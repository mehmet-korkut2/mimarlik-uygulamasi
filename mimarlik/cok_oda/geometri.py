"""Çok odalı plan geometrisi: oda başına kenar zinciri, kapanma, duvar yüzleri, odaların yerleştirilmesi.

Koordinatlar cm, DXF düzleminde (y yukarı). Oda iç yüzü saat yönünde yürünür: kenar boyunca ilerle, sonra sağa
`donus` derece dön. İç taraf yürüyüşün sağında, dış taraf solunda.
"""

import math
from dataclasses import dataclass, field

from mimarlik import varsayimlar
from mimarlik.cok_oda.plan import Oda, deger

Nokta = tuple[float, float]
EPS = 1e-6          # cm: kayan nokta payı (döndürülmüş odada 1 cm fark 1,0000001 çıkabiliyor)
KIRINTI = 0.01      # cm: bundan kısa ortak duvar gövdesi kayan nokta kırıntısıdır, çizilmez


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
            if all(p.tur == "bosluk" for p in k.parcalar):   # duvarsız kenar: kalınlık önemsiz, not yok
                kalinliklar.append(t)
                continue
            vs.append(Varsayim(k.id, "kalinlik", t, None, f"{k.id}: kalınlık krokide yazmıyor, dış duvar "
                                                          f"varsayılanı {t:g} cm"))
        else:
            t, soru = deger(k.kalinlik)
            if soru:
                vs.append(Varsayim(k.id, "kalinlik", t, soru, f"{k.id}: kalınlık {t:g} cm (soru {soru})"))
        kalinliklar.append(t)
    artik = (koseler[-1][0] - koseler[0][0], koseler[-1][1] - koseler[0][1])
    kapali = math.hypot(*artik) <= varsayimlar.KAPANMA_TOLERANSI_CM + EPS   # döndürmede kayan nokta payı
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


MITER_SINIRI = 3.0   # dış köşe, köşeden kalınlığın bu katından uzaksa düz kesilir (neredeyse düz köşede sivri)


def dis_yuz(koseler: list[Nokta], kalinliklar: list[float], bas: list[float] | None = None,
            son: list[float] | None = None) -> list[Nokta]:
    """Her kenar dışarı ötelenir; köşe = ardışık ötelenmiş doğruların kesişimi (miter).

    bas/son: kenarın başındaki ve sonundaki kalınlık (varsayılan kalinliklar). Köşe i, kenar i−1'in son
    kalınlığı ile kenar i'nin baş kalınlığıyla kurulur (ortak duvara değen uçta ortak duvarın kalınlığı).
    Miter köşeden MITER_SINIRI × kalınlıktan uzaksa kenar i'nin ötelenmiş başı kullanılır (düz kesim)."""
    n = len(koseler)
    bas = list(kalinliklar) if bas is None else bas
    son = list(kalinliklar) if son is None else son
    out = []
    for i in range(n):
        a0, a1 = koseler[i - 1], koseler[i]
        b1 = koseler[(i + 1) % n]
        n1, u1, t1 = dis_normal(a0, a1), _birim(a0, a1), son[i - 1]
        n2, u2, t2 = dis_normal(a1, b1), _birim(a1, b1), bas[i]
        p1 = (a1[0] + t1 * n1[0], a1[1] + t1 * n1[1])
        p2 = (a1[0] + t2 * n2[0], a1[1] + t2 * n2[1])
        capraz = u1[0] * u2[1] - u1[1] * u2[0]
        if abs(capraz) < 1e-9:   # aynı doğrultuda: kesişim yok, öteleme noktası
            out.append(p2)
            continue
        s = ((p2[0] - p1[0]) * u2[1] - (p2[1] - p1[1]) * u2[0]) / capraz
        m = (p1[0] + s * u1[0], p1[1] + s * u1[1])
        out.append(m if math.dist(m, a1) <= MITER_SINIRI * max(t1, t2) else p2)
    return out


def uc_kalinliklari(g: "OdaGeometri", haric_oda: dict) -> tuple[list[float], list[float]]:
    """Kenar başı ve sonu kalınlıkları: ortak duvar aralığı kenarın ucuna değiyorsa o uçta ortak duvarınki."""
    v = g.koseler[:-1]
    bas, son = list(g.kalinliklar), list(g.kalinliklar)
    for kid, araliklar in (haric_oda or {}).items():
        i = g.kenar_idler.index(kid)
        boy = math.dist(v[i], v[(i + 1) % len(v)])
        for s0, s1, t in araliklar:
            if s0 <= 1e-6:
                bas[i] = t
            if s1 >= boy - 1e-6:
                son[i] = t
    return bas, son


@dataclass
class OrtakDuvar:
    ad: str                      # "A–B"
    oda_a: str
    kenar_a: str
    oda_b: str
    kenar_b: str
    bas: Nokta                   # A'nın iç yüzünde çakışan aralığın uçları
    bit: Nokta
    kalinlik: float
    govdeler: list[tuple[float, float]] = field(default_factory=list)   # A kenarı boyunca (s0, s1): duvar gövdesi
    p0: Nokta = (0.0, 0.0)       # A kenarının başı
    u: Nokta = (1.0, 0.0)        # A kenarının yönü
    n: Nokta = (0.0, 1.0)        # A'nın dışı (B'ye doğru)


@dataclass
class PlanSonucu:
    odalar: dict[str, OdaGeometri]
    ortak_duvarlar: list[OrtakDuvar] = field(default_factory=list)
    varsayimlar: list[Varsayim] = field(default_factory=list)
    uyusmazliklar: list[str] = field(default_factory=list)
    plan: object = None
    haric: dict = field(default_factory=dict)        # {oda: {kenar: [(s0, s1, kalınlık)]}}: ortak duvar aralıkları
    iliskisiz: list[str] = field(default_factory=list)


def _kenar_indeksi(oda: Oda, kid: str) -> int:
    return [k.id for k in oda.kenarlar].index(kid)


def _yerlestir(oda: Oda, kid: str, hedef_bas: Nokta, hedef_yon: float) -> OdaGeometri:
    """Odayı, `kid` kenarının başı hedef_bas'ta ve yönü hedef_yon (derece) olacak şekilde kurar."""
    j = _kenar_indeksi(oda, kid)
    yon0 = hedef_yon + sum(deger(k.donus)[0] for k in oda.kenarlar[:j])
    g = oda_geometrisi(oda, (0.0, 0.0), yon0)
    kx, ky = g.koseler[j]
    return oda_geometrisi(oda, (hedef_bas[0] - kx, hedef_bas[1] - ky), yon0)


def _kenar_uclari(g: OdaGeometri, kid: str) -> tuple[Nokta, Nokta]:
    v = kose_noktalari(g)
    i = g.kenar_idler.index(kid)
    return v[i], v[(i + 1) % len(v)]


def _aci(v: Nokta) -> float:
    return math.degrees(math.atan2(v[1], v[0]))


def _duvar_araliklari(kenar) -> list[tuple[float, float]]:
    out, s = [], 0.0
    for p in kenar.parcalar:
        b = deger(p.boy)[0]
        if p.tur == "duvar":
            out.append((s, s + b))
        s += b
    return out


def _kesisim(a: list[tuple[float, float]], b: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out = []
    for a0, a1 in a:
        for b0, b1 in b:
            lo, hi = max(a0, b0), min(a1, b1)
            if hi - lo > KIRINTI:
                out.append((lo, hi))
    return sorted(out)


def _iliski_degerleri(il, sonuc: PlanSonucu) -> tuple[float, float]:
    ad = f"{il.oda_a}–{il.oda_b}"
    if il.kalinlik is None:
        t = float(varsayimlar.ODALAR_ARASI_DUVAR_KALINLIGI)
        sonuc.varsayimlar.append(Varsayim(ad, "kalinlik", t, None, f"{ad}: aradaki duvar kalınlığı krokide yazmıyor, "
                                                                     f"varsayılan {t:g} cm"))
    else:
        t, soru = deger(il.kalinlik)
        if soru:
            sonuc.varsayimlar.append(Varsayim(ad, "kalinlik", t, soru, f"{ad}: aradaki duvar {t:g} cm (soru {soru})"))
    if il.kayma is None:
        k = 0.0
        sonuc.varsayimlar.append(Varsayim(ad, "kayma", k, None, f"{ad}: kayma krokide yazmıyor, 0 cm kabul edildi"))
    else:
        k, soru = deger(il.kayma)
        if soru:
            sonuc.varsayimlar.append(Varsayim(ad, "kayma", k, soru, f"{ad}: kayma {k:g} cm (soru {soru})"))
    return t, k


def _b_icin_hedef(ga: OdaGeometri, il, t: float, k: float, plan) -> tuple[Nokta, float]:
    """A yerleşikken B'nin kenarının başı ve yönü."""
    p0, p1 = _kenar_uclari(ga, il.kenar_a)
    u, n = _birim(p0, p1), dis_normal(p0, p1)
    lb = plan.odalar[il.oda_b].kenar(il.kenar_b).boy
    q0 = (p0[0] + (k + lb) * u[0] + t * n[0], p0[1] + (k + lb) * u[1] + t * n[1])
    return q0, _aci((-u[0], -u[1]))


def _a_icin_hedef(gb: OdaGeometri, il, t: float, k: float) -> tuple[Nokta, float]:
    """B yerleşikken A'nın kenarının başı ve yönü."""
    q0, q1 = _kenar_uclari(gb, il.kenar_b)
    w = _birim(q0, q1)
    u = (-w[0], -w[1])
    n = (-u[1], u[0])
    p0 = (q1[0] - k * u[0] - t * n[0], q1[1] - k * u[1] - t * n[1])
    return p0, _aci(u)


def _ortak_duvar(il, ga: OdaGeometri, gb: OdaGeometri, t: float, plan, sonuc: PlanSonucu) -> None:
    p0, p1 = _kenar_uclari(ga, il.kenar_a)
    q0, q1 = _kenar_uclari(gb, il.kenar_b)
    u, n = _birim(p0, p1), dis_normal(p0, p1)
    la = math.dist(p0, p1)
    sb0 = (q1[0] - p0[0]) * u[0] + (q1[1] - p0[1]) * u[1]       # B kenarının sonu, A boyunca
    lb = math.dist(q0, q1)
    s0, s1 = max(0.0, sb0), min(la, sb0 + lb)
    ad = f"{il.oda_a}–{il.oda_b}"
    if s1 - s0 <= 1e-6:
        sonuc.uyusmazliklar.append(f"{ad}: {il.kenar_a} ile {il.kenar_b} çakışmıyor (ortak duvar yok)")
        return
    kenar_a, kenar_b = plan.odalar[il.oda_a].kenar(il.kenar_a), plan.odalar[il.oda_b].kenar(il.kenar_b)
    b_duvar = [(sb0 + lb - e, sb0 + lb - b) for b, e in _duvar_araliklari(kenar_b)]   # B parçaları, A boyunca
    govdeler = _kesisim(_kesisim(_duvar_araliklari(kenar_a), [(s0, s1)]), sorted(b_duvar))
    sonuc.ortak_duvarlar.append(OrtakDuvar(ad, il.oda_a, il.kenar_a, il.oda_b, il.kenar_b,
                                           (p0[0] + s0 * u[0], p0[1] + s0 * u[1]),
                                           (p0[0] + s1 * u[0], p0[1] + s1 * u[1]), t, govdeler, p0, u, n))
    sonuc.haric.setdefault(il.oda_a, {}).setdefault(il.kenar_a, []).append((s0, s1, t))
    sonuc.haric.setdefault(il.oda_b, {}).setdefault(il.kenar_b, []).append((sb0 + lb - s1, sb0 + lb - s0, t))


def kur(plan, odalar: list[str] | None = None) -> PlanSonucu:
    """Odaları kurar: ilk oda (0, 0)'da, diğerleri ilişkilerle sırayla (ağaç). Fazla ilişki denetlenir;
    ilişkisiz odalar sağa ODA_ARASI_BOSLUK ile dizilir."""
    secilen = [ad for ad in plan.odalar if odalar is None or ad in odalar]
    sonuc = PlanSonucu({}, plan=plan)
    iliskiler = [il for il in plan.iliskiler if il.oda_a in secilen and il.oda_b in secilen]
    kullanilan = set()
    for kok in secilen:
        if kok in sonuc.odalar:
            continue
        if sonuc.odalar:      # yeni bileşen: mevcutların sağına
            x = max(p[0] for g in sonuc.odalar.values() for p in dis_yuz(kose_noktalari(g), g.kalinliklar))
            x += ODA_ARASI_BOSLUK
        else:
            x = 0.0
        g0 = oda_geometrisi(plan.odalar[kok])
        sol = min(p[0] for p in dis_yuz(kose_noktalari(g0), g0.kalinliklar))
        sonuc.odalar[kok] = oda_geometrisi(plan.odalar[kok], baslangic=(x - sol if sonuc.odalar else 0.0, 0.0))
        bilesen = {kok}
        degisti = True
        while degisti:
            degisti = False
            for i, il in enumerate(iliskiler):
                if i in kullanilan:
                    continue
                a_var, b_var = il.oda_a in sonuc.odalar, il.oda_b in sonuc.odalar
                if a_var == b_var:
                    continue
                t, k = _iliski_degerleri(il, sonuc)
                if a_var:
                    bas, yon = _b_icin_hedef(sonuc.odalar[il.oda_a], il, t, k, plan)
                    sonuc.odalar[il.oda_b] = _yerlestir(plan.odalar[il.oda_b], il.kenar_b, bas, yon)
                    bilesen.add(il.oda_b)
                else:
                    bas, yon = _a_icin_hedef(sonuc.odalar[il.oda_b], il, t, k)
                    sonuc.odalar[il.oda_a] = _yerlestir(plan.odalar[il.oda_a], il.kenar_a, bas, yon)
                    bilesen.add(il.oda_a)
                _ortak_duvar(il, sonuc.odalar[il.oda_a], sonuc.odalar[il.oda_b], t, plan, sonuc)
                kullanilan.add(i)
                degisti = True
        if len(bilesen) == 1 and len(secilen) > 1:
            sonuc.iliskisiz.append(kok)
    for i, il in enumerate(iliskiler):      # fazla ilişkiler: ağaçta kullanılmadı, tutarlılık denetimi
        if i in kullanilan:
            continue
        t, k = _iliski_degerleri(il, sonuc)
        bas, yon = _b_icin_hedef(sonuc.odalar[il.oda_a], il, t, k, plan)
        beklenen = _yerlestir(plan.odalar[il.oda_b], il.kenar_b, bas, yon)
        fark = max(math.dist(p, q) for p, q in zip(beklenen.koseler, sonuc.odalar[il.oda_b].koseler))
        if fark > varsayimlar.KAPANMA_TOLERANSI_CM:
            sonuc.uyusmazliklar.append(f"{il.oda_a}–{il.oda_b} ({il.kenar_a}/{il.kenar_b}): ilişki diğer "
                                       f"ilişkilerle {fark:.0f} cm uyuşmuyor")
        else:
            _ortak_duvar(il, sonuc.odalar[il.oda_a], sonuc.odalar[il.oda_b], t, plan, sonuc)
    _tamami_ortak_kenarlar(sonuc, plan)
    sonuc.varsayimlar = [v for g in sonuc.odalar.values() for v in g.varsayimlar] + sonuc.varsayimlar
    return sonuc


def _tamami_ortak_kenarlar(sonuc: PlanSonucu, plan) -> None:
    """Boyunun tamamı ortak duvar olan kenar dış duvar değildir: kalınlığı ortak duvarınki (dış yüz ve köşe
    birleşimleri buna göre), "dış duvar varsayılanı" varsayımı kalkar. Kısmen ortak kenar kendi kalınlığını korur."""
    for ad, kenarlar in sonuc.haric.items():
        g = sonuc.odalar[ad]
        for kid, araliklar in kenarlar.items():
            boy = plan.odalar[ad].kenar(kid).boy
            kaplanan = sum(h1 - h0 for h0, h1, _ in araliklar)
            if kaplanan >= boy - 1e-6:
                g.kalinliklar[g.kenar_idler.index(kid)] = max(t for _, _, t in araliklar)
                g.varsayimlar = [v for v in g.varsayimlar if not (v.yer == kid and v.ne == "kalinlik")]
