"""Düzeltmeler (b), (c), (d) — RAPOR 5.2–5.4. Ürünün `Aşama2`'sinin alt sınıfı (`mimarlik/` değişmez).

(b) birim: sayı başına (yazılı birim; ≥ 30 → cm; < 5 → m; 5–30 oran sınaması); emin değilse tek soru (m / cm /
    karışık), karışıksa sayı başına soru.
(c) akla yatkın olmayan iç bağlama seçeneği yok; dış/toplam ölçü = ürünün "mesafe" kısıtı (D − t1 − t2); dış bağlama
    ve okuması sorulmuş sayının bağlaması doğrulanmıyorsa soru (sessiz bağlama yok).
(d) yazılı kalınlık: "cift" duvarın üstüne, yazı yönüne dik yazılmış 5–50 cm sayı; boy kısıtlarından çıkar; emin
    değilse soru.
(e) RAPOR 5.7: bağlaması sorulmuş sayının değeri de denetlenir (doğrulanmıyorsa okuma sorusu); aynı hedefe bağlı,
    emin olmayan, değeri cevaplanmamış okumalar birbirini doğrulamaz.
(g) RAPOR 5.11: aynı değerle kullanılan emin olmayan okumalar (hedef farklı olsa da) birbirini doğrulamaz.
(f) RAPOR 5.9: yazılı kalınlığı olmayan cift duvar varsa kroki başına tek soru "Dış duvar kaç cm, iç duvar kaç cm?"
    (öneri 25 / 10); dış / iç ayrımı oda çokgenlerinden (`dis_ic`).
"""

import math
from statistics import median

import cv2
import numpy as np

from mimarlik.faz3.asama2.akis import Aşama2, Soru, Yer, _sigma
from mimarlik.faz3.asama2.baglama import adaylar, parca_bolutleri
from mimarlik.faz3.asama2.cozucu import Kisit, cozu
from mimarlik.faz3.asama2.kalinlik import varsayilanlar
from mimarlik.faz3.asama2.sayilar import alternatifler, ayristir, birim_tahmini
from mimarlik import varsayimlar
from mimarlik.faz3.iskelet import Iskelet, oda_cokgeni

KESIN_CM, KESIN_M = 30.0, 5.0              # 5.2: ≥ 30 → cm, < 5 → m
ORAN_BIRIM, ORAN_IC, ORAN_DIS = 3.0, 3.0, 1.5
EN_AZ_R_BIRIM, EN_AZ_R = 2, 3
DIS_ACI, DIS_ADAY, DIS_CEZA = 10.0, 3, 1.0
KAYDIR, BELIRLI = 100.0, 10.0              # 5.3 madde 3
KAL_ARALIK, KAL_ACI, KAL_UZAK_H = (5.0, 50.0), 60.0, 1.0
SIRA = {"birim": 0, "birim_sayi": 1, "kalinlik": 2, "kalinlik_genel": 3, "aci": 4, "baglama": 5, "okuma": 6, "boy": 7}
DIS_IC_KAYMA_H = 1.0                       # 5.9 madde 2
AYNI_DEGER = 0.5                           # 5.11 (g): cm


def dis_ic(isk: Iskelet, h: float) -> dict[str, str]:
    """5.9 madde 2: duvar boyunca %25 / %50 / %75 noktalarından iki yana 1 h kayan noktalardan biri hiçbir odanın
    çokgeninde değilse "dis", değilse "ic" (ürünün "iki odaya değen = iç" kuralının yerine)."""
    cok = [np.array(oda_cokgeni(isk, o), np.float32).reshape(-1, 1, 2) for o in isk.odalar if len(o.duvarlar) >= 3]
    out = {}
    for w in isk.duvarlar:
        L = math.dist(w.a, w.b) or 1.0
        n = (-(w.b[1] - w.a[1]) / L, (w.b[0] - w.a[0]) / L)
        dis = False
        for s in (0.25, 0.5, 0.75):
            c = (w.a[0] + s * (w.b[0] - w.a[0]), w.a[1] + s * (w.b[1] - w.a[1]))
            for k in (1, -1):
                q = (float(c[0] + k * n[0] * DIS_IC_KAYMA_H * h), float(c[1] + k * n[1] * DIS_IC_KAYMA_H * h))
                if not any(cv2.pointPolygonTest(p, q, False) >= 0 for p in cok):
                    dis = True
        out[w.id] = "dis" if dis else "ic"
    return out


def birim_formu(metin: str) -> str | None:
    """5.2 madde 1–3: yazılı birim; birimsiz ≥ 30 → cm; < 5 → m; arası None (oran sınaması)."""
    s = ayristir(metin)
    if len(s) != 1:
        return None
    v, b = s[0]
    if b in ("m", "cm"):
        return b
    if v >= KESIN_CM:
        return "cm"
    if v < KESIN_M:
        return "m"
    return None


def birimli(metin: str, birim: str) -> str:
    s = ayristir(metin)
    if len(s) != 1 or s[0][1] is not None:
        return metin
    return f"{metin.strip()}{birim}"


def _merkez(y: Yer):
    return ((y.kutu[0] + y.kutu[2]) / 2, (y.kutu[1] + y.kutu[3]) / 2)


def _eksen(yon: int) -> tuple[float, float]:
    """Yazının okunduğu eksen (görüntü çerçevesi): 0/180 → yatay, 90/270 → dikey."""
    return (1.0, 0.0) if yon % 180 == 0 else (0.0, 1.0)


def _aci(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def _af(x, y) -> float:
    d = abs(x - y) % 180
    return min(d, 180 - d)


def hedef_px(isk: Iskelet, t, _onbellek={}) -> float:
    w, p = t
    if p is None:
        return isk.duvar(w).boy_px
    key = id(isk)
    if key not in _onbellek:
        _onbellek.clear()
        _onbellek[key] = parca_bolutleri(isk)
    a, b, _ = _onbellek[key][w][p]
    return math.dist(a, b)


def dis_adaylari(y: Yer, isk: Iskelet, h: float, R: float, deger_cm: float) -> list[tuple]:
    """5.3 madde 2: yazı eksenine dik iki duvar; sayı iki duvarın da ucunun ötesinde aynı tarafta; izdüşümü aralarında
    (± 1 h); oran [1/1,5; 1,5]. Orana en yakın 3 çift → [("dis", W1, W2)] (W1 eksende önce)."""
    u = _eksen(y.yon)
    v_ek = (-u[1], u[0])
    aci_dik = (_aci((0, 0), u) + 90) % 180
    c = _merkez(y)
    sn, vn = c[0] * u[0] + c[1] * u[1], c[0] * v_ek[0] + c[1] * v_ek[1]
    W = []
    for w in isk.duvarlar:
        if w.cizgi == "yok" or _af(w.aci, aci_dik) > DIS_ACI:
            continue
        s = ((w.a[0] + w.b[0]) / 2) * u[0] + ((w.a[1] + w.b[1]) / 2) * u[1]
        vs = sorted(p[0] * v_ek[0] + p[1] * v_ek[1] for p in (w.a, w.b))
        W.append((s, vs, w.id))
    out = []
    for i in range(len(W)):
        for j in range(len(W)):
            (s1, v1, a), (s2, v2, b) = W[i], W[j]
            if s2 <= s1:
                continue
            ote = (vn < v1[0] and vn < v2[0]) or (vn > v1[1] and vn > v2[1])
            if not ote or not (s1 - h <= sn <= s2 + h):
                continue
            r = deger_cm / ((s2 - s1) * R)
            if 1 / ORAN_DIS <= r <= ORAN_DIS:
                out.append((abs(math.log(r)), ("dis", a, b)))
    return [t for _, t in sorted(out)[:DIS_ADAY]]


class Aşama2E(Aşama2):
    def __init__(self, isk: Iskelet, yerler: list[Yer], h: float, kalinlik: dict[str, float], duzeltme=()):
        self.duz = set(duzeltme)
        yerler = [y for y in yerler if y.tur == "olcu" and len(ayristir(y.deger)) == 1]
        self.ham = {y.id: y for y in yerler}
        self.birimler: dict[str, str | None] = {}
        self.birim_sorusu = False
        if "b" in self.duz:
            self.birimler = self._birim_tahmini(yerler, isk, h)
            yerler = [self._birimli_yer(y) for y in yerler]
        kalinlik = dict(kalinlik)
        self.kal_yer: dict[str, tuple[str, float, bool]] = {}
        self.kal_varsayim = dict(kalinlik)
        if "d" in self.duz:
            yerler = self._kalinlik_oku(yerler, isk, h, kalinlik)
        self.kal_genel: list[float] | None = None
        super().__init__(isk, yerler, h, kalinlik)
        self.R = None
        self.dis: dict[str, list] = {}
        if "c" in self.duz:
            self._dis_hazirla()

    # --- (b) birim ---
    def _birim_tahmini(self, yerler, isk, h) -> dict:
        out = {y.id: birim_formu(y.deger) for y in yerler}
        oran = []
        for y in yerler:
            ad = adaylar(y.kutu, y.yon, isk, h)
            if out[y.id] and ad and hedef_px(isk, ad[0][0]) > 0:
                v, _ = ayristir(y.deger)[0]
                oran.append(v * (100 if out[y.id] == "m" else 1) / hedef_px(isk, ad[0][0]))
        R = median(oran) if len(oran) >= EN_AZ_R_BIRIM else None
        for y in yerler:
            if out[y.id] is not None or R is None:
                continue
            ad = adaylar(y.kutu, y.yon, isk, h)
            if not ad or hedef_px(isk, ad[0][0]) <= 0:
                continue
            v, px = ayristir(y.deger)[0][0], hedef_px(isk, ad[0][0])
            for b, k in (("cm", 1), ("m", 100)):
                if 1 / ORAN_BIRIM <= v * k / px / R <= ORAN_BIRIM:
                    out[y.id] = b
        return out

    def _birimli_yer(self, y: Yer) -> Yer:
        b = self.birimler.get(y.id)
        if b is None:
            return y
        return Yer(y.id, y.kutu, y.yon, birimli(y.deger, b), [birimli(a, b) for a in y.adaylar], y.emin, y.tur)

    def _birim_uygula(self, yid: str, b: str):
        self.birimler[yid] = b
        y = self._birimli_yer(self.ham[yid])
        for i, x in enumerate(self.yerler):
            if x.id == yid:
                self.yerler[i] = y
        self.alt[yid] = alternatifler(y.deger, self.birim, [a for a in y.adaylar if a != y.deger])

    # --- (d) kalınlık ---
    def _kalinlik_oku(self, yerler, isk, h, kalinlik) -> list[Yer]:
        birim = birim_tahmini([y.deger for y in yerler])
        kalan = []
        for y in yerler:
            alt = alternatifler(y.deger, birim, [])
            v = alt[0][0] if alt else None
            w = self._kalinlik_duvari(y, isk, h) if v is not None and KAL_ARALIK[0] <= v <= KAL_ARALIK[1] else None
            if w is None:
                kalan.append(y)
                continue
            self.kal_yer[y.id] = (w, v, y.emin)
            kalinlik[w] = v
        return kalan

    @staticmethod
    def _kalinlik_duvari(y: Yer, isk: Iskelet, h: float) -> str | None:
        c = _merkez(y)
        aci_yazi = _aci((0, 0), _eksen(y.yon))
        en = None
        for w in isk.duvarlar:
            if w.cizgi != "cift" or _af(w.aci, aci_yazi) < KAL_ACI:
                continue
            L2 = (w.b[0] - w.a[0]) ** 2 + (w.b[1] - w.a[1]) ** 2
            t = ((c[0] - w.a[0]) * (w.b[0] - w.a[0]) + (c[1] - w.a[1]) * (w.b[1] - w.a[1])) / L2
            if not 0 <= t <= 1:
                continue
            d = abs((w.b[0] - w.a[0]) * (w.a[1] - c[1]) - (w.a[0] - c[0]) * (w.b[1] - w.a[1])) / math.sqrt(L2)
            if d <= KAL_UZAK_H * h and (en is None or d < en[0]):
                en = (d, w.id)
        return None if en is None else en[1]

    # --- (c) dış ölçü, akla yatkınlık ---
    def _dis_hazirla(self):
        oran = []
        for y in self.yerler:
            ad, alt = self.aday[y.id], self.alt[y.id]
            if ad and alt and hedef_px(self.isk, ad[0][0]) > 0:
                oran.append(alt[0][0] / hedef_px(self.isk, ad[0][0]))
        self.R = median(oran) if len(oran) >= EN_AZ_R else None
        if self.R is None:
            return
        for y in self.yerler:
            alt = self.alt[y.id]
            self.dis[y.id] = dis_adaylari(y, self.isk, self.h, self.R, alt[0][0]) if alt else []

    def _yatkin(self, v: float, t) -> bool:
        if self.R is None or t[0] == "dis":
            return True
        px = hedef_px(self.isk, t)
        return px > 0 and 1 / ORAN_IC <= v / (px * self.R) <= ORAN_IC

    def secenekler(self, y: Yer):
        out = super().secenekler(y)
        if "c" not in self.duz or out == [None]:
            return out
        out = [s for s in out if s is None or self._yatkin(s[0], s[1])]
        d = self.durum
        if y.id not in d.hedef and self.dis.get(y.id):
            degerler = [(d.deger[y.id], 0.0)] if y.id in d.deger else self.alt[y.id][:4]
            ek = [(v, t, c1 + DIS_CEZA) for v, c1 in degerler for t in self.dis[y.id]]
            out = [s for s in out if s is not None] + ek + ([None] if None in out else [])
        return out

    def kisitlar(self, secim):
        ks = []
        for yid, s in secim.items():
            if s is None:
                continue
            if s[1][0] == "dis":
                _, w1, w2 = s[1]
                ks.append(Kisit([(w1, None), (w2, None)],
                                s[0] - self.kalinlik.get(w1, 0.0) - self.kalinlik.get(w2, 0.0), yid, "mesafe"))
            else:
                ks.append(Kisit([s[1]], s[0], yid))
        ks += [Kisit([(w, None)], v, f"boy:{w}") for w, v in self.durum.boy.items() if v is not None]
        return ks

    def _dis_dogrulaniyor(self, y: Yer, s) -> bool:
        """5.3 madde 3: o sayı olmadan iki duvar arası belirli ve yazılan değerle tutarlı mı?"""
        alt = {k: v for k, v in self.secim.items() if k != y.id}
        base = self.kisitlar(alt)
        _, w1, w2 = s[1]
        x = s[0] - self.kalinlik.get(w1, 0.0) - self.kalinlik.get(w2, 0.0)
        art = []
        for d in (0.0, KAYDIR):
            k = Kisit([(w1, None), (w2, None)], x + d, "_dis", "mesafe")
            c = cozu(self.isk, base + [k], self.kalinlik, dik=self.durum.dik)
            art.append(next(e for kk, e in c.artik if kk is k))
        return abs(art[1]) > BELIRLI and abs(art[0]) <= _sigma(s[0])

    def _dogrulaniyor(self, y: Yer, s) -> bool:
        if not self.duz & {"e", "g"}:
            return self._dogrulaniyor_ham(y, s)
        emin = {x.id: x.emin for x in self.yerler}
        tam = self.secim

        def es(v) -> bool:                                     # (e) 2: aynı hedef; (g): aynı değer (5.11)
            return ("e" in self.duz and v[1] == s[1]) or ("g" in self.duz and abs(v[0] - s[0]) <= AYNI_DEGER)
        self.secim = {k: v for k, v in tam.items()            # doğrulanmamış eşler çıkar
                      if k == y.id or v is None or not es(v) or emin[k] or k in self.durum.deger}
        try:
            return self._dogrulaniyor_ham(y, s)
        finally:
            self.secim = tam

    def _dogrulaniyor_ham(self, y: Yer, s) -> bool:
        if s[1][0] == "dis":
            return self._dis_dogrulaniyor(y, s)
        return super()._dogrulaniyor(y, s)

    # --- sorular ---
    def sorular(self) -> list[Soru]:
        d = self.durum
        out = []
        belirsiz = [yid for yid, b in self.birimler.items() if b is None]
        if "b" in self.duz and belirsiz:
            if "birim" not in d.sorulan:
                out.append(Soru("birim", "birim", "kroki", ["m", "cm", "karisik"], 100.0,
                                "Bu krokide ölçüler metre mi, cm mi?"))
            else:
                for yid in belirsiz:
                    out.append(Soru(f"birim:{yid}", "birim_sayi", yid, ["m", "cm"], 90.0,
                                    f"'{self.ham[yid].deger}' metre mi, cm mi?", self.ham[yid].kutu))
        for yid, (w, v, emin) in self.kal_yer.items():
            if not emin and f"kalinlik:{yid}" not in d.sorulan:
                out.append(Soru(f"kalinlik:{yid}", "kalinlik", w, [], 80.0,
                                f"Bu duvarın kalınlığı kaç cm? (okunan: {self.ham[yid].deger})", v))
        if "f" in self.duz and "kalinlik_genel" not in d.sorulan and self._varsayilan():
            out.append(Soru("kalinlik_genel", "kalinlik_genel", "kroki", [], 80.0, "Dış duvar kaç cm, iç duvar kaç cm?",
                            (float(varsayimlar.DIS_DUVAR_KALINLIGI), float(varsayimlar.IC_DUVAR_KALINLIGI))))
        if out:
            return sorted(out, key=lambda q: SIRA[q.tur])
        out = super().sorular()
        if "c" in self.duz:
            out = self._c_sorulari(out)
        if "e" in self.duz:
            out = self._e_sorulari(out)
        out.sort(key=lambda q: (SIRA[q.tur], -q.etki_cm))
        return out

    def _c_sorulari(self, out: list[Soru]) -> list[Soru]:
        d, secim = self.durum, self.secim
        var = {q.hedef for q in out if q.tur in ("baglama", "okuma")}
        for q in out:                                            # bağlama sorusuna dış seçenekler
            if q.tur == "baglama" and self.dis.get(q.hedef):
                q.secenekler = [t for t in q.secenekler if t is not None] + self.dis[q.hedef] + [None]
        for y in self.yerler:
            s = secim.get(y.id)
            if s is None or y.id in var or y.id in d.hedef or f"baglama:{y.id}" in d.sorulan:
                continue
            dis = s[1][0] == "dis"
            if not dis and f"okuma:{y.id}" not in d.sorulan:
                continue
            if self._dogrulaniyor(y, s):
                continue
            secenek = [t for t, _ in self.aday[y.id][:3] if self._yatkin(s[0], t)] + self.dis.get(y.id, [])
            if s[1] not in secenek:
                secenek.insert(0, s[1])
            out.append(Soru(f"baglama:{y.id}", "baglama", y.id, secenek + [None], 40.0,
                            f"'{y.deger}' hangi duvarın ölçüsü?", [v for v, _ in self.alt[y.id]]))
        return out

    def _e_sorulari(self, out: list[Soru]) -> list[Soru]:
        """5.7 madde 1: bağlaması cevaplanmış sayıya ürünün okuma kuralı (ürün bu sayıları atlıyordu)."""
        d, secim = self.durum, self.secim
        var = {q.hedef for q in out if q.tur in ("baglama", "okuma")}
        artik = None
        for y in self.yerler:
            s = secim.get(y.id)
            if (s is None or y.emin or y.id in var or y.id in d.deger or d.hedef.get(y.id) is None
                    or f"baglama:{y.id}" not in d.sorulan or f"okuma:{y.id}" in d.sorulan):
                continue
            if artik is None:
                artik = {k.kaynak: e for k, e in self.coz(secim).artik}
            e = artik.get(y.id, 0.0)
            if abs(e) <= 3 * _sigma(s[0]) and self._dogrulaniyor(y, s):
                continue
            out.append(Soru(f"okuma:{y.id}", "okuma", y.id, [v for v, _ in self.alt[y.id][:4]],
                            abs(e) + 10.0, f"Bu sayı kaç? (okunan: {y.deger})", s[1]))
        return out

    def _varsayilan(self) -> list[str]:
        return varsayilanlar(self.isk, {w: v for w, v, _ in self.kal_yer.values()})

    def cevapla(self, q: Soru, cevap):
        if q.tur == "kalinlik_genel":
            self.durum.sorulan.add(q.id)
            if cevap is not None:
                sinif = dis_ic(self.isk, self.h)
                for w in self._varsayilan():
                    self.kalinlik[w] = float(cevap[0] if sinif[w] == "dis" else cevap[1])
                self.kal_genel = [float(cevap[0]), float(cevap[1])]
            return
        if q.tur == "birim":
            self.durum.sorulan.add(q.id)
            self.birim_sorusu = True
            if cevap in ("m", "cm"):
                for yid in [k for k, b in self.birimler.items() if b is None]:
                    self._birim_uygula(yid, cevap)
            return
        if q.tur == "birim_sayi":
            self.durum.sorulan.add(q.id)
            self._birim_uygula(q.hedef, cevap if cevap in ("m", "cm") else "cm")
            return
        if q.tur == "kalinlik":
            self.durum.sorulan.add(q.id)
            if cevap is None:
                self.kalinlik[q.hedef] = self.kal_varsayim.get(q.hedef, 0.0)
            else:
                self.kalinlik[q.hedef] = float(cevap)
            return
        super().cevapla(q, cevap)

    def ek_rapor(self) -> dict:
        yazili = {w: v for w, v, _ in self.kal_yer.values()}
        return {"birimler": self.birimler, "birim_belirsiz": sum(b is None for b in self.birimler.values()),
                "R": self.R, "dis_adayli_sayi": sum(bool(v) for v in self.dis.values()),
                "kalinlik_okunan": {yid: list(x) for yid, x in self.kal_yer.items()},
                "kalinlik_varsayilan": (varsayilanlar(self.isk, yazili) if "d" in self.duz and self.kal_genel is None
                                        else []),
                "kalinlik_genel": self.kal_genel,
                "kalinlik_son": {w: self.kalinlik[w] for w in yazili}}
