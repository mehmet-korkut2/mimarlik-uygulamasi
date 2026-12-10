"""A4 komutları (plan Görev 4–5). Yalnız sentetik seviye veri setleri (`dataset/seviye_*`); gerçek kroki yok.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.calistir kahin --seviye yalin temiz
    ... calistir tahmin --model unet24_v4 --seviye yalin temiz --kume dogrulama   # önbellek (GPU)
    ... calistir ayar --model unet24_v4                                           # sıralı arama → ayarlar.json
    ... calistir olc --model unet24_v4 --seviye yalin temiz --kume test

Ayar araması yalnız `dogrulama` kümesinde (yalin + temiz); sıra: tahmin (ön işlem, ölçek, birleştirme) → morfoloji
→ çizgi. Ölçüt: görüntü başına ortalama duvar F1 (ana ölçüt). Seçilen ayar `a4/ayarlar.json` (commit'lenir).
"""

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.a4.olc import duvar_olc, kahin_maske_f1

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
                "f1_toplam": round(2 * p * rr / (p + rr), 4) if p + rr else 0.0,
                "eslesen": es, "bulunan": b, "dogru": d}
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


TEMEL = {"on_isleme": "yok", "uzunlar": [2048], "birlestir": "ort", "acma_h": 0.0, "kapama_h": 0.0,
         "en_kucuk_alan_h2": 0.0, **VARSAYILAN_CIZGI}
IZGARA_TAHMIN = {"on_isleme": ["yok", "aydinlik"],
                 "uzunlar": [[1024], [1536], [2048], [1024, 1536], [1024, 1536, 2048]], "birlestir": ["ort", "max"]}
IZGARA_MORF = {"acma_h": [0.0, 0.1], "kapama_h": [0.0, 0.3, 0.6], "en_kucuk_alan_h2": [0.0, 0.5, 2.0]}
IZGARA_CIZGI = {"iskelet": ["zhang", "lee"], "dp_h": [0.2, 0.4], "dal_h": [0.5, 1.0], "bosluk_h": [0.5, 1.5],
                "en_kisa_h": [0.75, 1.0, 2.0]}
UZUNLAR_HEPSI = (1024, 1536, 2048)


def ayar_yaz(ayar: dict, yol: Path = AYARLAR, ek: dict | None = None) -> None:
    yol.write_text(json.dumps({"ayar": ayar, **(ek or {})}, ensure_ascii=False, indent=1), encoding="utf-8")


def ayar_oku(yol: Path = AYARLAR) -> dict:
    return json.loads(Path(yol).read_text(encoding="utf-8"))["ayar"]


def tahmin_doldur(model_ad, seviyeler, kume, on_islemeler=("yok", "aydinlik"), uzunlar=UZUNLAR_HEPSI):
    """Önbelleği doldur (GPU, tek süreç). Var olanı atlar."""
    import cv2
    from deneyler.asama1_seg.a4.cok_olcek import olcekli, onbellek_yaz, onbellek_yolu
    from deneyler.asama1_seg.a4.morfoloji import on_morfoloji
    from deneyler.asama1_seg.egit import yukle_model
    import torch
    m, _ = yukle_model(model_ad)
    kanallar = [(0, model_ad)] + ([(1, model_ad + "_olcu")] if m.son.out_channels == 2 else [])
    for s in seviyeler:
        d = KOK / f"seviye_{s}"
        ids = veri_seti.kimlikler(d, kume)
        t0 = time.time()
        for i, kid in enumerate(ids):
            eksik = [(o, u) for o in on_islemeler for u in uzunlar
                     if not all(onbellek_yolu(ad, s, o, kid, u).exists() for _, ad in kanallar)]
            if not eksik:
                continue
            g = cv2.imread(str(d / "images" / f"{kid}.jpg"), cv2.IMREAD_COLOR)
            h = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))["h"]
            for o in sorted({o for o, _ in eksik}):
                go = on_morfoloji(g, h, {"on_isleme": o})
                with torch.no_grad():
                    for u in [u for oo, u in eksik if oo == o]:
                        for kn, ad in kanallar:
                            onbellek_yaz(olcekli(m, go, u, kanal=kn), onbellek_yolu(ad, s, o, kid, u))
            if i % 50 == 0:
                print(s, kume, i, len(ids), f"{time.time() - t0:.0f} s", flush=True)


def _olc_bir(arg):
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    from deneyler.asama1_seg.a4.dogru import dogru_iskelet
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    model_ad, s, kid, ayar = arg
    d = KOK / f"seviye_{s}"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    p = onbellek_oku(model_ad, s, ayar["on_isleme"], kid, ayar["uzunlar"], ayar["birlestir"])
    if ayar.get("olcu_bastir"):                           # ikincil (ölçüte girmez): p_ölçü > p_duvar → duvar değil
        from deneyler.asama1_seg.a4.olcu_olc import olcu_bastir
        p = olcu_bastir(p, onbellek_oku(model_ad + "_olcu", s, ayar["on_isleme"], kid, ayar["uzunlar"],
                                        ayar["birlestir"]))
    m = maske_temizle(p, e["h"], ayar)
    b = maske_iskelet(m, e["h"], ayar)
    r = duvar_olc(b, dogru_iskelet(e), e["h"], m.shape, e, olcek=max(ayar["uzunlar"]) / max(m.shape))
    r.pop("eslesme")
    r["id"] = kid
    return r


def degerlendir(model_ad, seviyeler, kume, ayar, surec=8, havuz=None, n=None) -> dict:
    out = {}
    for s in seviyeler:
        ids = veri_seti.kimlikler(KOK / f"seviye_{s}", kume)[:n]
        isler = [(model_ad, s, k, ayar) for k in ids]
        rs = list(havuz.map(_olc_bir, isler, chunksize=4)) if havuz else [_olc_bir(a) for a in isler]
        out[s] = {**ozet(rs), "en_kotu": sorted(((r["duvar"]["f1"], r["id"]) for r in rs))[:5]}
    return out


def _skor(r):
    return float(np.mean([v["duvar"]["f1_ort"] for v in r.values()]))


def ayar_ara(model_ad, seviyeler=("yalin", "temiz"), surec=8, n=100) -> tuple[dict, list]:
    """Sıralı ızgara: her grupta diğerleri sabit, bütün birleşimler; en iyi F1 (dogrulama) seçilir."""
    import itertools
    ayar, gunluk = dict(TEMEL), []
    with ProcessPoolExecutor(surec) as ex:
        for grup, izgara in (("tahmin", IZGARA_TAHMIN), ("morfoloji", IZGARA_MORF), ("cizgi", IZGARA_CIZGI)):
            en = None
            gorulen = set()
            for deg in itertools.product(*izgara.values()):
                a = {**ayar, **dict(zip(izgara, deg))}
                if len(a["uzunlar"]) == 1 and a["birlestir"] == "max":
                    continue                                    # tek ölçekte birleştirme anlamsız
                anahtar = json.dumps(a, sort_keys=True)
                if anahtar in gorulen:
                    continue
                gorulen.add(anahtar)
                t0 = time.time()
                r = degerlendir(model_ad, seviyeler, "dogrulama", a, havuz=ex, n=n)
                sk = _skor(r)
                gunluk.append({"grup": grup, **{k: a[k] for k in izgara}, "f1": round(sk, 4),
                               **{f"f1_{s}": v["duvar"]["f1_ort"] for s, v in r.items()},
                               **{f"f1_2h_{s}": v["duvar_2h"]["f1_ort"] for s, v in r.items()}})
                print(grup, {k: a[k] for k in izgara}, round(sk, 4), f"{time.time() - t0:.0f} s", flush=True)
                if en is None or sk > en[0] + 1e-9:
                    en = (sk, a)
            ayar = en[1]
    return ayar, gunluk


def _kaydet(ad, anahtar, deger):
    SONUC.mkdir(exist_ok=True)
    f = SONUC / f"a4_{ad}.json"
    tum = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    tum[anahtar] = deger
    f.write_text(json.dumps(tum, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("komut", choices=["kahin", "tahmin", "ayar", "olc", "olcu"])
    a.add_argument("--bastir", action="store_true", help="olc: ikincil, p_ölçü > p_duvar pikselde duvar yok")
    a.add_argument("--model", default="unet24_v4")
    a.add_argument("--seviye", nargs="+", default=["yalin", "temiz"])
    a.add_argument("--kume", default="dogrulama")
    a.add_argument("--n", type=int)
    a.add_argument("--surec", type=int, default=8)
    a.add_argument("--secili", action="store_true", help="tahmin: yalnız ayarlar.json'daki ön işlem ve ölçekler")
    g = a.parse_args()
    if g.komut == "kahin":
        r = kahin(g.seviye, g.kume, surec=g.surec, n=g.n)
        for s, v in r.items():
            _kaydet("kahin", f"{s}:{g.kume}", {"ayar": VARSAYILAN_CIZGI, **v})
    elif g.komut == "tahmin":
        if g.secili:
            sa = ayar_oku()
            tahmin_doldur(g.model, g.seviye, g.kume, (sa["on_isleme"],), tuple(sa["uzunlar"]))
        else:
            tahmin_doldur(g.model, g.seviye, g.kume)
    elif g.komut == "ayar":
        ayar, gunluk = ayar_ara(g.model, tuple(g.seviye), g.surec, g.n or 100)
        ayar_yaz(ayar, AYARLAR, {"model": g.model, "kume": "dogrulama", "plan": g.n or 100, "seviyeler": g.seviye})
        _kaydet("ayar_gunlugu", g.model, gunluk)
        print("seçilen", ayar)
    elif g.komut == "olcu":
        from deneyler.asama1_seg.a4.olcu_olc import olcu_olc
        ayar = ayar_oku()
        for s, v in olcu_olc(g.model, g.seviye, g.kume, ayar, g.surec).items():
            _kaydet(f"olcu_{g.model}", f"{s}:{g.kume}", {"ayar": ayar, **v})
    elif g.komut == "olc":
        ayar = {**ayar_oku(), **({"olcu_bastir": True} if g.bastir else {})}
        with ProcessPoolExecutor(g.surec) as ex:
            r = degerlendir(g.model, g.seviye, g.kume, ayar, havuz=ex, n=g.n)
        for s, v in r.items():
            _kaydet(f"olc_{g.model}", f"{s}:{g.kume}" + (":bastir" if g.bastir else ""), {"ayar": ayar, **v})
            print(s, json.dumps(v, ensure_ascii=False), flush=True)
