"""RAPOR_A4 §9 Deney 2: gerçek krokiyle ince ayar (maske, kayıp, kesit, eğri seçimi)."""

import numpy as np
import torch

from deneyler.asama1_seg.a4.ince_ayar import (GECERSIZ, egri_secimi, gercek_kesit, gercek_maske, maskeli_kayip)


def _etiket():
    return {"boyut": [400, 300],
            "duvarlar": [{"id": 1, "a": [50, 150], "b": [350, 150]}],
            "yoksay": [{"a": [200, 40], "b": [300, 40]}]}


def test_gercek_maske_duvar_halka_yoksay():
    m = gercek_maske(_etiket(), h=20.0, T=4.0, cift=False)
    assert m.shape == (300, 400) and m.dtype == np.uint8
    assert m[150, 200] == 1                         # duvar şeridi (G = 6 px)
    assert m[150 + 5, 200] == GECERSIZ              # şerit dışı 0,25 h = 5 px halka
    assert m[150 + 15, 200] == 0                    # halkanın dışı arka plan
    assert m[40, 250] == GECERSIZ and m[40 + 25, 250] == GECERSIZ   # yok sayılan şerit 1,5 h
    assert m[40 + 35, 250] == 0
    assert set(np.unique(m)) <= {0, 1, GECERSIZ}


def test_gercek_maske_cift_cizgi_govde():
    m = gercek_maske(_etiket(), h=20.0, T=16.0, cift=True)
    assert m[150 + 10, 200] == 1                    # (16 + 6) / 2 = 11 px yarı genişlik
    assert m[150 + 13, 200] == GECERSIZ


def test_maskeli_kayip_gecersiz_pikselleri_saymaz():
    torch.manual_seed(0)
    logit = torch.randn(2, 1, 16, 16)
    y = (torch.rand(2, 1, 16, 16) > 0.5).float()
    v = torch.ones_like(y)
    v[:, :, :4] = 0
    y2 = y.clone()
    y2[:, :, :4] = 1 - y2[:, :, :4]                 # yalnız geçersiz bölgede farklı
    assert torch.allclose(maskeli_kayip(logit, y, v), maskeli_kayip(logit, y2, v))
    assert not torch.allclose(maskeli_kayip(logit, y, torch.ones_like(y)), maskeli_kayip(logit, y2, torch.ones_like(y)))


def test_gercek_kesit_boyut_ve_degerler():
    rng = np.random.default_rng(0)
    g = np.full((600, 800, 3), 255, np.uint8)
    m = np.zeros((600, 800), np.uint8)
    m[290:310, 100:700] = 1
    m[100:120, 100:300] = GECERSIZ
    ayar = {"kesit": 512, "gercek_uzun_aralik": [900, 1700], "serbest_dondurme_derece": 10,
            "parlaklik_carpan": [0.75, 1.25], "parlaklik_ek": [-30, 30], "duvar_kesit_yegle": 0.7}
    for _ in range(5):
        x, y, v = gercek_kesit(g, m, ayar, rng)
        assert x.shape == (3, 512, 512) and y.shape == (1, 512, 512) and v.shape == (1, 512, 512)
        assert set(np.unique(y.numpy())) <= {0.0, 1.0}
        assert ((v.numpy() == 0) | (v.numpy() == 1)).all()
        assert not (y.numpy()[v.numpy() == 0]).any()   # geçersiz piksel hedefte 0


def test_egri_secimi_sabit_ve_disaridakini_icermez():
    kr = ["i01", "i02", "i06", "i07", "i08", "i09"]
    a = egri_secimi("i06", kr, 3)
    assert a == egri_secimi("i06", kr, 3) and len(a) == 3 and "i06" not in a and set(a) <= set(kr)
    b = egri_secimi("i06", kr, 1)
    assert len(b) == 1 and "i06" not in b


def test_model_adi_tohum0_eski_adlar():
    from deneyler.asama1_seg.a4.ince_ayar import model_adi
    assert model_adi(0, 0) == "a4ia_n0"
    assert model_adi(0, 5, "i01") == "a4ia_n5_i01"
    assert model_adi(2, 0) == "a4ia_t2_n0"
    assert model_adi(3, 5, "i09") == "a4ia_t3_n5_i09"
