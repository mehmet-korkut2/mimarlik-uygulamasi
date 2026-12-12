"""Kâhin (uçtan uca v1): `faz3_prototip.kahin.Kahin`'in doğru planı `uctan_uca/dogru`'dan okuyan hali.
- Doğru planda eşi olmayan (sahte) duvar hakkındaki soru: cevap "yok / bilmiyorum" (None ya da dik) ve `sahte_soru`
  sayacı artar (RAPOR 1.3).
- Birim ölçü dosyasından (i09: m).
- `kapi_cevabi`: açıklık adayı için "kapi" (doğru planda kapı / boşluk), "duvar" (orada doğru duvar var), "yok".
- RAPOR 5.2–5.4 soruları: birim (krokinin doğru sayılarının birimleri; birden çoksa "karisik"), sayı başına birim
  (kutusu en yakın doğru sayının birimi), kalınlık (doğru planda eşleşen duvarın kalınlığı; sahte → None), dış
  bağlama (doğru çözümde iki eşleşen duvarın dış yüzleri arası yazılı değere ≤ max(2 cm, %1) yakınsa o seçenek).
"""

import math

from deneyler.faz3_prototip.kahin import Kahin
from deneyler.uctan_uca.dogru import dogru_iskelet, sayi_degeri, yukle_olcu
from mimarlik.faz3.iskelet import Duvar, Iskelet


DOGRU_H = 0.0138 * 2048                     # doğru iskelet 2048 çerçevesinde; Aşama 1'in sabit h'si


class UKahin(Kahin):
    def __init__(self, kod: str, eslesme: dict[str, str] | None = None, program_iskeleti=None,
                 olcek: float | None = None):
        self.kod, self.isk, self.olcu = kod, dogru_iskelet(kod), yukle_olcu(kod)
        self.olcek = olcek
        self._dogru_cozum = None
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

    # --- RAPOR 5.2: birim ---
    def _birim(self, q):
        b = {s[5] if len(s) > 5 else self.olcu["birim"] for s in self.olcu["sayilar"] if sayi_degeri(s, self.olcu)}
        return b.pop() if len(b) == 1 else "karisik"

    def _birim_sayi(self, q):
        if self.olcek is None:
            from deneyler.uctan_uca.calistir import olcek
            self.olcek = olcek(self.kod)
        m = ((q.baglam[0] + q.baglam[2]) / 2, (q.baglam[1] + q.baglam[3]) / 2)
        en = None
        for s in self.olcu["sayilar"]:
            b = [v * self.olcek for v in s[3]]
            d = math.dist(m, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
            if d <= 100 and (en is None or d < en[0]):
                en = (d, s[5] if len(s) > 5 else self.olcu["birim"])
        return self.olcu["birim"] if en is None else en[1]

    # --- RAPOR 5.4: kalınlık ---
    def dogru_kalinlik(self) -> dict[str, float]:
        from deneyler.uctan_uca.dogru import kisitlar
        from mimarlik.faz3.asama2.kalinlik import kalinliklar
        _, yt = kisitlar(self.isk, self.olcu)
        return kalinliklar(self.isk, yt)

    def _kalinlik(self, q):
        if q.hedef not in self.ters:
            self.sahte_soru += 1
            return None
        return self.dogru_kalinlik()[self.ters[q.hedef]]

    # --- RAPOR 5.9: kroki başına kalınlık ---
    def _kalinlik_genel(self, q):
        """Doğru planın kalınlıkları, aynı dış/iç ayrımıyla; sınıf başına en sık değer (eşitlikte toplam boy)."""
        from collections import defaultdict
        from deneyler.uctan_uca.asama2_ek import dis_ic
        kal, sinif = self.dogru_kalinlik(), dis_ic(self.isk, DOGRU_H)
        out = []
        for i, s in enumerate(("dis", "ic")):
            say, boy = defaultdict(int), defaultdict(float)
            for w in self.isk.duvarlar:
                if w.cizgi == "cift" and sinif[w.id] == s:
                    say[kal[w.id]] += 1
                    boy[kal[w.id]] += w.boy_px
            out.append(max(say, key=lambda v: (say[v], boy[v])) if say else q.baglam[i])
        return tuple(out)

    # --- RAPOR 5.3: dış bağlama ---
    def dis_uzaklik(self, w1: str, w2: str) -> float:
        """Doğru çözümde iki (doğru) duvarın dış yüzleri arası: eksenler arası + (t1 + t2) / 2."""
        if self._dogru_cozum is None:
            from deneyler.uctan_uca.dogru import dogru_coz
            self._dogru_cozum = dogru_coz(self.kod)
        c, t = self._dogru_cozum, self.dogru_kalinlik()
        ux, uy = c.yon[w1]
        p1, p2 = c.nokta[c.dugum[w1][0]], c.nokta[c.dugum[w2][0]]
        return abs(-uy * (p2[0] - p1[0]) + ux * (p2[1] - p1[1])) + (t[w1] + t[w2]) / 2

    def _baglama(self, q):
        b = self._bul(q.baglam or [])
        if b is None:
            return None
        if b[1] is not None and b[1] in q.secenekler:
            return b[1]
        for s in q.secenekler:
            if isinstance(s, tuple) and len(s) == 3 and s[0] == "dis":
                d1, d2 = self.ters.get(s[1]), self.ters.get(s[2])
                if d1 and d2 and abs(self.dis_uzaklik(d1, d2) - b[0]) <= max(2.0, 0.01 * b[0]):
                    return s
        return None

    def _yazili(self):
        from deneyler.faz3_prototip.asama2_dogru import parca_esle
        from mimarlik.faz3.asama2.cozucu import parcalar
        par = parcalar(self.program_iskeleti)
        out = []
        for sy in self.olcu["sayilar"]:
            hedef, v = sy[1], sayi_degeri(sy, self.olcu)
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


def duvar_cevabi(g: Duvar, dogru: Iskelet, h: float) -> str:
    """RAPOR 6 "duvar mı?": g'nin ortası çizgili bir doğru duvarın gövdesinde (≤ 1 h, ≤ 10°) → "duvar"; çizgisiz
    sınırın ("yok") gövdesinde → "sinir"; değilse "hayir"."""
    m = ((g.a[0] + g.b[0]) / 2, (g.a[1] + g.b[1]) / 2)
    for cizgili in (True, False):
        for w in dogru.duvarlar:
            if (w.cizgi != "yok") != cizgili:
                continue
            t, d = _izdusum(m, w.a, w.b)
            if 0 <= t <= 1 and d <= h and _aci_farki(g, w) <= 10:
                return "duvar" if cizgili else "sinir"
    return "hayir"
