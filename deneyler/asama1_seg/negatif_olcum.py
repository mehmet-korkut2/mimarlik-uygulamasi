"""Adım (a): negatif çizgilerde yanlış pozitif oranı (yalnız sentetik; sürüm 3 etiketleri gerekli).

Test kümesinde ölçü (duvar başına / cephe), uzatma, kâğıt çerçevesi ve arsa çizgileri boyunca (uçlardan %10 içeride,
~3 px aralıkla) noktalar alınır; duvar / açıklık maskesine 3 px'ten yakın noktalar sayılmaz (kesişme ve değme). Oran:
modelin duvar dediği (olasılık ≥ 0,5) nokta payı, çizgi türüne göre. Düşük daha iyi.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.negatif_olcum unet24 unet24_v4
"""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.egit import ESIK, SONUCLAR, tahmin, yukle_model

VERI = Path("dataset/sentetik_v4_10k")


def cizgileri_al(e: dict) -> list[dict]:
    """Etiketteki negatif çizgiler, görüntü koordinatlarında (eski kayıtlarda asıl boyuttan ölçeklenir)."""
    f = 1.0 if e.get("cizgiler_olcekli") or "boyut_asil" not in e else e["boyut"][0] / e["boyut_asil"][0]
    return [{"a": (c["a"][0] * f, c["a"][1] * f), "b": (c["b"][0] * f, c["b"][1] * f), "tur": c["tur"]}
            for c in e.get("olcu_cizgileri", []) + e.get("cerceve_cizgileri", [])]


def cizgi_yanlis_pozitif(p: np.ndarray, maske: np.ndarray, cizgiler: list[dict], pay=3, adim=3.0) -> dict:
    """→ {tür: [duvar denen nokta, toplam nokta]}."""
    yakin = cv2.dilate((maske != 0).astype(np.uint8), np.ones((2 * pay + 1,) * 2, np.uint8)) > 0
    H, W = maske.shape
    out = defaultdict(lambda: [0, 0])
    for c in cizgiler:
        L = math.dist(c["a"], c["b"])
        for t in np.linspace(0.1, 0.9, max(3, int(L * 0.8 / adim))):
            x = int(round(c["a"][0] + (c["b"][0] - c["a"][0]) * t))
            y = int(round(c["a"][1] + (c["b"][1] - c["a"][1]) * t))
            if not (0 <= x < W and 0 <= y < H) or yakin[y, x]:
                continue
            out[c["tur"]][1] += 1
            out[c["tur"]][0] += int(p[y, x] >= ESIK)
    return dict(out)


def main(modeller, veri=VERI, kume="test"):
    ids = veri_seti.kimlikler(veri, kume)
    sonuc = {}
    for ad in modeller:
        m, _ = yukle_model(ad)
        top = defaultdict(lambda: [0, 0])
        ornek_tur = defaultdict(int)
        for kid in ids:
            o = veri_seti.oku(veri, kid)
            c = cizgileri_al(o["etiket"])
            if not c:
                continue
            r = cizgi_yanlis_pozitif(tahmin(m, o["goruntu"]), o["maske"], c)
            for k, (a, b) in r.items():
                top[k][0] += a
                top[k][1] += b
                ornek_tur[k] += 1
        hepsi = [sum(v[0] for v in top.values()), sum(v[1] for v in top.values())]
        sonuc[ad] = {k: {"yanlis_pozitif": round(a / max(1, b), 4), "nokta": b, "ornek": ornek_tur[k]}
                     for k, (a, b) in sorted(top.items())}
        sonuc[ad]["hepsi"] = {"yanlis_pozitif": round(hepsi[0] / max(1, hepsi[1]), 4), "nokta": hepsi[1]}
        print(ad, json.dumps(sonuc[ad], ensure_ascii=False))
        del m
    SONUCLAR.mkdir(exist_ok=True)
    (SONUCLAR / "a3b_negatif_cizgiler.json").write_text(
        json.dumps({"veri": str(veri), "kume": kume, "ornek": len(ids), "sonuc": sonuc}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    return sonuc


if __name__ == "__main__":
    main(sys.argv[1:])
