"""A4 (plan Görev 6 Step 3): morfoloji adımlarının ölçü çizgisi kaynaklı sahte duvarlara etkisi ve aynı anda kaç
gerçek duvarı kaybettirdiği. Seçilen ayardan (`a4/ayarlar.json`) başlanır, her seferinde TEK adım değiştirilir;
ayar seçilmez (yalnız rapor). Test kümesi, önbellekteki olasılıklar (yeniden tahmin yok).

Ölçü YP = yp_nedeni ∈ {duvar_olcu, cephe_olcu, uzatma}; gerçek duvar = eşleşen doğru duvar sayısı (azalması kayıp).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.morf_etki unet24_v4 gercekci temiz
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

from deneyler.asama1_seg.a4.calistir import _kaydet, ayar_oku, degerlendir

OLCU = ("duvar_olcu", "cephe_olcu", "uzatma")
DEGISKENLER = {"acma_h": [0.0, 0.1, 0.2], "kapama_h": [0.0, 0.3, 0.6], "en_kucuk_alan_h2": [0.0, 0.5, 2.0, 5.0],
               "en_kisa_h": [0.75, 1.0, 2.0, 3.0]}


def ozetle(v: dict) -> dict:
    return {"f1": v["duvar"]["f1_ort"], "olcu_yp": sum(v["yp_nedeni"].get(k, 0) for k in OLCU),
            "yp": sum(v["yp_nedeni"].values()), "eslesen": v["duvar"]["eslesen"], "dogru": v["duvar"]["dogru"]}


def calistir(model_ad: str, seviyeler) -> dict:
    temel = ayar_oku()
    out = {}
    with ProcessPoolExecutor(8) as ex:
        out["temel"] = {s: ozetle(v) for s, v in degerlendir(model_ad, seviyeler, "test", temel, havuz=ex).items()}
        print("temel", temel, out["temel"], flush=True)
        for k, degerler in DEGISKENLER.items():
            for d in degerler:
                if d == temel[k]:
                    continue
                r = degerlendir(model_ad, seviyeler, "test", {**temel, k: d}, havuz=ex)
                out[f"{k}={d}"] = {s: ozetle(v) for s, v in r.items()}
                print(k, d, out[f"{k}={d}"], flush=True)
    return {"temel_ayar": temel, "sonuc": out}


if __name__ == "__main__":
    model = sys.argv[1]
    r = calistir(model, sys.argv[2:] or ["gercekci", "temiz"])
    _kaydet("morf_etki", model, r)
    print(json.dumps(r, ensure_ascii=False)[:2000])
