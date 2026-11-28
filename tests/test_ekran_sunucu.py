"""mimarlik.ekran.sunucu: FastAPI uçları (sentetik veri ve fotoğrafla; gerçek fotoğraf gerekmez)."""

import cv2
import pytest
from fastapi.testclient import TestClient

from mimarlik.ekran.sunucu import uygulama
from mimarlik.ekran.veri import kaydet
from tests.sentetik import sentetik_kroki
from tests.test_ekran_veri import ornek


@pytest.fixture
def kurulum(tmp_path):
    veri, kayit, foto = tmp_path / "veri", tmp_path / "kayit", tmp_path / "foto"
    kaydet(ornek(), veri / "99_A.json")
    (foto / "ornekler").mkdir(parents=True)
    bgr, _ = sentetik_kroki()
    cv2.imwrite(str(foto / "ornekler" / "99.jpg"), bgr)
    return TestClient(uygulama(veri, kayit, foto)), kayit, foto


def test_kroki_ve_olay(kurulum):
    istemci, kayit, _ = kurulum
    r = istemci.get("/api/kroki/99", params={"kaynak": "A"})
    assert r.status_code == 200
    assert [y["id"] for y in r.json()["yerler"]] == ["y00", "y01", "y02"]
    assert istemci.get("/foto/99").headers["content-type"] == "image/jpeg"
    r = istemci.post("/api/olay", json={"kisi": "deneme", "kroki": "99", "kaynak": "A", "rol": "pilot",
                                        "yer": "y01", "tur": "aday_secimi", "sure_ms": 1200, "eski": "1,5 20",
                                        "yeni": "1,5 26"})
    assert r.status_code == 200
    assert len((kayit / "deneme" / "99.jsonl").read_text(encoding="utf-8").splitlines()) == 1


def test_gecersiz_olay_422(kurulum):
    istemci, _, _ = kurulum
    r = istemci.post("/api/olay", json={"kisi": "deneme", "kroki": "99", "tur": "tıklama"})
    assert r.status_code == 422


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


def test_okuma_verisi_yoksa_404(kurulum):
    istemci, _, _ = kurulum
    r = istemci.get("/api/kroki/98", params={"kaynak": "A"})
    assert r.status_code == 404 and "hata" in r.json()
