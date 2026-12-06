import json

import cv2
from fastapi.testclient import TestClient

from mimarlik.faz3.ekran.sunucu import uygulama
from tests.faz3.test_asama1 import _resim


def test_iskelet_soru_cevap_dongusu_ve_kayit(tmp_path):
    foto = tmp_path / "k.png"
    cv2.imwrite(str(foto), _resim())
    okuma = {"yerler": [{"id": "y0", "kutu": [440, 30, 500, 56], "yon": 0, "deger": "425", "emin": False}]}
    c = TestClient(uygulama(foto, okuma, tmp_path / "out", tmp_path / "kayit", "t"))
    d = c.get("/durum").json()
    assert d["asama"] == "iskelet" and d["duvarlar"]
    d = c.post("/iskelet/ekle", json={"a": [100, 650], "b": [900, 650]}).json()
    d = c.post("/iskelet/sil", json={"id": d["duvarlar"][-1]["id"]}).json()
    d = c.post("/iskelet/tamam", json={}).json()
    n = 0
    while d["asama"] == "sorular" and n < 60:
        q = d["soru"]
        cev = "400" if q["tur"] in ("okuma", "boy") else q["secenekler"][0]
        d = c.post("/cevap", json={"id": q["id"], "cevap": cev}).json()
        n += 1
    assert d["asama"] == "bitti" and d["sonuc"]["dxf"]
    assert c.get("/dosya/dxf").status_code == 200
    satirlar = (tmp_path / "kayit" / "t.jsonl").read_text(encoding="utf-8").splitlines()
    assert {json.loads(s)["tur"] for s in satirlar} >= {"duvar_ekle", "duvar_sil", "iskelet_tamam", "bitti"}


def test_eklenen_duvar_odayi_kapatir_ve_asama_korunur(tmp_path):
    foto = tmp_path / "k.png"
    cv2.imwrite(str(foto), _resim())
    c = TestClient(uygulama(foto, {"yerler": []}, tmp_path / "out", tmp_path / "kayit", "t"))
    d = c.get("/durum").json()
    alt = [w for w in d["duvarlar"] if w["cizgi"] != "yok" and abs(w["a"][1] - w["b"][1]) < 5 and w["a"][1] > 550]
    for w in alt:
        d = c.post("/iskelet/sil", json={"id": w["id"]}).json()
    d = c.post("/iskelet/ekle", json={"a": [101.7, 598.6], "b": [898.4, 601.3]}).json()   # 1–2 px kayık tıklama
    d = c.post("/iskelet/tamam", json={}).json()
    assert len(d["odalar"]) >= 1
    assert c.post("/iskelet/sil", json={"id": "x"}).status_code == 409
    if d["soru"] and d["soru"]["tur"] in ("okuma", "boy"):
        assert c.post("/cevap", json={"id": d["soru"]["id"], "cevap": "12a"}).status_code == 422
    assert c.get("/durum", headers={"host": "evil.example"}).status_code == 400
