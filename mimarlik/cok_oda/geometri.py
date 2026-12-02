"""Çok odalı plan geometrisi: oda başına kenar zinciri, kapanma, duvar yüzleri, odaların yerleştirilmesi.

Koordinatlar cm, DXF düzleminde (y yukarı). Oda iç yüzü saat yönünde yürünür: kenar boyunca ilerle, sonra sağa
`donus` derece dön. İç taraf yürüyüşün sağında, dış taraf solunda.
"""

import math
from dataclasses import dataclass, field

from mimarlik import varsayimlar
from mimarlik.cok_oda.plan import Oda, deger

Nokta = tuple[float, float]


@dataclass
class Varsayim:
    yer: str            # "WC.2" (kenar) ya da "WC–Koridor" (ilişki)
    ne: str             # "boy" | "donus" | "kalinlik" | "kayma"
    deger: float
    soru: str | None    # mimara sorulacak soru numarası; None: krokide yazmıyor, varsayılan kullanıldı
    aciklama: str


@dataclass
class OdaGeometri:
    ad: str
    koseler: list[Nokta]            # kenar başlangıçları (n) + yürüyüşün son noktası
    artik: tuple[float, float]      # son nokta − ilk nokta
    kapali: bool
    kalinliklar: list[float]
    varsayimlar: list[Varsayim] = field(default_factory=list)
    kenar_idler: list[str] = field(default_factory=list)


def oda_geometrisi(oda: Oda, baslangic: Nokta = (0.0, 0.0), yon_derece: float = 0.0) -> OdaGeometri:
    x, y = baslangic
    yon = yon_derece
    koseler, kalinliklar, vs = [(x, y)], [], []
    for k in oda.kenarlar:
        for p in k.parcalar:
            d, soru = deger(p.boy)
            if soru:
                vs.append(Varsayim(k.id, "boy", d, soru, f"{k.id}: parça boyu {d:g} cm (soru {soru})"))
        r = math.radians(yon)
        x, y = x + k.boy * math.cos(r), y + k.boy * math.sin(r)
        koseler.append((x, y))
        donus, soru = deger(k.donus)
        if soru:
            vs.append(Varsayim(k.id, "donus", donus, soru, f"{k.id}: dönüş {donus:g}° (soru {soru})"))
        yon -= donus
        if k.kalinlik is None:
            t = float(varsayimlar.DIS_DUVAR_KALINLIGI)
            vs.append(Varsayim(k.id, "kalinlik", t, None, f"{k.id}: kalınlık krokide yazmıyor, dış duvar "
                                                          f"varsayılanı {t:g} cm"))
        else:
            t, soru = deger(k.kalinlik)
            if soru:
                vs.append(Varsayim(k.id, "kalinlik", t, soru, f"{k.id}: kalınlık {t:g} cm (soru {soru})"))
        kalinliklar.append(t)
    artik = (koseler[-1][0] - koseler[0][0], koseler[-1][1] - koseler[0][1])
    kapali = math.hypot(*artik) <= varsayimlar.KAPANMA_TOLERANSI_CM
    return OdaGeometri(oda.ad, koseler, artik, kapali, kalinliklar, vs, [k.id for k in oda.kenarlar])


def kapanma_metni(g: OdaGeometri) -> str:
    if g.kapali:
        return "kapanıyor"
    return f"{abs(g.artik[0]):.0f} cm yatay, {abs(g.artik[1]):.0f} cm dikey fark"
