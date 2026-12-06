"""Görev 6–7: Aşama 1'in (iskelet_bul) doğru iskelete göre ölçümü + üst üste görsel (gorseller/asama1_<kod>.png,
depoya girmez). AYAR KURALI: eşikler bu sonuca bakılarak değiştirilmez; değiştirilirse rapora yazılır.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_prototip.asama1_olc
"""

import json
import sys
import time

import cv2
import numpy as np

from deneyler.faz3_prototip.olc import BASARI_KUMESI, FOTO, KLASOR, REPO, TUM, asama1_olc, dogru_iskelet, h_degeri
from mimarlik.faz3.asama1.iskelet_bul import iskelet_bul
from mimarlik.faz3.iskelet import iskelet_yaz


def kutular(kod):
    d = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))
    return [y["kutu"] for y in d["yerler"]]


def gorsel(kod, bgr, dogru, bulunan):
    img = cv2.addWeighted(bgr, 0.5, np.full_like(bgr, 255), 0.5, 0)
    k = max(2, int(max(bgr.shape[:2]) / 600))
    for w in dogru.duvarlar:
        if w.cizgi != "yok":
            cv2.line(img, tuple(map(int, w.a)), tuple(map(int, w.b)), (178, 114, 0), k + 2, cv2.LINE_AA)
    for w in bulunan.duvarlar:
        renk = (0, 159, 230) if w.cizgi != "yok" else (167, 121, 204)
        cv2.line(img, tuple(map(int, w.a)), tuple(map(int, w.b)), renk, k, cv2.LINE_AA)
    cv2.imwrite(str(KLASOR / "gorseller" / f"asama1_{kod}.png"), img)


def calistir(kod):
    bgr = cv2.imread(str(REPO / FOTO[kod]))
    h, sekil = h_degeri(kod)
    t0 = time.perf_counter()
    isk = iskelet_bul(bgr, kutular(kod), h, kod)
    s = round(time.perf_counter() - t0, 1)
    d = dogru_iskelet(kod)
    r = asama1_olc(isk, d, h, sekil)
    iskelet_yaz(isk, REPO / "output" / "faz3" / f"{kod}_asama1.json")
    gorsel(kod, bgr, d, isk)
    return {k: r[k] for k in ("duvar", "aciklik", "oda", "ortak_duvar", "eslesme", "oda_eslesme")} | {"sure_s": s}


def main(argv):
    kodlar = argv or TUM
    sonuc = {}
    print(f"{'kroki':<6}{'duvar P/R/F1':>18}{'açıklık R':>10}{'oda P/R':>12}{'ortak':>8}{'süre':>6}")
    for kod in kodlar:
        r = calistir(kod)
        sonuc[kod] = r
        d, a, o = r["duvar"], r["aciklik"], r["oda"]
        print(f"{kod:<6}{d['kesinlik']:>6.2f}/{d['duyarlilik']:.2f}/{d['f1']:.2f}{a['duyarlilik']:>10.2f}"
              f"{o['kesinlik']:>6.2f}/{o['duyarlilik']:.2f}{r['ortak_duvar']['dogru']:>5}/{r['ortak_duvar']['toplam']:<3}"
              f"{r['sure_s']:>6}", flush=True)
    bk = [sonuc[k] for k in BASARI_KUMESI if k in sonuc]
    if bk:
        ort = lambda f: round(float(np.mean([f(r) for r in bk])), 3)  # noqa: E731
        ozet = {"duvar_f1": ort(lambda r: r["duvar"]["f1"]), "oda_duyarlilik": ort(lambda r: r["oda"]["duyarlilik"]),
                "oda_duyarlilik_05_alti": sum(r["oda"]["duyarlilik"] < 0.5 for r in bk)}
        zayif = ozet["duvar_f1"] < 0.80 or ozet["oda_duyarlilik"] < 0.70 or ozet["oda_duyarlilik_05_alti"] >= 3
        ozet["zayif"] = zayif
        print("başarı kümesi:", ozet)
        sonuc["_ozet"] = ozet
    (KLASOR / "sonuclar" / "asama1.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
