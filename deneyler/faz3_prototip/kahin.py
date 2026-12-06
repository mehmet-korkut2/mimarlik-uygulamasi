"""Kâhin: programın sorularını doğru iskelet + doğru ölçüden cevaplar (insan beklemeden tekrarlanabilir ölçüm).
YALNIZ deney tarafında; mimarlik/faz3 bunu bilmez. Soru türleri `mimarlik.faz3.asama2.sorular.Soru` (Görev 4).
Doğru cevap Bilinmez (B) ise varsayılanı verir ve `bilinmez_cevap` sayacını artırır.
"""

from deneyler.faz3_prototip.dogru_olcu import yukle_olcu
from deneyler.faz3_prototip.olc import dogru_iskelet


class Kahin:
    def __init__(self, kod: str, eslesme: dict[str, str] | None = None, program_iskeleti=None):
        self.kod, self.isk, self.olcu = kod, dogru_iskelet(kod), yukle_olcu(kod)
        self.program_iskeleti = program_iskeleti or self.isk
        self.eslesme = eslesme or {w.id: w.id for w in self.isk.duvarlar}   # doğru id → programın id'si
        self.ters = {v: k for k, v in self.eslesme.items()}
        self.bilinmez_cevap = 0
        self.sayac = {}

    def cevapla(self, soru):
        f = getattr(self, f"_{soru.tur}", None)
        if f is None:
            raise ValueError(f"kâhin bu soru türünü bilmiyor: {soru.tur}")
        self.sayac[soru.tur] = self.sayac.get(soru.tur, 0) + 1
        return f(soru)

    # --- cevaplar (programın duvar id'leri → doğru id: self.ters) ---
    def dogru_deger(self, hedef) -> float | None:
        """Programın hedefine (duvar, parça | None) doğru ölçüdeki iç ölçü; B ise varsayılan (sayılır)."""
        from deneyler.faz3_prototip.asama2_dogru import parca_esle
        from deneyler.faz3_prototip.dogru_olcu import B, sayi
        from mimarlik.faz3.asama2.cozucu import parcalar
        w, p = hedef
        dw = self.ters.get(w)
        if dw is None or dw not in self.olcu["duvarlar"]:
            return None
        ps = self.olcu["duvarlar"][dw]
        if p is None:
            secili = ps
        else:
            es = parca_esle(ps, parcalar(self.program_iskeleti)[w])
            k = {v: i for i, v in es.items()}.get(p)
            if k is None:
                return None
            secili = [ps[k]]
        if any(isinstance(x[0], B) for x in secili):
            self.bilinmez_cevap += 1
        return sum(sayi(x[0]) for x in secili)

    def _aci(self, q):
        from deneyler.faz3_prototip.dogru_olcu.egik import EGIK
        return self.ters.get(q.hedef, q.hedef) not in EGIK[self.kod]

    def _boy(self, q):
        return self.dogru_deger((q.hedef, None))

    def _yazili(self):
        """[(yazılı değer cm, program hedefi | None)] doğru ölçünün sayılarından (birim m ise ×100)."""
        from deneyler.faz3_prototip.asama2_dogru import BIRIM_M, deger
        from deneyler.faz3_prototip.asama2_dogru import parca_esle
        from mimarlik.faz3.asama2.cozucu import parcalar
        par = parcalar(self.program_iskeleti)
        out = []
        for yazilan, hedef, *_ in self.olcu["sayilar"]:
            v = deger(yazilan, self.kod)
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

    def _bul(self, degerler):
        """Okuma yerinin olası değerlerinden (alternatifler) krokide yazılı olanı: en yakın (≤ %3, en az 2 cm)."""
        en = None
        for v, t in self._yazili():
            fark = min((abs(v - x) for x in degerler), default=1e9)
            if fark <= max(2.0, 0.03 * v) and (en is None or fark < en[2]):
                en = (v, t, fark)
        return en

    def _baglama(self, q):
        """Bu sayının doğru ölçüdeki hedefi seçeneklerde varsa o; yoksa None (hiçbiri / ölçü değil)."""
        b = self._bul(q.baglam or [])
        return b[1] if b and b[1] in q.secenekler else None

    def _okuma(self, q):
        """Yerde yazılı değer (kullanıcı fotoğrafta okur): alternatiflerden krokide yazılı olan; yoksa None."""
        b = self._bul(q.secenekler or [])
        return None if b is None else b[0]
