"""El yazısı metin: OFL el yazısı yazı tipleri (Pillow) ve çizgi tabanlı kendi rakamlarımız.

Çıktı: metnin örtme görüntüsü (float 0–1); kalem katmanına `kalem.Murekkep.ekle` ile basılır. Lisanslar:
`deneyler/asama1_seg/varliklar/yazi_tipleri/LISANSLAR.md` (SIL OFL 1.1). MNIST / EMNIST kullanılmaz.

Yazar üslubu (görünüm başına bir kez): yazı tipi ya da çizgi tabanlı rakam, eğim, harf aralığı, harf düzensizliği,
kalem kalınlığı. Harf başına: döndürme, ölçek, taban çizgisi oynaması; sözcük başına elastik bükülme.
"""

from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

KLASOR = Path(__file__).resolve().parents[1] / "varliklar" / "yazi_tipleri"
TURKCE = "ŞşĞğİıÇçÖöÜü"

# çizgi tabanlı rakamlar: her rakam bir ya da iki kalem darbesi; kutu x 0–0,6, y 0–1 (y aşağı)
RAKAM = {
    "0": [[(0.3, 0.0), (0.08, 0.15), (0.03, 0.5), (0.1, 0.88), (0.3, 1.0), (0.5, 0.88), (0.57, 0.5), (0.52, 0.15),
           (0.3, 0.0)]],
    "1": [[(0.12, 0.22), (0.35, 0.0), (0.35, 1.0)]],
    "2": [[(0.05, 0.25), (0.15, 0.05), (0.35, 0.0), (0.55, 0.15), (0.52, 0.38), (0.05, 1.0), (0.6, 0.98)]],
    "3": [[(0.05, 0.1), (0.3, 0.0), (0.55, 0.15), (0.45, 0.4), (0.25, 0.48), (0.5, 0.56), (0.58, 0.8), (0.35, 1.0),
           (0.03, 0.9)]],
    "4": [[(0.42, 1.0), (0.45, 0.0), (0.02, 0.66), (0.6, 0.64)]],
    "5": [[(0.55, 0.0), (0.12, 0.02), (0.08, 0.45), (0.35, 0.38), (0.58, 0.6), (0.5, 0.9), (0.25, 1.0), (0.03, 0.9)]],
    "6": [[(0.5, 0.05), (0.25, 0.12), (0.07, 0.45), (0.08, 0.85), (0.3, 1.0), (0.52, 0.85), (0.5, 0.6), (0.3, 0.5),
           (0.1, 0.62)]],
    "7": [[(0.03, 0.02), (0.58, 0.0), (0.25, 1.0)]],
    "8": [[(0.3, 0.48), (0.08, 0.3), (0.12, 0.05), (0.3, 0.0), (0.5, 0.06), (0.52, 0.3), (0.3, 0.48), (0.05, 0.7),
           (0.1, 0.95), (0.3, 1.0), (0.52, 0.93), (0.55, 0.7), (0.3, 0.48)]],
    "9": [[(0.52, 0.35), (0.3, 0.5), (0.08, 0.38), (0.12, 0.08), (0.35, 0.0), (0.55, 0.15), (0.52, 0.6), (0.35, 1.0)]],
    ",": [[(0.12, 0.85), (0.14, 1.0), (0.04, 1.15)]],
}
ARALIK = {",": 0.25}


@lru_cache(maxsize=1)
def yazi_tipleri() -> list[tuple[Path, bool]]:
    """(yol, Türkçe karakterleri kapsıyor mu)."""
    out = []
    for f in sorted(KLASOR.glob("*.ttf")):
        ft = ImageFont.truetype(str(f), 40)

        def ciz(c):
            im = Image.new("L", (80, 80))
            ImageDraw.Draw(im).text((10, 5), c, font=ft, fill=255)
            return im.tobytes()
        yok = ciz("")
        out.append((f, all(ciz(c) != yok for c in TURKCE)))
    if not out:
        raise FileNotFoundError(f"{KLASOR}: yazı tipi yok (LISANSLAR.md'ye bakın)")
    return out


@lru_cache(maxsize=64)
def _font(yol: str, boy: int):
    return ImageFont.truetype(yol, boy)


def uslup_sec(rng) -> dict:
    tipler = yazi_tipleri()
    i = int(rng.integers(len(tipler)))
    return {"yazi_tipi": tipler[i][0].name, "cizgi_rakam": bool(rng.random() < 0.35),
            "egim": float(rng.uniform(-0.25, 0.25)), "aralik": float(rng.uniform(0.0, 0.25)),
            "duzensizlik": float(rng.uniform(0.3, 1.0)), "kalinlik": float(rng.uniform(0.07, 0.16))}


def _yazi_tipi_yolu(uslup, metin):
    tipler = yazi_tipleri()
    yol = KLASOR / uslup["yazi_tipi"]
    if any(c in TURKCE for c in metin) and not dict((p.name, t) for p, t in tipler)[uslup["yazi_tipi"]]:
        yol = next(p for p, t in tipler if t)
    return str(yol)


def _harf_font(c, boy_px, yol):
    """Tek karakteri yazı tipiyle çizer → örtme (float), karakter yüksekliği ≈ boy_px."""
    ft = _font(yol, max(8, int(boy_px * 1.35)))
    x0, y0, x1, y1 = ft.getbbox("0")
    olcek = boy_px / max(1, y1 - y0)
    ft = _font(yol, max(8, int(boy_px * 1.35 * olcek)))
    l, t, r, b = ft.getbbox(c)
    im = Image.new("L", (max(1, r - l + 4), max(1, int(boy_px * 1.6) + 4)))
    _, t0, _, _ = ft.getbbox("0")
    ImageDraw.Draw(im).text((2 - l, 2 - t0), c, font=ft, fill=255)
    return np.asarray(im, np.float32) / 255


def _harf_cizgi(rng, c, boy_px, kal, duz):
    """Çizgi tabanlı rakam: kontrol noktaları oynatılır, yumuşatılır, değişken kalınlıkla çizilir."""
    w = int(boy_px * 0.7) + 6
    a = np.zeros((int(boy_px * 1.3) + 6, w), np.float32)
    for darbe in RAKAM.get(c, []):
        p = np.array(darbe, np.float32)
        p += rng.normal(0, 0.035 * duz, p.shape).astype(np.float32)
        t = np.linspace(0, len(p) - 1, len(p) * 8)
        x = np.interp(t, np.arange(len(p)), p[:, 0])
        y = np.interp(t, np.arange(len(p)), p[:, 1])
        k = np.ones(5) / 5
        if len(x) > 6:
            x = np.convolve(np.pad(x, 2, mode="edge"), k, "valid")
            y = np.convolve(np.pad(y, 2, mode="edge"), k, "valid")
        pts = np.stack([3 + x * boy_px, 3 + y * boy_px], 1)
        for i in range(len(pts) - 1):
            cv2.line(a, tuple(np.round(pts[i] * 4).astype(int)), tuple(np.round(pts[i + 1] * 4).astype(int)), 1.0,
                     max(1, int(round(kal * rng.uniform(0.8, 1.2)))), cv2.LINE_AA, shift=2)
    if c == ".":
        cv2.circle(a, (w // 4, int(boy_px * 0.95) + 3), max(1, int(kal)), 1.0, -1)
    return a


def metin_alfa(rng, metin: str, boy_px: float, uslup: dict, kalem_kalinlik: float) -> np.ndarray:
    """Metin → yatay örtme görüntüsü (float 0–1)."""
    yol = _yazi_tipi_yolu(uslup, metin)
    cizgi_ile = uslup["cizgi_rakam"] and all(c in RAKAM or c in " ." for c in metin)
    duz = uslup["duzensizlik"]
    harfler = []
    for c in metin:
        if c == " ":
            harfler.append(None)
            continue
        b = boy_px * rng.uniform(1 - 0.12 * duz, 1 + 0.12 * duz)
        a = _harf_cizgi(rng, c, b, max(1.0, kalem_kalinlik), duz) if cizgi_ile else _harf_font(c, b, yol)
        aci = rng.normal(0, 6 * duz)
        if abs(aci) > 0.5:
            R = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), aci, 1.0)
            a = cv2.warpAffine(a, R, (a.shape[1], a.shape[0]))
        harfler.append((a, rng.normal(0, 0.06 * duz) * boy_px))
    yuk = int(boy_px * 1.9) + 10
    gen = int(sum((h[0].shape[1] if h else boy_px * 0.45) for h in harfler) * (1 + uslup["aralik"]) + boy_px) + 10
    out = np.zeros((yuk, gen), np.float32)
    x = 4.0
    for h in harfler:
        if h is None:
            x += boy_px * 0.45
            continue
        a, dy = h
        y = int(yuk / 2 - boy_px / 2 + dy)
        hh, ww = a.shape
        ya, yb = max(0, y), min(yuk, y + hh)
        xa, xb = int(x), min(gen, int(x) + ww)
        if yb > ya and xb > xa:
            np.maximum(out[ya:yb, xa:xb], a[ya - y:yb - y, :xb - xa], out=out[ya:yb, xa:xb])
        x += ww * (1 - 0.15 + uslup["aralik"] * rng.uniform(0.5, 1.5))
    # eğme (italik) + elastik bükülme + kalınlık
    eg = uslup["egim"]
    A = np.array([[1, -eg, eg * yuk / 2], [0, 1, 0]], np.float32)
    out = cv2.warpAffine(out, A, (gen, yuk))
    s = max(2.0, 0.15 * boy_px)
    dx = cv2.GaussianBlur(rng.normal(0, 1, out.shape).astype(np.float32), (0, 0), s) * 0.06 * boy_px * duz * 8
    dy = cv2.GaussianBlur(rng.normal(0, 1, out.shape).astype(np.float32), (0, 0), s) * 0.06 * boy_px * duz * 8
    yy, xx = np.mgrid[0:yuk, 0:gen].astype(np.float32)
    out = cv2.remap(out, xx + dx, yy + dy, cv2.INTER_LINEAR)
    k = int(round(kalem_kalinlik - 1.5))
    if k >= 1 and not cizgi_ile:
        out = cv2.dilate(out, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    ys, xs = np.nonzero(out > 0.05)
    if xs.size == 0:
        return np.zeros((1, 1), np.float32)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def dondur(alfa: np.ndarray, aci_derece: float) -> np.ndarray:
    """Örtmeyi döndürür (taşmasız tuval)."""
    h, w = alfa.shape
    R = cv2.getRotationMatrix2D((w / 2, h / 2), aci_derece, 1.0)
    c, s = abs(R[0, 0]), abs(R[0, 1])
    nw, nh = int(h * s + w * c) + 2, int(h * c + w * s) + 2
    R[0, 2] += nw / 2 - w / 2
    R[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(alfa, R, (nw, nh))
