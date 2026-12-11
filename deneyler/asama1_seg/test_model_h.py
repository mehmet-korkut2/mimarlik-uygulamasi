"""RAPOR_A4 §18: modelin kendi bulduğu duvarlardan h (a4/model_h.py)."""

import cv2
import numpy as np
import pytest

from deneyler.asama1_seg.a4.model_h import ORAN, kalem_genisligi, model_h

H0 = 28.0


def _bos():
    return np.full((1000, 1000, 3), 255, np.uint8)


def _yazi(g):                                       # ince çizgiler: kalem genişliği ~4 px
    for i in range(8):
        cv2.line(g, (100 + 60 * i, 850), (130 + 60 * i, 900), (0, 0, 0), 4)


def test_tek_cizgi():
    g = _bos()
    ws = []
    for y in (200, 400, 600):
        cv2.line(g, (100, y), (900, y), (0, 0, 0), 4)
        ws.append(((100.0, float(y)), (900.0, float(y))))
    _yazi(g)
    r = model_h(g, ws, H0)
    assert r["uslup"] == "tek" and not r["yedek"]
    assert 3 <= r["T_px"] <= 6
    assert r["h"] == pytest.approx(r["T_px"] / ORAN["tek"])


def test_cift_cizgi():
    g = _bos()
    ws = []
    for y in (200, 400, 600):
        cv2.line(g, (100, y - 15), (900, y - 15), (0, 0, 0), 4)
        cv2.line(g, (100, y + 15), (900, y + 15), (0, 0, 0), 4)
        ws.append(((100.0, float(y)), (900.0, float(y))))
    _yazi(g)
    r = model_h(g, ws, H0)
    assert r["uslup"] == "cift"
    assert 30 <= r["T_px"] <= 38


def test_dolu_kalin_bant_cift_sayilir():
    g = _bos()
    ws = []
    for y in (200, 400, 600):
        cv2.rectangle(g, (100, y - 14), (900, y + 14), (0, 0, 0), -1)
        ws.append(((100.0, float(y)), (900.0, float(y))))
    _yazi(g)
    assert model_h(g, ws, H0)["uslup"] == "cift"


def test_az_duvar_sabit_h_yedegi():
    r = model_h(_bos(), [((100.0, 100.0), (900.0, 100.0))], H0)
    assert r["yedek"] and r["h"] == H0


def test_kalem_genisligi():
    g = _bos()
    _yazi(g)
    from deneyler.asama1_seg.a4.kroki_h import koyuluk
    assert 3 <= kalem_genisligi(koyuluk(g)) <= 6
