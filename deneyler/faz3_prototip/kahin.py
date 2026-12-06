"""Kâhin: programın sorularını doğru iskelet + doğru ölçüden cevaplar (insan beklemeden tekrarlanabilir ölçüm).
YALNIZ deney tarafında; mimarlik/faz3 bunu bilmez. Soru türleri `mimarlik.faz3.asama2.sorular.Soru` (Görev 4).
Doğru cevap Bilinmez (B) ise varsayılanı verir ve `bilinmez_cevap` sayacını artırır.
"""

from deneyler.faz3_prototip.dogru_olcu import yukle_olcu
from deneyler.faz3_prototip.olc import dogru_iskelet


class Kahin:
    def __init__(self, kod: str, eslesme: dict[str, str] | None = None):
        self.kod, self.isk, self.olcu = kod, dogru_iskelet(kod), yukle_olcu(kod)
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
