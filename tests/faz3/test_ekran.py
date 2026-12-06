import json

import cv2
from fastapi.testclient import TestClient

from mimarlik.faz3.ekran.sunucu import uygulama
from tests.faz3.test_asama1 import _resim


def _istemci(tmp_path, yerler=()):
    foto = tmp_path / "k.png"
    cv2.imwrite(str(foto), _resim())
    okuma = {"yerler": [dict(y, emin=False) for y in yerler]}
    return TestClient(uygulama(foto, okuma, tmp_path / "out", tmp_path / "kayit", "t"))


def test_cizim_oneri_kabul_denetim_dxf_ve_kayit(tmp_path):
    c = _istemci(tmp_path, [{"id": "y0", "kutu": [450, 30, 500, 56], "yon": 0, "deger": "800"},
                            {"id": "y1", "kutu": [40, 330, 90, 356], "yon": 90, "deger": "500"}])
    d = c.get("/durum").json()
    assert d["asama"] == "cizim" and d["oneri_duvarlar"]                    # Aşama 1 soluk öneri
    zincir = [(102, 98), (898, 103), (902, 597), (99, 602), (101, 101)]
    for a, b in zip(zincir, zincir[1:]):
        d = c.post("/duvar", json={"a": a, "b": b}).json()
        if d["oneri"] and d["oneri"][0]["deger"] in (800.0, 500.0):          # Enter: ilk öneriyi kabul
            w = next(x for x in d["duvarlar"] if x["id"] == d["son"])
            d = c.post("/ata", json={"P": w["a"], "Q": w["b"], "deger": d["oneri"][0]["deger"], "kaynak": "kabul",
                                     "yer": d["oneri"][0]["yer"]}).json()
    assert len(d["atamalar"]) == 2
    d = c.post("/cizim/tamam", json={}).json()
    n = 0
    while d["asama"] == "denetim" and n < 20:
        q = d["soru"]
        cev = "400" if q["tur"] == "boy" else q["secenekler"][0]
        d = c.post("/cevap", json={"id": q["id"], "cevap": cev}).json()
        n += 1
    assert d["asama"] == "bitti" and d["sonuc"]["dxf"]
    assert c.get("/dosya/dxf").status_code == 200
    olaylar = [json.loads(s) for s in (tmp_path / "kayit" / "t.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {o["tur"] for o in olaylar} >= {"basla", "duvar_ekle", "ata", "cizim_tamam", "bitti", "indir"}
    assert all("toplam_ms" in o for o in olaylar)


def test_hatali_girdi_asama_ve_host(tmp_path):
    c = _istemci(tmp_path)
    c.get("/durum")
    assert c.post("/duvar", json={"a": [100, 100], "b": [101, 100]}).status_code == 422      # çok kısa
    assert c.post("/duvar", json={"a": "x", "b": [1, 2]}).status_code == 422
    d = c.post("/duvar", json={"a": [100, 100], "b": [900, 100]}).json()
    assert c.post("/ata", json={"P": [100, 100], "Q": [900, 100], "deger": "12a"}).status_code == 422
    assert c.post("/duvar/tur", json={"id": d["son"], "cizgi": "kalin"}).status_code == 422
    d = c.post("/geri", json={}).json()
    assert d["duvarlar"] == []
    d = c.post("/duvar", json={"a": [100, 100], "b": [900, 100]}).json()
    r = c.post("/cizim/tamam", json={})
    assert r.status_code == 422 and "bağlı değil" in r.json()["detail"]          # oda kapanmadan bitmez
    assert len(c.get("/durum").json()["acik_uclar"]) == 2
    for a, b in [((900, 100), (900, 600)), ((900, 600), (100, 600)), ((100, 600), (100, 100))]:
        c.post("/duvar", json={"a": a, "b": b})
    assert c.post("/duvar", json={"a": [100, 100], "b": [900, 100]}).status_code == 422     # aynı duvar
    assert c.post("/cizim/tamam", json={}).status_code == 200
    assert c.post("/duvar", json={"a": [100, 100], "b": [100, 600]}).status_code == 409
    assert c.get("/durum", headers={"host": "evil.example"}).status_code == 400


def test_sayfa_sunucu_metnini_kacislar():
    """OCR metni ve notlar sayfaya kaçışlanarak girer (XSS): innerHTML'e giden sunucu alanları e(...) içinde."""
    from mimarlik.faz3.ekran.sunucu import SAYFA
    s = SAYFA.read_text(encoding="utf-8")
    assert "const e = s =>" in s
    for alan in ("o.metin", "q.metin", "n)", "mevcut.kaynak"):
        assert f"e({alan}" in s, alan
