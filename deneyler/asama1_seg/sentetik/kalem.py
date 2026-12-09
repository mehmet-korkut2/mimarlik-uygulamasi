"""Kalem ve mürekkep modeli: el çizimi çizgi karakteri.

Mürekkep, renk başına bir örtme (alpha, 0–255) katmanında toplanır (aynı renkte üst üste çizgi koyulaşmaz, en koyusu
kalır); en sonda kâğıtla birleştirilir: piksel = kâğıt · (1 − α) + renk · α (tükenmez mürekkep yarı saydam).

- basınç: çizgi boyunca yavaş değişen kalınlık (0,6–1,35 ×) ve yoğunluk (0,55–1,0);
- titreme (düşük frekans) + hafif yay (eğrilik) + yüksek frekanslı el titremesi;
- köşede taşma ya da tam birleşmeme (−0,4 h … +0,6 h);
- kopukluk (kalem atlaması), mürekkep birikmesi (uçta ya da ortada küçük leke);
- kesikli çizgi.
"""

import math

import cv2
import numpy as np

# BGR. Mavi tükenmez ağırlıklı; renk adı → tonlar
PALET = {
    "mavi": [(170, 85, 30), (150, 65, 25), (185, 110, 45), (135, 55, 20), (160, 95, 55)],
    "koyu_mavi": [(110, 40, 15), (95, 35, 25)],
    "siyah": [(30, 28, 28), (38, 34, 34), (22, 22, 26)],
    "kursun": [(105, 105, 108), (90, 90, 95), (120, 118, 118)],
    "kirmizi": [(45, 45, 195), (50, 30, 165), (60, 60, 210)],
    "yesil": [(70, 125, 45)],
}
DUVAR_KALEMI = {"mavi": 0.61, "koyu_mavi": 0.18, "siyah": 0.15, "kursun": 0.06}   # soluk (kurşun + ince açık) ≈ %10
OLCU_KALEMI = {"ayni": 0.62, "kirmizi": 0.28, "mavi": 0.05, "yesil": 0.05}   # "ayni": duvarla aynı kalem


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x] for x in k], float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


class GorunumRng:
    """Görünüm akışı (A4 seviyeleri): numpy Generator'ı sarar; `el` False ise çizim işlevleri el bozulmasını kapatır."""

    def __init__(self, g, el=True):
        self.g, self.el = g, el

    def __getattr__(self, ad):
        return getattr(self.g, ad)


def duz_kalem(k: "Kalem") -> "Kalem":
    """El kapalı: siyah, tam yoğunluk, aynı kalınlık (SVG gibi)."""
    return Kalem("siyah_duz", (0, 0, 0), k.kalinlik, 1.0, False, False)


class Kalem:
    def __init__(self, renk_adi, renk, kalinlik, yogunluk, kursun=False, soluk=False):
        self.renk_adi, self.renk, self.kalinlik, self.yogunluk, self.kursun = renk_adi, renk, kalinlik, yogunluk, kursun
        self.soluk = soluk or kursun

    def parametreler(self):
        return {"renk": self.renk_adi, "bgr": list(self.renk), "kalinlik": round(self.kalinlik, 2),
                "yogunluk": round(self.yogunluk, 2),
                "soluk": bool(self.soluk)}


def kalem_sec(rng, h, renk_adi=None, kalin_kat=1.0) -> Kalem:
    renk_adi = renk_adi or _sec(rng, DUVAR_KALEMI)
    tonlar = PALET[renk_adi]
    renk = tonlar[int(rng.integers(len(tonlar)))]
    kursun = renk_adi == "kursun"
    soluk = kursun or rng.random() < 0.03                             # ince, açık tükenmez (az)
    kal = max(1.2, rng.uniform(0.08, 0.22) * h * kalin_kat)          # tükenmez ~0,1 h; keçeli / bastırılmış kalın
    if not soluk:
        kal = max(kal, 1.8, 0.1 * h * kalin_kat)                     # koyu tükenmez: ince de olsa belirgin
    yog = rng.uniform(0.55, 0.8) if soluk else rng.uniform(0.88, 1.0)
    return Kalem(renk_adi, renk, kal, yog, kursun, soluk)


class Murekkep:
    def __init__(self, H, W):
        self.H, self.W = H, W
        self.katman = {}                                  # bgr → uint8 alpha

    def _k(self, renk):
        if renk not in self.katman:
            self.katman[renk] = np.zeros((self.H, self.W), np.uint8)
        return self.katman[renk]

    def ekle(self, renk, alfa, x0, y0):
        """alfa (float 0–1, küçük görüntü) → katmana (x0, y0) konumundan, en koyusu kalır."""
        K = self._k(renk)
        h, w = alfa.shape
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(self.W, x0 + w), min(self.H, y0 + h)
        if xb <= xa or yb <= ya:
            return
        a = (np.clip(alfa[ya - y0:yb - y0, xa - x0:xb - x0], 0, 1) * 255).astype(np.uint8)
        np.maximum(K[ya:yb, xa:xb], a, out=K[ya:yb, xa:xb])

    def birlestir(self, kagit):
        img = kagit.astype(np.float32)
        for renk, K in self.katman.items():
            a = (K.astype(np.float32) / 255)[..., None]
            img = img * (1 - a) + np.array(renk, np.float32) * a
        return img.clip(0, 255).astype(np.uint8)


def _yumusak(rng, n, sapma, olcek):
    """n noktada yavaş değişen 1 + sapma · gürültü."""
    k = max(2, int(n / max(1, olcek)) + 2)
    d = rng.normal(0, 1, k)
    return 1 + sapma * np.interp(np.linspace(0, k - 1, n), np.arange(k), d)


def cizgi(rng, mur: Murekkep, kalem: Kalem, pts, h, kopuk=0.0, leke=0.0):
    """Çoklu çizgi (N × 2, px) → değişen kalınlık ve yoğunlukla mürekkep. kopuk: kalem atlama olasılığı."""
    pts = np.asarray(pts, np.float32)
    if len(pts) < 2:
        return
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    L = float(seg.sum())
    if L < 1:
        return
    # yoğun örnekleme (≈ 2 px)
    t = np.concatenate([[0], np.cumsum(seg)])
    s = np.linspace(0, L, max(3, int(L / 2)))
    P = np.stack([np.interp(s, t, pts[:, 0]), np.interp(s, t, pts[:, 1])], 1)
    n = len(P)
    el = getattr(rng, "el", True)
    if el:
        kal = kalem.kalinlik * np.clip(_yumusak(rng, n, 0.18, 25), 0.6, 1.35)
        yog = kalem.yogunluk * np.clip(_yumusak(rng, n, 0.12, 15), 0.55, 1.0)
    else:                                                  # SVG gibi: sabit kalınlık ve yoğunluk
        kal, yog = np.full(n, kalem.kalinlik), np.full(n, kalem.yogunluk)
    acik = np.ones(n, bool)
    if el and rng.random() < kopuk and n > 20:
        i = int(rng.integers(5, n - 10))
        acik[i:i + max(2, int(rng.uniform(0.15, 0.7) * h / 2))] = False
    pad = int(kal.max() + 3)
    x0, y0 = int(P[:, 0].min()) - pad, int(P[:, 1].min()) - pad
    x1, y1 = int(P[:, 0].max()) + pad, int(P[:, 1].max()) + pad
    if x1 - x0 > 6000 or y1 - y0 > 6000:
        return
    a = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.float32)
    for i in range(n - 1):
        if not (acik[i] and acik[i + 1]):
            continue
        p, q = P[i] - (x0, y0), P[i + 1] - (x0, y0)
        cv2.line(a, (int(round(p[0] * 4)), int(round(p[1] * 4))), (int(round(q[0] * 4)), int(round(q[1] * 4))),
                 float(yog[i]), max(1, int(round(kal[i]))), cv2.LINE_AA, shift=2)
    if kalem.kursun and el:                                # kurşun: tanecikli
        a *= rng.uniform(0.7, 1.0, a.shape).astype(np.float32)
    if el and rng.random() < leke:
        i = int(rng.choice([0, n - 1, int(rng.integers(0, n))]))
        r = max(1, int(kal[i] * rng.uniform(0.8, 1.6)))
        c = P[i] - (x0, y0)
        cv2.circle(a, (int(c[0]), int(c[1])), r, 1.0, -1, cv2.LINE_AA)
    mur.ekle(kalem.renk, a, x0, y0)


def el_cizgisi(rng, p, q, h, titreme, egrilik=0.0, tasma=(0.0, 0.0)):
    """İdeal p→q doğrusu → el çizimi noktaları: uçlarda taşma / kısa kalma, yay, düşük ve yüksek frekans titreme."""
    L = math.dist(p, q)
    if L < 1:
        return np.array([p, q], np.float32)
    if not getattr(rng, "el", True):                       # düz çizgi; tasma yalnız yapısal kısım (çağıran verir)
        titreme, egrilik = 0.0, 0.0
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    n = (-u[1], u[0])
    t = np.linspace(-tasma[0], L + tasma[1], max(6, int(L / max(3, h / 3))))
    r = (t - t[0]) / max(1e-9, t[-1] - t[0])
    faz = rng.uniform(0, 2 * np.pi, 2)
    frek = rng.uniform(0.6, 2.2, 2)
    off = titreme * h * (0.7 * np.sin(frek[0] * np.pi * r + faz[0]) + 0.3 * np.sin(frek[1] * 3 * np.pi * r + faz[1]))
    off += egrilik * h * np.sin(np.pi * r)                 # yay
    if getattr(rng, "el", True):
        off += rng.normal(0, 0.012 * h + 0.25, t.size)     # el titremesi
    return np.stack([p[0] + u[0] * t + n[0] * off, p[1] + u[1] * t + n[1] * off], 1).astype(np.float32)


def kesikli(rng, mur, kalem, p, q, h, titreme):
    L = math.dist(p, q)
    if L < 1:
        return
    parca, bosluk = rng.uniform(0.6, 1.4) * h, rng.uniform(0.3, 0.8) * h
    t = 0.0
    while t < L:
        e = min(L, t + parca)
        a = (p[0] + (q[0] - p[0]) * t / L, p[1] + (q[1] - p[1]) * t / L)
        b = (p[0] + (q[0] - p[0]) * e / L, p[1] + (q[1] - p[1]) * e / L)
        cizgi(rng, mur, kalem, el_cizgisi(rng, a, b, h, titreme * 0.3), h)
        t = e + bosluk
