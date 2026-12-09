"""A3 model ve eğitim parçaları: biçim, kayıp, ölçüt (GPU gerekmez)."""

import numpy as np
import torch

from deneyler.asama1_seg.egit import Kesitler, kayip
from deneyler.asama1_seg.model import HafifUNet, parametre_sayisi


def test_unet_cikis_boyutu_ve_boyut():
    m = HafifUNet(24).eval()
    with torch.no_grad():
        y = m(torch.rand(1, 3, 96, 160))
    assert y.shape == (1, 1, 96, 160)
    assert 3e6 < parametre_sayisi(m) < 8e6          # GTX 1650'ye uygun hafif model


def test_kayip_dogru_tahminde_kucuk():
    h = torch.zeros(2, 1, 32, 32)
    h[:, :, 10:20, :] = 1
    iyi = kayip((h * 2 - 1) * 10, h)
    kotu = kayip(-(h * 2 - 1) * 10, h)
    assert float(iyi) < 0.05 < float(kotu)


def test_kesit_boyut_ve_ikili_hedef(tmp_path):
    from deneyler.asama1_seg import veri_seti
    d = veri_seti.sentetik_uret("deneme", 1, gorunum=1, tohum=3, kok=tmp_path, uzun_kenar=400)
    ds = Kesitler(d, veri_seti.kimlikler(d), boy=256)
    x, y = ds[0]
    assert x.shape == (3, 256, 256) and y.shape == (1, 256, 256)
    assert set(np.unique(y.numpy())) <= {0.0, 1.0} and 0 <= float(x.min()) and float(x.max()) <= 1


def test_lr_sure_isinma_kosinus_sonda_sifir_degil():
    from deneyler.asama1_seg.egit import lr_sure
    assert lr_sure(1.0, 0.0) < 0.1 and abs(lr_sure(1.0, 0.03) - 1.0) < 1e-6
    assert lr_sure(1.0, 0.5) < lr_sure(1.0, 0.2) and abs(lr_sure(1.0, 1.0) - 0.01) < 1e-6


def test_cizgi_yanlis_pozitif_ve_eski_etiket_olcegi():
    from deneyler.asama1_seg.negatif_olcum import cizgi_yanlis_pozitif, cizgileri_al
    m = np.zeros((100, 100), np.uint8)
    m[:, 48:52] = 1                                       # dikey duvar
    p = np.zeros((100, 100), np.float32)
    p[20, :] = 0.9                                        # 1. çizgi boyunca duvar dendi
    c = [{"a": (0, 20), "b": (99, 20), "tur": "cephe_olcu"}, {"a": (0, 70), "b": (99, 70), "tur": "arsa"}]
    r = cizgi_yanlis_pozitif(p, m, c)
    assert r["cephe_olcu"][0] == r["cephe_olcu"][1] > 0   # duvara yakın noktalar sayılmadı, kalanların hepsi FP
    assert r["arsa"][0] == 0 and r["arsa"][1] > 0
    e = {"boyut": [100, 50], "boyut_asil": [400, 200], "olcu_cizgileri": [{"a": [40, 80], "b": [400, 80], "tur": "x"}]}
    assert cizgileri_al(e)[0]["b"] == (100.0, 20.0)
    e["cizgiler_olcekli"] = True
    assert cizgileri_al(e)[0]["b"] == (400.0, 80.0)
