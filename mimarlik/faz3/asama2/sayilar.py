"""Okunan sayının değer alternatifleri ve akla yatkınlık (tasarım 2: virgül kaybı 35 ↔ 3,5 ↔ 350, birim m/cm).

Ceza: 0 = okunduğu gibi; 1 = tek dönüşüm (virgül kaybı ya da birim); modelin diğer adayları 0,5.
"""

import re
from statistics import median

SAYI = re.compile(r"(\d+(?:[.,]\d+)?)\s*(cm|m|M)?(?![\d])")
AKLA_YATKIN_CM = (1.0, 3000.0)   # bir duvar / parça iç ölçüsü


def ayristir(metin: str | None) -> list[tuple[float, str | None]]:
    """'3,5m' → [(3.5, 'm')]; '105,5 83' → [(105.5, None), (83.0, None)]; yükseklik önekli metin boş."""
    if not metin or re.match(r"\s*[hHK]", metin):
        return []
    return [(float(s.replace(",", ".")), (b or "").lower() or None) for s, b in SAYI.findall(metin)]


def birim_tahmini(degerler: list[str]) -> str:
    """Krokinin baskın birimi: yazılı 'm' varsa ya da değerlerin medyanı < 15 ise metre, değilse cm."""
    hepsi = [x for d in degerler for x in ayristir(d)]
    if any(b == "m" for _, b in hepsi):
        return "m"
    v = [x for x, _ in hepsi]
    return "m" if v and median(v) < 15 else "cm"


def akla_yatkin(cm: float) -> bool:
    return AKLA_YATKIN_CM[0] <= cm <= AKLA_YATKIN_CM[1]


def alternatifler(metin: str, birim: str, adaylar: list[str] = ()) -> list[tuple[float, float]]:
    """→ [(cm, ceza)] tekrarsız, akla yatkın olanlar, cezaya göre sıralı. Yalnız tek sayılı okuma."""
    out: dict[float, float] = {}

    def ekle(cm, ceza):
        cm = round(cm, 1)
        if akla_yatkin(cm) and ceza < out.get(cm, 99):
            out[cm] = ceza

    for i, m in enumerate([metin, *adaylar]):
        s = ayristir(m)
        if len(s) != 1:
            continue
        v, b = s[0]
        temel_ceza = 0.0 if i == 0 else 0.5
        olcek = 100 if (b or birim) == "m" else 1
        ekle(v * olcek, temel_ceza)
        if v >= 100 and float(v).is_integer():           # virgül kaybı: 1645 → 164,5 ; 5295 → 529,5
            ekle(v / 10 * olcek, temel_ceza + 1)
        if olcek == 100:
            ekle(v / 10 * 100, temel_ceza + 1)            # "35m" → 3,5 m
            ekle(v, temel_ceza + 1)                        # aslında cm
        else:
            ekle(v * 100, temel_ceza + 1)                  # aslında m ("3" → 300)
    return sorted(out.items(), key=lambda kv: kv[1])
