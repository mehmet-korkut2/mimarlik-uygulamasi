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
