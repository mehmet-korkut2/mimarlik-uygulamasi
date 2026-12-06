"""Görev 5: DWG/DXF ↔ DXF karşılaştırıcı (program çıktısı ↔ doğru plan; saklı testte mimarın AutoCAD çizimi).

Genel: iki çizimin duvar katmanlarındaki çizgiler (LINE, LWPOLYLINE, POLYLINE, blok içindekiler dahil) cm'ye
çevrilir ($INSUNITS: mm / cm / m; yoksa cm), aynı doğru üstündeki parçalar birleştirilir (açı ≤ 1°, kayma ≤ 0,5 cm,
boşluk ≤ 0,5 cm), program çizimi doğruya döndürme (baskın eksen farkı + k·90°) ve kaydırmayla (uç nokta oylaması +
yinelemeli en yakın uç) hizalanır. Duvar yüzleri Macar eşlemesiyle eşlenir (açı farkı ≤ 2°, iki ucun ortalama uzaklığı
≤ ESLESME_CM); boy farkı |L_program − L_doğru|. Açıklıklar (kapı / pencere katmanları) orta noktayla eşlenir.
DWG girdisi önce ODA File Converter ile DXF'e çevrilmelidir (`mimarlik.dwg`).

Mimarın çiziminde katman adları farklı olabilir: `duvar_katmani` / `aciklik_katmani` bir katman adı kümesi ya da
işlev alır (varsayılan: adında DUVAR / WALL; KAPI / PENCERE / DOOR / WINDOW geçen katmanlar).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_v2.karsilastir <program.dxf> <dogru.dxf>
"""

import json
import math
import sys

import ezdxf
import numpy as np
from scipy.optimize import linear_sum_assignment

BIRIM_CM = {0: 1.0, 1: 2.54, 4: 0.1, 5: 1.0, 6: 100.0}
ESLESME_CM = 10.0
BOY_TOL = 2.0


def _duvar_mi(ad):
    a = ad.upper()
    return "DUVAR" in a or "WALL" in a


def _aciklik_mi(ad):
    a = ad.upper()
    return any(k in a for k in ("KAPI", "PENCERE", "DOOR", "WINDOW"))


def _secici(k):
    if callable(k):
        return k
    kume = {x.upper() for x in k}
    return lambda ad: ad.upper() in kume


def _cizgiler(yol, secici) -> list[tuple[np.ndarray, np.ndarray]]:
    doc = ezdxf.readfile(str(yol))
    olcek = BIRIM_CM.get(doc.header.get("$INSUNITS", 5), 1.0)
    out = []

    def gez(varliklar, katman_ust=None):
        for e in varliklar:
            katman = e.dxf.get("layer", "0")
            if katman == "0" and katman_ust:
                katman = katman_ust
            t = e.dxftype()
            if t == "INSERT":
                gez(e.virtual_entities(), katman)
            elif not secici(katman):
                continue
            elif t == "LINE":
                out.append((np.array([e.dxf.start.x, e.dxf.start.y]), np.array([e.dxf.end.x, e.dxf.end.y])))
            elif t in ("LWPOLYLINE", "POLYLINE"):
                for v in e.virtual_entities():
                    if v.dxftype() == "LINE":
                        out.append((np.array([v.dxf.start.x, v.dxf.start.y]), np.array([v.dxf.end.x, v.dxf.end.y])))
    gez(doc.modelspace())
    return [(a * olcek, b * olcek) for a, b in out if np.linalg.norm(b - a) * olcek > 0.5]


def birlestir(cs, aci_tol=1.0, kayma_tol=0.5, bosluk=0.5):
    """Aynı doğru üstündeki çakışan / bitişik parçaları tek parça yapar."""
    gruplar = []
    for a, b in cs:
        d = b - a
        aci = math.degrees(math.atan2(d[1], d[0])) % 180
        u = np.array([math.cos(math.radians(aci)), math.sin(math.radians(aci))])
        n = np.array([-u[1], u[0]])
        off = float(np.dot(a, n))
        g = next((g for g in gruplar if min(abs(g["aci"] - aci), 180 - abs(g["aci"] - aci)) <= aci_tol
                  and abs(float(np.dot(a, g["n"])) - g["off"]) <= kayma_tol), None)
        if g is None:
            g = {"aci": aci, "u": u, "n": n, "off": off, "ara": []}
            gruplar.append(g)
        t1, t2 = float(np.dot(a, g["u"])), float(np.dot(b, g["u"]))
        g["ara"].append((min(t1, t2), max(t1, t2)))
    out = []
    for g in gruplar:
        ara = sorted(g["ara"])
        birlesik = [list(ara[0])]
        for s, e in ara[1:]:
            if s <= birlesik[-1][1] + bosluk:
                birlesik[-1][1] = max(birlesik[-1][1], e)
            else:
                birlesik.append([s, e])
        out += [(g["u"] * s + g["n"] * g["off"], g["u"] * e + g["n"] * g["off"]) for s, e in birlesik]
    return out


def _baskin(cs):
    ac = np.array([math.degrees(math.atan2((b - a)[1], (b - a)[0])) % 90 for a, b in cs])
    L = np.array([np.linalg.norm(b - a) for a, b in cs])
    adaylar = np.arange(0, 90, 0.25)
    return float(max(adaylar, key=lambda c: L[np.abs((ac - c + 45) % 90 - 45) <= 2].sum()))


def _dondur(cs, aci):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    R = np.array([[c, -s], [s, c]])
    return [(R @ a, R @ b) for a, b in cs]


def _uclar(cs):
    return np.array([p for a, b in cs for p in (a, b)])


def hizala(p, d):
    """Program çizgilerini doğruya hizalar → (hizalanmış, açı, kayma, puan)."""
    Ud = _uclar(d)
    uzun_d = _uclar(sorted(d, key=lambda s: -np.linalg.norm(s[1] - s[0]))[:20])
    en = None
    for k in range(4):
        aci = _baskin(d) - _baskin(p) + 90 * k
        pr = _dondur(p, aci)
        uzun_p = _uclar(sorted(pr, key=lambda s: -np.linalg.norm(s[1] - s[0]))[:20])
        fark = (uzun_d[None, :, :] - uzun_p[:, None, :]).reshape(-1, 2)
        kova = {}
        for f in np.round(fark / 5.0):
            kova[tuple(f)] = kova.get(tuple(f), 0) + 1
        for kv, _ in sorted(kova.items(), key=lambda x: -x[1])[:5]:
            t = np.array(kv) * 5.0
            for _ in range(5):                                  # yinelemeli en yakın uç
                Up = _uclar(pr) + t
                dist = np.linalg.norm(Up[:, None, :] - Ud[None, :, :], axis=2)
                j = dist.argmin(axis=1)
                yakin = dist[np.arange(len(Up)), j] <= ESLESME_CM
                if not yakin.any():
                    break
                t = t + (Ud[j[yakin]] - Up[yakin]).mean(axis=0)
            Up = _uclar(pr) + t
            en_yakin = np.linalg.norm(Up[:, None, :] - Ud[None, :, :], axis=2).min(axis=1)
            yakin = en_yakin <= ESLESME_CM               # puan: eşleşme eşiğindeki uç sayısı, eşitlikte ort. uzaklık
            puan = (int(yakin.sum()), -round(float(en_yakin[yakin].mean())) if yakin.any() else 0.0,
                    -min(aci % 360, 360 - aci % 360))   # eşitlikte küçük döndürme
            if en is None or puan > en[3]:
                en = ([(a + t, b + t) for a, b in pr], aci, t, puan)
    return en


def _maliyet(s, q):
    return min((np.linalg.norm(s[0] - q[0]) + np.linalg.norm(s[1] - q[1])) / 2,
               (np.linalg.norm(s[0] - q[1]) + np.linalg.norm(s[1] - q[0])) / 2)


def _aci_farki(s, q):
    a1 = math.degrees(math.atan2(*(s[1] - s[0])[::-1])) % 180
    a2 = math.degrees(math.atan2(*(q[1] - q[0])[::-1])) % 180
    d = abs(a1 - a2)
    return min(d, 180 - d)


def _esle(P, D):
    if not P or not D:
        return []
    M = np.array([[_maliyet(s, q) if _aci_farki(s, q) <= 2 else 1e9 for s in P] for q in D])
    r, c = linear_sum_assignment(M)
    return [(i, j) for i, j in zip(r, c) if M[i, j] <= ESLESME_CM]


def karsilastir(program, dogru, duvar_katmani=_duvar_mi, aciklik_katmani=_aciklik_mi) -> dict:
    sd, sa = _secici(duvar_katmani), _secici(aciklik_katmani)
    P, D = birlestir(_cizgiler(program, sd)), birlestir(_cizgiler(dogru, sd))
    Hp, aci, t, _ = hizala(P, D)
    es = _esle(Hp, D)
    hatalar = [abs(np.linalg.norm(Hp[j][1] - Hp[j][0]) - np.linalg.norm(D[i][1] - D[i][0])) for i, j in es]
    konum = [_maliyet(Hp[j], D[i]) for i, j in es]
    # açıklıklar: orta nokta
    Ap = [(a, b) for a, b in _dondur(_cizgiler(program, sa), aci)]
    Ap = [((a + b) / 2 + t) for a, b in Ap]
    Ad = [(a + b) / 2 for a, b in _cizgiler(dogru, sa)]
    ae = 0
    if Ap and Ad:
        M = np.array([[np.linalg.norm(p - q) for p in Ap] for q in Ad])
        r, c = linear_sum_assignment(M)
        ae = int(sum(M[i, j] <= ESLESME_CM for i, j in zip(r, c)))
    return {"duvar": {"dogru": len(D), "program": len(P), "eslesen": len(es), "eksik": len(D) - len(es),
                      "fazla": len(P) - len(es)},
            "boy": {"le_2cm": int(sum(h <= BOY_TOL + 1e-6 for h in hatalar)),
                    "mae_cm": round(float(np.mean(hatalar)), 1) if hatalar else None,
                    "en_buyuk_cm": round(float(max(hatalar)), 1) if hatalar else None},
            "konum_mae_cm": round(float(np.mean(konum)), 1) if konum else None,
            "aciklik": {"dogru": len(Ad), "program": len(Ap), "eslesen": ae, "eksik": len(Ad) - ae},
            "hizalama": {"aci": round(aci % 360, 2), "kayma_cm": [round(float(x), 1) for x in t]}}


if __name__ == "__main__":
    print(json.dumps(karsilastir(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=1))
