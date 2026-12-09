"""A4 Görev 4: iskelet → düz duvar parçaları → `Iskelet`.

1. İskelet pikselleri: komşu sayısı ≥ 3 olan pikseller düğüm, 1 olanlar uç.
2. Düğüm pikselleri çıkarılınca kalan bileşenler dal; her dal sıralı piksel yolu (kapalı döngü de olur).
3. Bir ucu boşta, diğeri düğüme değen ve `dal_h`·h'den kısa dal iskelet sakalıdır; budanır.
4. Dal yolu `approxPolyDP(dp_h·h)` ile kırık çizgiye, sonra düz parçalara bölünür. Parça uçları değdiği düğümün
   merkezine uzatılır (köşeler birleşik kalsın).
5. Doğrudaş parçalar (açı ≤ 6°, dik uzaklık ≤ 0,5 h, boşluk ≤ `bosluk_h`·h) birleşir; `en_kisa_h`·h'den kısa
   parça atılır.
6. Doğru iskeletle AYNI bölme işlevi (`dogru.bol`) kesişimlerde böler; `en_kisa_h`·h'den kısa duvar atılır.
   Doğru tarafta eşik sabit 1 h; bulunan tarafta ayar (üretici açıklığı uçtan tam 1 h koyabildiği için kestirim
   payı: tam 1 h'lik parçalar ~0,99 h bulunur).
"""

import math

import cv2
import numpy as np

from deneyler.asama1_seg.a4.morfoloji import iskelet as iskelet_cikar
from mimarlik.faz3.iskelet import Iskelet

BIRLESTIRME_ACI = 6.0
BIRLESTIRME_DIK_H = 0.5
EN_KISA_DUVAR_H = 1.0                                   # doğru tarafla aynı kural (dogru.py)
_K8 = np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], np.float32)


def _komsu(s):
    return cv2.filter2D(s.astype(np.float32), -1, _K8, borderType=cv2.BORDER_CONSTANT).astype(np.int32) * s


def _yol(px: set, bas) -> list:
    """Dal pikselleri (set of (y, x)) → bas'tan başlayan sıralı yol (açgözlü; dal 1 px kalınlıkta)."""
    yol, onceki, cur = [bas], None, bas
    gorulen = {bas}
    while True:
        y, x = cur
        aday = [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)
                and (y + dy, x + dx) in px and (y + dy, x + dx) not in gorulen]
        if not aday:
            return yol
        aday.sort(key=lambda q: abs(q[0] - y) + abs(q[1] - x))      # önce 4-komşu
        cur = aday[0]
        gorulen.add(cur)
        yol.append(cur)


def _aci(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180


def _af(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


def _birlestir(ps: list, h: float, bosluk: float) -> list:
    """Doğrudaş parçaları birleştir (tekrarlı)."""
    ps = [tuple(map(tuple, p)) for p in ps]
    degisti = True
    while degisti:
        degisti = False
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                (a, b), (c, d) = ps[i], ps[j]
                if _af(_aci(a, b), _aci(c, d)) > BIRLESTIRME_ACI:
                    continue
                L = math.dist(a, b) if math.dist(a, b) >= math.dist(c, d) else math.dist(c, d)
                p0, p1 = (a, b) if math.dist(a, b) >= math.dist(c, d) else (c, d)
                u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
                dik = lambda r: abs(-(r[0] - p0[0]) * u[1] + (r[1] - p0[1]) * u[0])  # noqa: E731
                t = lambda r: (r[0] - p0[0]) * u[0] + (r[1] - p0[1]) * u[1]  # noqa: E731
                if max(dik(r) for r in (a, b, c, d)) > BIRLESTIRME_DIK_H * h:
                    continue
                ti, tj = sorted((t(a), t(b))), sorted((t(c), t(d)))
                if max(ti[0], tj[0]) - min(ti[1], tj[1]) > bosluk:
                    continue
                t0, t1 = min(ti[0], tj[0]), max(ti[1], tj[1])
                yeni = ((p0[0] + u[0] * t0, p0[1] + u[1] * t0), (p0[0] + u[0] * t1, p0[1] + u[1] * t1))
                ps = [p for k, p in enumerate(ps) if k not in (i, j)] + [yeni]
                degisti = True
                break
            if degisti:
                break
    return ps


def parcalar(isk_px: np.ndarray, h: float, ayar: dict, maske: np.ndarray | None = None) -> list:
    """1 px iskelet → [((x0, y0), (x1, y1))] düz parçalar. maske verilirse serbest uçlar maskenin o noktadaki yarı
    genişliği kadar uzatılır (iskelet uçta yarıçap kadar kısalır; kısa uç parçaları 1 h kuralında kaybolmasın)."""
    s = (isk_px > 0).astype(np.uint8)
    if s.sum() < 2:
        return []
    k = _komsu(s)
    dug = (k >= 3).astype(np.uint8)
    dug = cv2.dilate(dug, np.ones((3, 3), np.uint8)) & s               # düğüm kümesi (dalları ayırmak için)
    nd, dug_et, _, dug_mrk = cv2.connectedComponentsWithStats(dug, connectivity=8)
    dal = s & (1 - dug)
    n, et = cv2.connectedComponents(dal, connectivity=8)
    dug_genis = cv2.dilate(dug_et.astype(np.float32), np.ones((3, 3), np.uint8)).astype(np.int32)  # dal ucu → düğüm
    eps = ayar.get("dp_h", 0.3) * h
    dt = cv2.distanceTransform((maske > 0).astype(np.uint8), cv2.DIST_L2, 5) if maske is not None else None
    out = []
    YY, XX = np.nonzero(et)
    LL = et[YY, XX]
    sira = np.argsort(LL, kind="stable")
    YY, XX, LL = YY[sira], XX[sira], LL[sira]
    sinir = np.searchsorted(LL, np.arange(1, n + 1))
    for i in range(1, n):
        ys, xs = YY[sinir[i - 1]:sinir[i]], XX[sinir[i - 1]:sinir[i]]
        px = set(zip(ys.tolist(), xs.tolist()))
        kd = {p: sum((p[0] + dy, p[1] + dx) in px for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx) for p in px}
        uclar = [p for p, c in kd.items() if c <= 1]
        kapali = not uclar
        bas = uclar[0] if uclar else min(px)
        yol = _yol(px, bas)
        if len(yol) < 2:
            continue
        # uçların değdiği düğümler
        bag = [int(dug_genis[p]) for p in (yol[0], yol[-1])] if not kapali else [0, 0]
        pts = np.array([(x, y) for y, x in yol], np.float32)
        if not kapali and dt is not None:                                 # serbest uçları yarıçap kadar uzat
            for j, (uc, ic) in enumerate(((0, min(len(pts) - 1, 5)), (-1, max(0, len(pts) - 6)))):
                if bag[j] == 0 and len(pts) >= 2:
                    v = pts[uc] - pts[ic]
                    nv = float(np.hypot(*v))
                    if nv > 0:
                        y_, x_ = yol[uc]
                        ek = pts[uc] + v / nv * float(dt[y_, x_])
                        pts = np.vstack([ek[None], pts]) if uc == 0 else np.vstack([pts, ek[None]])
        uzun = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
        if not kapali and (bag[0] > 0) != (bag[1] > 0) and uzun < ayar.get("dal_h", 1.0) * h:
            continue                                                      # sakal
        if bag[0] > 0:
            pts = np.vstack([dug_mrk[bag[0]][None], pts])
        if bag[1] > 0:
            pts = np.vstack([pts, dug_mrk[bag[1]][None]])
        ap = cv2.approxPolyDP(pts.astype(np.float32).reshape(-1, 1, 2), max(eps, 0.5), kapali).reshape(-1, 2)
        if kapali:
            ap = np.vstack([ap, ap[:1]])
        out += [(tuple(map(float, ap[j])), tuple(map(float, ap[j + 1]))) for j in range(len(ap) - 1)]
    # izole düğüm kümeleri (dalsız)
    out = [p for p in out if math.dist(*p) > 0]
    out = _birlestir(out, h, ayar.get("bosluk_h", 0.5) * h)
    return [p for p in out if math.dist(*p) >= ayar.get("en_kisa_h", 1.0) * h]


def maske_iskelet(m: np.ndarray, h: float, ayar: dict) -> Iskelet:
    """İkili duvar maskesi → `Iskelet` (görüntü koordinatı). Bölme doğru taraftakiyle aynı işlev (`dogru.bol`):
    `grafik` 1,5 h'den kısa sarkan ucu taşma sayıp sildiği için (KESISIM_PAYI) kullanılmadı."""
    from deneyler.asama1_seg.a4.dogru import bol
    ps = parcalar(iskelet_cikar(m, ayar.get("iskelet", "zhang")), h, ayar, m)
    ws = [{"id": f"b{i}", "a": p, "b": q, "cizgi": "tek"} for i, (p, q) in enumerate(ps)]
    duvarlar, _ = bol(ws, [], h, (m.shape[1], m.shape[0]), ayar.get("en_kisa_h", EN_KISA_DUVAR_H))
    return Iskelet("", duvarlar)
