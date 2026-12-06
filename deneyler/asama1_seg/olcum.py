"""Aşama 1 duvar tespiti ölçüm yardımcıları (A0–A5; yalnız ölçüm, ayar yok).

Test verisi: 9 doğru iskelet (01–06, i03–i05) + 07 ayrı. Bu kroki ve doğru iskeletler yalnız ÖLÇÜM içindir; hiçbir eşik
bunlara bakılarak seçilmez. m01 kullanılmaz.

- `kapsanan(d, cizgiler, h)`: çizgili her doğru duvarın ≥ %70'i, ona paralel (≤ 10°) ve (k/2 + 0,6 h) içindeki
  çizgilerle örtülü mü → örtülü duvar sayısı (analizde "kapsanan duvar").
- `murekkep_kapsama(maske, d, h)`: doğru duvar çizgilerinin (tek çizgi: orta çizgi; çift: iki yüz) piksellerinin
  0,25 h içinde mürekkep olan oranı ("gerçek duvar çizgisi korunmuş mu"); `gurultu(maske, d, h)`: mürekkebin doğru
  duvar bandı (k/2 + 0,6 h) dışında kalan oranı.
- `v1_asamalari(m, k, h, d, sekil, sira)`: v1 boru hattını verilen maskeyle ve sırayla çalıştırır; her adımda kapsanan
  duvar, çizgi sayısı; sonda duvar F1 ve oda (`asama1_olc`).
"""

import math

import cv2
import numpy as np

import mimarlik.faz3.asama1.iskelet_bul as ib
from deneyler.faz3_prototip.olc import asama1_olc

KAPSAMA_ORANI = 0.7


def _yuzler(d):
    """Doğru iskeletin çizilmiş çizgileri: tek çizgide orta çizgi, çift çizgide iki yüz."""
    out = []
    for w in d.duvarlar:
        if w.cizgi == "yok":
            continue
        if w.cizgi == "cift" and w.kalinlik_px:
            L = math.dist(w.a, w.b) or 1e-9
            n = (-(w.b[1] - w.a[1]) / L, (w.b[0] - w.a[0]) / L)
            for s in (w.kalinlik_px / 2, -w.kalinlik_px / 2):
                out.append(((w.a[0] + s * n[0], w.a[1] + s * n[1]), (w.b[0] + s * n[0], w.b[1] + s * n[1])))
        else:
            out.append((w.a, w.b))
    return out


def _cizgi_maskesi(cizgiler, sekil, kalinlik):
    m = np.zeros(sekil, np.uint8)
    for a, b in cizgiler:
        cv2.line(m, (int(round(a[0])), int(round(a[1]))), (int(round(b[0])), int(round(b[1]))), 1, max(1, int(kalinlik)))
    return m > 0


def murekkep_kapsama(maske, d, h):
    cizgi = _cizgi_maskesi(_yuzler(d), maske.shape, 1)
    r = max(1, int(round(0.25 * h)))
    yakin = cv2.dilate(maske.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0
    return float((cizgi & yakin).sum() / max(1, cizgi.sum()))


def duvar_bandi(d, sekil, h, ek=0.6):
    m = np.zeros(sekil, np.uint8)
    for w in d.duvarlar:
        if w.cizgi == "yok":
            continue
        k = (w.kalinlik_px or 0) / 2 + ek * h
        cv2.line(m, (int(w.a[0]), int(w.a[1])), (int(w.b[0]), int(w.b[1])), 1, max(1, int(2 * k)))
    return m > 0


def gurultu(maske, d, h):
    return float((maske & ~duvar_bandi(d, maske.shape, h)).sum() / max(1, maske.sum()))


def kapsanan(d, cizgiler, h):
    n = 0
    for w in d.duvarlar:
        if w.cizgi == "yok":
            continue
        L = math.dist(w.a, w.b)
        u = ((w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L)
        aw = math.degrees(math.atan2(u[1], u[0])) % 180
        ar = []
        for p, q in cizgiler:
            a1 = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180
            if min(abs(a1 - aw), 180 - abs(a1 - aw)) > 10:
                continue
            ts, ok = [], True
            for r in (p, q):
                t = (r[0] - w.a[0]) * u[0] + (r[1] - w.a[1]) * u[1]
                dd = abs(-(r[0] - w.a[0]) * u[1] + (r[1] - w.a[1]) * u[0])
                if dd > (w.kalinlik_px or 0) / 2 + 0.6 * h:
                    ok = False
                ts.append(t)
            if ok:
                ar.append((max(0.0, min(ts)), min(L, max(ts))))
        ar.sort()
        top, cur = 0.0, None
        for s, e in ar:
            if e <= s:
                continue
            if cur and s <= cur[1]:
                cur[1] = max(cur[1], e)
            else:
                if cur:
                    top += cur[1] - cur[0]
                cur = [s, e]
        if cur:
            top += cur[1] - cur[0]
        n += top / L >= KAPSAMA_ORANI
    return n


def v1_asamalari(m, k, h, d, sekil, sira="v1", kroki=""):
    """sira: "v1" (ince eleme → çift eşleme) ya da "a0" (çift eşleme → ince eleme)."""
    seg = lambda xs: [(c.p, c.q) for c in xs]  # noqa: E731
    cs = ib.parcalar(m, k, h)
    if sira == "v1":
        ara1 = ib.ince_ele(cs)
        ara2 = ib.cift_eslestir(ara1, h)
        adlar = ("ince_ele", "cift")
    else:
        ara1 = ib.cift_eslestir(cs, h)
        ara2 = ib.ince_ele(ara1)
        adlar = ("cift", "ince_ele")
    isk = ib.grafik(ara2, h, kroki)
    son = asama1_olc(isk, d, h, sekil)
    return {"kapsanan": {"birlestirme": kapsanan(d, seg(cs), h), adlar[0]: kapsanan(d, seg(ara1), h),
                         adlar[1]: kapsanan(d, seg(ara2), h),
                         "grafik": kapsanan(d, [(w.a, w.b) for w in isk.duvarlar if w.cizgi != "yok"], h)},
            "cizgi": {"birlestirme": len(cs), adlar[0]: len(ara1), adlar[1]: len(ara2)},
            "f1": son["duvar"]["f1"], "kesinlik": son["duvar"]["kesinlik"], "duyarlilik": son["duvar"]["duyarlilik"],
            "oda": f"{son['oda']['eslesen']}/{son['oda']['dogru']}", "oda_duyarlilik": son["oda"]["duyarlilik"]}
