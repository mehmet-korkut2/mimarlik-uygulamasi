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
                      "baglama_yanlis")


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
