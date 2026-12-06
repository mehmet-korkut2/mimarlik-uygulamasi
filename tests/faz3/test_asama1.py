"""Aşama 1, sentetik görsellerle (eşikler h'ye oranlı; gerçek krokiye göre ayar yok)."""

import cv2
import numpy as np

from mimarlik.faz3.asama1.iskelet_bul import iskelet_bul

H = 16.0


def _resim():
    img = np.full((700, 1000, 3), 235, np.uint8)
    mavi = (150, 60, 20)
    for (x0, y0, x1, y1) in [(100, 100, 900, 100), (900, 100, 900, 600), (900, 600, 100, 600), (100, 600, 100, 100)]:
        cv2.line(img, (x0, y0), (x1, y1), mavi, 5)
    cv2.line(img, (500, 100), (500, 300), mavi, 5)          # ara duvar, 300–380 kapı boşluğu
    cv2.line(img, (500, 380), (500, 600), mavi, 5)
    cv2.line(img, (100, 60), (900, 60), (170, 130, 110), 1)  # ince ölçü çizgisi
    cv2.putText(img, "425", (450, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (170, 130, 110), 1)
    return img


def test_iki_oda_ve_kapi_olcu_cizgisi_duvar_degil():
    isk = iskelet_bul(_resim(), [[440, 30, 500, 56]], H)
    assert len(isk.odalar) == 2, [o.duvarlar for o in isk.odalar]
    assert len(isk.acikliklar) == 1
    assert not any(abs(w.a[1] - 60) < 5 and abs(w.b[1] - 60) < 5 for w in isk.duvarlar)


def test_cift_cizgi_tek_duvar():
    img = np.full((500, 800, 3), 235, np.uint8)
    for y in (100, 116):
        cv2.line(img, (100, y), (700, y), (40, 40, 40), 3)
    for (x0, y0, x1, y1) in [(100, 100, 100, 400), (700, 100, 700, 400), (100, 400, 700, 400)]:
        cv2.line(img, (x0, y0), (x1, y1), (40, 40, 40), 3)
    isk = iskelet_bul(img, [], H)
    ust = [w for w in isk.duvarlar if abs(w.a[1] - w.b[1]) < 5 and w.a[1] < 150]
    assert len(ust) == 1 and ust[0].cizgi == "cift" and 12 <= ust[0].kalinlik_px <= 20


def test_soluk_defter_cizgileri_duvar_degil():
    img = _resim()
    for x in range(60, 1000, 45):                            # soluk dikey defter çizgileri
        cv2.line(img, (x, 0), (x + 20, 699), (200, 200, 200), 1)
    isk = iskelet_bul(img, [[440, 30, 500, 56]], H)
    assert len(isk.odalar) == 2
