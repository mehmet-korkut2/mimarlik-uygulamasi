"""RAPOR 6: temizlik eşiklerinin YALNIZ sentetik doğrulamada seçimi (seviye_gercekci + seviye_el, dogrulama 300 + 300).
Geliştirme krokilerinde arama yok. Sayı kutuları sentetik etiketten (ideal okuyucu; iyimser).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.uctan_uca.temizlik_ara [n]
"""

import itertools
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from deneyler.uctan_uca import temizlik as T
from mimarlik.faz3.iskelet import Iskelet

AYAR = Path(__file__).resolve().parent / "temizlik.json"
SONUC = Path(__file__).resolve().parent / "sonuclar" / "temizlik_arama.json"
SEVIYELER = ("gercekci", "el")
IZ_5A = [{"S": s, "D": d, "K": k} for s, d, k in itertools.product((1.5, 3.0), (4.0, 8.0), (2.0, 4.0))]
IZ_5B = [{"M": m} for m in (0.5, 1.0, 2.0)]
IZ_5C = [{"N": n, "G": g} for n, g in itertools.product((2, 3, 4), (0.25, 0.4))]
IZ_5D = [{"C": c} for c in (0.4, 0.5, 0.6, 0.7)]
ZARAR, GERCEK_PAY = 0.001, 0.01          # F1 en çok 0,001 düşebilir; silinen gerçek ≤ eşleşenlerin %1'i
KAPI_KESINLIK, PENCERE_KESINLIK = 0.95, 0.90


def _cikar(B: Iskelet, sil) -> Iskelet:
    s = set(sil)
    return Iskelet(B.kroki, [w for w in B.duvarlar if w.id not in s])


def _bir(arg):
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, birlesik_iskelet
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    from deneyler.asama1_seg.a4.dogru import dogru_iskelet
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    from deneyler.asama1_seg.a4.olc import _cizgili, _f1
    from deneyler.uctan_uca.asama1 import aciklik_adaylari
    from deneyler.uctan_uca.turler import ortu
    s, kid = arg
    a, b = ayar_oku(), ayar_oku_b()
    d = veri_seti.KOK / f"seviye_{s}"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    h = e["h"]
    m = maske_temizle(onbellek_oku("unet24_v4", s, a["on_isleme"], kid, a["uzunlar"], a["birlestir"]), h, a)
    B = _cizgili(birlesik_iskelet(m, h, a, b))
    D = _cizgili(dogru_iskelet(e))
    ink = T.murekkep(cv2.imread(str(d / "images" / f"{kid}.jpg"), cv2.IMREAD_GRAYSCALE), h)
    r0, es = _f1(B, D, h)
    gercek = set(es.values())
    kutular = [x["kutu"] for x in e["sayilar"]]
    out = {"f1": r0["f1"], "eslesen": len(gercek)}
    out["5a"] = {}
    for P in IZ_5A:
        sil = T.olcu_cizgileri(B, kutular, ink, h, P)
        out["5a"][json.dumps(P)] = (_f1(_cikar(B, sil), D, h)[0]["f1"], len(sil), len(set(sil) & gercek))
    out["5b"] = {}
    for P in IZ_5B:
        sil, sor = T.zarf(B, m, h, P)
        out["5b"][json.dumps(P)] = (_f1(_cikar(B, sil), D, h)[0]["f1"], len(sil), len(set(sil) & gercek), len(sor),
                                    len(set(sor) & gercek))
    kesik = []
    if e["parametreler"]["negatif"].get("arsa_kesikli"):
        kesik = [(tuple(c["a"]), tuple(c["b"])) for c in e["cerceve_cizgileri"] if c["tur"] == "arsa"]
    poz = {w.id for w in B.duvarlar if w.id not in gercek and any(ortu(w, k, h, 0.5) >= 0.5 for k in kesik)}
    out["5c"] = {}
    for P in IZ_5C:
        sor = set(T.kesikli(B, ink, h, P))
        out["5c"][json.dumps(P)] = (len(sor & poz), len(poz), len(sor & gercek), len(gercek), len(sor))
    # 5d: açıklık adayları doğru açıklıklarla (orta nokta ≤ 1 h, açı ≤ 10°)
    A = aciklik_adaylari(B, h)
    sayilar = [(x["metin"], x["kutu"]) for x in e["sayilar"]]
    dogru_ac = [(o["tur"], tuple(o["a"]), tuple(o["b"])) for o in e["acikliklar"]]
    adaylar = []
    for o in A.acikliklar:
        mm = ((o.a[0] + o.b[0]) / 2, (o.a[1] + o.b[1]) / 2)
        tur = None
        for t, p, q in dogru_ac:
            if T._parca_uzakligi(mm, p, q) <= h and T._af(T._aci(p, q), T._aci(o.a, o.b)) <= 10:
                tur = t
                break
        adaylar.append((tuple(o.a), tuple(o.b), tur))
    out["5d"] = {}
    for P in IZ_5D:
        out["5d"][json.dumps(P)] = [(tur, T.kapi_pencere(p, q, ink, h, P, sayilar)) for p, q, tur in adaylar]
    xs, xq = T.x_isaretli(B, ink, h)
    out["x"] = (len(xs), len(set(xs) & gercek), len(xq), len(set(xq) & gercek))
    return out


def sec(R: list) -> dict:
    n_es = sum(r["eslesen"] for r in R)
    f1_0 = float(np.mean([r["f1"] for r in R]))
    S = {"f1_taban": round(f1_0, 4), "eslesen": n_es}

    def ozet(k, P):
        X = [r[k][json.dumps(P)] for r in R]
        return float(np.mean([x[0] for x in X])), sum(x[1] for x in X), sum(x[2] for x in X)

    for k, iz in (("5a", IZ_5A), ("5b", IZ_5B)):
        tab = {json.dumps(P): ozet(k, P) for P in iz}
        uygun = [P for P in iz if tab[json.dumps(P)][0] >= f1_0 - ZARAR and tab[json.dumps(P)][2] <= GERCEK_PAY * n_es]
        sec_ = None
        if uygun:
            en = max(tab[json.dumps(P)][0] for P in uygun)
            sec_ = min([P for P in uygun if tab[json.dumps(P)][0] >= en - 1e-4], key=lambda P: tab[json.dumps(P)][1])
        S[k] = {"secilen": sec_, "tablo": {a: [round(v[0], 4), v[1], v[2]] for a, v in tab.items()}}
    tab = {}
    for P in IZ_5C:
        X = [r["5c"][json.dumps(P)] for r in R]
        tp, poz, fp, neg, sor = (sum(x[i] for x in X) for i in range(5))
        tab[json.dumps(P)] = (tp / poz if poz else 0.0) - (fp / neg if neg else 0.0), tp, poz, fp, neg, sor
    en = max(v[0] for v in tab.values())
    secc = min([P for P in IZ_5C if tab[json.dumps(P)][0] >= en - 1e-4], key=lambda P: tab[json.dumps(P)][5])
    S["5c"] = {"secilen": secc, "tablo": {a: [round(v[0], 4), *v[1:]] for a, v in tab.items()}}
    tab = {}
    for P in IZ_5D:
        X = [x for r in R for x in r["5d"][json.dumps(P)]]
        kapi = [t for t, k in X if k == "kapi"]
        pen = [t for t, k in X if k == "pencere"]
        tab[json.dumps(P)] = {"aday": len(X), "dogru_kapi": sum(t == "kapi" for t, _ in X),
                              "dogru_pencere": sum(t == "pencere" for t, _ in X),
                              "emin_kapi": len(kapi), "emin_kapi_dogru": sum(t == "kapi" for t in kapi),
                              "emin_pencere": len(pen), "emin_pencere_dogru": sum(t == "pencere" for t in pen),
                              "soru": sum(k is None for _, k in X)}
    uygun = [P for P in IZ_5D if tab[json.dumps(P)]["emin_kapi"] and
             tab[json.dumps(P)]["emin_kapi_dogru"] / tab[json.dumps(P)]["emin_kapi"] >= KAPI_KESINLIK]
    secd = max(uygun, key=lambda P: (tab[json.dumps(P)]["emin_kapi_dogru"], P["C"])) if uygun else None
    t = tab[json.dumps(secd or IZ_5D[-1])]
    pencere = bool(t["emin_pencere"]) and t["emin_pencere_dogru"] / t["emin_pencere"] >= PENCERE_KESINLIK
    S["5d"] = {"secilen": secd, "pencere_kurali": pencere, "tablo": tab,
               "x": [sum(r["x"][i] for r in R) for i in range(4)]}
    return S


def ara(n: int | None = None, surec: int = 4) -> dict:
    from deneyler.asama1_seg import veri_seti
    R = []
    with ProcessPoolExecutor(surec) as ex:
        for s in SEVIYELER:
            t0 = time.time()
            ids = veri_seti.kimlikler(veri_seti.KOK / f"seviye_{s}", "dogrulama")[:n]
            R += list(ex.map(_bir, [(s, k) for k in ids], chunksize=2))
            print(s, len(ids), f"{time.time() - t0:.0f} s", flush=True)
    S = sec(R)
    print(json.dumps({k: (v["secilen"] if isinstance(v, dict) and "secilen" in v else v) for k, v in S.items()},
                     ensure_ascii=False), flush=True)
    if n is None:
        SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
        AYAR.write_text(json.dumps({"aciklama": "RAPOR 6: sentetik doğrulamada seçilen temizlik eşikleri; geliştirme "
                                    "ölçümünden ÖNCE commit.", "5a": S["5a"]["secilen"], "5b": S["5b"]["secilen"],
                                    "5c": S["5c"]["secilen"], "5d": S["5d"]["secilen"],
                                    "5d_pencere": S["5d"]["pencere_kurali"]}, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    return S


if __name__ == "__main__":
    ara(int(sys.argv[1]) if len(sys.argv) > 1 else None)
