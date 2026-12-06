"""Çözülmüş duvar grafiğinden çok odalı DXF / DWG / PNG önizleme (Faz 3 prototip).

Katmanlar ürünle aynı (`standartlar`): DUVAR (kalınlık > 0 ise iki yüz, değilse tek çizgi), KAPI (kanat + yay),
PENCERE (boşlukta iki ince çizgi), OLCU (iç yüz boyunca hizalı ölçü), KONTROL (varsayımlar, oda kapanma farkı,
cevaplanmamış sorular: planın sağında numaralı liste), oda adları. Koordinatlar cm; fotoğrafın y aşağı ekseni DXF'te
yukarı çevrilir. Ortak duvar bir kez çizilir (grafikte zaten tek duvar).
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np

from mimarlik import dxf_yazici as dx
from mimarlik import standartlar as st
from mimarlik.cok_oda.cizim import kontrol_listesi
from mimarlik.faz3.asama2.cozucu import Cozum, parcalar
from mimarlik.faz3.iskelet import Iskelet


def _p(c: Cozum, j):
    x, y = c.nokta[j]
    return (x, -y)


def _ic_normal(isk, c, w_id):
    """Duvarın odanın içine bakan birim normali (ilk odasının ağırlık merkezine doğru); oda yoksa sol."""
    s = c.dugum[w_id]
    a, b = _p(c, s[0]), _p(c, s[-1])
    L = math.dist(a, b) or 1.0
    n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
    odalar = [o for o in isk.odalar if w_id in o.duvarlar]
    if odalar:
        pts = [_p(c, j) for w in odalar[0].duvarlar for j in c.dugum[w]]
        m = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        if (m[0] - a[0]) * n[0] + (m[1] - a[1]) * n[1] < 0:
            n = (-n[0], -n[1])
    return n


def _kesisim(p, d, q, e):
    """p + s·d ile q + u·e doğrularının kesişimi; paralelse None."""
    cr = d[0] * e[1] - d[1] * e[0]
    if abs(cr) < math.sin(math.radians(5)):
        return None
    s = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / cr
    return (p[0] + s * d[0], p[1] + s * d[1])


def _koseler(isk, c, kalinlik, normaller) -> dict:
    """Kalın duvar yüzlerinin düğümlerdeki uç noktaları (köşe birleştirme).

    Her düğümde, oradan çıkan duvar ışınları açıya göre sıralanır; ardışık iki ışının arasındaki bölgeyi sınırlayan
    yüzler (ışın i'nin solu, ışın i+1'in sağı) kesiştirilir: L, T ve X köşeleri boşluksuz ve taşmasız birleşir.
    Tek ışınlı düğüm (açık uç) ya da paralel yüzler: düz uç (düğümden yarım kalınlık). Çizgisiz (yok) duvar ışın
    değildir. → {(düğüm, duvar, yüz işareti σ, ışın yönü ±1): nokta}
    """
    isinlar = {}
    for w in isk.duvarlar:
        if w.cizgi == "yok" or w.id not in c.dugum:
            continue
        s = c.dugum[w.id]
        a, b = _p(c, s[0]), _p(c, s[-1])
        L = math.dist(a, b)
        if L < 0.01:
            continue
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i, j in enumerate(s):
            for yon in ((1,) if i == 0 else (-1,) if i == len(s) - 1 else (1, -1)):
                isinlar.setdefault(j, []).append((w.id, yon, (u[0] * yon, u[1] * yon)))
    out = {}
    for j, rs in isinlar.items():
        if len({r[0] for r in rs}) < 2:
            continue
        N = _p(c, j)
        rs = sorted(rs, key=lambda r: math.atan2(r[2][1], r[2][0]))
        for k in range(len(rs)):
            (w1, y1, d1), (w2, y2, d2) = rs[k], rs[(k + 1) % len(rs)]
            h1, h2 = kalinlik.get(w1, 0.0) / 2, kalinlik.get(w2, 0.0) / 2
            sol1 = (-d1[1], d1[0])                      # ışın 1'in solu (saat yönü tersi)
            sag2 = (d2[1], -d2[0])                      # ışın 2'nin sağı
            p1 = (N[0] + sol1[0] * h1, N[1] + sol1[1] * h1)
            p2 = (N[0] + sag2[0] * h2, N[1] + sag2[1] * h2)
            x = _kesisim(p1, d1, p2, d2)
            if x is not None and math.dist(x, N) > 5 * max(h1, h2, 1.0):
                x = None                                # çok dar açı: düz uç
            n1, n2 = normaller[w1], normaller[w2]
            s1 = 1 if sol1[0] * n1[0] + sol1[1] * n1[1] > 0 else -1
            s2 = 1 if sag2[0] * n2[0] + sag2[1] * n2[1] > 0 else -1
            out[(j, w1, s1, y1)] = x if x is not None else p1
            out[(j, w2, s2, y2)] = x if x is not None else p2
    return out


def _duvar_yuzleri(isk, c, kalinlik, par, normaller) -> list[tuple]:
    """Kalın duvarların iki yüzü (köşeler birleşik) + açık uçta ve açıklık kenarında kapak (söve) çizgisi."""
    kose = _koseler(isk, c, kalinlik, normaller)
    out = []
    for w in isk.duvarlar:
        t = kalinlik.get(w.id, 0.0)
        if w.cizgi == "yok" or t <= 0:
            continue
        n = normaller[w.id]
        for j0, j1, tur in par[w.id]:
            if tur != "duvar":
                continue
            a, b = _p(c, j0), _p(c, j1)
            if math.dist(a, b) < 0.01:
                continue
            uc = {}
            for j, p, yon in ((j0, a, 1), (j1, b, -1)):
                for s in (1, -1):
                    uc[(j, s)] = kose.get((j, w.id, s, yon), (p[0] + s * t / 2 * n[0], p[1] + s * t / 2 * n[1]))
            for s in (1, -1):
                out.append((*uc[(j0, s)], *uc[(j1, s)]))
            for j in (j0, j1):                          # köşe yoksa (açık uç / açıklık kenarı) kapak
                if (j, w.id, 1, 1) not in kose and (j, w.id, 1, -1) not in kose:
                    out.append((*uc[(j, 1)], *uc[(j, -1)]))
    return out


def ciz(isk: Iskelet, c: Cozum, kalinlik: dict[str, float], klasor: Path, ad: str,
        notlar: list[str] = ()) -> dict:
    klasor = Path(klasor)
    doc = dx.yeni_cizim("cm")
    par = parcalar(isk)
    cizgiler = {st.KATMAN_DUVAR: [], st.KATMAN_PENCERE: [], st.KATMAN_KAPI: []}
    normaller = {w.id: _ic_normal(isk, c, w.id) for w in isk.duvarlar if w.cizgi != "yok" and w.id in c.dugum}
    cizgiler[st.KATMAN_DUVAR] += _duvar_yuzleri(isk, c, kalinlik, par, normaller)
    for w in isk.duvarlar:
        if w.cizgi == "yok":
            continue
        t = kalinlik.get(w.id, 0.0)
        n = _ic_normal(isk, c, w.id)
        for j0, j1, tur in par[w.id]:
            a, b = _p(c, j0), _p(c, j1)
            if math.dist(a, b) < 0.01:
                continue
            if tur == "duvar":
                if t <= 0:                              # kalın duvarlar _duvar_yuzleri'nde
                    cizgiler[st.KATMAN_DUVAR].append((*a, *b))
            elif tur == "pencere":
                for s in (t / 4 or 2.0, -(t / 4 or 2.0)):
                    cizgiler[st.KATMAN_PENCERE].append((a[0] + s * n[0], a[1] + s * n[1],
                                                        b[0] + s * n[0], b[1] + s * n[1]))
            elif tur == "kapi":
                r = math.dist(a, b)
                uc = (a[0] + r * n[0], a[1] + r * n[1])
                cizgiler[st.KATMAN_KAPI].append((*a, *uc))
                bas = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                son = math.degrees(math.atan2(n[1], n[0]))
                b1, b2 = (bas, son) if (son - bas) % 360 <= 180 else (son, bas)
                dx.yay_ekle(doc, a, r, b1, b2, st.KATMAN_KAPI)
        # iç ölçü
        s = c.dugum[w.id]
        a, b = _p(c, s[0]), _p(c, s[-1])
        L = math.dist(a, b)
        if L > 1:
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            ic = c.ic_boy[w.id]
            k = (L - ic) / 2
            p1 = (a[0] + u[0] * k + n[0] * t / 2, a[1] + u[1] * k + n[1] * t / 2)
            p2 = (b[0] - u[0] * k + n[0] * t / 2, b[1] - u[1] * k + n[1] * t / 2)
            if math.dist(p1, p2) > 1:
                dx.olcu_ekle(doc, p1, p2, -20.0 if (n[0] * -u[1] + n[1] * u[0]) > 0 else 20.0, st.KATMAN_OLCU)
    for katman, cs in cizgiler.items():
        cs = [x for x in cs if math.hypot(x[2] - x[0], x[3] - x[1]) > 0.01]
        if cs:
            dx.cizgi_ekle(doc, cs, katman)
    tum = [_p(c, j) for j in c.nokta]
    xs, ys = [p[0] for p in tum], [p[1] for p in tum]
    for o in isk.odalar:
        pts = [_p(c, j) for w in o.duvarlar for j in c.dugum[w]]
        m = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        dx.yazi_ekle(doc, o.ad, m, 15.0, st.KATMAN_KONTROL if not o.emin else st.KATMAN_OLCU, ortala=True)
    maddeler = [(m, None) for m in notlar]
    for o, (fx, fy) in c.kapanma.items():
        if math.hypot(fx, fy) > 2.0:
            maddeler.append((f"{o}: kapanmıyor, fark {math.hypot(fx, fy):.1f} cm", None))
    if maddeler:
        kontrol_listesi(doc, maddeler, max(xs) + 80, max(ys))
    klasor.mkdir(parents=True, exist_ok=True)
    dxf = dx.kaydet(doc, klasor / f"{ad}.dxf")
    try:
        from mimarlik.dwg import dwg_yaz
        dwg = dwg_yaz(dxf)
    except Exception:                                   # ODA File Converter yoksa yalnız DXF
        dwg = None
    png = klasor / f"{ad}.png"
    onizleme(cizgiler, png)
    rapor = {"kapanma": c.kapanma, "belirsiz": c.belirsiz, "notlar": list(notlar),
             "ic_boy": {k: round(v, 1) for k, v in c.ic_boy.items()}}
    (klasor / f"{ad}.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"dxf": str(dxf), "dwg": str(dwg) if dwg else None, "png": str(png), "rapor_json": str(klasor / f"{ad}.json")}


def onizleme(cizgiler: dict, yol: Path, boy: int = 1200) -> None:
    hepsi = [x for cs in cizgiler.values() for x in cs]
    if not hepsi:
        return
    a = np.array(hepsi)
    x0, x1 = min(a[:, 0].min(), a[:, 2].min()), max(a[:, 0].max(), a[:, 2].max())
    y0, y1 = min(a[:, 1].min(), a[:, 3].min()), max(a[:, 1].max(), a[:, 3].max())
    olc = (boy - 80) / max(x1 - x0, y1 - y0, 1)
    img = np.full((int((y1 - y0) * olc) + 80, int((x1 - x0) * olc) + 80, 3), 255, np.uint8)
    renk = {st.KATMAN_DUVAR: (40, 40, 40), st.KATMAN_PENCERE: (178, 114, 0), st.KATMAN_KAPI: (0, 159, 230)}
    for katman, cs in cizgiler.items():
        for xa, ya, xb, yb in cs:
            p = (int((xa - x0) * olc) + 40, int((y1 - ya) * olc) + 40)
            q = (int((xb - x0) * olc) + 40, int((y1 - yb) * olc) + 40)
            cv2.line(img, p, q, renk[katman], 2, cv2.LINE_AA)
    cv2.imwrite(str(yol), img)
