"""A4 Görev 3: modele girmeden önce aydınlık düzeltme; model çıktısında maske morfolojisi ve iskelet.

Bütün uzunluklar h (karakter yüksekliği) katı; piksel karşılığı görüntünün kendi h'si ile.
"""

import cv2
import numpy as np
from skimage.morphology import skeletonize

ESIK = 0.5


def _tek(n: float) -> int:
    n = max(1, int(round(n)))
    return n if n % 2 else n + 1


def maske_temizle(p: np.ndarray, h: float, ayar: dict) -> np.ndarray:
    """Olasılık → ikili maske (uint8 0/1): eşik 0,5 → açma → yönlü kapama → küçük bileşen silme → delik doldurma."""
    m = (p > ESIK).astype(np.uint8)
    if ayar.get("acma_h", 0) > 0:
        k = _tek(ayar["acma_h"] * h)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    if ayar.get("kapama_h", 0) > 0:                       # yatay ve dikey çizgi elemanı: kırık duvarı birleştirir
        k = _tek(ayar["kapama_h"] * h)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((1, k), np.uint8)) | \
            cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, 1), np.uint8))
    if ayar.get("en_kucuk_alan_h2", 0) > 0:
        n, et, ist, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        kucuk = np.nonzero(ist[:, cv2.CC_STAT_AREA] < ayar["en_kucuk_alan_h2"] * h * h)[0]
        m[np.isin(et, kucuk[kucuk > 0])] = 0
    if ayar.get("delik_h2", 0) > 0:                       # kenara değmeyen küçük arka plan bölgeleri doldurulur
        n, et, ist, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)
        H, W = m.shape
        for i in range(1, n):
            x, y, w, hh, a = ist[i]
            if a < ayar["delik_h2"] * h * h and x > 0 and y > 0 and x + w < W and y + hh < H:
                m[et == i] = 1
    return m


def iskelet(m: np.ndarray, yontem: str = "zhang") -> np.ndarray:
    """İkili maske → 1 px iskelet (uint8 0/1). zhang: cv2.ximgproc.thinning; lee: skimage."""
    if yontem == "zhang":
        s = cv2.ximgproc.thinning((m > 0).astype(np.uint8) * 255, thinningType=cv2.ximgproc.THINNING_ZHANGSUEN) > 0
    elif yontem == "lee":
        s = skeletonize(m > 0, method="lee") > 0
    else:
        raise ValueError(yontem)
    return s.astype(np.uint8)


def on_morfoloji(bgr: np.ndarray, h: float, ayar: dict) -> np.ndarray:
    """Aydınlık düzeltme (gri / kapama · 255; kapama mürekkebi siler, kâğıt aydınlığını bırakır); isteğe bağlı siyah
    şapka ile ince çizgi güçlendirme. Çıkış 3 kanal gri (model BGR bekler)."""
    tur = ayar.get("on_isleme", "yok")
    if tur == "yok":
        return bgr
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    k = _tek(2 * h)
    el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    zemin = cv2.morphologyEx(g, cv2.MORPH_CLOSE, el)
    out = g / np.maximum(zemin, 1) * 255
    if tur == "aydinlik+siyah_sapka":
        ks = _tek(0.5 * h)
        sapka = cv2.morphologyEx(out, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ks, ks)))
        out = out - sapka
    elif tur != "aydinlik":
        raise ValueError(tur)
    out = out.clip(0, 255).astype(np.uint8)
    return cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)
