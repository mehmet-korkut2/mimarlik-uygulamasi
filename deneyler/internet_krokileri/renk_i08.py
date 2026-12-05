"""i08: ölçüleri renkle ayırmak ne kadar işe yarar? (model çağırmaz; Florence kutuları sonuclar/karo.json'dan)

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/internet_krokileri/renk_i08.py
Mürekkep = yerel zeminden belirgin koyu piksel (medyan 31 px, fark > 18); renk tonu ile kırmızı / mavi / koyu.
Sayı kutuları: puanla.py kümelerinde sayı seçilen kutular; harf kutuları: rakamsız Florence okumaları (oda adları).
Görsel yalnız bellekte.
"""

import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR))
from oku import dosyalar  # noqa: E402
from puanla import kumele, sec, tespitler  # noqa: E402


def maskeler(bgr):
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, s, _ = cv2.split(cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV))
    m = cv2.medianBlur(gri, 31).astype(int) - gri.astype(int) > 18
    kirmizi = m & ((h <= 12) | (h >= 160)) & (s > 35)
    mavi = m & (h >= 95) & (h <= 140) & (s > 35)
    return m, kirmizi, mavi


def paylar(kutular, m, kirmizi, mavi):
    say = np.zeros(3)
    for x0, y0, x1, y1 in kutular:
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        mm = m[y0:y1, x0:x1]
        say += [(kirmizi[y0:y1, x0:x1] & mm).sum(), (mavi[y0:y1, x0:x1] & mm).sum(), mm.sum()]
    k, b, top = say
    return {"kirmizi": round(k / top, 3), "mavi": round(b / top, 3), "koyu": round((top - k - b) / top, 3),
            "murekkep_px": int(top), "kutu": len(kutular)}


def main():
    kayit = json.loads((KLASOR / "sonuclar" / "karo.json").read_text(encoding="utf-8"))["i08"]
    bgr = cv2.imread(str(dosyalar()["i08"]))
    m, kirmizi, mavi = maskeler(bgr)
    ic = np.zeros_like(m)
    ic[60:880, 30:700] = True                       # kağıt (kenardaki kırmızı zemin hariç)
    m, kirmizi, mavi = m & ic, kirmizi & ic, mavi & ic
    kumeler = kumele(tespitler(kayit))
    sayi_kutu = [max(k, key=lambda t: t[0] == sec(k)[0])[1] for k in kumeler]
    harf_kutu = [t["kutu"] for t in kayit["tespitler"] if t["aci"] == "0" and not re.search(r"\d", t["metin"])
                 and len(t["metin"]) >= 3]
    sonuc = {"butun_murekkep": paylar([[0, 0, m.shape[1], m.shape[0]]], m, kirmizi, mavi),
             "sayi_kutulari": paylar(sayi_kutu, m, kirmizi, mavi),
             "harf_kutulari (oda adları)": paylar(harf_kutu, m, kirmizi, mavi)}
    # kırmızı mürekkebin ne kadarı sayı kutularında? (kırmızı = ölçü ise yüksek olmalı)
    ks = np.zeros_like(m)
    for x0, y0, x1, y1 in sayi_kutu:
        ks[int(y0):int(y1), int(x0):int(x1)] = True
    sonuc["kirmizinin_sayi_kutusundaki_payi"] = round(float((kirmizi & ks).sum() / max(1, kirmizi.sum())), 3)
    sonuc["mavinin_sayi_kutusundaki_payi"] = round(float((mavi & ks).sum() / max(1, mavi.sum())), 3)
    for a, v in sonuc.items():
        print(f"{a}: {v}")
    (KLASOR / "sonuclar" / "renk_i08.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
