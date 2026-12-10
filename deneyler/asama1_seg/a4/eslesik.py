"""A4 Aşama 3: v5 − v4 görüntü başına eşli duvar F1 farkı, bootstrap %95 GA (test, Aşama 2 ayarı).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.eslesik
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
            f = {m: np.array([r["duvar"]["f1"] for r in ex.map(c._olc_bir, [(m, s, k, ayar) for k in ids], chunksize=4)])
                 for m in ("unet24_v4", "unet24_v5")}
            d = f["unet24_v5"] - f["unet24_v4"]
            rng = np.random.default_rng(0)
            b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
            out[s] = {"fark": round(float(d.mean()), 4),
                      "ga95": [round(float(np.percentile(b, 2.5)), 4), round(float(np.percentile(b, 97.5)), 4)],
                      "v5_iyi": int((d > 0.01).sum()), "v5_kotu": int((d < -0.01).sum()), "n": len(d)}
            print(s, out[s], flush=True)
    with open("deneyler/asama1_seg/sonuclar/a4_v4_v5_eslesik.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
