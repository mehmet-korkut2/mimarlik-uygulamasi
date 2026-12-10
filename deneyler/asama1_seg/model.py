"""A3 modelleri: duvar segmentasyonu (tek çıkış kanalı = duvar olasılığı, logit).

- `HafifUNet`: sıfırdan eğitilen hafif U-Net (4 iniş, taban kanal `taban`; taban 24 ≈ 4,4 M parametre). Ana model.
- `ResNet18UNet`: ImageNet ön eğitimli ResNet18 kodlayıcı + U-Net çözücü. **Yalnız karşılaştırma içindir**
  (ImageNet ağırlıklarının kullanım koşulları ticari ürün için belirsiz; ürüne girmez).

Girdi: RGB, [0, 1], kenarları 32'nin katı.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


def _blok(gir, cik):
    return nn.Sequential(nn.Conv2d(gir, cik, 3, padding=1, bias=False), nn.BatchNorm2d(cik), nn.ReLU(inplace=True),
                         nn.Conv2d(cik, cik, 3, padding=1, bias=False), nn.BatchNorm2d(cik), nn.ReLU(inplace=True))


class _Yukari(nn.Module):
    def __init__(self, gir, atla, cik):
        super().__init__()
        self.blok = _blok(gir + atla, cik)

    def forward(self, x, a):
        x = F.interpolate(x, size=a.shape[-2:], mode="bilinear", align_corners=False)
        return self.blok(torch.cat([x, a], 1))


class HafifUNet(nn.Module):
    def __init__(self, taban: int = 24, cikis: int = 1):
        super().__init__()
        c = [taban, taban * 2, taban * 4, taban * 8, taban * 16]
        self.giris = _blok(3, c[0])
        self.inis = nn.ModuleList([_blok(c[i], c[i + 1]) for i in range(4)])
        self.cikis_yol = nn.ModuleList([_Yukari(c[i + 1], c[i], c[i]) for i in reversed(range(4))])
        self.son = nn.Conv2d(c[0], cikis, 1)

    def forward(self, x):
        atl = [self.giris(x)]
        for b in self.inis:
            atl.append(b(F.max_pool2d(atl[-1], 2)))
        y = atl.pop()
        for u in self.cikis_yol:
            y = u(y, atl.pop())
        return self.son(y)


class ResNet18UNet(nn.Module):
    def __init__(self, onegitimli: bool = True):
        super().__init__()
        import torchvision
        r = torchvision.models.resnet18(weights="IMAGENET1K_V1" if onegitimli else None)
        self.k0 = nn.Sequential(r.conv1, r.bn1, r.relu)            # /2, 64
        self.k1 = nn.Sequential(r.maxpool, r.layer1)               # /4, 64
        self.k2, self.k3, self.k4 = r.layer2, r.layer3, r.layer4   # /8 128, /16 256, /32 512
        self.y4 = _Yukari(512, 256, 256)
        self.y3 = _Yukari(256, 128, 128)
        self.y2 = _Yukari(128, 64, 64)
        self.y1 = _Yukari(64, 64, 48)
        self.y0 = _Yukari(48, 3, 24)
        self.son = nn.Conv2d(24, 1, 1)
        self.register_buffer("ort", torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1))

    def forward(self, x):
        z = (x - self.ort) / self.std
        a0 = self.k0(z)
        a1 = self.k1(a0)
        a2 = self.k2(a1)
        a3 = self.k3(a2)
        a4 = self.k4(a3)
        y = self.y4(a4, a3)
        y = self.y3(y, a2)
        y = self.y2(y, a1)
        y = self.y1(y, a0)
        y = self.y0(y, x)
        return self.son(y)


def model_kur(ad: str, cikis: int = 1) -> nn.Module:
    """cikis: 1 = duvar (A3 / v4); 2 = duvar + ölçü (A4 ölçü sınıfı, kanal 0 duvar, kanal 1 ölçü)."""
    if ad.startswith("unet"):                              # "unet24", "unet24_v4" (ek: yalnız ad)
        return HafifUNet(int(ad[4:].split("_")[0] or 24), cikis)
    if ad == "resnet18":
        return ResNet18UNet(True)
    raise ValueError(ad)


def parametre_sayisi(m: nn.Module) -> int:
    return sum(p.numel() for p in m.parameters() if p.requires_grad)
