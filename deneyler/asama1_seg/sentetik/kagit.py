"""Kâğıt: yalnız gerçekçi renkler (beyaz, krem, hafif sararmış); düz / çizgili / kareli / noktalı; desen çizgileri
bazen duvar kadar belirgin (model bunları duvar sanmamalı; maskede 0). Kenar boşluğu çizgisi, katlanma izi, doku."""

import numpy as np
import cv2

RENK = {"beyaz": ((246, 248, 249), 0.55), "krem": ((222, 235, 243), 0.3), "sararmis": ((200, 224, 236), 0.15)}
TUR = {"duz": 0.2, "cizgili": 0.3, "kareli": 0.35, "noktali": 0.15}
DESEN_RENK = {"acik_mavi": (226, 196, 165), "gri": (175, 175, 178), "mavi": (205, 150, 100), "yesilimsi": (190, 210, 180)}


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x][1] if isinstance(d[x], tuple) else d[x] for x in k], float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def kagit_uret(rng, W, H, h) -> tuple[np.ndarray, dict]:
    renk_adi = _sec(rng, RENK)
    taban = np.array(RENK[renk_adi][0], np.float32) + rng.normal(0, 3, 3)
    img = np.ones((H, W, 3), np.float32) * taban
    dusuk = cv2.resize(rng.normal(0, 1, (8, 8)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    img += (dusuk * rng.uniform(1, 4))[..., None] + rng.normal(0, 1.8, (H, W, 1))
    tur = _sec(rng, TUR)
    guclu = rng.random() < 0.25                          # desen duvar kadar belirgin
    desen = list(DESEN_RENK)[int(rng.choice(4, p=[0.45, 0.25, 0.2, 0.1]))]
    alfa = rng.uniform(0.7, 1.0) if guclu else rng.uniform(0.2, 0.55)
    renk = np.array(DESEN_RENK[desen if not guclu else "mavi" if desen != "gri" else "gri"], np.float32)
    s = rng.uniform(0.8, 1.8) * h
    a = np.zeros((H, W), np.float32)
    egrilik = rng.uniform(0, 0.004) * max(W, H)
    kal = 1 if rng.random() < 0.7 else 2
    if tur in ("cizgili", "kareli"):
        for y in np.arange(rng.uniform(0, s), H, s):
            xs = np.linspace(0, W, 30)
            ys = y + egrilik * np.sin(np.pi * xs / W)
            cv2.polylines(a, [np.round(np.stack([xs, ys], 1) * 4).astype(np.int32)], False, 1.0, kal, cv2.LINE_AA, 2)
        if tur == "kareli":
            for x in np.arange(rng.uniform(0, s), W, s):
                ys = np.linspace(0, H, 30)
                xs = x + egrilik * np.sin(np.pi * ys / H)
                cv2.polylines(a, [np.round(np.stack([xs, ys], 1) * 4).astype(np.int32)], False, 1.0, kal, cv2.LINE_AA, 2)
    elif tur == "noktali":
        r = 1 if rng.random() < 0.6 else 2
        for y in np.arange(rng.uniform(0, s), H, s):
            for x in np.arange(rng.uniform(0, s), W, s):
                cv2.circle(a, (int(x), int(y)), r, 1.0, -1, cv2.LINE_AA)
    a *= alfa
    img = img * (1 - a[..., None]) + renk * a[..., None]
    kenar = tur == "cizgili" and rng.random() < 0.35
    if kenar:                                             # kırmızı kenar boşluğu çizgisi
        x = int(rng.uniform(0.06, 0.12) * W)
        cv2.line(img, (x, 0), (x, H), (120, 120, 215), 1, cv2.LINE_AA)
    katlanma = rng.random() < 0.15
    if katlanma:
        x = int(rng.uniform(0.3, 0.7) * W) if rng.random() < 0.5 else None
        if x is not None:
            img[:, x:] *= rng.uniform(0.93, 0.99)
            cv2.line(img, (x, 0), (x + int(rng.uniform(-20, 20)), H), (taban * 0.85).tolist(), 1, cv2.LINE_AA)
        else:
            y = int(rng.uniform(0.3, 0.7) * H)
            img[y:] *= rng.uniform(0.93, 0.99)
            cv2.line(img, (0, y), (W, y + int(rng.uniform(-20, 20))), (taban * 0.85).tolist(), 1, cv2.LINE_AA)
    return img.clip(0, 255).astype(np.uint8), {"renk": renk_adi, "tur": tur, "desen_rengi": desen,
                                                "desen_belirgin": bool(guclu), "desen_aralik_h": round(s / h, 2),
                                                "kenar_cizgisi": bool(kenar), "katlanma": bool(katlanma)}
