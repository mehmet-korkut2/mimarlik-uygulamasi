import cv2
import numpy as np

from mimarlik.faz3.iskelet import Duvar, koyuluk
from mimarlik.faz3.oturt import oturt, uclari_kesistir


def _kagit():
    return np.full((400, 400, 3), 245, np.uint8)


def _uzaklik(p, a, b):
    a, b, p = np.array(a, float), np.array(b, float), np.array(p, float)
    u = (b - a) / np.linalg.norm(b - a)
    d = p - a
    return abs(u[0] * d[1] - u[1] * d[0])


def test_tek_cizgi_tiklama_gurultusu():
    g = _kagit()
    cv2.line(g, (50, 100), (350, 104), (30, 30, 30), 3)
    o = oturt(koyuluk(g), (50, 112), (350, 95), h=16)
    assert o.cizgi == "tek" and o.kalinlik_px is None and o.oturdu
    assert _uzaklik(o.a, (50, 100), (350, 104)) < 1.5 and _uzaklik(o.b, (50, 100), (350, 104)) < 1.5
    assert abs(o.a[0] - 50) < 1 and abs(o.b[0] - 350) < 1        # boyuna tıklanan yerde kalır


def test_cift_cizgi_orta_ve_kalinlik():
    g = _kagit()
    cv2.line(g, (40, 200), (360, 200), (30, 30, 30), 3)
    cv2.line(g, (40, 214), (360, 214), (30, 30, 30), 3)
    o = oturt(koyuluk(g), (40, 210), (360, 203), h=16)
    assert o.cizgi == "cift" and abs(o.kalinlik_px - 14) <= 2
    assert abs(o.a[1] - 207) <= 1.5 and abs(o.b[1] - 207) <= 1.5


def test_tarali_cift_cizgi():
    g = _kagit()
    cv2.line(g, (40, 200), (360, 200), (30, 30, 30), 2)             # iki yüz + arada çapraz tarama
    cv2.line(g, (40, 211), (360, 211), (30, 30, 30), 2)
    for x in range(40, 360, 6):
        cv2.line(g, (x, 211), (x + 8, 200), (90, 90, 90), 1)
    o = oturt(koyuluk(g), (40, 196), (360, 214), h=16)
    assert o.cizgi == "cift" and abs(o.kalinlik_px - 11) <= 2
    assert abs(o.a[1] - 205.5) <= 1.5 and abs(o.b[1] - 205.5) <= 1.5


def test_kalin_tek_cizgi_cift_sayilmaz():
    g = _kagit()
    cv2.line(g, (40, 200), (360, 200), (30, 30, 30), 8)            # kalın kalem: ~0,5 h, çukur yok
    o = oturt(koyuluk(g), (40, 205), (360, 195), h=16)
    assert o.cizgi == "tek" and abs(o.a[1] - 200) <= 1.5


def test_soluk_defter_cizgisi_cift_sayilmaz():
    g = _kagit()
    cv2.line(g, (40, 200), (360, 200), (30, 30, 30), 3)
    cv2.line(g, (0, 212), (399, 212), (215, 205, 190), 1)          # defter çizgisi: soluk
    o = oturt(koyuluk(g), (40, 205), (360, 205), h=16)
    assert o.cizgi == "tek" and abs(o.a[1] - 200) <= 1.5


def test_bos_yer_oturmadi():
    o = oturt(koyuluk(_kagit()), (40, 205), (360, 205), h=16)
    assert not o.oturdu and o.a == (40.0, 205.0)                   # mürekkep yoksa tıklama korunur


def test_uclari_kesistir_kose():
    dikey = Duvar("v", (50.0, 100.0), (50.0, 300.0), "tek")
    a, b = uclari_kesistir((54.0, 101.0), (300.0, 103.0), [dikey], pay=20)
    assert abs(a[0] - 50) < 0.5 and abs(b[0] - 300) < 1e-9          # yalnız yakın uç kesişime gider
    a, b = uclari_kesistir((150.0, 101.0), (300.0, 103.0), [dikey], pay=20)
    assert a == (150.0, 101.0)                                     # uzaksa dokunmaz
