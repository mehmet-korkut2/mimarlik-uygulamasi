"""RAPOR_A4 §11: parça birleştirme son işlemi (a4/birlestirme.py)."""

import math

from deneyler.asama1_seg.a4.birlestirme import (acik_kapali, gelistirme_bosluklari, iskelet_kur,
                                                parca_birlestir)

H = 20.0


def _yatay(x0, x1, y=100.0):
    return ((x0 * H, y), (x1 * H, y))


def test_ayni_hatta_kisa_bosluk_birlesir():
    ps = parca_birlestir([_yatay(0, 10), _yatay(11.2, 20)], H, aci=6, dik_h=0.5, bosluk_h=1.5)
    assert len(ps) == 1
    (a, b), = ps
    assert sorted((a[0], b[0])) == [0.0, 20 * H]


def test_kapi_genisliginde_bosluk_birlesmez():
    ps = parca_birlestir([_yatay(0, 10), _yatay(12.2, 20)], H, aci=6, dik_h=0.5, bosluk_h=1.75)
    assert len(ps) == 2


def test_bindiren_kopya_dik_esige_gore_tek_parcaya_iner():
    ps = [_yatay(0, 10), _yatay(4, 12, y=100.0 + 0.7 * H)]
    assert len(parca_birlestir(ps, H, aci=6, dik_h=0.5, bosluk_h=1.5)) == 2
    tek = parca_birlestir(ps, H, aci=6, dik_h=0.75, bosluk_h=1.5)
    assert len(tek) == 1
    (a, b), = tek
    assert abs(a[1] - 100.0) < 1e-6 and abs(b[1] - 100.0) < 1e-6           # uzun parçanın hattında
    assert sorted((a[0], b[0])) == [0.0, 12 * H]


def test_aci_esigi():
    t = math.radians(8)
    egik = ((10.5 * H, 100.0), (10.5 * H + 8 * H * math.cos(t), 100.0 + 8 * H * math.sin(t)))
    ps = [_yatay(0, 10), egik]
    assert len(parca_birlestir(ps, H, aci=6, dik_h=1.5, bosluk_h=1.5)) == 2
    assert len(parca_birlestir(ps, H, aci=10, dik_h=1.5, bosluk_h=1.5)) == 1


def test_t_koruma_kisa_sap_duvari_bolmez():
    uzun = _yatay(0, 20)
    sap = ((10 * H, 100.0), (10 * H, 100.0 + 1.5 * H))
    boyut = (2000, 2000)
    assert len(iskelet_kur([uzun, sap], H, boyut, t_kisa_h=0).duvarlar) == 3
    assert len(iskelet_kur([uzun, sap], H, boyut, t_kisa_h=2).duvarlar) == 2
    uzun_sap = ((10 * H, 100.0), (10 * H, 100.0 + 3 * H))
    assert len(iskelet_kur([uzun, uzun_sap], H, boyut, t_kisa_h=2).duvarlar) == 3


def test_acik_kapali():
    ac = [((10 * H, 100.0), (13 * H, 100.0))]
    kapali = iskelet_kur([((0.0, 100.0 + 0.3 * H), (20 * H, 100.0 + 0.3 * H))], H, (2000, 2000))
    acik = iskelet_kur([_yatay(0, 10), _yatay(13, 20)], H, (2000, 2000))
    assert acik_kapali(kapali, ac, H) == [True]
    assert acik_kapali(acik, ac, H) == [False]


def test_gelistirme_bosluklari():
    duvarlar = [{"a": [0, 100], "b": [10 * H, 100]}, {"a": [14 * H, 100], "b": [20 * H, 100]},   # 4 h boşluk
                {"a": [0, 300], "b": [10 * H, 300]}, {"a": [10.5 * H, 300], "b": [20 * H, 300]},  # 0,5 h: değil
                {"a": [30 * H, 0], "b": [30 * H, 10 * H]}]                                     # dik: değil
    b = gelistirme_bosluklari(duvarlar, H)
    assert len(b) == 1
    (p, q), = b
    assert sorted((p[0], q[0])) == [10 * H, 14 * H]


def test_olcum_h_cikarim_h_den_ayri():
    """olcum_h verilmezse eski davranış; verilirse yalnız ölçüm birimi değişir (çıkarım aynı h ile)."""
    import pytest
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, gelistirme_olc_p
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.gelistirme_etiket import olasilik
    try:
        p = olasilik("i09", "unet24_v4")["p_d"]
    except Exception:
        pytest.skip("geliştirme verisi yok")
    a, b = ayar_oku(), ayar_oku_b()
    x = gelistirme_olc_p("i09", p, 28.26, a, b)
    assert gelistirme_olc_p("i09", p, 28.26, a, b, olcum_h=28.26) == x
    assert gelistirme_olc_p("i09", p, 28.26, a, b, olcum_h=1.0)["duvar"]["f1"] < x["duvar"]["f1"]
