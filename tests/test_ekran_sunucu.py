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


# --- Görev 4: yazma kuralları, çift cevap, emin düzeltme, ekleme ------------------------------------------

def test_ayni_yer_iki_kez_tek_cevap(kurulum):
    istemci, kayit, _ = kurulum
    assert istemci.post("/api/olay", json=olay()).status_code == 200
    r = istemci.post("/api/olay", json=olay(tur="onay", yeni="1,5 20"))
    assert r.status_code == 409 and "hata" in r.json()
    assert len(satirlar(kayit, "mimar", "99")) == 1


def test_yazma_gecersiz_deger_reddedilir(kurulum):
    istemci, kayit, _ = kurulum
    for kotu in ("12o", "", " 12", "45+", "1,", "12  3", None):
        assert istemci.post("/api/olay", json=olay(tur="yazma", yeni=kotu)).status_code == 422, kotu
    assert not (kayit / "mimar" / "99.jsonl").exists()


def test_arti_kabul_ve_hesaplanir(kurulum):
    istemci, kayit, _ = kurulum
    assert istemci.post("/api/olay", json=olay(tur="yazma", yeni="45+2")).status_code == 200
    assert istemci.post("/api/olay", json=olay(yer="y02", tur="yazma", yeni="1,5+0,5 20")).status_code == 200
    s = satirlar(kayit, "mimar", "99")
    assert (s[0]["yeni"], s[0]["yeni_deger"]) == ("45+2", "47")
    assert (s[1]["yeni"], s[1]["yeni_deger"]) == ("1,5+0,5 20", "2 20")


def test_aday_ve_sayi_yok_yeni_deger(kurulum):
    istemci, kayit, _ = kurulum
    istemci.post("/api/olay", json=olay())
    istemci.post("/api/olay", json=olay(yer="y02", tur="sayi_yok", yeni=None))
    s = satirlar(kayit, "mimar", "99")
    assert s[0]["yeni_deger"] == "1,5 26" and s[1]["yeni_deger"] is None


def test_emin_duzeltme_tekrar_yazilabilir(kurulum):
    istemci, kayit, _ = kurulum
    for yeni in ("126", "128", None):
        assert istemci.post("/api/olay", json=olay(yer="y00", tur="emin_duzeltme", eski="120",
                                                   yeni=yeni)).status_code == 200
    assert [x["yeni_deger"] for x in satirlar(kayit, "mimar", "99")] == ["126", "128", None]
    assert istemci.post("/api/olay", json=olay(yer="y00", tur="emin_duzeltme", yeni="12a")).status_code == 422


def test_ekleme_kutu_ister(kurulum):
    istemci, kayit, _ = kurulum
    ek = olay(yer="e1", tur="ekleme", eski=None, yeni="85")
    assert istemci.post("/api/olay", json=ek).status_code == 422               # kutu yok
    assert istemci.post("/api/olay", json={**ek, "kutu": [1, 2, 3]}).status_code == 422
    assert istemci.post("/api/olay", json={**ek, "yer": "y9", "kutu": [1, 2, 30, 40]}).status_code == 422
    assert istemci.post("/api/olay", json={**ek, "kutu": [1, 2, 30, 40]}).status_code == 200
    assert istemci.post("/api/olay", json={**ek, "kutu": [1, 2, 30, 40]}).status_code == 409   # aynı e1
    assert satirlar(kayit, "mimar", "99")[0]["kutu"] == [1, 2, 30, 40]


# --- Görev 5: açılış, geçmiş (kaldığın yerden devam), ara, bitti -------------------------------------------

def test_acilis_gecmis_ara_bitti(kurulum, tmp_path):
    istemci, kayit, _ = kurulum
    r = istemci.post("/api/acilis", json={"kisi": "mimar", "kroki": "04"})
    assert r.status_code == 200 and "kaynak" not in r.text and '"B"' not in r.text
    istemci.post("/api/olay", json=olay(kroki="04"))
    g = istemci.get("/api/gecmis/04", params={"kisi": "mimar"})
    assert g.status_code == 200 and [o["yer"] for o in g.json()] == ["y01"]
    assert "kaynak" not in g.text and "rol" not in g.json()[0]
    assert istemci.post("/api/ara", json={"kisi": "mimar", "kroki": "04", "ms": 5000}).status_code == 200
    assert istemci.post("/api/ara", json={"kisi": "mimar", "kroki": "04", "ms": -1}).status_code == 422
    b = istemci.post("/api/bitti", json={"kisi": "mimar", "kroki": "04", "son_sayilar": [], "hazir_onayi": True})
    assert b.status_code == 200
    assert b.json()["plan_mesaji"] == "Bu kroki için plan henüz kurulamıyor (çok oda / eğik duvar, Faz 3)"
    assert "kaynak" not in b.text and '"B"' not in b.text
    assert (tmp_path / "yedek" / "mimar" / "04_ozet.json").exists()   # göreli yedek, ayar dosyasının yanında
    oturum = istemci.get("/api/oturum/mimar").json()
    assert next(k for k in oturum if k["kod"] == "04")["bitti"] is True


def test_bitti_acilissiz_ve_yabanci_kisi(kurulum):
    istemci, _, _ = kurulum
    assert istemci.post("/api/bitti", json={"kisi": "misafir", "kroki": "04", "son_sayilar": [], "hazir_onayi": True}).status_code == 422
    assert istemci.post("/api/bitti", json={"kisi": "mimar", "kroki": "04", "son_sayilar": "x"}).status_code == 422


# --- Son inceleme: Bitti son durumdur; ikinci "yanlış duvar" sayılmaz; kalan süre etkin süreye girer --------

def test_bittiden_sonra_olay_ara_ve_ikinci_bitti_reddedilir(kurulum):
    istemci, kayit, _ = kurulum
    istemci.post("/api/acilis", json={"kisi": "mimar", "kroki": "04"})
    istemci.post("/api/olay", json=olay(kroki="04"))
    assert istemci.post("/api/bitti", json={"kisi": "mimar", "kroki": "04", "son_sayilar": [],
                                            "kalan_ms": 4000, "hazir_onayi": True}).status_code == 200
    assert istemci.post("/api/olay", json=olay(kroki="04", yer="y02", tur="sayi_yok", yeni=None)).status_code == 409
    assert istemci.post("/api/ara", json={"kisi": "mimar", "kroki": "04", "ms": 10}).status_code == 409
    assert istemci.post("/api/bitti", json={"kisi": "mimar", "kroki": "04", "son_sayilar": [], "hazir_onayi": True}).status_code == 409
    ozet = json.loads((kayit / "mimar" / "04_ozet.json").read_text(encoding="utf-8"))
    assert ozet["son_ms"] == 4000 and ozet["etkin_ms"] == 1200 + 4000
    assert len(satirlar(kayit, "mimar", "04")) == 1


def test_kalan_ms_dogrulanir(kurulum):
    istemci, _, _ = kurulum
    istemci.post("/api/acilis", json={"kisi": "mimar", "kroki": "04"})
    r = istemci.post("/api/bitti", json={"kisi": "mimar", "kroki": "04", "son_sayilar": [], "kalan_ms": -5, "hazir_onayi": True})
    assert r.status_code == 422


def test_yanlis_duvar_ikinci_kez_sayilmaz(kurulum):
    istemci, kayit, _ = kurulum
    bd = olay(tur="baglama_yanlis", yeni=None)
    assert istemci.post("/api/olay", json=bd).status_code == 200
    assert istemci.post("/api/olay", json=bd).status_code == 409
    assert len(satirlar(kayit, "mimar", "99")) == 1


# --- Ölçüm v2: onaysız "Bitti" yok; aşama olayı ------------------------------------------------------------

@pytest.mark.parametrize("onay", [None, False, "evet", 1])
def test_bitti_hazir_onayi_olmadan_reddedilir(kurulum, onay):
    istemci, kayit, _ = kurulum
    istemci.post("/api/acilis", json={"kisi": "mimar", "kroki": "04"})
    govde = {"kisi": "mimar", "kroki": "04", "son_sayilar": []}
    if onay is not None:
        govde["hazir_onayi"] = onay
    r = istemci.post("/api/bitti", json=govde)
    assert r.status_code == 422 and "AutoCAD" in r.json()["hata"]
    assert istemci.get("/api/oturum/mimar").json()[1]["bitti"] is False


def test_bitti_hazir_onayi_ozete_yazilir(kurulum):
    istemci, kayit, _ = kurulum
    istemci.post("/api/acilis", json={"kisi": "mimar", "kroki": "04"})
    assert istemci.post("/api/bitti", json={"kisi": "mimar", "kroki": "04", "son_sayilar": [],
                                            "hazir_onayi": True}).status_code == 200
    assert json.loads((kayit / "mimar" / "04_ozet.json").read_text(encoding="utf-8"))["hazir_onayi"] is True


def test_asama_olayi_ve_alani(kurulum):
    istemci, kayit, _ = kurulum
    assert istemci.post("/api/olay", json=olay(asama=1)).status_code == 200
    assert istemci.post("/api/olay", json=olay(yer="asama", tur="asama", eski=1, yeni=2, asama=1)).status_code == 200
    assert istemci.post("/api/olay", json=olay(yer="asama", tur="asama", eski=2, yeni=2, asama=2)).status_code == 422
    assert istemci.post("/api/olay", json=olay(yer="y02", asama=5)).status_code == 422
    s = satirlar(kayit, "mimar", "99")
    assert [(o["tur"], o.get("asama")) for o in s] == [("aday_secimi", 1), ("asama", 1)]
    g = istemci.get("/api/gecmis/99", params={"kisi": "mimar"}).json()
    assert g[1]["tur"] == "asama" and g[1]["yeni"] == 2      # kaldığın yerden devam: aşama geri kurulur


# --- Önbellek (pilot, 2026-12-06): ekran güncellenince tarayıcı eski CSS/JS'i kullanmasın ------------------

@pytest.mark.parametrize("yol", ["/", "/static/index.html", "/static/ekran.css", "/static/ekran.js",
                                 "/static/akis.js"])
def test_ekran_dosyalari_onbellege_alinmaz(kurulum, yol):
    istemci, _, _ = kurulum
    r = istemci.get(yol)
    assert r.status_code == 200
    assert r.headers["cache-control"] == "no-cache"      # her açılışta sunucuya sorulur (değişmediyse 304)


def test_degismeyen_statik_dosya_304(kurulum):
    istemci, _, _ = kurulum
    ilk = istemci.get("/static/ekran.js")
    r = istemci.get("/static/ekran.js", headers={"If-None-Match": ilk.headers["etag"]})
    assert r.status_code == 304 and r.headers["cache-control"] == "no-cache"


def test_fotograf_onbellek_basligi_almaz(kurulum):
    istemci, _, _ = kurulum
    assert "cache-control" not in istemci.get("/foto/99").headers   # fotoğraf değişmez; önbellekte kalabilir
