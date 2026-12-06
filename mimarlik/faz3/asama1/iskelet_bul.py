"""Aşama 1: fotoğraftan ölçüsüz iskelet (duvar grafiği), kural tabanlı. Sayılara bakmaz (okuma kutuları yalnız
maskeden silinir). Bütün eşikler karakter yüksekliği h'nin katı; tek bir krokiye göre ayar yok.

Adımlar:
1. Mürekkep maskesi (renkten bağımsız koyuluk + Otsu); okuma kutuları (biraz genişletilmiş) silinir.
2. Doğru parçaları (Hough), doğrudaş olanların birleştirilmesi (açı ≤ BIRLESTIRME_ACI, dik uzaklık ≤ CIZGI_PAYI·h,
   boşluk ≤ BOSLUK·h).
3. Uzunluk ≥ EN_KISA_DUVAR·h; her çizginin kalınlığı (dik kesitte mürekkep genişliği) ve koyuluğu. Puan = kalınlık ×
   koyuluk; iki küme belirgin ayrılıyorsa (oran ≥ AYRIM_ORANI) ince küme (ölçü çizgisi) atılır.
4. Çift çizgi: paralel, dik uzaklık ÇİFT_ARALIK·h içinde, örtüşme ≥ %50 → tek duvar (orta çizgi, kalınlık = aralık).
5. Grafik: kesişimler (uçlar KESISIM_PAYI·h uzatılarak), düğüm birleştirme, kenarlara bölme; aynı doğrudaki iki boş
   uç arası KAPI_ARALIGI·h içindeyse açıklık (kapı, emin değil) ve sanal kenar.
6. Odalar: düzlemsel grafiğin iç yüzleri (en küçük alan EN_KUCUK_ODA·h²); dış yüz atılır.
"""

import math

import cv2
import numpy as np

from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet, Oda, koyuluk, murekkep_maskesi

BIRLESTIRME_ACI = 6.0
CIZGI_PAYI = 0.35
BOSLUK = 0.8
EN_KISA_DUVAR = 2.5
AYRIM_ORANI = 1.6
CIFT_ARALIK = (0.25, 2.5)
KESISIM_PAYI = 1.5
DUGUM_PAYI = 0.8
KAPI_ARALIGI = (1.0, 8.0)
EN_KUCUK_ODA = 30.0
KUTU_PAYI = 0.3


def _aci(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180


def _af(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


class _C:
    __slots__ = ("p", "q", "kal", "koy", "cift")

    def __init__(self, p, q, kal=0.0, koy=0.0, cift=None):
        self.p, self.q, self.kal, self.koy, self.cift = tuple(map(float, p)), tuple(map(float, q)), kal, koy, cift

    @property
    def L(self):
        return math.dist(self.p, self.q)

    @property
    def a(self):
        return _aci(self.p, self.q)

    def u(self):
        L = self.L or 1e-9
        return ((self.q[0] - self.p[0]) / L, (self.q[1] - self.p[1]) / L)

    def t(self, r):
        u = self.u()
        return (r[0] - self.p[0]) * u[0] + (r[1] - self.p[1]) * u[1]

    def dik(self, r):
        u = self.u()
        return -(r[0] - self.p[0]) * u[1] + (r[1] - self.p[1]) * u[0]


KAGIT_AYRIMI = 1.8   # koyu mürekkep sınıfının ortalaması soluk sınıfınkinin en az bu katıysa soluk sınıf atılır


def _koyu_murekkep(bgr):
    """Mürekkep maskesi; mürekkep pikselleri iki seviyeye belirgin ayrılıyorsa (soluk defter / kâğıt çizgisi + koyu
    kalem) yalnız koyu seviye. (Görev 6, 1. deneme; ilk ölçümden SONRA eklendi: 03'te defter çizgileri.)"""
    k = koyuluk(bgr)
    m = murekkep_maskesi(bgr)
    v = k[m].astype(np.uint8)
    if v.size < 100:
        return m
    esik, _ = cv2.threshold(v.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    alt, ust = v[v < esik], v[v >= esik]
    if alt.size and ust.size and ust.mean() >= KAGIT_AYRIMI * alt.mean():
        return m & (k >= esik)
    return m


def maske(bgr, kutular, h):
    # Not: _koyu_murekkep (Görev 6, 1. deneme) gerçek krokilerde sonucu kötüleştirdi (duvar F1 0,28 → 0,14);
    # kullanılmıyor, rapora yazıldı.
    m = murekkep_maskesi(bgr).astype(np.uint8)
    pay = KUTU_PAYI * h
    for x0, y0, x1, y1 in kutular:
        cv2.rectangle(m, (int(x0 - pay), int(y0 - pay)), (int(x1 + pay), int(y1 + pay)), 0, -1)
    return m > 0


def _birlestir(cs, h):
    """Doğrudaş parçaları tek çizgiye (uçların eksen üstündeki en uç izdüşümleri)."""
    cs = sorted(cs, key=lambda c: -c.L)
    out = []
    for c in cs:
        for o in out:
            if _af(c.a, o.a) <= BIRLESTIRME_ACI and abs(o.dik(c.p)) <= CIZGI_PAYI * h and \
                    abs(o.dik(c.q)) <= CIZGI_PAYI * h:
                ts = [o.t(c.p), o.t(c.q)]
                if min(ts) <= o.L + BOSLUK * h and max(ts) >= -BOSLUK * h:
                    t0, t1 = min(0.0, *ts), max(o.L, *ts)
                    u = o.u()
                    o.p, o.q = (o.p[0] + u[0] * t0, o.p[1] + u[1] * t0), (o.p[0] + u[0] * t1, o.p[1] + u[1] * t1)
                    break
        else:
            out.append(_C(c.p, c.q))
    return out


def _olc(c, m, k, h):
    """Kalınlık (px) ve koyuluk: çizgi boyunca 15 dik kesitte."""
    u = c.u()
    n = (-u[1], u[0])
    gen, koy = [], []
    R = int(max(3, 1.5 * h))
    for s in np.linspace(0.15, 0.85, 15):
        x, y = c.p[0] + u[0] * s * c.L, c.p[1] + u[1] * s * c.L
        prof = []
        for d in range(-R, R + 1):
            xi, yi = int(round(x + n[0] * d)), int(round(y + n[1] * d))
            prof.append(bool(m[yi, xi]) if 0 <= yi < m.shape[0] and 0 <= xi < m.shape[1] else False)
        # merkeze en yakın mürekkep koşusunun genişliği
        kos, bas = [], None
        for i, v in enumerate(prof + [False]):
            if v and bas is None:
                bas = i
            if not v and bas is not None:
                kos.append((bas, i))
                bas = None
        if kos:
            b, e = min(kos, key=lambda be: abs((be[0] + be[1]) / 2 - R))
            gen.append(e - b)
            xi, yi = int(round(x)), int(round(y))
            if 0 <= yi < k.shape[0] and 0 <= xi < k.shape[1]:
                koy.append(float(k[yi, xi]))
    c.kal = float(np.median(gen)) if gen else 0.0
    c.koy = float(np.median(koy)) if koy else 0.0


def parcalar(m, k, h):
    ham = cv2.HoughLinesP(m.astype(np.uint8) * 255, 1, np.pi / 360, threshold=max(10, int(h / 2)),
                          minLineLength=int(h), maxLineGap=int(max(2, h / 4)))
    cs = [] if ham is None else [_C((x1, y1), (x2, y2)) for x1, y1, x2, y2 in ham.reshape(-1, 4)]
    cs = [c for c in _birlestir(cs, h) if c.L >= EN_KISA_DUVAR * h]
    for c in cs:
        _olc(c, m, k, h)
    return cs


def ince_ele(cs):
    """Puan (kalınlık × koyuluk) iki kümeye belirgin ayrılıyorsa ince kümeyi (ölçü çizgileri) at."""
    if len(cs) < 4:
        return cs
    p = np.array([c.kal * c.koy for c in cs], float)
    if p.max() <= 0:
        return cs
    esik, _ = cv2.threshold(np.clip(p / p.max() * 255, 0, 255).astype(np.uint8), 0, 255,
                            cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    es = esik / 255 * p.max()
    alt, ust = p[p < es], p[p >= es]
    if len(alt) and len(ust) and ust.mean() >= AYRIM_ORANI * alt.mean():
        return [c for c, v in zip(cs, p) if v >= es]
    return cs


def cift_eslestir(cs, h):
    kullanildi, out = set(), []
    for i, a in enumerate(cs):
        if i in kullanildi:
            continue
        en = None
        for j, b in enumerate(cs):
            if j <= i or j in kullanildi or _af(a.a, b.a) > BIRLESTIRME_ACI:
                continue
            d = (a.dik(b.p) + a.dik(b.q)) / 2
            if not (CIFT_ARALIK[0] * h <= abs(d) <= CIFT_ARALIK[1] * h):
                continue
            ts = sorted([a.t(b.p), a.t(b.q)])
            ort = min(a.L, ts[1]) - max(0.0, ts[0])
            if ort >= 0.5 * min(a.L, b.L) and (en is None or abs(d) < abs(en[1])):
                en = (j, d, ts)
        if en is None:
            out.append(a)
            continue
        j, d, ts = en
        kullanildi.update({i, j})
        u, n = a.u(), (-a.u()[1], a.u()[0])
        t0, t1 = min(0.0, ts[0]), max(a.L, ts[1])
        o = (a.p[0] + n[0] * d / 2, a.p[1] + n[1] * d / 2)
        out.append(_C((o[0] + u[0] * t0, o[1] + u[1] * t0), (o[0] + u[0] * t1, o[1] + u[1] * t1),
                      abs(d), max(a.koy, cs[j].koy), cift=abs(d)))
    return out


def _kesisim(a, b):
    r, s = (a.q[0] - a.p[0], a.q[1] - a.p[1]), (b.q[0] - b.p[0], b.q[1] - b.p[1])
    d = r[0] * s[1] - r[1] * s[0]
    if abs(d) < 1e-9:
        return None
    t = ((b.p[0] - a.p[0]) * s[1] - (b.p[1] - a.p[1]) * s[0]) / d
    return (a.p[0] + t * r[0], a.p[1] + t * r[1])


def grafik(cs, h, kroki=""):
    pay = KESISIM_PAYI * h
    noktalar = {i: [] for i in range(len(cs))}            # çizgi → [(t, nokta)]
    for i, a in enumerate(cs):
        for j, b in enumerate(cs):
            if j <= i or _af(a.a, b.a) < 30:
                continue
            x = _kesisim(a, b)
            if x is None:
                continue
            ta, tb = a.t(x), b.t(x)
            if -pay <= ta <= a.L + pay and -pay <= tb <= b.L + pay:
                noktalar[i].append(x)
                noktalar[j].append(x)
    # düğümler
    dug = []

    def dugum(p):
        for k, q in enumerate(dug):
            if math.dist(p, q) <= DUGUM_PAYI * h:
                return k
        dug.append(p)
        return len(dug) - 1

    kenarlar = []                                          # (d0, d1, çizgi indisi)
    serbest = []                                           # (çizgi, düğüm, yön) boşta kalan uçlar
    for i, c in enumerate(cs):
        ps = sorted({dugum(x) for x in noktalar[i]}, key=lambda k: c.t(dug[k]))
        if not ps:                                         # kesişimsiz çizgi: iki boşta uçlu tek kenar
            k0, k1 = dugum(c.p), dugum(c.q)
            if k0 != k1:
                kenarlar.append((k0, k1, i))
                serbest += [(i, k0), (i, k1)]
            continue
        uc_bas, uc_son = c.t(dug[ps[0]]), c.t(dug[ps[-1]])
        if uc_bas > pay:                                   # baştaki boşta parça
            k = dugum(c.p)
            ps = [k] + ps
            serbest.append((i, k))
        if c.L - uc_son > pay:
            k = dugum(c.q)
            ps = ps + [k]
            serbest.append((i, k))
        for d0, d1 in zip(ps, ps[1:]):
            if d0 != d1:
                kenarlar.append((d0, d1, i))
    # kapı: aynı doğrudaki iki boşta uç arası
    acik = []
    for x in range(len(serbest)):
        for y in range(x + 1, len(serbest)):
            (i, k), (j, l) = serbest[x], serbest[y]
            if i == j or _af(cs[i].a, cs[j].a) > BIRLESTIRME_ACI:
                continue
            p, q = dug[k], dug[l]
            if abs(cs[i].dik(q)) <= KESISIM_PAYI * h and KAPI_ARALIGI[0] * h <= math.dist(p, q) <= KAPI_ARALIGI[1] * h:
                acik.append((k, l, i))
    duvarlar, gorulen = [], set()
    for n, (d0, d1, i) in enumerate(kenarlar):
        key = tuple(sorted((d0, d1)))
        if key in gorulen:
            continue
        gorulen.add(key)
        c = cs[i]
        duvarlar.append(Duvar(f"w{n}", dug[d0], dug[d1], "cift" if c.cift else "tek", c.cift))
    aciklik = []
    for n, (k, l, i) in enumerate(acik):
        wid = f"k{n}"
        duvarlar.append(Duvar(wid, dug[k], dug[l], "yok", None, emin=False))
        aciklik.append(Aciklik(f"a{n}", wid, dug[k], dug[l], "kapi", emin=False))
    isk = Iskelet(kroki, duvarlar, aciklik)
    isk.odalar = odalar(isk, h)
    return isk


def odalar(isk: Iskelet, h) -> list[Oda]:
    """Düzlemsel grafiğin iç yüzleri (her yönlü kenarın solundaki yüz; en sağa dönüşle yürüyüş)."""
    nokta, merkez = {}, []                                 # uçlar DUGUM_PAYI·h içinde aynı düğüm
    for w in isk.duvarlar:
        for p in (w.a, w.b):
            j = next((i for i, q in enumerate(merkez) if math.dist(p, q) <= DUGUM_PAYI * h), None)
            if j is None:
                merkez.append(p)
                j = len(merkez) - 1
            nokta[p] = j
    kom = {}
    for w in isk.duvarlar:
        a, b = nokta[w.a], nokta[w.b]
        if a == b:
            continue
        kom.setdefault(a, []).append((b, w.id))
        kom.setdefault(b, []).append((a, w.id))
    P = dict(enumerate(merkez))
    gorulen, out = set(), []
    for a in kom:
        for b, wid in kom[a]:
            if (a, b) in gorulen:
                continue
            yuz, dw, (x, y) = [], [], (a, b)
            for _ in range(200):
                gorulen.add((x, y))
                yuz.append(x)
                dw.append(next(w for v, w in kom[x] if v == y))
                gel = math.atan2(P[x][1] - P[y][1], P[x][0] - P[y][0])
                adaylar = [(v, w) for v, w in kom[y] if v != x] or [(x, None)]
                v = min(adaylar, key=lambda vw: (math.atan2(P[vw[0]][1] - P[y][1], P[vw[0]][0] - P[y][0]) - gel)
                        % (2 * math.pi))[0]
                x, y = y, v
                if (x, y) == (a, b):
                    break
            else:
                continue
            pts = np.array([P[i] for i in yuz], float)
            alan = 0.5 * np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
            if abs(alan) > EN_KUCUK_ODA * h * h and len(set(dw)) >= 3:
                out.append((alan, list(dict.fromkeys(dw))))
    if not out:
        return []
    dis = max(out, key=lambda x: abs(x[0]))                 # dış yüz: en büyük, iç yüzlerle ters işaretli
    ic = [d for a, d in out if np.sign(a) != np.sign(dis[0])]
    return [Oda(f"Oda {i + 1}", d, emin=False) for i, d in enumerate(ic)]


def iskelet_bul(bgr, kutular, h, kroki="") -> Iskelet:
    m = maske(bgr, kutular, h)
    k = koyuluk(bgr)
    cs = ince_ele(parcalar(m, k, h))
    cs = cift_eslestir(cs, h)
    return grafik(cs, h, kroki)
