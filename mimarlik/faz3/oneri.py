"""Yöntem v2: kullanıcı bir duvarı (ya da parçasını) çizince yanındaki okuma v3 sayılarını önerir.

Puan (küçük iyi; h: karakter yüksekliği) = v1 bağlama puanı (`asama2.baglama`): yazı merkezinin parçaya dik uzaklığı
+ 2 × dışına taşma, / h; yazı yönü duvarla uyuşmazsa +3. Kullanılmış yerler (başka duvara kabul edilmiş) önerilmez.
Birden çok sayılı okuma ("39 56") önerilir ama değeri seçilmeden kabul edilmez (`deger_cm` None); sayıları ayrı
alternatiflerdir.

Ölçü çizgisi uyumu (yazının yanındaki paralel çizginin duvar parçasıyla örtüşmesi) denendi ve bırakıldı: geliştirme
krokilerinde uyum hemen her adayda 0,6–0,9 (defter ve komşu ölçü çizgileri), sıralamayı hiç değiştirmedi.
"""

import math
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


def oneri_duvarlari(parcalar, h: float, aci_tol: float = 3.0, kayma: float = 0.5, bosluk: float = 3.0):
    """Aşama 1 öneri duvarları: aynı doğru üstündeki parçalar (açı ≤ aci_tol°, dik uzaklık ≤ kayma·h, aradaki
    boşluk ≤ bosluk·h) tek duvar olur (yazı kutusu ya da kopuk kalem yüzünden yarım kalan öneriler).
    parcalar: [(a, b)] → [(a, b)]."""
    ps = [(tuple(map(float, a)), tuple(map(float, b))) for a, b in parcalar]
    ana = list(range(len(ps)))

    def bul(i):
        while ana[i] != i:
            ana[i] = ana[ana[i]]
            i = ana[i]
        return i

    def uyar(s, q):
        (a, b), (c, d) = s, q
        L = math.dist(a, b) or 1e-9
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        aci = abs(math.degrees(math.atan2(d[1] - c[1], d[0] - c[0]) - math.atan2(uy, ux))) % 180
        if min(aci, 180 - aci) > aci_tol:
            return False
        ts = []
        for p in (c, d):
            if abs(-(p[0] - a[0]) * uy + (p[1] - a[1]) * ux) > kayma * h:
                return False
            ts.append((p[0] - a[0]) * ux + (p[1] - a[1]) * uy)
        return min(ts) <= L + bosluk * h and max(ts) >= -bosluk * h

    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            if uyar(ps[i], ps[j]) or uyar(ps[j], ps[i]):
                ana[bul(i)] = bul(j)
    gruplar = {}
    for i in range(len(ps)):
        gruplar.setdefault(bul(i), []).append(ps[i])
    out = []
    for g in gruplar.values():
        a, b = max(g, key=lambda s: math.dist(*s))
        L = math.dist(a, b) or 1e-9
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        ts = [(p[0] - a[0]) * ux + (p[1] - a[1]) * uy for s in g for p in s]
        nx, ny = -uy, ux
        agr = sum(math.dist(*s) for s in g)
        off = sum(math.dist(*s) * (((s[0][0] + s[1][0]) / 2 - a[0]) * nx + ((s[0][1] + s[1][1]) / 2 - a[1]) * ny)
                  for s in g) / agr                          # orta noktaların boya göre ağırlıklı dik kayması
        out.append(((a[0] + min(ts) * ux + off * nx, a[1] + min(ts) * uy + off * ny),
                    (a[0] + max(ts) * ux + off * nx, a[1] + max(ts) * uy + off * ny)))
    return out
