"""Etiketten doğru iskelet: duvar F1'in ölçüm birimi (A4 Görev 2).

Bulunan iskelet (maske → iskelet → çizgi, `cizgi.py`) ile AYNI birimle sayılsın diye doğru duvarlar:
1. başka bir duvarın ucunun düştüğü yerde (≤ 0,5 h; T ve artı birleşimi) ve iki duvarın iç kesişiminde bölünür;
2. açıklık aralığında bölünür, açıklık parçası sayılmaz (maskede duvar değil);
3. görüntü sınırında kırpılır (tamamen dışarıdaki atılır);
4. 1 h'den kısa parçalar atılır (kapı yanı kırpıntıları; bulunan tarafta da aynı kural).

`Duvar.cizgi` "tek" / "cift" (taralı → "cift"); çizgisiz ("yok") duvar girmez. İnce duvar analizi için her duvara
`kalem_px` özniteliği eklenir (`mimarlik.faz3.iskelet.Duvar` değiştirilmez; dataclass, öznitelik eklenebilir).
"""

import math

from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet, Kolon

UC_ESIK_H = 0.5


def _izdusum(p, a, u, L):
    """p'nin a + t u doğrusundaki t'si ve doğruya uzaklığı."""
    dx, dy = p[0] - a[0], p[1] - a[1]
    t = dx * u[0] + dy * u[1]
    return t, abs(-dx * u[1] + dy * u[0])


def _kesisim_t(a, b, c, d):
    """[a, b] ve [c, d] iç kesişimi → ab üzerindeki t oranı (0–1) ya da None."""
    r = (b[0] - a[0], b[1] - a[1])
    s = (d[0] - c[0], d[1] - c[1])
    den = r[0] * s[1] - r[1] * s[0]
    if abs(den) < 1e-9:
        return None
    q = (c[0] - a[0], c[1] - a[1])
    t = (q[0] * s[1] - q[1] * s[0]) / den
    v = (q[0] * r[1] - q[1] * r[0]) / den
    return t if 0 < t < 1 and 0 < v < 1 else None


def _kirp(a, u, L, W, H):
    """Liang–Barsky: [0, L] aralığının [0, W] × [0, H] içindeki kısmı → (t0, t1) ya da None."""
    t0, t1 = 0.0, L
    for p, q in ((-u[0], a[0]), (u[0], W - a[0]), (-u[1], a[1]), (u[1], H - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return None
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
    return (t0, t1) if t1 > t0 else None


def bol(duvarlar_: list, acikliklar_: list, h: float, boyut, en_kisa_h: float = 1.0) -> tuple[list, list]:
    """Ortak bölme kuralı (doğru ve bulunan taraf AYNI birim): duvar sözlükleri (id, a, b, cizgi, kalinlik_px,
    kalem_px) + açıklıklar → (Duvar listesi, Aciklik listesi)."""
    W, H = boyut
    ws = [w for w in duvarlar_ if w.get("cizgi", "tek") != "yok"]
    aciklik = {}
    for o in acikliklar_:
        aciklik.setdefault(o["duvar"], []).append(o)
    duvarlar, acikliklar = [], []
    for w in ws:
        a, b = tuple(w["a"]), tuple(w["b"])
        L = math.dist(a, b)
        if L < 1e-9:
            continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        kes = set()
        for v in ws:
            if v is w:
                continue
            for p in (v["a"], v["b"]):                              # T / artı: başka duvarın ucu bu duvarda
                t, d = _izdusum(p, a, u, L)
                if d <= UC_ESIK_H * h and 0 < t < L:
                    kes.add(t)
            t = _kesisim_t(a, b, v["a"], v["b"])                    # iç kesişim (uçsuz artı)
            if t is not None:
                kes.add(t * L)
        bosluk = sorted([(*sorted(_izdusum(q, a, u, L)[0] for q in (o["a"], o["b"])), o)
                         for o in aciklik.get(w["id"], [])], key=lambda x: x[:2])
        sinir = _kirp(a, u, L, W, H)
        if sinir is None:
            continue
        noktalar = sorted({0.0, L, *kes, *(x for b0, b1, _ in bosluk for x in (b0, b1))})
        parcalar = []
        for t0, t1 in zip(noktalar, noktalar[1:]):
            m = (t0 + t1) / 2
            if any(b0 <= m <= b1 for b0, b1, _ in bosluk):
                continue
            t0, t1 = max(t0, sinir[0]), min(t1, sinir[1])
            if t1 - t0 >= en_kisa_h * h:
                parcalar.append((t0, t1))
        for k, (t0, t1) in enumerate(parcalar):
            d = Duvar(f"{w['id']}_{k}", (a[0] + u[0] * t0, a[1] + u[1] * t0), (a[0] + u[0] * t1, a[1] + u[1] * t1),
                      "tek" if w.get("cizgi", "tek") == "tek" else "cift", w.get("kalinlik_px"))
            d.kalem_px = w.get("kalem_px")
            duvarlar.append(d)
        for j, (b0, b1, o) in enumerate(bosluk):                    # açıklık, solundaki (yoksa sağındaki) parçada
            yan = [i for i, (t0, t1) in enumerate(parcalar) if abs(t1 - b0) < 1e-6] or \
                  [i for i, (t0, t1) in enumerate(parcalar) if abs(t0 - b1) < 1e-6]
            if yan:
                acikliklar.append(Aciklik(f"{w['id']}_a{j}", f"{w['id']}_{yan[0]}", tuple(o["a"]), tuple(o["b"]),
                                          o.get("tur", "kapi")))
    return duvarlar, acikliklar


def dogru_iskelet(etiket: dict, en_kisa_h: float = 1.0) -> Iskelet:
    h = float(etiket["h"])
    duvarlar, acikliklar = bol(etiket["duvarlar"], etiket.get("acikliklar", []), h, etiket["boyut"], en_kisa_h)
    kolonlar = []
    for i, c in enumerate(etiket.get("kolonlar", [])):
        xs, ys = [q[0] for q in c["kose"]], [q[1] for q in c["kose"]]
        kolonlar.append(Kolon(f"k{i}", (min(xs), min(ys)), (max(xs), max(ys))))
    return Iskelet(kroki=str(etiket.get("plan_tohumu", "")), duvarlar=duvarlar, acikliklar=acikliklar,
                   kolonlar=kolonlar)
