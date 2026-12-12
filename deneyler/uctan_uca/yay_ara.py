"""RAPOR 6.3 a: kapı yayı kuralının sentetik doğrulamada AYRI tanısı (seviye_gercekci + seviye_el, dogrulama 300 + 300).

Önceden yazılan ölçüt (6): kapı kesinliği ≥ 0,95 olan ayarlardan en çok doğru kapı. Izgara 6.1'deki C ∈ {0,4 … 0,7}
ve uzatma C ∈ {0,8; 0,9}. Seviye başına ve yanlış emin kapıların dökümü. Geçerse `temizlik.json` "5d" o C olur.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.uctan_uca.yay_ara [n]
"""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2

from deneyler.uctan_uca import temizlik as T
from deneyler.uctan_uca.temizlik_ara import AYAR, KAPI_KESINLIK, PENCERE_KESINLIK, SEVIYELER

SONUC = Path(__file__).resolve().parent / "sonuclar" / "yay_arama.json"
IZ_ANA = [0.4, 0.5, 0.6, 0.7]
IZ_UZATMA = [0.8, 0.9]


def _bir(arg):
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, birlesik_iskelet
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    from deneyler.asama1_seg.a4.olc import _cizgili
    from deneyler.uctan_uca.asama1 import aciklik_adaylari
    s, kid = arg
    a, b = ayar_oku(), ayar_oku_b()
    d = veri_seti.KOK / f"seviye_{s}"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    h = e["h"]
    m = maske_temizle(onbellek_oku("unet24_v4", s, a["on_isleme"], kid, a["uzunlar"], a["birlestir"]), h, a)
    B = _cizgili(birlesik_iskelet(m, h, a, b))
    ink = T.murekkep(cv2.imread(str(d / "images" / f"{kid}.jpg"), cv2.IMREAD_GRAYSCALE), h)
    A = aciklik_adaylari(B, h)                                 # 6.1 ile aynı aday ve eşleşme tanımı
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
    yay, tam = {}, {}
    for c in IZ_ANA + IZ_UZATMA:
        tam[str(c)] = [(tur, T.kapi_pencere(p, q, ink, h, {"C": c}, sayilar)) for p, q, tur in adaylar]
        yay[str(c)] = [(tur, k if k == "kapi" else None) for tur, k in tam[str(c)]]   # yalnız yay kuralı
    return {"seviye": s, "yay": yay, "tam": tam}


def pencere_sec(R: list, c: float) -> dict:
    """6.3 a-ek: seçilen C'de pencere kesinliği (6.1'deki kural: < 0,90 → kapalı)."""
    X = [x for r in R for x in r["tam"][str(c)]]
    pen = [t for t, k in X if k == "pencere"]
    dogru = sum(t == "pencere" for t in pen)
    return {"C": c, "emin_pencere": len(pen), "emin_pencere_dogru": dogru,
            "kesinlik": round(dogru / len(pen), 4) if pen else None,
            "acik": bool(pen) and dogru / len(pen) >= PENCERE_KESINLIK}


def _tablo(X: list) -> dict:
    kapi = [t for t, k in X if k == "kapi"]
    yanlis = {}
    for t in kapi:
        if t != "kapi":
            ad = "aciklik_degil" if t is None else t
            yanlis[ad] = yanlis.get(ad, 0) + 1
    return {"aday": len(X), "dogru_kapi": sum(t == "kapi" for t, _ in X), "emin_kapi": len(kapi),
            "emin_kapi_dogru": sum(t == "kapi" for t in kapi),
            "kesinlik": round(sum(t == "kapi" for t in kapi) / len(kapi), 4) if kapi else None, "yanlis": yanlis}


def yay_sec(R: list) -> dict:
    iz = IZ_ANA + IZ_UZATMA
    tab = {str(c): _tablo([x for r in R for x in r["yay"][str(c)]]) for c in iz}
    uygun = [c for c in iz if tab[str(c)]["emin_kapi"] and
             tab[str(c)]["emin_kapi_dogru"] / tab[str(c)]["emin_kapi"] >= KAPI_KESINLIK]
    sec = max(uygun, key=lambda c: (tab[str(c)]["emin_kapi_dogru"], c)) if uygun else None
    seviye = {s: {str(c): _tablo([x for r in R if r["seviye"] == s for x in r["yay"][str(c)]]) for c in iz}
              for s in sorted({r["seviye"] for r in R})}
    return {"secilen": sec, "uzatmayla": sec in IZ_UZATMA, "olcut": f"kesinlik ≥ {KAPI_KESINLIK}",
            "tablo": tab, "seviye": seviye}


def ara(n: int | None = None, surec: int = 4) -> dict:
    from deneyler.asama1_seg import veri_seti
    R = []
    with ProcessPoolExecutor(surec) as ex:
        for s in SEVIYELER:
            t0 = time.time()
            ids = veri_seti.kimlikler(veri_seti.KOK / f"seviye_{s}", "dogrulama")[:n]
            R += list(ex.map(_bir, [(s, k) for k in ids], chunksize=2))
            print(s, len(ids), f"{time.time() - t0:.0f} s", flush=True)
    S = yay_sec(R)
    S["pencere"] = pencere_sec(R, S["secilen"] if S["secilen"] is not None else IZ_ANA[-1])
    print(json.dumps({"secilen": S["secilen"], "uzatmayla": S["uzatmayla"], "pencere": S["pencere"],
                      "kesinlik": {c: v["kesinlik"] for c, v in S["tablo"].items()}}, ensure_ascii=False), flush=True)
    if n is None:
        SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
        if S["secilen"] is not None:                           # kullanıcı kararı 5a: ölçütü geçerse aç
            ayar = json.loads(AYAR.read_text(encoding="utf-8"))
            ayar["5d"] = {"C": S["secilen"]}
            ayar["5d_pencere"] = S["pencere"]["acik"]
            ayar["5d_not"] = "RAPOR 6.3 a: yay kuralı ayrı tanıda ölçütü geçti" + (
                " (ızgara uzatmasıyla)" if S["uzatmayla"] else "")
            AYAR.write_text(json.dumps(ayar, ensure_ascii=False, indent=1), encoding="utf-8")
    return S


if __name__ == "__main__":
    ara(int(sys.argv[1]) if len(sys.argv) > 1 else None)
