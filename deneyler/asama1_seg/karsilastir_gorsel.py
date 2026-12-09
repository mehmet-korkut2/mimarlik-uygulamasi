"""A3: iki modelin geliştirme seti tahminlerini yan yana (yalnız i01, i02, i06–i09; izin listesi `gelistirme_tahmin`).

Önce her model için `gelistirme_tahmin <model>` çalışmış olmalı (olasılık PNG'leri). Çıktı:
`gorseller/a3/karsilastirma/<model1>_<model2>/<kroki>_<uzun kenar>.jpg`: fotoğraf | model 1 | model 2.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.karsilastir_gorsel unet24 resnet18
"""

import sys

import cv2
import numpy as np

from deneyler.asama1_seg.gelistirme_tahmin import KLASOR, bindir, gelistirme_dosyalari, olcekle


def _baslik(img, yazi):
    b = np.full((40, img.shape[1], 3), 255, np.uint8)
    cv2.putText(b, yazi, (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2, cv2.LINE_AA)
    return np.vstack([b, img])


def main(m1, m2, uzunlar=(1024, 1536)):
    d = KLASOR / "karsilastirma" / f"{m1}_{m2}"
    d.mkdir(parents=True, exist_ok=True)
    for f in gelistirme_dosyalari():
        g0 = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_COLOR)
        k = f.stem[:3]
        for uz in uzunlar:
            g = olcekle(g0, uz)
            parcalar = [_baslik(g, f"{k} ({uz} px)")]
            for m in (m1, m2):
                p = cv2.imread(str(KLASOR / m / f"{k}_{uz}_olasilik.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
                parcalar.append(_baslik(bindir(g, p), m))
            out = np.hstack(parcalar)
            s = min(1.0, 2400 / out.shape[1])
            out = cv2.resize(out, (int(out.shape[1] * s), int(out.shape[0] * s)), interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(d / f"{k}_{uz}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(d)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
