"""A4 Görev 4: duvar ölçümü.

- `duvar`: ANA ölçüt, bütün parçalarla duvar F1 (`faz3_prototip.olc.duvar_eslesmesi`: ≤ 3 h, ≤ 10°, Macar).
- `duvar_2h`: ikincil, iki tarafta da yalnız ≥ 2 h parçalar (sonuçlardan önce yazıldı, RAPOR_A4 §2.0).
- `ince`: doğru duvarların model girişindeki kalem kalınlığına göre (kalem_px · olcek) duyarlılık kovaları; `soluk`
  kalemli örnekte bütün duvarlar ayrıca `soluk` kovasına.
- `yp_nedeni`: eşleşmeyen bulunan duvarın iki ucu bir negatif çizgiye (ölçü, uzatma, çerçeve, arsa) ≤ 1,5 h ve açı
  ≤ 10° ise o tür; değilse orta noktası bir yazı / sayı kutusunda (0,5 h genişletilmiş) ise `yazi`; değilse kâğıt /
  görüntü kenarına ≤ 1 h ise `kenar`; değilse `diger`.
"""

import math

from deneyler.faz3_prototip.olc import _prf, duvar_eslesmesi
from mimarlik.faz3.iskelet import Iskelet

KOVALAR = (("<1.5", 0.0, 1.5), ("1.5-2.5", 1.5, 2.5), ("2.5-4", 2.5, 4.0), (">=4", 4.0, math.inf))
YP_ESIK_H = 1.5
KENAR_ESIK_H = 1.0
YAZI_PAY_H = 0.5
ACI_ESIK = 10.0
IKINCIL_H = 2.0


def _aci(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180


def _af(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


def _nokta_parca(r, a, b):
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    if L2 == 0:
        return math.dist(r, a)
    t = max(0.0, min(1.0, ((r[0] - a[0]) * (b[0] - a[0]) + (r[1] - a[1]) * (b[1] - a[1])) / L2))
    return math.dist(r, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


def _cizgili(isk: Iskelet, en_kisa=0.0) -> Iskelet:
    return Iskelet(isk.kroki, [w for w in isk.duvarlar if w.cizgi != "yok" and w.boy_px >= en_kisa])


def _f1(bulunan, dogru, h):
    es = duvar_eslesmesi(bulunan, dogru, h)
    return _prf(len(es), len(bulunan.duvarlar), len(dogru.duvarlar)), es


def yp_nedeni(w, etiket: dict, h: float) -> str:
    for c in etiket.get("olcu_cizgileri", []) + etiket.get("cerceve_cizgileri", []):
        if _af(_aci(w.a, w.b), _aci(c["a"], c["b"])) <= ACI_ESIK and \
                max(_nokta_parca(r, c["a"], c["b"]) for r in (w.a, w.b)) <= YP_ESIK_H * h:
            return c["tur"]
    m = ((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)
    p = YAZI_PAY_H * h
    for y in etiket.get("yazilar", []) + etiket.get("sayilar", []):
        x0, y0, x1, y1 = y["kutu"]
        if x0 - p <= m[0] <= x1 + p and y0 - p <= m[1] <= y1 + p:
            return "yazi"
    W, H = etiket["boyut"]
    kenarlar = [((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))]
    k = etiket.get("kagit_koseleri")
    if k:
        kenarlar += [(k[i], k[(i + 1) % 4]) for i in range(4)]
    for a, b in kenarlar:
        if max(_nokta_parca(r, a, b) for r in (w.a, w.b)) <= KENAR_ESIK_H * h:
            return "kenar"
    return "diger"


def duvar_olc(bulunan: Iskelet, dogru: Iskelet, h: float, sekil, etiket: dict, olcek: float = 1.0) -> dict:
    B, D = _cizgili(bulunan), _cizgili(dogru)
    ana, es = _f1(B, D, h)
    ikincil, _ = _f1(_cizgili(B, IKINCIL_H * h), _cizgili(D, IKINCIL_H * h), h)
    ince = {}
    soluk = bool(etiket.get("parametreler", {}).get("cizim", {}).get("duvar_kalemi", {}).get("soluk", False))
    for ad, lo, hi in KOVALAR + (("soluk", None, None),):
        if ad == "soluk":
            ws = D.duvarlar if soluk else []
        else:
            ws = [w for w in D.duvarlar if getattr(w, "kalem_px", None) is not None and lo <= w.kalem_px * olcek < hi]
        n_es = sum(w.id in es for w in ws)
        ince[ad] = {"dogru": len(ws), "bulunan": n_es, "duyarlilik": round(n_es / len(ws), 3) if ws else None}
    eslesen = set(es.values())
    neden = {}
    for w in B.duvarlar:
        if w.id not in eslesen:
            n = yp_nedeni(w, etiket, h)
            neden[n] = neden.get(n, 0) + 1
    return {"duvar": ana, "duvar_2h": ikincil, "ince": ince, "yp_nedeni": neden, "eslesme": es}


def kahin_maske_f1(ornek: dict, ayar: dict) -> dict:
    """Doğru maske (sınıf 1) → iskelet → çizgi → F1: yöntemin tavanı (modelden bağımsız)."""
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.dogru import dogru_iskelet
    e = ornek["etiket"]
    m = (ornek["maske"] == 1).astype("uint8")
    b = maske_iskelet(m, e["h"], ayar)
    return duvar_olc(b, dogru_iskelet(e), e["h"], m.shape, e)
