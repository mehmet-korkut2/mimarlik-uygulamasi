"""Kâhin (uçtan uca v1): `faz3_prototip.kahin.Kahin`'in doğru planı `uctan_uca/dogru`'dan okuyan hali.
- Doğru planda eşi olmayan (sahte) duvar hakkındaki soru: cevap "yok / bilmiyorum" (None ya da dik) ve `sahte_soru`
  sayacı artar (RAPOR 1.3).
- Birim ölçü dosyasından (i09: m).
- `kapi_cevabi`: açıklık adayı için "kapi" (doğru planda kapı / boşluk), "duvar" (orada doğru duvar var), "yok".
"""

import math

from deneyler.faz3_prototip.kahin import Kahin
from deneyler.uctan_uca.dogru import deger, dogru_iskelet, yukle_olcu
from mimarlik.faz3.iskelet import Duvar, Iskelet


class UKahin(Kahin):
    def __init__(self, kod: str, eslesme: dict[str, str] | None = None, program_iskeleti=None):
        self.kod, self.isk, self.olcu = kod, dogru_iskelet(kod), yukle_olcu(kod)
        self.program_iskeleti = program_iskeleti or self.isk
        self.eslesme = eslesme if eslesme is not None else {w.id: w.id for w in self.isk.duvarlar}
        self.ters = {v: k for k, v in self.eslesme.items()}
        self.bilinmez_cevap = 0
        self.sayac = {}
        self.sahte_soru = 0

    def _aci(self, q):
        if q.hedef not in self.ters:
            self.sahte_soru += 1
            return True
        return self.ters[q.hedef] not in self.olcu.get("egik", [])

    def _boy(self, q):
        if q.hedef not in self.ters:
            self.sahte_soru += 1
            return None
        return self.dogru_deger((q.hedef, None))

    def _yazili(self):
        from deneyler.faz3_prototip.asama2_dogru import parca_esle
        from mimarlik.faz3.asama2.cozucu import parcalar
        par = parcalar(self.program_iskeleti)
        out = []
        for yazilan, hedef, *_ in self.olcu["sayilar"]:
            v = deger(yazilan, self.olcu["birim"])
            if v is None:
                continue
            t = None
            if isinstance(hedef, str) and hedef in self.eslesme:
                t = (self.eslesme[hedef], None)
            elif isinstance(hedef, tuple) and hedef[0] not in ("t", "mesafe") and hedef[0] in self.eslesme:
                pw = self.eslesme[hedef[0]]
                k = parca_esle(self.olcu["duvarlar"][hedef[0]], par.get(pw, [])).get(hedef[1])
                t = None if k is None else (pw, k)
            out.append((v, t))
        return out


def _izdusum(p, a, b):
    """(t, dik uzaklık) p'nin a→b doğrusuna izdüşümü; t ∈ [0, 1] parça içi."""
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2
    q = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    return t, math.dist(p, q)


def _aci_farki(u: Duvar, v) -> float:
    a1 = math.degrees(math.atan2(u.b[1] - u.a[1], u.b[0] - u.a[0])) % 180
    a2 = math.degrees(math.atan2(v.b[1] - v.a[1], v.b[0] - v.a[0])) % 180
    d = abs(a1 - a2) % 180
    return min(d, 180 - d)


def kapi_cevabi(g: Duvar, dogru: Iskelet, h: float) -> str:
    """Açıklık adayı g (dolgu): orta noktası doğru bir açıklığın içinde (≤ 1 h) → "kapi"; doğru çizgili bir duvarın
    gövdesinde (≤ 1 h, açı ≤ 10°) → "duvar"; değilse "yok"."""
    m = ((g.a[0] + g.b[0]) / 2, (g.a[1] + g.b[1]) / 2)
    for a in dogru.acikliklar:
        t, d = _izdusum(m, a.a, a.b)
        if -0.1 <= t <= 1.1 and d <= h and _aci_farki(g, a) <= 10:
            return "kapi"
    for w in dogru.duvarlar:
        if w.cizgi == "yok":
            continue
        t, d = _izdusum(m, w.a, w.b)
        if 0 <= t <= 1 and d <= h and _aci_farki(g, w) <= 10:
            return "duvar"
    return "yok"
