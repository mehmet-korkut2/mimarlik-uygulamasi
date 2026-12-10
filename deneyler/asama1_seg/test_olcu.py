"""A4 ölçü sınıfı (sınıf 5) testleri: etiket, maske, görüntünün değişmediği, model 2 kanal."""

import json
import math
from pathlib import Path

import cv2
import numpy as np
import pytest

H = 10.0


def test_tik_parcalari_turleri():
    from deneyler.asama1_seg.sentetik import tik_parcalari
    p, u, n = (100.0, 100.0), (1.0, 0.0), (0.0, 1.0)
    egik = tik_parcalari(p, u, n, H, "egik")
    dik = tik_parcalari(p, u, n, H, "dik")
    ok = tik_parcalari(p, u, n, H, "ok")
    nokta = tik_parcalari(p, u, n, H, "nokta")
    assert len(egik) == 1 and math.dist(*egik[0]) == pytest.approx(0.6 * H)
    assert len(dik) == 1 and dik[0][0][0] == pytest.approx(100) and math.dist(*dik[0]) == pytest.approx(0.6 * H)
    assert len(ok) == 2
    assert len(nokta) == 1 and 0 < math.dist(*nokta[0]) <= 0.3 * H


def test_maske_olcu_sinifi_duvar_kazanir():
    from deneyler.asama1_seg.sentetik.maske import maske_ciz
    duvar = [{"id": "w", "a": (20, 50), "b": (180, 50), "cizgi": "tek", "kalinlik_px": 0.0}]
    olcu = [{"a": (20, 80), "b": (180, 80), "tur": "duvar_olcu"}, {"a": (100, 40), "b": (100, 90), "tur": "uzatma"}]
    m = maske_ciz((120, 200), duvar, H, olcu=olcu)
    assert m[80, 60] == 5 and m[50, 60] == 1
    assert m[50, 100] == 1                                # kesişimde duvar kazanır
    assert m[65, 100] == 5 and m[20, 100] == 0
    m0 = maske_ciz((120, 200), duvar, H)
    assert np.array_equal(np.where(m == 5, 0, m), m0)     # sınıf 1–4 değişmez


def test_uret_olcu_ogeleri_ve_maske():
    from deneyler.asama1_seg.sentetik import uret
    o = uret(3, 0, seviye="gercekci")
    e = o["etiket"]
    turler = {x["tur"] for x in e["olcu_ogeleri"]}
    assert "tik" in turler
    assert len(e["olcu_ogeleri"]) >= len(e["olcu_cizgileri"])
    assert (o["maske"] == 5).sum() > 0
    y = uret(3, 0, seviye="yalin")
    assert y["etiket"]["olcu_ogeleri"] == [] and (y["maske"] == 5).sum() == 0


def test_olcekle_olcu_ogeleri():
    from deneyler.asama1_seg.sentetik import uret
    from deneyler.asama1_seg.veri_seti import olcekle
    o = uret(3, 0, seviye="temiz")
    k = olcekle(o, 512)
    f = 512 / max(o["goruntu"].shape[:2])
    a0, a1 = o["etiket"]["olcu_ogeleri"][0]["a"], k["etiket"]["olcu_ogeleri"][0]["a"]
    assert a1[0] == pytest.approx(a0[0] * f) and a1[1] == pytest.approx(a0[1] * f)
    assert (k["maske"] == 5).sum() > 0


SEVIYE = Path(__file__).resolve().parents[2] / "dataset"


@pytest.mark.skipif(not (SEVIYE / "seviye_gercekci" / "bolunme.csv").exists(), reason="seviye veri seti yok")
@pytest.mark.parametrize("seviye", ["gercekci", "temiz"])
def test_goruntu_degismez(seviye):
    """Etiket eklemek görüntüyü değiştirmemeli: Aşama 1'de (ölçü etiketi yokken) üretilen seviye görüntüsüyle piksel
    piksel aynı (JPEG kodlaması dahil); maskenin sınıf 1–4'ü de aynı."""
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.sentetik import uret
    d = SEVIYE / f"seviye_{seviye}"
    kid = veri_seti.kimlikler(d)[0]
    plan = int(kid[1:7])
    o = veri_seti.olcekle(uret(plan, 0, seviye=seviye), 2048)
    ok, buf = cv2.imencode(".jpg", o["goruntu"], [cv2.IMWRITE_JPEG_QUALITY, 95])
    eski = cv2.imread(str(d / "images" / f"{kid}.jpg"), cv2.IMREAD_COLOR)
    assert np.array_equal(cv2.imdecode(buf, cv2.IMREAD_COLOR), eski)
    m_eski = cv2.imread(str(d / "masks" / f"{kid}.png"), cv2.IMREAD_UNCHANGED)
    assert np.array_equal(np.where(o["maske"] == 5, 0, o["maske"]), m_eski)


def test_model_iki_kanal_ve_kayip():
    import torch
    from deneyler.asama1_seg.egit import kayip_cok
    from deneyler.asama1_seg.model import model_kur
    m = model_kur("unet8", cikis=2)
    x = torch.rand(1, 3, 64, 64)
    assert m(x).shape == (1, 2, 64, 64)
    assert model_kur("unet8")(x).shape == (1, 1, 64, 64)
    y = torch.zeros(1, 2, 64, 64)
    L = kayip_cok(m(x), y, (1.0, 0.5))
    assert L.ndim == 0 and float(L) > 0


def test_hedef_kanallari():
    from deneyler.asama1_seg.egit import hedef
    m = np.array([[0, 1, 5], [2, 5, 1]], np.uint8)
    assert hedef(m, 1).shape == (1, 2, 3)
    t = hedef(m, 2)
    assert t.shape == (2, 2, 3)
    assert t[0].tolist() == [[0, 1, 0], [0, 0, 1]] and t[1].tolist() == [[0, 0, 1], [0, 1, 0]]


def test_olcekli_kanal():
    import torch
    from deneyler.asama1_seg.a4.cok_olcek import olcekli

    class Iki(torch.nn.Module):
        def forward(self, x):
            return torch.cat([torch.full_like(x[:, :1], 5.0), torch.full_like(x[:, :1], -5.0)], 1)
    g = np.full((64, 96, 3), 255, np.uint8)
    p0 = olcekli(Iki(), g, 96, cihaz="cpu")
    p1 = olcekli(Iki(), g, 96, cihaz="cpu", kanal=1)
    assert p0.shape == (64, 96) and p0.min() > 0.99 and p1.max() < 0.01


def test_olcu_kanal_olcumu():
    from deneyler.asama1_seg.a4.olcu_olc import olcu_piksel
    m = np.zeros((10, 10), np.uint8)
    m[2, :] = 5
    m[6, :] = 1
    p_o = np.zeros((10, 10), np.float32)
    p_o[2, :5] = 0.9                                      # ölçünün yarısı bulundu
    p_o[6, :2] = 0.8                                      # duvarın 2/10'u ölçü sanıldı
    p_o[8, :5] = 0.7                                      # 5 yanlış ölçü pikseli
    r = olcu_piksel(m, p_o)
    assert (r["tp"], r["fp"], r["fn"]) == (5, 7, 5)
    assert r["duvar_piksel"] == 10 and r["duvar_olcu_sanilan"] == 2


def test_duvar_parca_olcu_sanilan():
    from deneyler.asama1_seg.a4.olcu_olc import parca_olcu_sanilan
    from mimarlik.faz3.iskelet import Duvar, Iskelet
    d = Iskelet("", [Duvar("a", (10, 20), (90, 20)), Duvar("b", (10, 60), (90, 60))])
    p_o = np.zeros((100, 100), np.float32)
    p_o[15:26, 10:90] = 0.9                               # a tamamen ölçü sanıldı
    p_o[55:66, 10:30] = 0.9                               # b'nin 1/4'ü
    assert parca_olcu_sanilan(d, p_o, 10.0) == (1, 2)


def test_olcu_bastir():
    from deneyler.asama1_seg.a4.olcu_olc import olcu_bastir
    p = np.array([[0.9, 0.6, 0.2]], np.float32)
    q = np.array([[0.1, 0.7, 0.9]], np.float32)
    assert np.allclose(olcu_bastir(p, q), [[0.9, 0.0, 0.0]])
