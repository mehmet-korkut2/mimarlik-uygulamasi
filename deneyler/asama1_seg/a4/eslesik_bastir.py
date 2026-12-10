"""A4 ölçü sınıfı, BİLGİ İÇİN (ölçüte girmez): v4 ile v6 + `olcu_bastir` (ikincil son işlem) eşli F1 farkı, %95 GA.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.eslesik_bastir
"""
import json

import numpy as np
from concurrent.futures import ProcessPoolExecutor

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.a4 import calistir as c

if __name__ == "__main__":
    ayar = c.ayar_oku()
    out = {}
    with ProcessPoolExecutor(8) as ex:
        for s in ("yalin", "temiz", "el", "kagit", "foto", "gercekci"):
            ids = veri_seti.kimlikler(c.KOK / f"seviye_{s}", "test")
            f0 = np.array([r["duvar"]["f1"] for r in ex.map(c._olc_bir, [("unet24_v4", s, k, ayar) for k in ids], chunksize=4)])
            f1 = np.array([r["duvar"]["f1"] for r in ex.map(c._olc_bir, [("unet24_v6", s, k, {**ayar, "olcu_bastir": True})
                                                                          for k in ids], chunksize=4)])
            d = f1 - f0
            rng = np.random.default_rng(0)
            b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
            out[s] = {"fark": round(float(d.mean()), 4),
                      "ga95": [round(float(np.percentile(b, 2.5)), 4), round(float(np.percentile(b, 97.5)), 4)]}
            print(s, out[s], flush=True)
    with open("deneyler/asama1_seg/sonuclar/a4_v4_v6bastir_eslesik.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
