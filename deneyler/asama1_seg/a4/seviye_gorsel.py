"""Aynı planın 6 seviyesini yan yana gösteren görsel: `gorseller/a4/seviyeler/<plan>.jpg` (git dışı).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.seviye_gorsel [plan ...]
"""

import sys
from pathlib import Path

import cv2
import numpy as np

from deneyler.asama1_seg.sentetik import uret
from deneyler.asama1_seg.sentetik.seviye import SEVIYELER
from deneyler.asama1_seg.seviye_veri import planlar

CIKTI = Path(__file__).resolve().parents[1] / "gorseller" / "a4" / "seviyeler"


def seviye_gorseli(plan: int, yukseklik: int = 700) -> np.ndarray:
    kareler = []
    for s in SEVIYELER:
        o = uret(plan, 0, seviye=s)
        g = o["goruntu"]
        g = cv2.resize(g, (round(g.shape[1] * yukseklik / g.shape[0]), yukseklik), interpolation=cv2.INTER_AREA)
        cv2.putText(g, s, (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3, cv2.LINE_AA)
        kareler.append(g)
    ust, alt = kareler[:3], kareler[3:]
    gen = max(sum(k.shape[1] for k in ust), sum(k.shape[1] for k in alt))
    satir = lambda ks: np.hstack(ks + [np.full((yukseklik, gen - sum(k.shape[1] for k in ks), 3), 128, np.uint8)])  # noqa: E731
    return np.vstack([satir(ust), satir(alt)])


if __name__ == "__main__":
    CIKTI.mkdir(parents=True, exist_ok=True)
    pl = [int(x) for x in sys.argv[1:]] or planlar(300)[:5]
    for p in pl:
        cv2.imwrite(str(CIKTI / f"p{p:06d}.jpg"), seviye_gorseli(p), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(CIKTI / f"p{p:06d}.jpg")
