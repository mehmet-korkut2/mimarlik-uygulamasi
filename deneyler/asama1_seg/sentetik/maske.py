"""Ortak duvar maskesi tanımı: eğitim (sentetik) ve test (A5, doğru iskelet) AYNI işlevle çizilir.

Kullanıcı onayı 2026-12-08. Maske, görüntünün kendi piksellerinde (h o görüntüdeki karakter yüksekliği) ve duvarın
İDEAL geometrisinden (düz orta çizgi; sentetikte titretmeden önceki plan, testte doğru iskelet) çizilir; titrek
mürekkebin kendisi değil.

- G = max(3 px, 0,3 h)
- tek çizgili duvar: orta çizgi etrafında G genişliğinde şerit;
- çift / taralı duvar: iki yüz arası gövde dahil, genişlik k + G (k: yüzler arası mesafe, `kalinlik_px`);
- uçlar köşede max(k, G) / 2 uzatılır (L, T, artı birleşimlerde boşluk kalmaz);
- açıklık: aralık duvar maskesinden çıkar; kapı 2, pencere 3, yalın boşluk 0; genişlik duvarınki;
- kolon 4 (çokgen);
- çizgisiz ("yok") duvar maskeye girmez; sayı, yazı, kâğıt çizgisi, çerçeve, arsa, eşya, X, kesikli çizgi 0;
- ölçü (A4 ölçü sınıfı, 2026-12-10; `olcu` verilirse): ölçü / uzatma çizgisi, tik, oda içi oklu ölçü 5; ideal parça
  etrafında G şerit (uçlar G/2 uzatılır); YALNIZ 0 olan piksele yazılır (duvar, açıklık, kolon kazanır: sınıf 1–4
  `olcu` verilmemiş hâliyle birebir aynı). `olcu` verilmezse maske A3 / v4 ile aynı.

Ana başarı ölçütü duvar F1'dir (uç noktası eşleşmesi, `deneyler/faz3_prototip/olc.asama1_olc`); bu maske piksel
IoU / Dice ve toleranslı ölçüt içindir.
"""

import math

import cv2
import numpy as np

SINIFLAR = {0: "arka", 1: "duvar", 2: "kapi", 3: "pencere", 4: "kolon", 5: "olcu"}
OLCU_SINIFI = 5
ACIKLIK_SINIFI = {"kapi": 2, "pencere": 3, "bosluk": 0}


def tek_genislik(h: float) -> float:
    return max(3.0, 0.3 * float(h))


def _al(o, ad, vars_=None):
    return o.get(ad, vars_) if isinstance(o, dict) else getattr(o, ad, vars_)


def _govde(w, h) -> tuple[float, float]:
    """→ (şerit genişliği, uç uzatma)."""
    G = tek_genislik(h)
    cizgi = _al(w, "cizgi", "tek")
    k = float(_al(w, "kalinlik_px") or 0.0) if cizgi not in ("tek", "yok") else 0.0
    return k + G, max(k, G) / 2


def _serit(a, b, yari, uzat0, uzat1=None):
    uzat1 = uzat0 if uzat1 is None else uzat1
    L = math.dist(a, b)
    if L < 1e-9:
        return None
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -uy, ux
    p0 = (a[0] - ux * uzat0, a[1] - uy * uzat0)
    p1 = (b[0] + ux * uzat1, b[1] + uy * uzat1)
    return np.array([[p0[0] + nx * yari, p0[1] + ny * yari], [p1[0] + nx * yari, p1[1] + ny * yari],
                     [p1[0] - nx * yari, p1[1] - ny * yari], [p0[0] - nx * yari, p0[1] - ny * yari]], np.float32)


def _doldur(m, poli, deger):
    if poli is not None:
        cv2.fillPoly(m, [np.round(poli * 4).astype(np.int32)], int(deger), cv2.LINE_8, shift=2)


def maske_ciz(sekil, duvarlar, h: float, acikliklar=(), kolonlar=(), olcu=()) -> np.ndarray:
    """sekil: (H, W); duvarlar: a, b, cizgi, kalinlik_px, id (sözlük ya da nesne); acikliklar: duvar, a, b, tur;
    kolonlar: köşe noktaları listesi ("kose") ya da a / b (eksenlere paralel dikdörtgen)."""
    m = np.zeros(sekil, np.uint8)
    gen = {}
    for w in duvarlar:
        if _al(w, "cizgi", "tek") == "yok":
            continue
        W, uz = _govde(w, h)
        gen[_al(w, "id")] = W
        _doldur(m, _serit(_al(w, "a"), _al(w, "b"), W / 2, uz), 1)
    for o in acikliklar:
        W = gen.get(_al(o, "duvar"), tek_genislik(h))
        _doldur(m, _serit(_al(o, "a"), _al(o, "b"), W / 2 + 0.5, 0.0), ACIKLIK_SINIFI.get(_al(o, "tur"), 0))
    for k in kolonlar:
        kose = _al(k, "kose")
        if kose is None:
            (x0, y0), (x1, y1) = _al(k, "a"), _al(k, "b")
            kose = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        _doldur(m, np.array(kose, np.float32), 4)
    if olcu:
        G = tek_genislik(h)
        o = np.zeros(sekil, np.uint8)
        for c in olcu:
            _doldur(o, _serit(_al(c, "a"), _al(c, "b"), G / 2, G / 2), 1)
        m[(o == 1) & (m == 0)] = OLCU_SINIFI
    return m
