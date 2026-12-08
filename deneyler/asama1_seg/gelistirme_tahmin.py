"""A3: modeli YALNIZ geliştirme seti krokilerinde (i01, i02, i06, i07, i08, i09) çalıştırır; tahmin maskesini bindirir.

Doğru cevap yok: yalnız gözle inceleme. Test krokileri (01–07, i03–i05) ve m01 bu betikte açılamaz (izin listesi).
Görseller `gorseller/a3/<model>/` (git dışı). Görüntü uzun kenarı eğitimdeki gibi 1024'e getirilir; ayrıca 1536.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.gelistirme_tahmin unet24
"""

import sys
from pathlib import Path

import cv2
import numpy as np

from deneyler.asama1_seg.egit import ESIK, tahmin, yukle_model

REPO = Path(__file__).resolve().parents[2]
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")       # izin listesi: başka kroki açılmaz
KLASOR = Path(__file__).resolve().parent / "gorseller" / "a3"


def gelistirme_dosyalari():
    out = []
    for k in GELISTIRME:
        f = sorted((REPO / "ornekler" / "internet").glob(f"{k}_*"))
        assert len(f) == 1 and f[0].name.startswith(k + "_"), k
        out.append(f[0])
    return out


def bindir(g, p):
    """Gri görüntü üstüne tahmin: duvar kırmızı (olasılık ≥ eşik), kararsız bölge (0,3–0,5) sarı."""
    gri = cv2.cvtColor(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    u = (gri * 0.6 + 100).clip(0, 255).astype(np.uint8)
    u[p >= ESIK] = (30, 30, 230)
    u[(p >= 0.3) & (p < ESIK)] = (0, 200, 230)
    return u


def olcekle(g, uzun):
    f = uzun / max(g.shape[:2])
    return cv2.resize(g, (round(g.shape[1] * f), round(g.shape[0] * f)),
                      interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)


def main(ad, uzunlar=(1024, 1536)):
    model, _ = yukle_model(ad)
    d = KLASOR / ad
    d.mkdir(parents=True, exist_ok=True)
    for f in gelistirme_dosyalari():
        g0 = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_COLOR)
        for uz in uzunlar:
            g = olcekle(g0, uz)
            p = tahmin(model, g)
            cv2.imwrite(str(d / f"{f.stem[:3]}_{uz}_yan.jpg"), np.hstack([g, bindir(g, p)]),
                        [cv2.IMWRITE_JPEG_QUALITY, 90])
            cv2.imwrite(str(d / f"{f.stem[:3]}_{uz}_olasilik.png"), (p * 255).astype(np.uint8))
            print(f.stem[:3], uz, "duvar payı", round(float((p >= ESIK).mean()), 4))
    print(d)


if __name__ == "__main__":
    main(sys.argv[1])
