"""mimarlik.ekran.kayit: her düzeltme anında JSONL'e yazılır."""

import json

import pytest

from mimarlik.ekran.kayit import TURLER, deger_hesapla, olay_yaz


def olay(**ek):
    o = {"kisi": "deneme", "kroki": "04", "kaynak": "A", "rol": "pilot", "yer": "y07", "tur": "aday_secimi",
         "sure_ms": 4210, "eski": "65", "yeni": "85"}
    o.update(ek)
    return o


def test_turler():
    assert TURLER == ("onay", "aday_secimi", "yazma", "sayi_yok", "emin_duzeltme", "ekleme", "kapi_cevabi",
                      "baglama_yanlis", "asama")


def test_olay_satiri_yazilir(tmp_path):
    yol = olay_yaz(tmp_path, olay())
    assert yol == tmp_path / "deneme" / "04.jsonl"
    satirlar = yol.read_text(encoding="utf-8").splitlines()
    assert len(satirlar) == 1
    kayit = json.loads(satirlar[0])
    assert {k: v for k, v in kayit.items() if k not in ("zaman", "yeni_deger")} == olay()
    assert kayit["yeni_deger"] == "85"
    assert kayit["zaman"][:2] == "20"
    olay_yaz(tmp_path, olay(yer="y08"))
    assert len(yol.read_text(encoding="utf-8").splitlines()) == 2


def test_bilinmeyen_tur_hata(tmp_path):
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay(tur="tıklama"))


def test_eksik_alan_ve_rol_hata(tmp_path):
    eksik = olay()
    del eksik["sure_ms"]
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, eksik)
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay(rol="misafir"))


@pytest.mark.parametrize("kisi", ["../x", "a/b", "a\\b", ""])
def test_yol_kacisi_reddedilir(tmp_path, kisi):
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay(kisi=kisi))


@pytest.mark.parametrize("metin, beklenen", [("120", "120"), ("45+2", "47"), ("1,5+0,5 20", "2 20"),
                                             ("236,5", "236,5"), ("45 + 2", "47"), ("1000000+0,25", "1000000,25"),
                                             ("0,1+0,2", "0,3"), ("90 15", "90 15")])
def test_deger_hesapla(metin, beklenen):
    assert deger_hesapla(metin) == beklenen


@pytest.mark.parametrize("metin", ["12o", "", " 12", "45+", "1,", "12  3", "+5", "1.5", None])
def test_deger_hesapla_hata(metin):
    with pytest.raises(ValueError):
        deger_hesapla(metin)


# --- İnceleme bulguları 4, 7, 9 ---------------------------------------------------------------------------

def test_zaman_sunucunun_ve_fazla_alan_atilir(tmp_path):
    yol = olay_yaz(tmp_path, olay(zaman="1999-01-01T00:00:00", gizli="x", kutu=None))
    kayit = json.loads(yol.read_text(encoding="utf-8"))
    assert not kayit["zaman"].startswith("1999") and "gizli" not in kayit


@pytest.mark.parametrize("sure", ["abc", -5, None, 1.5, True])
def test_sure_ms_negatif_olmayan_tamsayi(tmp_path, sure):
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay(sure_ms=sure))


def test_degismeyen_emin_duzeltme_reddedilir(tmp_path):
    with pytest.raises(ValueError, match="değişiklik"):
        olay_yaz(tmp_path, olay(tur="emin_duzeltme", eski="85", yeni="85"))
    with pytest.raises(ValueError, match="değişiklik"):
        olay_yaz(tmp_path, olay(tur="emin_duzeltme", eski=None, yeni=None))


def test_bozuk_son_satir_yazmayi_durdurmaz(tmp_path):
    yol = olay_yaz(tmp_path, olay())
    with yol.open("a", encoding="utf-8") as f:
        f.write('{"zaman": "2026-11-29T01:00", "kisi": "den')   # elektrik kesintisinde yarım kalmış satır
    olay_yaz(tmp_path, olay(yer="y09"))
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay())                              # ilk satır hâlâ okunuyor: çift cevap yakalanır


# --- Görev 5: özet (ilk açılış, ara, bitiş, boşta, yedek) ---------------------------------------------------

from datetime import datetime, timedelta  # noqa: E402

from mimarlik.ekran.kayit import acilis, ara, bitir, ozet_yolu  # noqa: E402

T0 = datetime(2026, 12, 1, 10, 0, 0).astimezone()


def _olay_satiri(kok, zaman, **ek):
    yol = kok / "pilot" / "04.jsonl"
    yol.parent.mkdir(parents=True, exist_ok=True)
    o = {"zaman": zaman.isoformat(timespec="milliseconds"), **olay(kisi="pilot", **ek)}
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")


def test_yeniden_acinca_ilk_acilis_korunur(tmp_path):
    ilk = acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0)
    ikinci = acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0 + timedelta(hours=1))
    assert ikinci["ilk_acilis"] == ilk["ilk_acilis"] == T0.isoformat(timespec="milliseconds")
    assert ikinci["acilislar"] == 2
    assert ozet_yolu(tmp_path, "pilot", "04") == tmp_path / "pilot" / "04_ozet.json"


def test_toplam_aradan_dusulur(tmp_path):
    acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0)
    ara(tmp_path, "pilot", "04", 60000, simdi=T0 + timedelta(minutes=3))
    o = bitir(tmp_path, "pilot", "04", [], tmp_path / "yedek", simdi=T0 + timedelta(minutes=5))
    assert o["ara_ms"] == 60000
    assert o["toplam_ms"] == 5 * 60000 - 60000


def test_bosta_isaretlenir(tmp_path):
    acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0)
    _olay_satiri(tmp_path, T0 + timedelta(seconds=10), yer="y01")
    _olay_satiri(tmp_path, T0 + timedelta(seconds=160), yer="y02")     # 150 s sessizlik
    _olay_satiri(tmp_path, T0 + timedelta(seconds=400), yer="y03")     # 240 s, ama 200 s'si ara: boşta değil
    ara(tmp_path, "pilot", "04", 200000, simdi=T0 + timedelta(seconds=390))
    o = bitir(tmp_path, "pilot", "04", [], tmp_path / "yedek", simdi=T0 + timedelta(seconds=420))
    assert [round(b["ms"] / 1000) for b in o["bosta"]] == [150]
    assert o["etkin_ms"] == sum(olay()["sure_ms"] for _ in range(3))


def test_bitince_yedege_kopyalanir(tmp_path):
    acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0)
    _olay_satiri(tmp_path, T0 + timedelta(seconds=10))
    son = [{"yer": "y01", "kutu": [1, 2, 3, 4], "deger": "45+2", "tur": "olcu"}]
    o = bitir(tmp_path, "pilot", "04", son, tmp_path / "yedek", simdi=T0 + timedelta(seconds=30))
    assert o["bitis"] and o["son_sayilar"][0]["deger_hesaplanan"] == "47"
    assert (tmp_path / "yedek" / "pilot" / "04.jsonl").exists()
    assert json.loads((tmp_path / "yedek" / "pilot" / "04_ozet.json").read_text(encoding="utf-8"))["bitis"]


def test_yedek_yazilamazsa_bitis_yine_kaydedilir(tmp_path):
    acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0)
    engel = tmp_path / "yedek_dosya"
    engel.write_text("klasör değil", encoding="utf-8")          # yedek "klasörü" aslında dosya: OSError
    o = bitir(tmp_path, "pilot", "04", [], engel, simdi=T0 + timedelta(seconds=30))
    assert o["bitis"] and o["yedek_hatasi"]
    assert json.loads(ozet_yolu(tmp_path, "pilot", "04").read_text(encoding="utf-8"))["bitis"]


# --- Ölçüm v2: aşamalar (1 programın soruları, 2 eksik sayılar, 3 son kontrol) ve hazır onayı ----------------

def test_asama_alani_yazilir(tmp_path):
    yol = olay_yaz(tmp_path, olay(asama=2))
    assert json.loads(yol.read_text(encoding="utf-8"))["asama"] == 2


@pytest.mark.parametrize("asama", [0, 4, "2", None, 1.5])
def test_asama_alani_1_2_3_olmali(tmp_path, asama):
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay(asama=asama))


def test_asama_gecisi_olay_olarak_yazilir(tmp_path):
    yol = olay_yaz(tmp_path, olay(yer="asama", tur="asama", eski=1, yeni=2, asama=1))
    k = json.loads(yol.read_text(encoding="utf-8"))
    assert (k["tur"], k["eski"], k["yeni"], k["yeni_deger"], k["asama"]) == ("asama", 1, 2, 2, 1)
    olay_yaz(tmp_path, olay(yer="asama", tur="asama", eski=2, yeni=1, asama=2))   # geri dönüş: tekrar yazılır


@pytest.mark.parametrize("eski,yeni", [(1, 1), (0, 1), (3, 4), ("1", 2), (1, None)])
def test_gecersiz_asama_gecisi(tmp_path, eski, yeni):
    with pytest.raises(ValueError):
        olay_yaz(tmp_path, olay(yer="asama", tur="asama", eski=eski, yeni=yeni))


def test_hazir_onayi_ozete_yazilir(tmp_path):
    acilis(tmp_path, "pilot", "04", "A", "pilot", simdi=T0)
    o = bitir(tmp_path, "pilot", "04", [], tmp_path / "yedek", simdi=T0 + timedelta(seconds=30), hazir_onayi=True)
    assert o["hazir_onayi"] is True
    acilis(tmp_path, "pilot", "05", "A", "pilot", simdi=T0)
    assert bitir(tmp_path, "pilot", "05", [], tmp_path / "yedek", simdi=T0)["hazir_onayi"] is False
