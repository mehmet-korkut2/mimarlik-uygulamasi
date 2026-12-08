"""Sentetik veri görsel kontrolü (görseller `gorseller/a2v2/`, git dışı).

1. `pano.jpg`: bütün örneklerin küçük resimleri (kimlik ve stil yazılı);
2. `ucluler_*.jpg`: (1) sentetik kroki, (2) duvar maskesi (sınıf renkli), (3) bindirme;
3. `gelistirme_yan_yana.jpg`: sentetik örnekler ile geliştirme seti (i01, i02, i06, i07, i08, i09). Test seti (01–07,
   i03–i05) ve m01 bu görsele girmez.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.gorsel_kontrol dataset/sentetik_v2_100
"""

import sys
from pathlib import Path

import cv2
import numpy as np

from deneyler.asama1_seg import veri_seti

KLASOR = Path(__file__).resolve().parent / "gorseller" / "a2v2"
REPO = Path(__file__).resolve().parents[2]
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")
RENK = np.array([[0, 0, 0], [40, 40, 230], [40, 190, 40], [230, 90, 40], [200, 40, 200]], np.uint8)   # BGR


def maske_renkli(m):
    out = np.full((*m.shape, 3), 255, np.uint8)
    out[m > 0] = RENK[m[m > 0]]
    return out


def bindir(g, m, a=0.5):
    u = g.copy()
    k = m > 0
    u[k] = (u[k] * (1 - a) + RENK[m[k]] * a).astype(np.uint8)
    return u


def _karo(img, boy, yazi=None):
    s = boy / max(img.shape[:2])
    im = cv2.resize(img, (max(1, int(img.shape[1] * s)), max(1, int(img.shape[0] * s))), interpolation=cv2.INTER_AREA)
    t = np.full((boy + (24 if yazi else 0), boy, 3), 255, np.uint8)
    y = 24 if yazi else 0
    t[y + (boy - im.shape[0]) // 2:y + (boy - im.shape[0]) // 2 + im.shape[0],
      (boy - im.shape[1]) // 2:(boy - im.shape[1]) // 2 + im.shape[1]] = im
    if yazi:
        cv2.putText(t, yazi, (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
    return t


def _izgara(karolar, sutun):
    while len(karolar) % sutun:
        karolar.append(np.full_like(karolar[0], 255))
    return np.vstack([np.hstack(karolar[i:i + sutun]) for i in range(0, len(karolar), sutun)])


def main(d):
    d = Path(d)
    KLASOR.mkdir(parents=True, exist_ok=True)
    ids = veri_seti.kimlikler(d)
    b = veri_seti.bolunme(d)
    karolar = []
    for kid in ids:
        o = veri_seti.oku(d, kid)
        p = o["etiket"]["parametreler"]
        karolar.append(_karo(o["goruntu"], 300, f"{kid[:7]} {p['cizim']['duvar_stili']} {p['kagit']['tur']} "
                                                f"{b.get(kid, '')[:3]}"))
    cv2.imwrite(str(KLASOR / "pano.jpg"), _izgara(karolar, 10), [cv2.IMWRITE_JPEG_QUALITY, 85])
    for j in range(0, min(len(ids), 24), 4):
        satirlar = []
        for kid in ids[j:j + 4]:
            o = veri_seti.oku(d, kid)
            g, m = o["goruntu"], o["maske"]
            satirlar.append(np.hstack([_karo(g, 560, kid), _karo(maske_renkli(m), 560, "maske (duvar kirmizi, kapi "
                                                                                   "yesil, pencere mavi)"),
                                       _karo(bindir(g, m), 560, "bindirme")]))
        cv2.imwrite(str(KLASOR / f"ucluler_{j // 4 + 1}.jpg"), np.vstack(satirlar), [cv2.IMWRITE_JPEG_QUALITY, 88])
    gercek = [_karo(cv2.imread(str(f)), 520, "GERCEK " + f.stem[:3])
              for k in GELISTIRME for f in sorted((REPO / "ornekler" / "internet").glob(f"{k}_*"))[:1]]
    sent = [_karo(veri_seti.oku(d, kid)["goruntu"], 520, "SENTETIK " + kid) for kid in ids[:len(gercek)]]
    cv2.imwrite(str(KLASOR / "gelistirme_yan_yana.jpg"), np.vstack([np.hstack(sent), np.hstack(gercek)]),
                [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(KLASOR)


if __name__ == "__main__":
    main(sys.argv[1])
