"""A4 komutları (plan Görev 4–5). Yalnız sentetik seviye veri setleri (`dataset/seviye_*`); gerçek kroki yok.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.calistir kahin --seviye yalin temiz
"""

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.a4.olc import kahin_maske_f1

KOK = veri_seti.KOK
SONUC = Path(__file__).resolve().parents[1] / "sonuclar"
AYARLAR = Path(__file__).resolve().parent / "ayarlar.json"
VARSAYILAN_CIZGI = {"iskelet": "zhang", "dp_h": 0.3, "dal_h": 1.0, "bosluk_h": 0.5, "en_kisa_h": 0.75}


def ozet(sonuclar: list[dict]) -> dict:
    """Görüntü başına sonuçlar → ortalama F1 (ana ölçüt) + toplanmış P/R/F1, ikincil, ince kovalar, YP nedenleri."""
    def topla(anahtar):
        es = sum(r[anahtar]["eslesen"] for r in sonuclar)
        b = sum(r[anahtar]["bulunan"] for r in sonuclar)
        d = sum(r[anahtar]["dogru"] for r in sonuclar)
        p, rr = es / b if b else 0.0, es / d if d else 0.0
        return {"f1_ort": round(float(np.mean([r[anahtar]["f1"] for r in sonuclar])), 4),
                "kesinlik": round(p, 4), "duyarlilik": round(rr, 4),
                "f1_toplam": round(2 * p * rr / (p + rr), 4) if p + rr else 0.0}
    ince = {}
    for k in sonuclar[0]["ince"]:
        d = sum(r["ince"][k]["dogru"] for r in sonuclar)
        b = sum(r["ince"][k]["bulunan"] for r in sonuclar)
        ince[k] = {"dogru": d, "duyarlilik": round(b / d, 4) if d else None}
    yp = {}
    for r in sonuclar:
        for k, v in r["yp_nedeni"].items():
            yp[k] = yp.get(k, 0) + v
    return {"ornek": len(sonuclar), "duvar": topla("duvar"), "duvar_2h": topla("duvar_2h"), "ince": ince,
            "yp_nedeni": dict(sorted(yp.items(), key=lambda x: -x[1]))}


def _kahin_bir(arg):
    d, kid, ayar = arg
    r = kahin_maske_f1(veri_seti.oku(Path(d), kid), ayar)
    r.pop("eslesme")
    r["id"] = kid
    return r


def kahin(seviyeler, kume="dogrulama", ayar=None, surec=8, n=None) -> dict:
    ayar = ayar or VARSAYILAN_CIZGI
    out = {}
    for s in seviyeler:
        d = KOK / f"seviye_{s}"
        ids = veri_seti.kimlikler(d, kume)[:n]
        t0 = time.time()
        with ProcessPoolExecutor(surec) as ex:
            rs = list(ex.map(_kahin_bir, [(str(d), k, ayar) for k in ids], chunksize=4))
        out[s] = {**ozet(rs), "sure_s": round(time.time() - t0, 1), "en_kotu": sorted(
            ((r["duvar"]["f1"], r["id"]) for r in rs))[:5]}
        print(s, json.dumps(out[s], ensure_ascii=False), flush=True)
    return out


def _kaydet(ad, anahtar, deger):
    SONUC.mkdir(exist_ok=True)
    f = SONUC / f"a4_{ad}.json"
    tum = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    tum[anahtar] = deger
    f.write_text(json.dumps(tum, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("komut", choices=["kahin"])
    a.add_argument("--seviye", nargs="+", default=["yalin", "temiz"])
    a.add_argument("--kume", default="dogrulama")
    a.add_argument("--n", type=int)
    a.add_argument("--surec", type=int, default=8)
    g = a.parse_args()
    if g.komut == "kahin":
        r = kahin(g.seviye, g.kume, surec=g.surec, n=g.n)
        for s, v in r.items():
            _kaydet("kahin", f"{s}:{g.kume}", {"ayar": VARSAYILAN_CIZGI, **v})
