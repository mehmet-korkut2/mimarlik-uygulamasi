"""mimarlik.cok_oda.geometri: tek oda kenar zinciri ve oda başına kapanma."""

import math

import pytest

from mimarlik.cok_oda.geometri import kapanma_metni, oda_geometrisi
from mimarlik.cok_oda.plan import Bilinmez, Kenar, Oda, Parca


def oda(boylar, donusler=None, kalinlik=None, ad="A"):
    donusler = donusler or [90] * len(boylar)
    return Oda(ad, [Kenar(f"{ad}.{i + 1}", [Parca(b, "duvar")], d, kalinlik) for i, (b, d) in
                    enumerate(zip(boylar, donusler))])


def yakin(a, b, tol=1e-6):
    return all(abs(x - y) <= tol for p, q in zip(a, b) for x, y in zip(p, q))


def test_dikdortgen_kapanir():
    g = oda_geometrisi(oda([300, 200, 300, 200]))
    assert yakin(g.koseler, [(0, 0), (300, 0), (300, -200), (0, -200), (0, 0)])
    assert g.artik == pytest.approx((0, 0), abs=1e-9) and g.kapali
    assert kapanma_metni(g) == "kapanıyor"


def test_yanlis_deger_artik():
    g = oda_geometrisi(oda([300, 200, 300, 180]))
    assert g.artik == pytest.approx((0, -20), abs=1e-9) and not g.kapali
    assert kapanma_metni(g) == "0 cm yatay, 20 cm dikey fark"


def test_L_oda():
    # 400 doğu, 150 güney, 200 batı, 100 güney (iç köşe: sola dönüş = sağa 270), 200 batı, 250 kuzey
    g = oda_geometrisi(oda([400, 150, 200, 100, 200, 250], [90, 90, 270, 90, 90, 90]))
    assert g.kapali


def test_egik_aci():
    g = oda_geometrisi(oda([300, 400, 500], [90, 180 - math.degrees(math.atan2(3, 4)),
                                             180 - math.degrees(math.atan2(4, 3))]))
    assert math.hypot(*g.artik) < 0.01 and g.kapali


def test_bilinmez_donus_varsayim():
    o = oda([300, 200, 300, 200])
    o.kenarlar[1].donus = Bilinmez("S7", 90)
    g = oda_geometrisi(o)
    assert g.kapali
    v = [v for v in g.varsayimlar if v.ne == "donus"]
    assert len(v) == 1 and v[0].soru == "S7" and v[0].yer == "A.2" and v[0].deger == 90


def test_bilinmez_boy_varsayim():
    o = oda([300, 200, 300, 200])
    o.kenarlar[0].parcalar = [Parca(Bilinmez("S2", 300), "duvar")]
    g = oda_geometrisi(o)
    assert [(v.ne, v.soru, v.yer) for v in g.varsayimlar if v.ne == "boy"] == [("boy", "S2", "A.1")]


def test_kalinlik_yoksa_dis_duvar_varsayimi():
    g = oda_geometrisi(oda([300, 200, 300, 200]))
    assert g.kalinliklar == [25, 25, 25, 25]
    k = [v for v in g.varsayimlar if v.ne == "kalinlik"]
    assert len(k) == 4 and all(v.soru is None and v.deger == 25 for v in k)


def test_kalinlik_yazili_varsayim_yok():
    g = oda_geometrisi(oda([300, 200, 300, 200], kalinlik=15))
    assert g.kalinliklar == [15] * 4 and not [v for v in g.varsayimlar if v.ne == "kalinlik"]


def test_baslangic_ve_yon():
    g = oda_geometrisi(oda([300, 200, 300, 200]), baslangic=(100, 50), yon_derece=-90)
    assert yakin(g.koseler[:2], [(100, 50), (100, -250)])


def test_bosluk_kenarinda_kalinlik_varsayimi_yok():
    o = oda([106, 382.5, 107, 382.5])
    o.kenarlar[0].parcalar = [Parca(106, "bosluk")]
    g = oda_geometrisi(o)
    assert [v.yer for v in g.varsayimlar if v.ne == "kalinlik"] == ["A.2", "A.3", "A.4"]
