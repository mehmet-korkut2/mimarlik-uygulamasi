import numpy as np

from deneyler.uctan_uca.paralel import kalinlik_etiketle, paralel_birlestir
from mimarlik.faz3.iskelet import Duvar, Iskelet

H = 20.0


def test_paralel_cakisan_iki_yuz_orta_cizgide_tek_parca():
    ps = [((0, 0), (200, 0)), ((10, 10), (190, 10))]           # 0,5 h aralıklı iki yüz
    out, orta = paralel_birlestir(ps, H, aci=6, dik_h=1.0)
    assert len(out) == 1 and len(orta) == 1
    (a, b), kal = orta[0]
    assert abs(a[1] - 5) < 1e-6 and abs(b[1] - 5) < 1e-6          # orta çizgi
    assert abs(a[0] - 0) < 1e-6 and abs(b[0] - 200) < 1e-6        # birleşik boy
    assert abs(kal - 10) < 1e-6


def test_ayni_hat_cakismayan_dik_ve_uzak_parcalar_birlesmez():
    ps = [((0, 0), (200, 0)), ((0, 2), (150, 2)),                # aynı hat (< 0,2 h): A5 birleştirmesinin işi
          ((300, 10), (400, 10)),                                # paralel ama çakışmıyor
          ((100, 30), (100, 200)),                               # dik
          ((0, 100), (200, 100))]                                # 5 h uzakta
    out, orta = paralel_birlestir(ps, H, aci=6, dik_h=1.0)
    assert orta == [] and len(out) == len(ps)


def test_kisa_parca_eslesmez():
    ps = [((0, 0), (200, 0)), ((50, 10), (60, 10))]               # 0,5 h boyunda kırıntı
    out, orta = paralel_birlestir(ps, H, aci=6, dik_h=1.0)
    assert orta == [] and len(out) == 2


def test_kalinlik_etiketi_maske_genisligi_ve_orta_cizgi():
    m = np.zeros((300, 300), np.uint8)
    m[48:53, 20:280] = 1                                          # ince çizgi (5 px = 0,25 h)
    m[140:160, 20:280] = 1                                        # kalın bant (20 px = 1 h)
    isk = Iskelet("x", [Duvar("w0", (20.0, 50.0), (280.0, 50.0)), Duvar("w1", (20.0, 150.0), (280.0, 150.0)),
                        Duvar("w2", (20.0, 250.0), (280.0, 250.0))])
    orta = [(((20.0, 250.0), (280.0, 250.0)), 12.0)]              # w2 bir paralel çiftin orta çizgisi
    out = kalinlik_etiketle(isk, m, H, W=0.5, orta=orta)
    d = {w.id: w for w in out.duvarlar}
    assert d["w0"].cizgi == "tek" and d["w1"].cizgi == "cift" and d["w2"].cizgi == "cift"
    assert abs(d["w1"].kalinlik_px - 20) <= 2 and d["w2"].kalinlik_px == 12.0


def test_kalinlik_etiketi_kapali_ise_hepsi_tek():
    m = np.ones((100, 100), np.uint8)
    isk = Iskelet("x", [Duvar("w0", (10.0, 50.0), (90.0, 50.0))])
    assert kalinlik_etiketle(isk, m, H, W=None, orta=[]).duvarlar[0].cizgi == "tek"
