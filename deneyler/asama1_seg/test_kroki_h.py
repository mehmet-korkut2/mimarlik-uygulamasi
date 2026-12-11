"""Kroki başına h: duvar kalınlığını dik kesit profilinden ölçme (a4/kroki_h.py)."""

import cv2
import numpy as np
import pytest


def _kagit(n=400):
    return np.full((n, n), 235, np.uint8)


def test_tek_cizgi_kalinligi():
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinligi, koyuluk
    g = _kagit()
    cv2.rectangle(g, (50, 198), (350, 202), 40, -1)                         # 5 px
    t = duvar_kalinligi(koyuluk(g), (50, 200), (350, 200), cift=False)
    assert t == pytest.approx(5, abs=1.5)


def test_cift_cizgi_dis_kenardan_dis_kenara():
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinligi, koyuluk
    g = _kagit()
    cv2.rectangle(g, (50, 189), (350, 191), 40, -1)
    cv2.rectangle(g, (50, 209), (350, 211), 40, -1)
    t = duvar_kalinligi(koyuluk(g), (50, 200), (350, 200), cift=True)
    assert t == pytest.approx(23, abs=2)


def test_dolu_kalin_duvar():
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinligi, koyuluk
    g = _kagit()
    cv2.rectangle(g, (50, 188), (350, 212), 50, -1)
    t = duvar_kalinligi(koyuluk(g), (50, 200), (350, 200), cift=True)
    assert t == pytest.approx(25, abs=2)


def test_yaziyi_ortanca_bastirir():
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinligi, koyuluk
    g = _kagit()
    cv2.rectangle(g, (50, 198), (350, 202), 40, -1)
    cv2.putText(g, "120", (150, 225), cv2.FONT_HERSHEY_SIMPLEX, 0.8, 40, 2)    # duvarın hemen altında yazı
    t = duvar_kalinligi(koyuluk(g), (50, 200), (350, 200), cift=False)
    assert t == pytest.approx(5, abs=1.5)


def test_kisa_duvar_olculmez():
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinligi, koyuluk
    g = _kagit()
    assert duvar_kalinligi(koyuluk(g), (50, 200), (60, 200), cift=False) is None
