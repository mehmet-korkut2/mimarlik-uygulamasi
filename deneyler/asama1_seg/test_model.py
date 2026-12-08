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
