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


# --- Dış yüz ve plan (Görev 3) -----------------------------------------------------------------------------

ODA_ARASI_BOSLUK = 200.0   # cm: ilişkisi olmayan odalar yan yana bu boşlukla dizilir


def kose_noktalari(g: OdaGeometri) -> list[Nokta]:
    """Çizimde kullanılan kapalı çokgen: kenar başlangıçları (kapanmayan odada son kenar ilk köşeye kapatılır)."""
    return g.koseler[:-1]


def _birim(a: Nokta, b: Nokta) -> Nokta:
    d = math.dist(a, b)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d) if d else (1.0, 0.0)


def dis_normal(a: Nokta, b: Nokta) -> Nokta:
    """Yürüyüş yönünün solu (saat yönünde yürünen odada dışarısı)."""
    u = _birim(a, b)
    return (-u[1], u[0])


def dis_yuz(koseler: list[Nokta], kalinliklar: list[float]) -> list[Nokta]:
    """Her kenar dışarı kalınlığı kadar ötelenir; köşe = ardışık ötelenmiş doğruların kesişimi (miter)."""
    n = len(koseler)
    hatlar = []
    for i in range(n):
        a, b = koseler[i], koseler[(i + 1) % n]
        no, t = dis_normal(a, b), kalinliklar[i]
        hatlar.append(((a[0] + t * no[0], a[1] + t * no[1]), _birim(a, b)))
    out = []
    for i in range(n):
        (p1, u1), (p2, u2) = hatlar[i - 1], hatlar[i]
        capraz = u1[0] * u2[1] - u1[1] * u2[0]
        if abs(capraz) < 1e-9:   # aynı doğrultuda: kesişim yok, öteleme noktası
            out.append(p2)
            continue
        s = ((p2[0] - p1[0]) * u2[1] - (p2[1] - p1[1]) * u2[0]) / capraz
        out.append((p1[0] + s * u1[0], p1[1] + s * u1[1]))
    return out


@dataclass
class PlanSonucu:
    odalar: dict[str, OdaGeometri]
    ortak_duvarlar: list = field(default_factory=list)
    varsayimlar: list[Varsayim] = field(default_factory=list)
    uyusmazliklar: list[str] = field(default_factory=list)
    plan: object = None


def kur(plan, odalar: list[str] | None = None) -> PlanSonucu:
    """Odaları kurar. İlişkisiz odalar soldan sağa, aralarında ODA_ARASI_BOSLUK ile dizilir."""
    secilen = [ad for ad in plan.odalar if odalar is None or ad in odalar]
    sonuc = PlanSonucu({}, plan=plan)
    x = 0.0
    for ad in secilen:
        g0 = oda_geometrisi(plan.odalar[ad])
        dis = dis_yuz(kose_noktalari(g0), g0.kalinliklar)
        sol = min(p[0] for p in dis)
        g = oda_geometrisi(plan.odalar[ad], baslangic=(x - sol, 0.0))
        sonuc.odalar[ad] = g
        sonuc.varsayimlar += g.varsayimlar
        x = max(p[0] for p in dis_yuz(kose_noktalari(g), g.kalinliklar)) + ODA_ARASI_BOSLUK
    return sonuc
