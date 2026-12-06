"""Yöntem v2 ekran oturumu: kullanıcı iskeleti çizer, sayıları atar; program denetler ve DWG üretir.

HTTP'den bağımsızdır (sunucu: `ekran/sunucu.py`). Aşamalar:
1. "cizim": `duvar_ekle` (iki tık → mürekkebe oturtma, uçlar var olan düğüme ya da bir duvarın üstüne yapışır; duvarın
   ortasına düşen uç o duvarı böler), `duvar_sil`, `tur_degistir`, `aciklik_ekle`, `ata` (bir sayı → fotoğrafta duvar
   doğrusu üstünde P–Q aralığı), `mesafe_ekle` (iki paralel duvar arası), `oneriler`, `geri_al`, `cizim_tamam`.
2. "denetim": `soru` / `cevapla`. Sırayla: eksenden 8–20° sapan duvar dik mi (aci); hiçbir sayının belirlemediği
   çizgili duvarın ölçüsü (boy); sayılar birbirini tutmuyorsa (bir sayının en küçük kareler artığı > 1 cm;
   çözücünün oda kapanma ölçüsü çok odalı planda kaba) tek başına çıkarılınca planı kapatan sayılar ve kapatan
   değerleri seçenek (kapanma), ya da "krokide böyle".
3. `bitir`: DXF / DWG / PNG; çözülemeyen her şey KONTROL katmanında (sessiz hata yok).

Sayı ataması geometriktir (P, Q): duvar sonradan bölünse ya da açıklık eklense de aynı aralığa düşen duvar/parçalara
toplam kısıt olur (`hedefler`).
"""

import copy
import math
from dataclasses import dataclass, field

from mimarlik.faz3.asama1.iskelet_bul import DUGUM_PAYI, odalar
from mimarlik.faz3.asama2.cozucu import (SORU_BANDI, TOL_PX, YAKALAMA_DERECE, Cozum, Kisit, cozu, parca_bolutleri,
                                         sapmalar)
from mimarlik.faz3.asama2.kalinlik import kalinliklar, varsayilanlar
from mimarlik.faz3.asama2.sayilar import birim_tahmini
from mimarlik.faz3.cizim import ciz
from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet
from mimarlik.faz3.oneri import Oneri, oneriler
from mimarlik.faz3.oturt import oturt, uclari_kesistir

ESIK_ARTIK = 1.0             # cm; bir sayının en küçük kareler artığı bunu aşarsa sayılar birbirini tutmuyor
EN_COK_SUPHELI = 4
EN_COK_DENEME = 12


@dataclass
class Atama:
    P: tuple[float, float]
    Q: tuple[float, float]
    deger: float
    kaynak: str = "yaz"                 # "kabul" | "sec" | "yaz" | "soru" | "kapanma"
    yer: str | None = None


@dataclass
class Mesafe:
    w1: str
    w2: str
    deger: float


@dataclass
class Soru:
    id: str
    tur: str                            # "aci" | "boy" | "kapanma"
    metin: str
    hedef: str                          # duvar id ya da oda adı
    secenekler: list = field(default_factory=list)


def _izdusum(p, a, b):
    L = math.dist(a, b) or 1e-9
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    t = (p[0] - a[0]) * ux + (p[1] - a[1]) * uy
    d = abs(-(p[0] - a[0]) * uy + (p[1] - a[1]) * ux)
    return t, d, L, (a[0] + t * ux, a[1] + t * uy)


class Oturum:
    def __init__(self, harita, h: float, yerler: list, kroki: str = "kroki"):
        self.harita, self.h, self.yerler = harita, float(h), list(yerler)
        self.birim = birim_tahmini([y.deger for y in self.yerler if y.deger])
        self.isk = Iskelet(kroki, [])
        self.atamalar: list[Atama] = []
        self.mesafeler: list[Mesafe] = []
        self.kalinlik_yazili: dict[str, float] = {}
        self.dik: dict[str, bool] = {}
        self.bilinmeyen_boy: set[str] = set()
        self.tutarsizlik_kabul = False      # kullanıcı: "krokide böyle"
        self._uzayan: set[str] = set()      # öneriden alınmış (uzayabilen) duvarlar
        self.asama = "cizim"
        self._n = 0
        self._yigin: list = []

    # --- yardımcılar ---
    @property
    def pay(self) -> float:
        return DUGUM_PAYI * self.h

    def _yeni_id(self, on="d") -> str:
        self._n += 1
        return f"{on}{self._n}"

    def _cizim_asamasi(self):
        if self.asama != "cizim":
            raise RuntimeError("çizim aşaması bitti")

    def _anlik(self):
        self._yigin.append(copy.deepcopy((self.isk, self.atamalar, self.mesafeler, self.kalinlik_yazili, self._n,
                                          self._uzayan)))

    def geri_al(self) -> bool:
        if not self._yigin or self.asama != "cizim":
            return False
        self.isk, self.atamalar, self.mesafeler, self.kalinlik_yazili, self._n, self._uzayan = self._yigin.pop()
        return True

    def _dugum(self, p, pay=None):
        """p'ye `pay` içinde en yakın var olan duvar ucu."""
        en, q = pay or self.pay, None
        for w in self.isk.duvarlar:
            for u in (w.a, w.b):
                d = math.dist(p, u)
                if d <= en:
                    en, q = d, u
        return q

    def _bol(self, w: Duvar, q) -> None:
        """w'yi q'da ikiye böler (w.id: a→q, yeni: q→b); açıklıklar bulunduğu parçaya geçer."""
        yeni = Duvar(self._yeni_id(), q, w.b, w.cizgi, w.kalinlik_px)
        tq, _, _, _ = _izdusum(q, w.a, w.b)
        for o in self.isk.acikliklar:
            if o.duvar == w.id and _izdusum(o.a, w.a, w.b)[0] > tq:
                o.duvar = yeni.id
        w.b = q
        self.isk.duvarlar.append(yeni)
        if w.id in self.kalinlik_yazili:
            self.kalinlik_yazili[yeni.id] = self.kalinlik_yazili[w.id]

    def _uca_yapistir(self, tik, aday):
        """Duvar ucu: tıklamaya ya da oturmuş uca 2·pay içinde düğüm varsa o (köşenin hemen yanında küçük parça
        kalmasın); yoksa oturmuş doğrunun ucu bir duvarın üstündeyse (uçlarından 2·pay uzakta) o duvarı böler."""
        q = self._dugum(tik) or self._dugum(aday) or self._dugum(tik, 2 * self.pay) or self._dugum(aday, 2 * self.pay)
        if q is not None:
            return q
        for w in list(self.isk.duvarlar):
            t, d, L, izd = _izdusum(aday, w.a, w.b)
            if 2 * self.pay < t < L - 2 * self.pay and d <= self.pay:
                self._bol(w, izd)
                return izd
        return aday

    # --- 1. çizim ---
    def _cakisan(self, A, B) -> Duvar | None:
        """Aynı doğru üstünde ve yarısından çoğu üst üste binen var olan duvar (aynı duvar ikinci kez eklenmesin)."""
        L = math.dist(A, B)
        for v in self.isk.duvarlar:
            ta, da, Lv, _ = _izdusum(A, v.a, v.b)
            tb, db, _, _ = _izdusum(B, v.a, v.b)
            if max(da, db) > self.pay:
                continue
            ortak = min(max(ta, tb), Lv) - max(min(ta, tb), 0.0)
            if ortak >= 0.5 * min(L, Lv):
                return v
        return None

    def _uzunluk_siniri(self, L):
        """Yarım öneri en çok bu kadar uzar (öneriler doğru duvarın %30–90'ını kapsıyor; ilk çarpılan duvarda durur)."""
        return max(6 * self.h, 1.5 * L)

    def _isin(self, E, u, en_cok, haric=()) -> tuple | None:
        """E'den u yönünde en_cok içinde ilk karşılaşılan duvar ya da köşe (öneri duvarını uzatmak için)."""
        en = None
        for v in self.isk.duvarlar:
            if v.id in haric:
                continue
            for n in (v.a, v.b):                                   # yol üstündeki köşe
                s = (n[0] - E[0]) * u[0] + (n[1] - E[1]) * u[1]
                dik = abs(-(n[0] - E[0]) * u[1] + (n[1] - E[1]) * u[0])
                if 0 < s <= en_cok and dik <= self.pay and (en is None or s < en[0]):
                    en = (s, n)
            Lv = v.boy_px
            if Lv < 1e-9:
                continue
            vx, vy = (v.b[0] - v.a[0]) / Lv, (v.b[1] - v.a[1]) / Lv
            cr = u[0] * vy - u[1] * vx
            if abs(cr) < math.sin(math.radians(20)):
                continue
            s = ((v.a[0] - E[0]) * vy - (v.a[1] - E[1]) * vx) / cr      # ışın parametresi
            r = ((v.a[0] - E[0]) * u[1] - (v.a[1] - E[1]) * u[0]) / cr  # duvar üstünde (px)
            if 0 < s <= en_cok and -self.pay <= r <= Lv + self.pay and (en is None or s < en[0]):
                q = (E[0] + s * u[0], E[1] + s * u[1])
                if r < 2 * self.pay:
                    q = v.a
                elif r > Lv - 2 * self.pay:
                    q = v.b
                en = (s, q)
        return None if en is None else en[1]

    def _bagli_mi(self, tik, aday) -> bool:
        if (self._dugum(tik, 2 * self.pay) or self._dugum(aday, 2 * self.pay)) is not None:
            return True
        return any(_izdusum(aday, w.a, w.b)[1] <= self.pay and 0 <= _izdusum(aday, w.a, w.b)[0] <= w.boy_px
                   for w in self.isk.duvarlar)

    def duvar_ekle(self, a, b, cizgi: str | None = None, otur: bool = True, uzat: bool = False) -> Duvar:
        """İki tık → duvar. uzat (öneri duvarı): bağlı olmayan uç, yönünde en yakın duvara / köşeye kadar uzar; sonra
        çizilen bir duvara kadar da uzayabilir (`_sarkanlari_uzat`)."""
        self._cizim_asamasi()
        a, b = tuple(map(float, a)), tuple(map(float, b))
        if math.dist(a, b) < self.pay:
            raise ValueError("duvar çok kısa")
        o = oturt(self.harita, a, b, self.h) if otur else None
        A, B = (o.a, o.b) if o is not None and o.oturdu else (a, b)
        A, B = uclari_kesistir(A, B, self.isk.duvarlar, 1.5 * self.pay)
        v = self._cakisan(A, B)
        if v is not None:
            raise ValueError(f"Bu duvar zaten var ({v.id})")
        self._anlik()
        if uzat:
            L = math.dist(A, B)
            u = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
            if not self._bagli_mi(a, A):
                A = self._isin(A, (-u[0], -u[1]), self._uzunluk_siniri(L)) or A
            if not self._bagli_mi(b, B):
                B = self._isin(B, u, self._uzunluk_siniri(L)) or B
            a, b = A, B
        A = self._uca_yapistir(a, A)
        B = self._uca_yapistir(b, B)
        if math.dist(A, B) < self.pay:
            self._yigin.pop()
            raise ValueError("duvar çok kısa")
        w = Duvar(self._yeni_id(), A, B, cizgi or (o.cizgi if o is not None and o.oturdu else "tek"),
                  o.kalinlik_px if o is not None and o.oturdu else None)
        self.isk.duvarlar.append(w)
        if uzat:
            self._uzayan.add(w.id)
        self._ustundeki_uclar(w)
        self._sarkanlari_uzat(w)
        return w

    def _sarkanlari_uzat(self, w: Duvar) -> None:
        """Öneriden alınmış duvarların boşta kalan uçları, yönlerinde yeni duvara çarpıyorsa ona kadar uzar."""
        for v in list(self.isk.duvarlar):
            if v.id not in self._uzayan or v is w:
                continue
            for uc in ("a", "b"):
                E = getattr(v, uc)
                if sum(E in (x.a, x.b) for x in self.isk.duvarlar) != 1:
                    continue
                diger = v.b if uc == "a" else v.a
                L = math.dist(E, diger)
                u = ((E[0] - diger[0]) / L, (E[1] - diger[1]) / L)
                adaylar = [x.id for x in self.isk.duvarlar if x.id != w.id and x.id not in self._parcalar_of(w)]
                q = self._isin(E, u, self._uzunluk_siniri(L), haric=set(adaylar) | {v.id})
                if q is None:
                    continue
                hedef = next((x for x in self.isk.duvarlar if x.id in self._parcalar_of(w)
                              and _izdusum(q, x.a, x.b)[1] <= 1e-6
                              and 2 * self.pay < _izdusum(q, x.a, x.b)[0] < x.boy_px - 2 * self.pay), None)
                setattr(v, uc, q)
                if hedef is not None:
                    self._bol(hedef, q)

    def _parcalar_of(self, w: Duvar) -> set[str]:
        """w ve w'den bölünerek çıkmış, aynı doğru üstündeki duvarlar."""
        return {x.id for x in self.isk.duvarlar
                if max(_izdusum(x.a, w.a, w.b)[1], _izdusum(x.b, w.a, w.b)[1]) <= 1e-6}

    def uc_tasi(self, wid: str, uc: str, p) -> None:
        """Bir duvar ucunu sürükle (o köşeyi kullanan bütün duvarlarla): yakın köşeye yapışır, bir duvarın ortasına
        düşerse o duvarı böler."""
        self._cizim_asamasi()
        w = self.isk.duvar(wid)
        if uc not in ("a", "b"):
            raise ValueError("uç a ya da b")
        eski = getattr(w, uc)
        p = tuple(map(float, p))
        self._anlik()
        komsu = [x for x in self.isk.duvarlar if eski in (x.a, x.b)]
        karsi = {k.b if k.a == eski else k.a for k in komsu}       # komşu duvarların öbür uçları: oraya yapışmaz
        q = None
        en = 2 * self.pay
        for x in self.isk.duvarlar:
            for n in (x.a, x.b):
                if n != eski and n not in karsi and math.dist(n, p) <= en:
                    en, q = math.dist(n, p), n
        if q is None:
            for x in list(self.isk.duvarlar):
                if x in komsu:
                    continue
                t, d, L, izd = _izdusum(p, x.a, x.b)
                if 2 * self.pay < t < L - 2 * self.pay and d <= self.pay:
                    self._bol(x, izd)
                    q = izd
                    break
        q = q or p
        for x in komsu:
            if x.a == eski:
                x.a = q
            if x.b == eski:
                x.b = q
        if any(x.boy_px < self.pay for x in komsu):
            self.isk, self.atamalar, self.mesafeler, self.kalinlik_yazili, self._n, self._uzayan = self._yigin.pop()
            raise ValueError("duvar çok kısa olur")

    def acik_uclar(self) -> list[tuple[float, float]]:
        """Yalnız bir duvarın kullandığı (hiçbir köşeye ya da duvara bağlı olmayan) uçlar."""
        sayi = {}
        for w in self.isk.duvarlar:
            for u in (w.a, w.b):
                sayi[u] = sayi.get(u, 0) + 1
        return sorted(u for u, n in sayi.items() if n == 1)

    def _ustundeki_uclar(self, w: Duvar) -> None:
        """Daha önce çizilmiş bir duvarın ucu yeni duvarın üstüne düşüyorsa (T birleşiminde kol önce çizilmiş): uç
        duvara taşınır (o ucu kullanan bütün duvarlarda) ve yeni duvar orada bölünür."""
        uclar = {u for v in self.isk.duvarlar if v is not w for u in (v.a, v.b)}
        adaylar = []
        for u in uclar:
            t, d, L, izd = _izdusum(u, w.a, w.b)
            if 2 * self.pay < t < L - 2 * self.pay and d <= self.pay:
                adaylar.append((t, u, izd))
        parca = w
        for _, u, izd in sorted(adaylar, key=lambda x: -x[0]):   # uzaktan yakına: w.a→izd parçası w'de kalır
            for v in self.isk.duvarlar:
                if v.a == u:
                    v.a = izd
                if v.b == u:
                    v.b = izd
            self._bol(parca, izd)

    def duvar_sil(self, wid: str) -> None:
        self._cizim_asamasi()
        self._anlik()
        self.isk.duvarlar = [w for w in self.isk.duvarlar if w.id != wid]
        self.isk.acikliklar = [a for a in self.isk.acikliklar if a.duvar != wid]
        self.mesafeler = [m for m in self.mesafeler if wid not in (m.w1, m.w2)]
        self.kalinlik_yazili.pop(wid, None)

    def tur_degistir(self, wid: str, cizgi: str, kalinlik_cm: float | None = None) -> None:
        self._cizim_asamasi()
        if cizgi not in ("tek", "cift", "yok"):
            raise ValueError("çizgi türü tek / cift / yok")
        self._anlik()
        self.isk.duvar(wid).cizgi = cizgi
        if kalinlik_cm is not None:
            self.kalinlik_yazili[wid] = float(kalinlik_cm)

    def aciklik_ekle(self, wid: str, a, b, tur: str) -> Aciklik:
        self._cizim_asamasi()
        if tur not in ("kapi", "pencere", "bosluk"):
            raise ValueError("açıklık türü kapi / pencere / bosluk")
        w = self.isk.duvar(wid)
        self._anlik()
        pa, pb = _izdusum(a, w.a, w.b)[3], _izdusum(b, w.a, w.b)[3]
        o = Aciklik(self._yeni_id("a"), wid, pa, pb, tur)
        self.isk.acikliklar.append(o)
        return o

    def oneriler(self, P, Q, n: int = 3) -> list[Oneri]:
        kullanilan = {x.yer for x in self.atamalar if x.yer}
        return oneriler(P, Q, self.yerler, self.h, self.birim, kullanilan, n)

    def ata(self, P, Q, deger: float | None, kaynak: str = "yaz", yer: str | None = None) -> None:
        """Bir sayıyı fotoğraftaki P–Q aralığına atar (aynı aralıkta önceki atamanın yerine); None: atamayı kaldırır."""
        self._anlik()
        P, Q = tuple(map(float, P)), tuple(map(float, Q))
        self.atamalar = [x for x in self.atamalar
                         if not (min(math.dist(x.P, P) + math.dist(x.Q, Q), math.dist(x.P, Q) + math.dist(x.Q, P))
                                 <= self.pay)]
        if deger is not None:
            if not 0 < float(deger) <= 5000:
                self._yigin.pop()
                raise ValueError("ölçü 0–5000 cm arasında olmalı")
            self.atamalar.append(Atama(P, Q, float(deger), kaynak, yer))

    def mesafe_ekle(self, w1: str, w2: str, deger: float) -> None:
        self._anlik()
        self.isk.duvar(w1), self.isk.duvar(w2)
        self.mesafeler.append(Mesafe(w1, w2, float(deger)))

    def cizim_tamam(self, acik_uc_kabul: bool = False) -> None:
        """Bağlı olmayan köşe varsa (kullanıcı bilerek kabul etmedikçe) ya da hiç kapalı oda yoksa bitmez."""
        self._cizim_asamasi()
        acik = self.acik_uclar()
        if acik and not acik_uc_kabul:
            raise ValueError(f"{len(acik)} köşe bağlı değil (kırmızı daire): ucu sürükleyip köşeye bağlayın ya da "
                             "eksik duvarı çizin")
        oda = odalar(self.isk, self.h)
        if not oda:
            raise ValueError("Hiç kapalı oda yok: odanın bütün duvarları çizilip köşeler bağlanmalı")
        self.isk.odalar = oda
        self.asama = "denetim"

    # --- kısıtlar ve çözüm ---
    def hedefler(self, P, Q) -> list[tuple[str, int | None]]:
        """P–Q aralığına düşen duvarlar / parçalar (doğru üstünde, aralığın içinde)."""
        tol = max(TOL_PX, 0.5 * self.h)
        pb = parca_bolutleri(self.isk)
        out = []
        for w in self.isk.duvarlar:
            ta, da, L, _ = _izdusum(w.a, P, Q)
            tb, db, _, _ = _izdusum(w.b, P, Q)
            if da > tol or db > tol:
                continue
            lo, hi = min(ta, tb), max(ta, tb)
            if hi <= tol or lo >= L - tol:
                continue
            if lo >= -tol and hi <= L + tol:
                out.append((w.id, None))
                continue
            for i, (p, q, _) in enumerate(pb.get(w.id, [])):
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                tm = _izdusum(m, P, Q)[0]
                tp, tq = _izdusum(p, P, Q)[0], _izdusum(q, P, Q)[0]
                if 0 < tm < L and min(tp, tq) >= -tol and max(tp, tq) <= L + tol:
                    out.append((w.id, i))
        return out

    def kisitlar(self, haric: int | None = None, degis: dict[int, float] | None = None) -> list[Kisit]:
        degis = degis or {}
        out = []
        for i, x in enumerate(self.atamalar):
            if i == haric:
                continue
            hd = self.hedefler(x.P, x.Q)
            if hd:
                out.append(Kisit(hd, degis.get(i, x.deger), f"a{i}"))
        for m in self.mesafeler:
            out.append(Kisit([(m.w1, None), (m.w2, None)], m.deger, "mesafe", "mesafe"))
        return out

    def kalinlik(self) -> dict[str, float]:
        return kalinliklar(self.isk, self.kalinlik_yazili)

    def coz(self, haric: int | None = None, degis: dict[int, float] | None = None) -> Cozum:
        return cozu(self.isk, self.kisitlar(haric, degis), self.kalinlik(), dik=self.dik)

    # --- 2. denetim ---
    @staticmethod
    def _en_buyuk_artik(c: Cozum) -> float:
        return max((abs(e) for _, e in c.artik), default=0.0)

    def _supheliler(self, c: Cozum) -> list[tuple[int, float]]:
        """Tek başına çıkarıldığında bütün artıkları ESIK_ARTIK altına indiren atamalar ve planı kapatan değerleri
        (artığı büyükten küçüğe; elle yazılan / sorulan sonda)."""
        art = {int(k.kaynak[1:]): abs(e) for k, e in c.artik if k.kaynak.startswith("a")}
        out = []
        for i in sorted(art, key=art.get, reverse=True)[:EN_COK_DENEME]:
            if art[i] < 0.05:
                break
            hd = self.hedefler(self.atamalar[i].P, self.atamalar[i].Q)
            c2 = self.coz(haric=i)
            if self._en_buyuk_artik(c2) > ESIK_ARTIK:
                continue
            if any(w in c2.belirsiz for w, _ in hd) or any((w, p) in c2.parca_belirsiz for w, p in hd if p is not None):
                continue                         # çıkarınca boyu belirsiz kalıyor: kapatan değer yok
            v = sum(c2.ic_boy[w] if p is None else c2.parca_ic[w][p] for w, p in hd)
            out.append((i, round(v * 2) / 2))
        sira = {"yaz": 1, "soru": 1, "kapanma": 2}
        out.sort(key=lambda s: sira.get(self.atamalar[s[0]].kaynak, 0))
        return out[:EN_COK_SUPHELI]

    def soru(self) -> Soru | None:
        if self.asama != "denetim":
            return None
        sp = sapmalar(self.isk)
        for w in self.isk.duvarlar:
            if w.id not in self.dik and YAKALAMA_DERECE < sp.get(w.id, 0) <= SORU_BANDI:   # çizgisiz da (i04)
                return Soru(f"aci-{w.id}", "aci", f"Bu duvar eksenden {sp[w.id]:.0f}° sapıyor. Dik mi, eğik mi?",
                            w.id, [True, False])
        c = self.coz()
        for wid in c.belirsiz:
            w = self.isk.duvar(wid)
            if w.cizgi != "yok" and wid not in self.bilinmeyen_boy:
                return Soru(f"boy-{wid}", "boy", "Bu duvarın ölçüsü hiçbir sayıdan çıkmıyor. Ölçüsü kaç cm?", wid,
                            [round(c.ic_boy.get(wid, 0.0))])
        if not self.tutarsizlik_kabul and self._en_buyuk_artik(c) > ESIK_ARTIK:
            sup = self._supheliler(c)
            if not sup:
                self.tutarsizlik_kabul = True    # tek sayıyla düzelmiyor: KONTROL'de işaretlenir
                return None
            return Soru(f"kapanma-{len(self.atamalar)}-{sup[0][0]}", "kapanma",
                        "Sayılar birbirini tutmuyor (plan kapanmıyor). Hangi sayı yanlış okunmuş ya da yanlış "
                        "yazılmış? Seçeneklerde planı kapatan değer var.", "plan",
                        [(f"a{i}", v) for i, v in sup] + ["kroki"])
        return None

    def cevapla(self, q: Soru, cevap) -> None:
        if q.tur == "aci":
            self.dik[q.hedef] = cevap in (True, "True", "dik", "evet")
        elif q.tur == "boy":
            if cevap in (None, ""):
                self.bilinmeyen_boy.add(q.hedef)
            else:
                w = self.isk.duvar(q.hedef)
                self.atamalar.append(Atama(w.a, w.b, float(cevap), "soru"))
        elif q.tur == "kapanma":
            if cevap == "kroki":
                self.tutarsizlik_kabul = True
            else:
                sec = next((s for s in q.secenekler if s != "kroki" and (s == cevap or list(s) == list(cevap)
                                                                         if not isinstance(cevap, str)
                                                                         else s[0] == cevap)), None)
                if sec is None:
                    raise ValueError("seçenek yok")
                i = int(sec[0][1:])
                self.atamalar[i].deger, self.atamalar[i].kaynak = float(sec[1]), "kapanma"
        else:
            raise ValueError(q.tur)

    # --- 3. bitir ---
    def notlar(self, c: Cozum) -> list[str]:
        out = []
        v = varsayilanlar(self.isk, self.kalinlik_yazili)
        if v:
            out.append(f"Kalınlık varsayım (dış 25 / iç 10 cm): {', '.join(v)}")
        for wid in c.belirsiz:
            if self.isk.duvar(wid).cizgi != "yok":
                out.append(f"{wid}: ölçüsü yok, fotoğraftan oranla")
        par = sorted({w for w, _ in c.parca_belirsiz} - set(c.belirsiz))
        if par:
            out.append(f"Açıklık / parça yeri fotoğraftan oranla: {', '.join(par)}")
        for x in self.atamalar:
            if not self.hedefler(x.P, x.Q):
                out.append(f"Kullanılmayan sayı {x.deger:g} cm: hiçbir duvarın üstüne düşmüyor")
        for k, e in c.artik:
            if abs(e) > ESIK_ARTIK:
                hd = ", ".join(w if p is None else f"{w}/{p + 1}" for w, p in k.hedefler)
                out.append(f"Tutmayan sayı {k.deger_cm:g} cm ({hd}): çözümde {k.deger_cm - e:.1f} cm"
                           + (" (kullanıcı: krokide böyle)" if self.tutarsizlik_kabul else ""))
        return out

    def bitir(self, klasor, ad: str) -> dict:
        c = self.coz()
        self.asama = "bitti"
        return ciz(self.isk, c, self.kalinlik(), klasor, ad, self.notlar(c)) | {"kapanma": c.kapanma}
