"""Aşama 2 akışı: okunan sayılar + iskelet → değer ve duvar seçimi (arama) → sorular → cevapla → yeniden çöz.

Arama: her okuma yeri için (değer alternatifi, hedef duvar/parça) ya da "kullanma"; maliyet = Σ (artık / σ)² +
CEZA × (alternatif cezası + bağlama puanı / 4) + KULLANMAMA; σ = max(5 cm, %2). Açgözlü başlangıç, sonra yerel
iyileştirme (birkaç tur). Sorular (sırayla, tasarım 9):
1. aci: eksenden 8–20° sapan duvar dik mi eğik mi;
2. baglama: en iyi iki hedef aynı derecede uyuyorsa ya da sayı kullanılamadıysa "bu sayı hangi duvarın?";
3. okuma: emin olmayan okuma kısıtlarla doğrulanamıyorsa (o sayı olmadan aynı boy çıkmıyorsa) ya da emin okuma
   kısıtlarla çelişiyorsa;
4. boy: hiçbir sayının belirlemediği çizgili duvar.
Kısıtla doğrulanan okuma sorulmaz (Review Focus 5).
"""

import math
from dataclasses import dataclass, field

from mimarlik.faz3.asama2.baglama import adaylar
from mimarlik.faz3.asama2.cozucu import SORU_BANDI, YAKALAMA_DERECE, Cozum, Kisit, cozu, sapmalar
from mimarlik.faz3.asama2.sayilar import alternatifler, ayristir, birim_tahmini
from mimarlik.faz3.iskelet import Iskelet

CEZA = 2.0
KULLANMAMA = 3.0
TUR_SAYISI = 3
EN_COK_SORU = 80


@dataclass
class Yer:
    """Okuma yeri (okuma v3 / ekran biçimi)."""
    id: str
    kutu: list[float]
    yon: int
    deger: str | None
    adaylar: list[str] = field(default_factory=list)
    emin: bool = False
    tur: str = "olcu"


@dataclass
class Soru:
    id: str
    tur: str                      # "aci" | "baglama" | "okuma" | "boy"
    hedef: str                    # yer id ya da duvar id
    secenekler: list = field(default_factory=list)
    etki_cm: float = 0.0
    metin: str = ""
    baglam: object = None         # okuma: şu anki hedef; baglama: sayının olası değerleri (cm)


@dataclass
class Durum:
    deger: dict[str, float] = field(default_factory=dict)      # cevaplanmış değer (cm) / None: ölçü değil
    hedef: dict[str, tuple] = field(default_factory=dict)      # cevaplanmış hedef / None
    dik: dict[str, bool] = field(default_factory=dict)
    boy: dict[str, float | None] = field(default_factory=dict)
    sorulan: set[str] = field(default_factory=set)


def _sigma(v):
    return max(5.0, 0.02 * abs(v))


class Aşama2:
    def __init__(self, isk: Iskelet, yerler: list[Yer], h: float, kalinlik: dict[str, float]):
        self.isk, self.h, self.kalinlik = isk, h, kalinlik
        self.yerler = [y for y in yerler if y.tur == "olcu" and len(ayristir(y.deger)) == 1]
        self.birim = birim_tahmini([y.deger for y in self.yerler])
        self.alt = {y.id: alternatifler(y.deger, self.birim, [a for a in y.adaylar if a != y.deger])
                    for y in self.yerler}
        self.aday = {y.id: adaylar(y.kutu, y.yon, isk, h) for y in self.yerler}
        self.durum = Durum()
        self.secim: dict[str, tuple | None] = {}

    # --- seçenekler ve maliyet ---
    def secenekler(self, y: Yer):
        d = self.durum
        degerler = [(d.deger[y.id], 0.0)] if y.id in d.deger else self.alt[y.id]
        hedefler = [(d.hedef[y.id], 0.0)] if y.id in d.hedef else self.aday[y.id]
        if d.deger.get(y.id, 1) is None or (y.id in d.hedef and d.hedef[y.id] is None):
            return [None]
        out = [(v, t, c1 + p / 4) for v, c1 in degerler[:4] for t, p in hedefler[:3] if t is not None]
        return out + ([None] if y.id not in d.deger and y.id not in d.hedef else [])

    def kisitlar(self, secim):
        ks = [Kisit([s[1]], s[0], yid) for yid, s in secim.items() if s is not None]
        ks += [Kisit([(w, None)], v, f"boy:{w}") for w, v in self.durum.boy.items() if v is not None]
        return ks

    def coz(self, secim) -> Cozum:
        return cozu(self.isk, self.kisitlar(secim), self.kalinlik, dik=self.durum.dik)

    def maliyet(self, secim) -> float:
        c = self.coz(secim)
        m = sum((e / _sigma(k.deger_cm)) ** 2 for k, e in c.artik)
        m += sum(CEZA * s[2] if s is not None else KULLANMAMA for s in secim.values())
        return m

    def ara(self):
        secim = {}
        for y in self.yerler:
            s = [x for x in self.secenekler(y) if x is not None]
            secim[y.id] = s[0] if s else None
        for _ in range(TUR_SAYISI):
            degisti = False
            for y in sorted(self.yerler, key=lambda y: y.emin):
                eski = secim[y.id]
                en, en_m = eski, None
                for s in self.secenekler(y):
                    secim[y.id] = s
                    m = self.maliyet(secim)
                    if en_m is None or m < en_m - 1e-9:
                        en, en_m = s, m
                secim[y.id] = en
                degisti = degisti or en != eski
            if not degisti:
                break
        self.secim = secim
        return secim

    # --- sorular ---
    def sorular(self) -> list[Soru]:
        d, secim = self.durum, self.secim
        c = self.coz(secim)
        out = []
        sp = sapmalar(self.isk)
        for w in self.isk.duvarlar:
            if YAKALAMA_DERECE < sp[w.id] <= SORU_BANDI and w.id not in d.dik and f"aci:{w.id}" not in d.sorulan:
                out.append(Soru(f"aci:{w.id}", "aci", w.id, [True, False],
                                c.boy[w.id] * math.sin(math.radians(sp[w.id])),
                                f"{w.id} duvarı dik mi (eğik çizilmiş gibi görünüyor)?"))
        artik = {k.kaynak: e for k, e in c.artik}
        for y in self.yerler:
            s = secim.get(y.id)
            if f"baglama:{y.id}" in d.sorulan or f"okuma:{y.id}" in d.sorulan:
                continue
            if y.id not in d.hedef:
                ad = [t for t, _ in self.aday[y.id]]
                if s is None and ad:
                    out.append(Soru(f"baglama:{y.id}", "baglama", y.id, ad[:3] + [None], 50.0,
                                    f"'{y.deger}' hangi duvarın ölçüsü?", [v for v, _ in self.alt[y.id]]))
                    continue
                if s is not None and len(self.aday[y.id]) > 1:
                    puan = dict(self.aday[y.id])
                    diger = [(t, p) for t, p in self.aday[y.id] if t != s[1]]
                    if diger and abs(diger[0][1] - puan.get(s[1], diger[0][1])) < 1.0:
                        alt = dict(secim)
                        alt[y.id] = (s[0], diger[0][0], s[2])
                        if self.maliyet(alt) - self.maliyet(secim) < 2.0:
                            out.append(Soru(f"baglama:{y.id}", "baglama", y.id,
                                            [t for t, _ in self.aday[y.id][:3]] + [None], 30.0,
                                            f"'{y.deger}' hangi duvarın ölçüsü?", [v for v, _ in self.alt[y.id]]))
                            continue
            if s is None or y.id in d.deger:
                continue
            e = artik.get(y.id, 0.0)
            celisik = abs(e) > 3 * _sigma(s[0])
            if y.emin and not celisik:
                continue
            if not celisik and self._dogrulaniyor(y, s):
                continue
            out.append(Soru(f"okuma:{y.id}", "okuma", y.id, [v for v, _ in self.alt[y.id][:4]],
                            abs(e) + 10.0, f"Bu sayı kaç? (okunan: {y.deger})", s[1]))
        bagli = {s[1][0] for s in secim.values() if s is not None and s[1][1] is None}
        for w in c.belirsiz:
            if self.isk.duvar(w).cizgi != "yok" and w not in d.boy and w not in bagli:
                out.append(Soru(f"boy:{w}", "boy", w, [], 5.0, f"{w} duvarının iç ölçüsü kaç cm?"))
        sira = {"aci": 0, "baglama": 1, "okuma": 2, "boy": 3}
        out.sort(key=lambda q: (sira[q.tur], -q.etki_cm))
        return out

    def _dogrulaniyor(self, y: Yer, s) -> bool:
        """Bu sayı olmadan da hedefin boyu aynı çıkıyor mu (başka sayılar belirliyor mu)?"""
        alt = {k: v for k, v in self.secim.items() if k != y.id}
        c = self.coz(alt)
        w, p = s[1]
        if w in c.belirsiz if p is None else (w, p) in c.parca_belirsiz:
            return False
        tahmin = c.ic_boy[w] if p is None else c.parca_ic[w][p]
        return abs(tahmin - s[0]) <= _sigma(s[0])

    def cevapla(self, q: Soru, cevap):
        d = self.durum
        d.sorulan.add(q.id)
        if q.tur == "aci":
            d.dik[q.hedef] = bool(cevap)
        elif q.tur == "baglama":
            d.hedef[q.hedef] = cevap
        elif q.tur == "okuma":
            d.deger[q.hedef] = cevap                             # yazılı değer; bağlama ayrıca sorulabilir
        elif q.tur == "boy":
            d.boy[q.hedef] = cevap

    def akis(self, cevaplayici, en_cok: int = EN_COK_SORU):
        """cevaplayici(soru) → cevap. → (Cozum, [(soru, cevap)])"""
        kayit = []
        self.ara()
        while len(kayit) < en_cok:
            qs = self.sorular()
            if not qs:
                break
            q = qs[0]
            cevap = cevaplayici(q)
            kayit.append((q, cevap))
            self.cevapla(q, cevap)
            self.ara()
        return self.coz(self.secim), kayit
