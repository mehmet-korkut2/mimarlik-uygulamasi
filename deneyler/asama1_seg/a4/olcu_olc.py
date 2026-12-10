"""A4 ölçü sınıfı: ölçü kanalının kendi başarısı ve gerçek duvarların "ölçü" sanılması (ölçüte girmez, rapor için).

- `olcu_piksel`: ölçü kanalı piksel TP / FP / FN (tahmin `p_ölçü ≥ 0,5`, doğru maske sınıfı 5) + duvar pikselinin
  (sınıf 1) kaçında `p_ölçü ≥ 0,5`.
- `parca_olcu_sanilan`: doğru duvar parçasının (`dogru_iskelet`) G şeridindeki piksellerin yarısından fazlasında
  `p_ölçü ≥ 0,5` ise o parça "ölçü sanılmış".
- `olcu_bastir`: ikincil son işlem; `p_ölçü > p_duvar` olan pikselde duvar olasılığı 0.

Doğru ölçü maskesi `dataset/seviye_<s>/masks_olcu/<id>.png` (`seviye_veri --olcu-maske`; görüntü Aşama 1 ile aynı).
"""

import json
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.sentetik.maske import _doldur, _serit, tek_genislik

ESIK = 0.5


def olcu_piksel(m: np.ndarray, p_o: np.ndarray, esik: float = ESIK) -> dict:
    t, y, d = p_o >= esik, m == 5, m == 1
    return {"tp": int((t & y).sum()), "fp": int((t & ~y).sum()), "fn": int((~t & y).sum()),
            "duvar_piksel": int(d.sum()), "duvar_olcu_sanilan": int((t & d).sum())}


def parca_olcu_sanilan(isk, p_o: np.ndarray, h: float, esik: float = ESIK) -> tuple[int, int]:
    G = tek_genislik(h)
    n = top = 0
    for w in isk.duvarlar:
        if getattr(w, "cizgi", "tek") == "yok":
            continue
        b = np.zeros(p_o.shape, np.uint8)
        _doldur(b, _serit(w.a, w.b, G / 2, 0.0), 1)
        if not b.any():
            continue
        top += 1
        n += float((p_o[b == 1] >= esik).mean()) > 0.5
    return n, top


def olcu_bastir(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    return np.where(q > p, 0.0, p).astype(np.float32)


def _bir(arg):
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    from deneyler.asama1_seg.a4.dogru import dogru_iskelet
    model_ad, s, kid, ayar = arg
    d = veri_seti.KOK / f"seviye_{s}"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    m = cv2.imread(str(d / "masks_olcu" / f"{kid}.png"), cv2.IMREAD_UNCHANGED)
    q = onbellek_oku(model_ad + "_olcu", s, ayar["on_isleme"], kid, ayar["uzunlar"], ayar["birlestir"])
    r = olcu_piksel(m, q)
    r["parca_sanilan"], r["parca"] = parca_olcu_sanilan(dogru_iskelet(e), q, e["h"])
    return r


def olcu_olc(model_ad: str, seviyeler, kume: str, ayar: dict, surec: int = 8) -> dict:
    out = {}
    with ProcessPoolExecutor(surec) as ex:
        for s in seviyeler:
            ids = veri_seti.kimlikler(veri_seti.KOK / f"seviye_{s}", kume)
            rs = list(ex.map(_bir, [(model_ad, s, k, ayar) for k in ids], chunksize=4))
            t = {k: sum(r[k] for r in rs) for k in rs[0]}
            tp, fp, fn = t["tp"], t["fp"], t["fn"]
            out[s] = {"ornek": len(rs), "olcu_iou": round(tp / max(1, tp + fp + fn), 4),
                      "olcu_f1": round(2 * tp / max(1, 2 * tp + fp + fn), 4),
                      "olcu_kesinlik": round(tp / max(1, tp + fp), 4), "olcu_duyarlilik": round(tp / max(1, tp + fn), 4),
                      "olcu_piksel": tp + fn,
                      "duvar_piksel_olcu_orani": round(t["duvar_olcu_sanilan"] / max(1, t["duvar_piksel"]), 4),
                      "duvar_parca_olcu_orani": round(t["parca_sanilan"] / max(1, t["parca"]), 4),
                      "duvar_parca_olcu": [t["parca_sanilan"], t["parca"]]}
            print(s, out[s], flush=True)
    return out
