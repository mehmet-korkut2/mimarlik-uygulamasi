"""Aşama 2 çözücü: duvar grafiği + sayı kısıtları → köşe konumları (cm), en küçük kareler.

Bilinmeyenler düğüm konumları (duvar uçları, T birleşimleri, açıklık uçları). Denklemler:
- yön (sert, ağırlık AGIR_YON): her duvarın düğümleri duvarın doğrusu üstünde: n·(P − P_a) = 0. Yön iskeletten;
  baskın eksene ≤ YAKALAMA_DERECE yakınsa eksene yakalanır (dik), değilse fotoğraftaki açı korunur (eğik).
- sayı kısıtı: Σ u·(P_son − P_bas) − kalınlık düzeltmesi = değer (iç ölçü). Hedef bir duvar, bir parça (açıklık
  uçlarıyla bölünmüş), parça zinciri ya da iki paralel duvar arası mesafe olabilir.
- sabitleme: ilk düğüm (0, 0).
- zayıf oran ipucu: duvar boyu ≈ piksel boyu × ölçek (sayılı duvarların medyanı); kısıtlar önce çözülür, ipucu
  yalnız sıfır uzayında (sayıyla belirlenmeyen yönlerde) uygulanır, belirlenmiş boyları değiştirmez; bu duvarlar "belirsiz" listesinde (soru olur).
Kalınlık düzeltmesi (tasarım 9): iç ölçü = orta çizgi boyu − her uçta birleşen duvarların en büyük yarım kalınlığı
(parçalar açıklık uçlarında ve T birleşimlerinde bölünür; açıklık ucunda düzeltme yok). Kapanma farkı (oda başına): ortak duvarı olmayan odada duvar başına (yazılan − çözülen)·u toplamı (röleve kapanma
farkı); çok odalı krokide oda duvarlarına bağlı kısıtların en büyük artığı (x bileşeninde, y = 0).
"""

import math
from dataclasses import dataclass, field

import numpy as np

from mimarlik.faz3.iskelet import Iskelet

YAKALAMA_DERECE = 8.0
AGIR_YON = 30.0
AGIR_ORAN = 0.02
TOL_PX = 12.0


@dataclass
class Kisit:
    hedefler: list[tuple[str, int | None]]   # [(duvar, parça | None)]; tur == "mesafe" ise iki duvar
    deger_cm: float
    kaynak: str = ""
    tur: str = "boy"                         # "boy" | "mesafe"


@dataclass
class Cozum:
    nokta: dict[int, tuple[float, float]]
    boy: dict[str, float]                    # orta çizgi boyu (cm)
    ic_boy: dict[str, float]                 # iç ölçü (cm)
    parca_boy: dict[str, list[float]]        # orta çizgi
    artik: list[tuple[Kisit, float]]         # (kısıt, yazılan − çözülen)
    kapanma: dict[str, tuple[float, float]]  # oda → fark vektörü (cm)
    belirsiz: list[str]
    olcek: float | None
    yon: dict[str, tuple[float, float]] = field(default_factory=dict)
    dugum: dict[str, list[int]] = field(default_factory=dict)   # duvar → a'dan b'ye düğüm sırası
    parca_ic: dict[str, list[float]] = field(default_factory=dict)   # iç ölçü (uç düğüm düzeltmeli)
    parca_belirsiz: set = field(default_factory=set)                 # {(duvar, parça)}
    dogrulanamadi: list[str] = field(default_factory=list)           # fazla kısıtı olmayan (kapanması denetlenemeyen) oda


def _baskin_eksen(isk: Iskelet) -> float:
    """Dik duvarların ortak ekseni (0–90): ±YAKALAMA_DERECE içine en çok duvar boyu düşen açı, sonra yalnız bu
    duvarların ağırlıklı ortalaması (eğik duvarlar ekseni kaydırmasın)."""
    ws = [w for w in isk.duvarlar if w.cizgi != "yok"] or isk.duvarlar
    ac = np.array([w.aci % 90 for w in ws])
    ag = np.array([w.boy_px for w in ws])

    def sapma(c):
        return (ac - c + 45) % 90 - 45

    adaylar = np.arange(0, 90, 0.25)
    en = max(adaylar, key=lambda c: ag[np.abs(sapma(c)) <= YAKALAMA_DERECE].sum())
    ic = np.abs(sapma(en)) <= YAKALAMA_DERECE
    return float((en + (ag[ic] * sapma(en)[ic]).sum() / ag[ic].sum()) % 90)


SORU_BANDI = 20.0   # derece: eksenden YAKALAMA_DERECE ile bu kadar sapan duvar için "dik mi, eğik mi?" sorulur


def sapmalar(isk: Iskelet) -> dict[str, float]:
    """Her duvarın baskın eksenden sapması (derece, 0–45)."""
    e = _baskin_eksen(isk)
    out = {}
    for w in isk.duvarlar:
        a = math.degrees(math.atan2(w.b[1] - w.a[1], w.b[0] - w.a[0]))
        out[w.id] = abs((a - e + 45) % 90 - 45)
    return out


def yonler(isk: Iskelet, dik: dict[str, bool] | None = None) -> dict[str, tuple[float, float]]:
    """dik: {duvar: True (eksene yakala) / False (fotoğraftaki açı)}; verilmeyende kural: sapma ≤ YAKALAMA_DERECE."""
    dik = dik or {}
    e = _baskin_eksen(isk)
    out = {}
    for w in isk.duvarlar:
        dx, dy = w.b[0] - w.a[0], w.b[1] - w.a[1]
        a = math.degrees(math.atan2(dy, dx))
        k = round((a - e) / 90)
        if dik.get(w.id, abs(a - (e + 90 * k)) <= YAKALAMA_DERECE):
            a = e + 90 * k
        out[w.id] = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    return out


def _dugumler(isk: Iskelet, tol: float):
    """Uç noktaları kümeler; T birleşimi ve açıklık uçlarını duvar üstüne düğüm olarak ekler.
    → (düğüm konumları px, {duvar: [düğüm sırası a→b]}, {duvar: [(düğüm, düğüm)] açıklık aralıkları})"""
    pts, kim = [], []
    for w in isk.duvarlar:
        for p in (w.a, w.b):
            j = next((i for i, q in enumerate(pts) if math.dist(p, q) <= tol), None)
            if j is None:
                pts.append(p)
                j = len(pts) - 1
            kim.append(j)
    uc = {w.id: (kim[2 * i], kim[2 * i + 1]) for i, w in enumerate(isk.duvarlar)}
    sira = {}
    for w in isk.duvarlar:
        L = max(w.boy_px, 1e-6)
        ux, uy = (w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L
        ara = []
        for j, q in enumerate(pts):
            if j in uc[w.id]:
                continue
            t = (q[0] - w.a[0]) * ux + (q[1] - w.a[1]) * uy
            d = abs(-(q[0] - w.a[0]) * uy + (q[1] - w.a[1]) * ux)
            if tol < t < L - tol and d <= tol:
                ara.append((t, j))
        sira[w.id] = [uc[w.id][0], *[j for _, j in sorted(ara)], uc[w.id][1]]
    acik = {}
    for o in isk.acikliklar:
        w = isk.duvar(o.duvar)
        L = max(w.boy_px, 1e-6)
        ux, uy = (w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L
        ids = []
        for p in (o.a, o.b):
            t = min(max((p[0] - w.a[0]) * ux + (p[1] - w.a[1]) * uy, 1.0), L - 1.0)
            q = (w.a[0] + t * ux, w.a[1] + t * uy)
            j = next((j for j in sira[w.id] if math.dist(pts[j], q) <= tol), None)
            if j is None:
                pts.append(q)
                j = len(pts) - 1
            ids.append((t, j))
        ids.sort()
        acik.setdefault(w.id, []).append((ids[0][1], ids[1][1], o.tur))
        s = sira[w.id]
        ts = {j: (pts[j][0] - w.a[0]) * ux + (pts[j][1] - w.a[1]) * uy for j in s}
        ts.update({j: t for t, j in ids})
        sira[w.id] = sorted(ts, key=ts.get)
    return pts, sira, acik


def parcalar(isk: Iskelet, tol: float = TOL_PX) -> dict[str, list[tuple[int, int, str]]]:
    """Duvar parçaları (a→b): açıklık uçlarında ve çizgili bir duvarın birleştiği düğümlerde bölünür (çizgisiz
    sınırın ucu parça sınırı değildir). → {duvar: [(düğüm, düğüm, tur)]}"""
    _, sira, acik = _dugumler(isk, tol)
    out = {}
    for w in isk.duvarlar:
        turler = {(a, b): t for a, b, t in acik.get(w.id, [])}
        acik_j = {j for a, b, _ in acik.get(w.id, []) for j in (a, b)}
        cizgili = {j for v in isk.duvarlar if v.id != w.id and v.cizgi != "yok" for j in sira[v.id]}
        s = [j for i, j in enumerate(sira[w.id]) if i in (0, len(sira[w.id]) - 1) or j in acik_j or j in cizgili]
        out[w.id] = [(a, b, turler.get((a, b), turler.get((b, a), "duvar"))) for a, b in zip(s, s[1:])]
    return out


def parca_bolutleri(isk: Iskelet, tol: float = TOL_PX) -> dict[str, list[tuple[tuple, tuple, str]]]:
    """Parçaların fotoğraftaki uçları (px): {duvar: [(p, q, tur)]} (bağlama için)."""
    pts, _, _ = _dugumler(isk, tol)
    return {w: [(pts[a], pts[b], t) for a, b, t in ps] for w, ps in parcalar(isk, tol).items()}


def _acik_dugumler(isk: Iskelet, tol: float) -> set[int]:
    _, _, acik = _dugumler(isk, tol)
    return {j for v in acik.values() for a, b, _ in v for j in (a, b)}


def _yari_kalinlik(isk, w_id, j, sira, kalinlik, acik_dugum) -> float:
    """w'nin j düğümünde birleşen diğer (çizgili) duvarların en büyük yarım kalınlığı; açıklık ucunda 0."""
    if j in acik_dugum.get(w_id, ()):
        return 0.0
    return max([kalinlik.get(v.id, 0.0) / 2 for v in isk.duvarlar if v.id != w_id and j in sira[v.id]] or [0.0])


def cozu(isk: Iskelet, kisitlar: list[Kisit], kalinlik: dict[str, float] | None = None,
         tol: float = TOL_PX, dik: dict[str, bool] | None = None) -> Cozum:
    kalinlik = kalinlik or {}
    pts, sira, acik = _dugumler(isk, tol)
    parca = parcalar(isk, tol)
    acik_dugum = {w: {j for a, b, _ in v for j in (a, b)} for w, v in acik.items()}
    yon = yonler(isk, dik)
    n = len(pts)
    satir_sert, b_sert, satir_say, b_say, kis_satir = [], [], [], [], []

    def satir():
        return np.zeros(2 * n)

    for w in isk.duvarlar:
        ux, uy = yon[w.id]
        a = sira[w.id][0]
        for j in sira[w.id][1:]:
            r = satir()
            r[2 * j], r[2 * j + 1], r[2 * a], r[2 * a + 1] = -uy, ux, uy, -ux
            satir_sert.append(r * AGIR_YON)
            b_sert.append(0.0)
    for eksen in (0, 1):                      # sabitleme: ilk düğüm (0, 0)
        r = satir()
        r[eksen] = AGIR_YON
        satir_sert.append(r)
        b_sert.append(0.0)

    def uzunluk_satiri(w_id, p):
        ux, uy = yon[w_id]
        if p is None:
            j0, j1 = sira[w_id][0], sira[w_id][-1]
        else:
            j0, j1, _ = parca[w_id][p]
        r = satir()
        r[2 * j1] += ux
        r[2 * j1 + 1] += uy
        r[2 * j0] -= ux
        r[2 * j0 + 1] -= uy
        duz = _yari_kalinlik(isk, w_id, j0, sira, kalinlik, acik_dugum) +             _yari_kalinlik(isk, w_id, j1, sira, kalinlik, acik_dugum)
        return r, duz

    for k in kisitlar:
        if k.tur == "mesafe":
            (w1, _), (w2, _) = k.hedefler[:2]
            ux, uy = yon[w1]
            j1, j2 = sira[w1][0], sira[w2][0]
            r = satir()
            r[2 * j2], r[2 * j2 + 1], r[2 * j1], r[2 * j1 + 1] = -uy, ux, uy, -ux
            p1, p2 = pts[j1], pts[j2]
            if (-(p2[0] - p1[0]) * uy + (p2[1] - p1[1]) * ux) < 0:
                r = -r
            duz = (kalinlik.get(w1, 0.0) + kalinlik.get(w2, 0.0)) / 2
        else:
            r, duz = satir(), 0.0
            for w_id, p in k.hedefler:
                rr, dd = uzunluk_satiri(w_id, p)
                r, duz = r + rr, duz + dd
        satir_say.append(r)
        b_say.append(k.deger_cm + duz)
        kis_satir.append(k)

    A_cekirdek = np.array(satir_sert + satir_say) if satir_say else np.array(satir_sert)
    # belirsiz duvarlar: sayı + yön denklemleriyle boyu belirlenmeyenler (sıfır uzayına giren boy işlevi)
    _, s, vt = np.linalg.svd(A_cekirdek, full_matrices=True)
    rank = int((s > 1e-8 * s.max()).sum())
    bos = vt[rank:]
    belirsiz = []
    for w in isk.duvarlar:
        g, _ = uzunluk_satiri(w.id, None)
        if bos.size and np.abs(bos @ g).max() > 1e-6:
            belirsiz.append(w.id)
    # ölçek: sayısı olan tek-duvar kısıtlarının cm/px medyanı
    oranlar = []
    for k in kisitlar:
        if k.tur == "boy" and len(k.hedefler) == 1 and k.hedefler[0][1] is None:
            px = isk.duvar(k.hedefler[0][0]).boy_px
            if px > 0:
                oranlar.append(k.deger_cm / px)
    olcek = float(np.median(oranlar)) if oranlar else None
    satir_oran, b_oran = [], []                 # her duvarın ardışık düğüm aralıkları ≈ piksel × ölçek
    for w in isk.duvarlar:
        ux, uy = yon[w.id]
        for j0, j1 in zip(sira[w.id], sira[w.id][1:]):
            g = satir()
            g[2 * j1] += ux
            g[2 * j1 + 1] += uy
            g[2 * j0] -= ux
            g[2 * j0 + 1] -= uy
            px = (pts[j1][0] - pts[j0][0]) * ux + (pts[j1][1] - pts[j0][1]) * uy
            satir_oran.append(g * AGIR_ORAN)
            b_oran.append(px * (olcek or 1.0) * AGIR_ORAN)
    b_cekirdek = np.array(b_sert + b_say)
    x0, *_ = np.linalg.lstsq(A_cekirdek, b_cekirdek, rcond=None)
    if bos.size:                                  # oran ipucu yalnız belirlenemeyen yönlerde (kısıtlar bozulmaz)
        Pm, pb = np.array(satir_oran), np.array(b_oran)
        z, *_ = np.linalg.lstsq(Pm @ bos.T, pb - Pm @ x0, rcond=None)
        x = x0 + bos.T @ z
    else:
        x = x0
    P = {j: (float(x[2 * j]), float(x[2 * j + 1])) for j in range(n)}

    def boy_of(w_id, p=None):
        ux, uy = yon[w_id]
        j0, j1 = (sira[w_id][0], sira[w_id][-1]) if p is None else parca[w_id][p][:2]
        return (P[j1][0] - P[j0][0]) * ux + (P[j1][1] - P[j0][1]) * uy

    boy = {w.id: boy_of(w.id) for w in isk.duvarlar}
    ic = {w.id: boy[w.id] - _yari_kalinlik(isk, w.id, sira[w.id][0], sira, kalinlik, acik_dugum)
          - _yari_kalinlik(isk, w.id, sira[w.id][-1], sira, kalinlik, acik_dugum) for w in isk.duvarlar}
    pb = {w.id: [boy_of(w.id, i) for i in range(len(parca[w.id]))] for w in isk.duvarlar}
    pic, pbel = {}, set()
    for w in isk.duvarlar:
        pic[w.id] = []
        for i, (j0, j1, _) in enumerate(parca[w.id]):
            pic[w.id].append(pb[w.id][i] - _yari_kalinlik(isk, w.id, j0, sira, kalinlik, acik_dugum)
                             - _yari_kalinlik(isk, w.id, j1, sira, kalinlik, acik_dugum))
            g, _ = uzunluk_satiri(w.id, i)
            if bos.size and np.abs(bos @ g).max() > 1e-6:
                pbel.add((w.id, i))
    artik = []
    for k, r, bb in zip(kis_satir, satir_say, b_say):
        artik.append((k, float(bb - r @ x)))
    # oda kapanma farkı: duvar başına yazılan iç ölçü (bütün duvar kısıtı; yoksa bütün parçaları kısıtlıysa toplamı)
    olculen = {}
    for k, e in artik:
        if k.tur == "boy" and len(k.hedefler) == 1 and k.hedefler[0][1] is None:
            olculen[k.hedefler[0][0]] = e
    parca_art = {}
    for k, e in artik:
        if k.tur == "boy" and len(k.hedefler) == 1 and k.hedefler[0][1] is not None:
            parca_art.setdefault(k.hedefler[0][0], {})[k.hedefler[0][1]] = e
    for w_id, d in parca_art.items():
        if w_id not in olculen and len(d) == len(parca[w_id]):
            olculen[w_id] = sum(d.values())
    kapanma = {}
    for o in isk.odalar:
        if all(len(isk.odalari(w)) == 1 for w in o.duvarlar):     # ortak duvarı olmayan oda: kapanma vektörü
            dx = sum(olculen[w] * yon[w][0] for w in o.duvarlar if w in olculen)
            dy = sum(olculen[w] * yon[w][1] for w in o.duvarlar if w in olculen)
            kapanma[o.ad] = (round(dx, 1), round(dy, 1))
        else:                                                     # çok odalı: oda kısıtlarının en büyük artığı
            ek = [abs(e) for k, e in artik if all(h[0] in o.duvarlar for h in k.hedefler)]
            kapanma[o.ad] = (round(max(ek or [0.0]), 1), 0.0)
    dogrulanamadi = [o.ad for o in isk.odalar
                     if any(w not in olculen for w in o.duvarlar if isk.duvar(w).cizgi != "yok")]
    return Cozum(P, boy, ic, pb, artik, kapanma, belirsiz, olcek, yon, sira, pic, pbel, dogrulanamadi)
