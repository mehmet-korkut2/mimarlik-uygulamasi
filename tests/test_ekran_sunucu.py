"""mimarlik.ekran.sunucu: FastAPI uçları (sentetik veri ve fotoğrafla; gerçek fotoğraf gerekmez)."""

import json
from dataclasses import replace

import cv2
import pytest
from fastapi.testclient import TestClient

from mimarlik.ekran.sunucu import uygulama
from mimarlik.ekran.veri import kaydet
from tests.sentetik import sentetik_kroki
from tests.test_ekran_veri import ornek

AYAR = {"yedek_klasoru": "yedek",
        "kisiler": {"mimar": {"isinma": "02", "sira": ["04", "99"], "kaynak": {"04": "B", "99": "A"}},
                    "iç mimar": {"isinma": "02", "sira": ["99", "04"], "kaynak": {"04": "A", "99": "B"}},
                    "pilot": {"isinma": "02", "sira": ["99"], "kaynak": {"99": "A"}, "olcume_girmez": True}}}


@pytest.fixture
def kurulum(tmp_path):
    veri, kayit, foto = tmp_path / "veri", tmp_path / "kayit", tmp_path / "foto"
    (foto / "ornekler").mkdir(parents=True)
    bgr, _ = sentetik_kroki()
    for kod in ("04", "99"):
        for kaynak in ("A", "B"):
            kaydet(replace(ornek(), kroki=kod, kaynak=kaynak, fotograf=f"ornekler/{kod}.jpg"),
                   veri / f"{kod}_{kaynak}.json")
        cv2.imwrite(str(foto / "ornekler" / f"{kod}.jpg"), bgr)
    ayar = tmp_path / "olcum.json"
    ayar.write_text(json.dumps(AYAR, ensure_ascii=False), encoding="utf-8")
    return TestClient(uygulama(veri, kayit, foto, ayar)), kayit, foto


def olay(**ek):
    o = {"kisi": "mimar", "kroki": "99", "yer": "y01", "tur": "aday_secimi", "sure_ms": 1200,
         "eski": "1,5 20", "yeni": "1,5 26"}
    o.update(ek)
    return o


def satirlar(kayit, kisi, kroki):
    return [json.loads(s) for s in (kayit / kisi / f"{kroki}.jsonl").read_text(encoding="utf-8").splitlines()]


def test_kroki_ve_olay(kurulum):
    istemci, kayit, _ = kurulum
    r = istemci.get("/api/kroki/99", params={"kisi": "mimar"})
    assert r.status_code == 200
    assert [y["id"] for y in r.json()["yerler"]] == ["y00", "y01", "y02"]
    assert istemci.get("/foto/99").headers["content-type"] == "image/jpeg"
    assert istemci.post("/api/olay", json=olay()).status_code == 200
    s = satirlar(kayit, "mimar", "99")
    assert len(s) == 1 and s[0]["kaynak"] == "A" and s[0]["rol"] == "olcum"


def test_yanitta_kaynak_yok(kurulum):
    istemci, _, _ = kurulum
    r = istemci.get("/api/kroki/04", params={"kisi": "mimar"})
    assert r.status_code == 200
    assert "kaynak" not in r.json()
    assert '"A"' not in r.text and '"B"' not in r.text


def test_olaya_kaynak_sunucuda_eklenir(kurulum):
    istemci, kayit, _ = kurulum
    assert istemci.post("/api/olay", json=olay(kroki="04", kaynak="A", rol="pilot")).status_code == 200
    s = satirlar(kayit, "mimar", "04")[0]
    assert s["kaynak"] == "B" and s["rol"] == "olcum"   # istemcinin gönderdiği yok sayılır


def test_pilot_ve_isinma_rolu(kurulum):
    istemci, kayit, _ = kurulum
    istemci.post("/api/olay", json=olay(kisi="pilot"))
    assert satirlar(kayit, "pilot", "99")[0]["rol"] == "pilot"


def test_kisiler_ve_oturum(kurulum):
    istemci, _, _ = kurulum
    assert istemci.get("/api/kisiler").json() == ["mimar", "iç mimar", "pilot"]
    r = istemci.get("/api/oturum/pilot")
    assert r.json() == [{"kod": "02", "rol": "isinma", "hazir": False, "bitti": False},
                        {"kod": "99", "rol": "pilot", "hazir": True, "bitti": False}]
    assert [k["kod"] for k in istemci.get("/api/oturum/iç mimar").json()] == ["02", "99", "04"]
    assert "kaynak" not in r.text


def test_bilinmeyen_kisi_ve_listede_olmayan_kroki(kurulum):
    istemci, _, _ = kurulum
    assert istemci.get("/api/oturum/misafir").status_code == 404
    assert istemci.get("/api/kroki/99", params={"kisi": "misafir"}).status_code == 404
    r = istemci.get("/api/kroki/98", params={"kisi": "mimar"})
    assert r.status_code == 404 and "hata" in r.json()
    assert istemci.post("/api/olay", json=olay(kisi="misafir")).status_code == 422
    assert istemci.post("/api/olay", json=olay(kroki="98")).status_code == 422


def test_gecersiz_olay_422(kurulum):
    istemci, _, _ = kurulum
    assert istemci.post("/api/olay", json=olay(tur="tıklama")).status_code == 422


def test_index_html(kurulum):
    istemci, _, _ = kurulum
    r = istemci.get("/")
    assert r.status_code == 200 and "<html" in r.text.lower()


def test_fotograf_yoksa_404_ve_mesaj(kurulum):
    istemci, _, foto = kurulum
    (foto / "ornekler" / "99.jpg").unlink()
    r = istemci.get("/foto/99")
    assert r.status_code == 404
    assert "Fotoğraf bulunamadı: ornekler/99.jpg" in r.json()["hata"]
