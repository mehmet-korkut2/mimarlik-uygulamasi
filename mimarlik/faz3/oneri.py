"""Yöntem v2: kullanıcı bir duvarı (ya da parçasını) çizince yanındaki okuma v3 sayılarını önerir.

Puan (küçük iyi; h: karakter yüksekliği) = v1 bağlama puanı (`asama2.baglama`): yazı merkezinin parçaya dik uzaklığı
+ 2 × dışına taşma, / h; yazı yönü duvarla uyuşmazsa +3. Kullanılmış yerler (başka duvara kabul edilmiş) önerilmez.
Birden çok sayılı okuma ("39 56") önerilir ama değeri seçilmeden kabul edilmez (`deger_cm` None); sayıları ayrı
alternatiflerdir.

Ölçü çizgisi uyumu (yazının yanındaki paralel çizginin duvar parçasıyla örtüşmesi) denendi ve bırakıldı: geliştirme
krokilerinde uyum hemen her adayda 0,6–0,9 (defter ve komşu ölçü çizgileri), sıralamayı hiç değiştirmedi.
"""

from dataclasses import dataclass

from mimarlik.faz3.asama2.baglama import _uzaklik, _yon_cezasi
from mimarlik.faz3.asama2.sayilar import akla_yatkin, alternatifler, ayristir

EN_COK_PUAN = 10.0


@dataclass
class Oneri:
    yer_id: str
    metin: str | None
    deger_cm: float | None             # ilk (cezasız) alternatif; çok sayılı okumada None
    alternatifler: list[float]
    puan: float


def _alternatifler(y, birim) -> tuple[float | None, list[float]]:
    alt = [a for a, _ in alternatifler(y.deger or "", birim, y.adaylar)]
    parcalar = ayristir(y.deger)
    if len(parcalar) > 1:                            # "39 56": her sayı ayrı seçenek
        olcek = lambda b: 100 if (b or birim) == "m" else 1  # noqa: E731
        ek = [round(v * olcek(b), 1) for v, b in parcalar if akla_yatkin(v * olcek(b))]
        return None, list(dict.fromkeys(ek + alt))
    return (alt[0] if alt else None), alt


def oneriler(p, q, yerler, h: float, birim: str, kullanilan: set = frozenset(), n: int = 3) -> list[Oneri]:
    """Parça (p, q) (fotoğraf px) için en iyi `n` öneri (puana göre)."""
    out = []
    for y in yerler:
        if y.id in kullanilan or getattr(y, "tur", "olcu") != "olcu":
            continue
        deger, alt = _alternatifler(y, birim)
        if not alt:
            continue
        c = ((y.kutu[0] + y.kutu[2]) / 2, (y.kutu[1] + y.kutu[3]) / 2)
        dist, aci = _uzaklik(c, p, q)
        puan = dist / h + _yon_cezasi(y.yon, aci)
        if puan <= EN_COK_PUAN:
            out.append(Oneri(y.id, y.deger, deger, alt, puan))
    out.sort(key=lambda o: o.puan)
    return out[:n]
