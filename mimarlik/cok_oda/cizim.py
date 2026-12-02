"""Çok odalı planın DXF'i: iki yüzlü taralı duvarlar, kapı açıklıkları, iç ölçüler, oda adları, KONTROL notları.

Ürünün `dxf_yazici` ve `standartlar` modülleri ile tek oda çiziminin (`plan_cizimi`) KONTROL düzeni kullanılır:
notun yeri planda numaralı daire, metni planın sağında liste.
"""

import math

from ezdxf.document import Drawing

from mimarlik.cok_oda.geometri import (Nokta, OdaGeometri, PlanSonucu, dis_normal, dis_yuz, kapanma_metni,
                                       kose_noktalari, uc_kalinliklari)
from mimarlik.cok_oda.plan import deger
from mimarlik.dxf_yazici import cizgi_ekle, daire_ekle, olcu_ekle, yay_ekle, yazi_ekle, yeni_cizim
from mimarlik.plan_cizimi import ISARET, LISTE_MESAFESI, SATIR, YAZI
from mimarlik.standartlar import KATMAN_DUVAR, KATMAN_KAPI, KATMAN_KONTROL, KATMAN_OLCU, KATMAN_PENCERE, OLCU_STILI

OLCU_ICERI = 40.0     # cm: iç ölçü çizgisi kenardan içeri bu kadar
ODA_ADI_YAZI = 20.0   # cm


def _nokta(a: Nokta, u: Nokta, s: float, no: Nokta = (0.0, 0.0), t: float = 0.0) -> Nokta:
    return (a[0] + s * u[0] + t * no[0], a[1] + s * u[1] + t * no[1])


def _govde(doc: Drawing, kose: list[Nokta]) -> None:
    """Duvar gövdesi [iç0, iç1, dış1, dış0]: yalnız iç ve dış yüz çizilir (köşede duvarlar birleşir, uç çizgisi
    olmaz; kapı söveleri ayrıca çizilir); tarama gövdenin tamamında."""
    cizgi_ekle(doc, [(*kose[0], *kose[1]), (*kose[2], *kose[3])], KATMAN_DUVAR)
    tarama = doc.modelspace().add_hatch(dxfattribs={"layer": KATMAN_DUVAR})
    tarama.set_pattern_fill("ANSI31", scale=1.0)
    tarama.paths.add_polyline_path(kose, is_closed=True)


def oda_ciz(doc: Drawing, g: OdaGeometri, oda, haric: dict | None = None) -> list[tuple[str, Nokta]]:
    """Bir odanın duvarlarını, kapılarını ve ölçülerini çizer. Döner: [(KONTROL notu, yeri)].

    haric: {kenar id: [(s0, s1, kalınlık), ...]}: kenar boyunca ortak duvar aralıkları (Görev 5). Orada odanın
    kendi dış gövdesi çizilmez; kapı/pencere söveleri ortak duvarın kalınlığında çizilir.
    """
    koseler = kose_noktalari(g)
    dis = dis_yuz(koseler, g.kalinliklar, *uc_kalinliklari(g, haric))
    n = len(koseler)
    for i, k in enumerate(oda.kenarlar):
        a, b = koseler[i], koseler[(i + 1) % n]
        u, no, t = _birim(a, b), dis_normal(a, b), g.kalinliklar[i]
        uzunluk = math.dist(a, b)
        ortak = (haric or {}).get(k.id, [])
        s = 0.0
        for j, p in enumerate(k.parcalar):
            boy = deger(p.boy)[0]
            s0, s1 = min(s, uzunluk), min(s + boy, uzunluk)
            s += boy
            if s1 <= s0:
                continue
            if p.tur == "bosluk":   # duvarsız açıklık: hiçbir şey çizilmez
                continue
            if p.tur in ("kapi", "pencere"):
                t = next((tk for h0, h1, tk in ortak if h0 - 1e-6 <= s0 and s1 <= h1 + 1e-6), g.kalinliklar[i])
                cizgi_ekle(doc, [(*_nokta(a, u, s0), *_nokta(a, u, s0, no, t)),
                                 (*_nokta(a, u, s1), *_nokta(a, u, s1, no, t))], KATMAN_DUVAR)   # söveler
            if p.tur == "pencere":   # duvarın içinde iki ince çizgi (cam)
                cizgi_ekle(doc, [(*_nokta(a, u, s0, no, t / 3), *_nokta(a, u, s1, no, t / 3)),
                                 (*_nokta(a, u, s0, no, 2 * t / 3), *_nokta(a, u, s1, no, 2 * t / 3))],
                           KATMAN_PENCERE)
                continue
            if p.tur == "kapi":
                w = s1 - s0
                mentese, iceri = _nokta(a, u, s0), (-no[0], -no[1])
                cizgi_ekle(doc, [(*mentese, *_nokta(a, u, s0, iceri, w))], KATMAN_KAPI)
                yay_ekle(doc, mentese, w, math.degrees(math.atan2(iceri[1], iceri[0])),
                         math.degrees(math.atan2(u[1], u[0])), KATMAN_KAPI)
                continue
            t = g.kalinliklar[i]
            for h0, h1 in _kirp(s0, s1, [(h0, h1) for h0, h1, _ in ortak]):
                ic0, ic1 = _nokta(a, u, h0), _nokta(a, u, h1)
                dis0 = dis[i] if h0 == 0 else _nokta(a, u, h0, no, t)
                dis1 = dis[(i + 1) % n] if h1 >= uzunluk else _nokta(a, u, h1, no, t)
                _govde(doc, [ic0, ic1, dis1, dis0])
        if s < uzunluk - 0.5:   # kapanmayan odanın kapatma kenarı yazılandan uzun: kalan uç da duvar
            t = g.kalinliklar[i]
            for h0, h1 in _kirp(s, uzunluk, [(h0, h1) for h0, h1, _ in ortak]):
                dis1 = dis[(i + 1) % n] if h1 >= uzunluk - 1e-6 else _nokta(a, u, h1, no, t)
                _govde(doc, [_nokta(a, u, h0), _nokta(a, u, h1), dis1, _nokta(a, u, h0, no, t)])
        if abs(k.boy - uzunluk) > 0.5:   # çizilen boy yazılandan farklı (kapatma kenarı): ölçüde yazılı değer
            olcu = doc.modelspace().add_aligned_dim(p1=a, p2=b, distance=-OLCU_ICERI, dimstyle=OLCU_STILI,
                                                    text=f"{k.boy:g}".replace(".", ","),
                                                    dxfattribs={"layer": KATMAN_OLCU})
            olcu.render()
        else:
            olcu_ekle(doc, a, b, -OLCU_ICERI, KATMAN_OLCU)
    orta = (sum(p[0] for p in koseler) / n, sum(p[1] for p in koseler) / n)
    yazi_ekle(doc, g.ad, orta, ODA_ADI_YAZI, KATMAN_OLCU, ortala=True)

    notlar = []
    # Krokide yazmayan kalınlıklar oda başına tek notta (her duvar için ayrı not KONTROL listesini boğuyordu)
    yazmayan = [v for v in g.varsayimlar if v.ne == "kalinlik" and v.soru is None]
    if yazmayan:
        degerler = sorted({v.deger for v in yazmayan})
        notlar.append((f"varsayım: {g.ad}: kalınlık krokide yazmıyor ({', '.join(v.yer for v in yazmayan)}); dış duvar "
                       f"varsayılanı {', '.join(f'{d:g}' for d in degerler)} cm", orta))
    for v in g.varsayimlar:
        if v in yazmayan:
            continue
        i = g.kenar_idler.index(v.yer) if v.yer in g.kenar_idler else None
        yer = None if i is None else _orta(koseler[i], koseler[(i + 1) % n])
        notlar.append((f"varsayım: {v.aciklama}", yer))
    if not g.kapali:   # kapatma kenarının ortasında (fark orada)
        notlar.append((f"{g.ad} kapanmıyor: {kapanma_metni(g)}; son kenar kapatılarak çizildi",
                       _orta(koseler[-1], koseler[0])))
    return notlar


def _birim(a: Nokta, b: Nokta) -> Nokta:
    d = math.dist(a, b)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d) if d else (1.0, 0.0)


def _orta(a: Nokta, b: Nokta) -> Nokta:
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def _kirp(s0: float, s1: float, haric: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """[s0, s1] aralığından hariç aralıklar çıkarılınca kalan parçalar."""
    parcalar = [(s0, s1)]
    for h0, h1 in haric:
        yeni = []
        for a, b in parcalar:
            if h1 <= a or h0 >= b:
                yeni.append((a, b))
                continue
            if h0 > a:
                yeni.append((a, h0))
            if h1 < b:
                yeni.append((h1, b))
        parcalar = yeni
    return [(a, b) for a, b in parcalar if b - a > 1e-6]


def kontrol_listesi(doc: Drawing, maddeler: list[tuple[str, Nokta | None]], sag_x: float, ust_y: float) -> None:
    yigin = {}
    for n, (_, nokta) in enumerate(maddeler, 1):
        if nokta is not None:   # aynı yerdeki notlar yan yana (ürünün plan_cizimi düzeni gibi)
            anahtar = (round(nokta[0], 1), round(nokta[1], 1))
            sira = yigin.get(anahtar, 0)
            yigin[anahtar] = sira + 1
            nokta = (nokta[0] + sira * ISARET * 2.6, nokta[1])
            daire_ekle(doc, nokta, ISARET, KATMAN_KONTROL)
            yazi_ekle(doc, str(n), nokta, ISARET * 0.9, KATMAN_KONTROL, ortala=True)
    if not maddeler:
        return
    x = sag_x + LISTE_MESAFESI
    yazi_ekle(doc, "KONTROL NOTLARI", (x, ust_y), YAZI * 1.25, KATMAN_KONTROL)
    for n, (metin, _) in enumerate(maddeler, 1):
        yazi_ekle(doc, f"{n}. {metin}", (x, ust_y - (n + 0.5) * YAZI * SATIR), YAZI, KATMAN_KONTROL)


def ciz(sonuc: PlanSonucu) -> tuple[Drawing, list[str]]:
    doc = yeni_cizim()
    maddeler = []
    haric = getattr(sonuc, "haric", {}) or {}
    for ad, g in sonuc.odalar.items():
        maddeler += oda_ciz(doc, g, sonuc.plan.odalar[ad], haric.get(ad))
    maddeler += ortak_duvarlari_ciz(doc, sonuc)
    maddeler += [(f"uyuşmazlık: {m}", None) for m in sonuc.uyusmazliklar]
    maddeler += [(f"{ad}: başka odayla ilişkisi yok, yan tarafa yerleştirildi", None) for ad in sonuc.iliskisiz
                 if sonuc.plan.iliskiler]
    noktalar = [p for g in sonuc.odalar.values() for p in dis_yuz(kose_noktalari(g), g.kalinliklar)]
    kontrol_listesi(doc, maddeler, max((p[0] for p in noktalar), default=0.0),
                    max((p[1] for p in noktalar), default=0.0))
    return doc, [m for m, _ in maddeler]


def ortak_duvarlari_ciz(doc: Drawing, sonuc: PlanSonucu) -> list[tuple[str, Nokta | None]]:
    """Ortak duvarlar: iki iç yüz arası tek gövde (kapı/pencere aralıklarında boşluk). Döner: ilişki varsayımlarının
    KONTROL notları (ortak duvarın ortasında)."""
    orta = {}
    for o in sonuc.ortak_duvarlar:
        for s0, s1 in o.govdeler:
            _govde(doc, [_nokta(o.p0, o.u, s0), _nokta(o.p0, o.u, s1), _nokta(o.p0, o.u, s1, o.n, o.kalinlik),
                         _nokta(o.p0, o.u, s0, o.n, o.kalinlik)])
        orta.setdefault(o.ad, _orta(o.bas, o.bit))
    return [(f"varsayım: {v.aciklama}", orta.get(v.yer)) for v in sonuc.varsayimlar if "–" in v.yer]
