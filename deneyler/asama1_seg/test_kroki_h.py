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


def test_duvar_basina_kalinlik():
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinliklari, etikete_kalinlik_ekle
    g = np.full((600, 900, 3), 255, np.uint8)
    cv2.line(g, (100, 150), (800, 150), (0, 0, 0), 4)
    cv2.line(g, (100, 400), (800, 400), (0, 0, 0), 12)
    ws = [{"a": [100.0, 150.0], "b": [800.0, 150.0]}, {"a": [100.0, 400.0], "b": [800.0, 400.0]},
          {"a": [100.0, 550.0], "b": [800.0, 550.0]}]
    t = duvar_kalinliklari(g, ws, cift=False)
    assert 3 <= t[0] <= 6 and 10 <= t[1] <= 14 and t[2] is None
    e = {"duvarlar": [dict(w, id=str(i)) for i, w in enumerate(ws)]}
    y = etikete_kalinlik_ekle(e, g, cift=False)
    assert [w["kalinlik_px"] for w in y["duvarlar"]] == [round(x, 2) if x else None for x in t]
    assert y["kalinlik_uslup"] == "tek" and "kalinlik_px" not in e["duvarlar"][0]   # girdi değişmez
