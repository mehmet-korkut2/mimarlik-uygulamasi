"""A4 eşli zorluk seviyesi veri setleri: `dataset/seviye_<seviye>/` (veri seti yapısı `veri_seti.py`).

Her seviyede AYNI plan tohumları (plan 0'dan başlayarak ilk N `dogrulama` ve ilk N `test` kümesi planı; eğitim kümesi
planları yok) ve aynı görünüm tohumu (0): bir planın 6 seviyesi aynı doğru cevabı paylaşır (`sentetik/seviye.py`).
Kayıt uzun kenar 2048 (çok ölçekli tahmin gerçek ayrıntıyı görsün).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.seviye_veri --hepsi
    ... -m deneyler.asama1_seg.seviye_veri temiz --plan 300
"""

import argparse
import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from deneyler.asama1_seg.sentetik.seviye import SEVIYELER
from deneyler.asama1_seg.veri_seti import KOK, _bir, istatistik, klasor_hazirla, kume


def planlar(plan_sayisi_kume: int) -> list[int]:
    """İlk N dogrulama + ilk N test planı (plan tohumu sırasıyla)."""
    out, say, p = [], {"dogrulama": 0, "test": 0}, 0
    while min(say.values()) < plan_sayisi_kume:
        k = kume(p)
        if k in say and say[k] < plan_sayisi_kume:
            out.append(p)
            say[k] += 1
        p += 1
    return out


def seviye_veri_uret(seviye: str, plan_sayisi_kume: int = 300, uzun_kenar: int = 2048, surec: int = 10,
                     kok: Path = KOK) -> Path:
    if seviye not in SEVIYELER:
        raise ValueError(f"bilinmeyen seviye: {seviye}")
    d = klasor_hazirla(f"seviye_{seviye}", kok)
    isler = [(p, 0, str(d), uzun_kenar, seviye) for p in planlar(plan_sayisi_kume)]
    t0 = time.time()
    if surec > 1:
        with ProcessPoolExecutor(surec) as ex:
            satirlar = list(ex.map(_bir, isler, chunksize=4))
    else:
        satirlar = [_bir(a) for a in isler]
    with (d / "bolunme.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["id", "plan_tohumu", "kume"])
        w.writeheader()
        for s in satirlar:
            w.writerow({k: s[k] for k in ("id", "plan_tohumu", "kume")})
    ist = {"seviye": seviye, **SEVIYELER[seviye], **istatistik(satirlar, time.time() - t0)}
    (d / "istatistik.json").write_text(json.dumps(ist, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("seviye", nargs="?")
    a.add_argument("--hepsi", action="store_true")
    a.add_argument("--plan", type=int, default=300, help="küme başına plan (dogrulama ve test)")
    a.add_argument("--uzun-kenar", type=int, default=2048)
    a.add_argument("--surec", type=int, default=10)
    g = a.parse_args()
    for s in (SEVIYELER if g.hepsi else [g.seviye]):
        t = time.time()
        print(s, seviye_veri_uret(s, g.plan, g.uzun_kenar, g.surec), f"{time.time() - t:.0f} s", flush=True)
