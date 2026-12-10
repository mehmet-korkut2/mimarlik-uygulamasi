"""A4 Görev 5: çok ölçekli / karolu duvar olasılığı ve önbellek.

`olasilik`: her uzun kenarda (L) görüntü yeniden ölçeklenir, tahmin edilir, olasılık asıl boyuta geri ölçeklenir,
"ort" ya da "max" ile birleşir. Karolu tahmin: karo (32'nin katı) + her yanda `PAY` px bağlam, karo başlangıçları
32'nin katı (havuzlama ızgarası karosuzla aynı); bellek hatasında 1024 karoya düşülür.

Önbellek: `dataset/a4_onbellek/<model>/<seviye>/<on_isleme>/<id>_<L>.png` — tek ölçek olasılığı, asıl boyutta,
uint8 (p · 255; eşik 0,5 ve ortalama için yeterli, fp16 npz'nin ~1/5'i).
"""

from pathlib import Path

import cv2
import numpy as np
import torch

from deneyler.asama1_seg.egit import tahmin
from deneyler.asama1_seg.veri_seti import KOK

PAY = 128
ONBELLEK = KOK / "a4_onbellek"


def _karolu(model, g, karo, cihaz, kanal=0):
    H, W = g.shape[:2]
    Hp, Wp = (H + 31) // 32 * 32, (W + 31) // 32 * 32
    gp = cv2.copyMakeBorder(g, 0, Hp - H, 0, Wp - W, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    out = np.zeros((Hp, Wp), np.float32)
    for y0 in range(0, Hp, karo):
        for x0 in range(0, Wp, karo):
            y1, x1 = min(Hp, y0 + karo), min(Wp, x0 + karo)
            a0, b0 = max(0, y0 - PAY), max(0, x0 - PAY)
            a1, b1 = min(Hp, y1 + PAY), min(Wp, x1 + PAY)
            p = tahmin(model, gp[a0:a1, b0:b1], cihaz, kanal=kanal)
            out[y0:y1, x0:x1] = p[y0 - a0:y1 - a0, x0 - b0:x1 - b0]
    return out[:H, :W]


def _tek(model, g, karo, cihaz, kanal=0):
    if karo:
        return _karolu(model, g, karo, cihaz, kanal)
    try:
        return tahmin(model, g, cihaz, kanal=kanal)
    except torch.cuda.OutOfMemoryError:
        torch.cuda.empty_cache()
        return _karolu(model, g, 1024, cihaz, kanal)


def olcekli(model, bgr: np.ndarray, uzun: int, karo: int | None = None, cihaz: str = "cuda", kanal: int = 0) -> np.ndarray:
    """Tek ölçek: uzun kenar `uzun` px'te tahmin → asıl boyutta olasılık (float32). kanal: 0 duvar, 1 ölçü."""
    H, W = bgr.shape[:2]
    f = uzun / max(H, W)
    if abs(f - 1) < 1e-9:
        return _tek(model, bgr, karo, cihaz, kanal)
    g = cv2.resize(bgr, (round(W * f), round(H * f)), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
    p = _tek(model, g, karo, cihaz, kanal)
    return cv2.resize(p, (W, H), interpolation=cv2.INTER_LINEAR)


def birlestir_(ps: list, birlestir: str = "ort") -> np.ndarray:
    if birlestir == "ort":
        return np.mean(ps, 0).astype(np.float32)
    if birlestir == "max":
        return np.max(ps, 0).astype(np.float32)
    raise ValueError(birlestir)


def olasilik(model, bgr: np.ndarray, uzunlar: tuple, birlestir: str = "ort", karo: int | None = None,
             cihaz: str = "cuda") -> np.ndarray:
    with torch.no_grad():
        return birlestir_([olcekli(model, bgr, u, karo, cihaz) for u in uzunlar], birlestir)


def onbellek_yolu(model_ad: str, seviye: str, on_isleme: str, kid: str, uzun: int) -> Path:
    return ONBELLEK / model_ad / seviye / on_isleme / f"{kid}_{uzun}.png"


def onbellek_oku(model_ad, seviye, on_isleme, kid, uzunlar, birlestir="ort") -> np.ndarray:
    ps = [cv2.imread(str(onbellek_yolu(model_ad, seviye, on_isleme, kid, u)), cv2.IMREAD_UNCHANGED).astype(np.float32)
          / 255 for u in uzunlar]
    return birlestir_(ps, birlestir)


def onbellek_yaz(p: np.ndarray, yol: Path) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(yol), np.round(p * 255).astype(np.uint8))
