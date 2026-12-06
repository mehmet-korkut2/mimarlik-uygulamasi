"""Görev 2 ölçümü: kullanıcı doğru köşelere ±1 h gürültüyle tıklarsa oturtma uçları doğru köşeye ne kadar yakın?

Her çizgili doğru duvar için tıklama = doğru uç + daire içinde düzgün gürültü (yarıçap h; 3 tekrar, tohum sabit).
Bütün duvarlar ayrı oturtulur, sonra her uç komşu oturmuş duvarlarla kesiştirilir (pay 1,5 h). Ölçü: uç hatası / h
(≤ 0,5 h oranı, ortanca), tek/çift doğru, çift kalınlık hatası / h. Karşılaştırma: ham tıklama (oturtmasız).
Yanlılık: doğru iskeletler aynı ailedeki yöntemle (iskelet_araci, elle onaylı) oturtuldu → sonuç iyimser olabilir.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_v2.oturt_olc
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np

from deneyler.faz3_prototip.olc import FOTO, REPO, TUM, dogru_iskelet, h_degeri
from mimarlik.faz3.iskelet import Duvar, koyuluk
from mimarlik.faz3.oturt import oturt, uclari_kesistir

KLASOR = Path(__file__).resolve().parent
TEKRAR = 3


def olc(kod: str, rng) -> dict:
    d = dogru_iskelet(kod)
    h, _ = h_degeri(kod)
    harita = koyuluk(cv2.imread(str(REPO / FOTO[kod])))
    ws = [w for w in d.duvarlar if w.cizgi != "yok"]
    ham, otur, tur_ok, k_hata = [], [], 0, []
    for _ in range(TEKRAR):
        tik = {}
        for w in ws:
            r = h * np.sqrt(rng.random(2)); aci = rng.random(2) * 2 * math.pi
            tik[w.id] = [(w.a[0] + r[0] * math.cos(aci[0]), w.a[1] + r[0] * math.sin(aci[0])),
                         (w.b[0] + r[1] * math.cos(aci[1]), w.b[1] + r[1] * math.sin(aci[1]))]
        fit = {w.id: oturt(harita, *tik[w.id], h) for w in ws}
        yeni = {i: Duvar(i, o.a, o.b, o.cizgi) for i, o in fit.items()}
        for w in ws:
            o = fit[w.id]
            a, b = uclari_kesistir(o.a, o.b, [v for i, v in yeni.items() if i != w.id], 1.5 * h)
            for p, q in ((tik[w.id][0], w.a), (tik[w.id][1], w.b)):
                ham.append(math.dist(p, q) / h)
            otur += [math.dist(a, w.a) / h, math.dist(b, w.b) / h]
            tur_ok += o.cizgi == w.cizgi
            if w.cizgi == "cift" and o.cizgi == "cift" and w.kalinlik_px:
                k_hata.append(abs(o.kalinlik_px - w.kalinlik_px) / h)
    n = len(ws) * TEKRAR
    oz = lambda x: {"ort_h": round(float(np.median(x)), 2), "le_05h": round(float(np.mean(np.array(x) <= 0.5)), 2)}  # noqa
    return {"duvar": len(ws), "h": round(h, 1), "ham": oz(ham), "oturt": oz(otur),
            "tur_dogru": round(tur_ok / n, 2), "cift_k_hata_h": round(float(np.median(k_hata)), 2) if k_hata else None}


def main():
    rng = np.random.default_rng(0)
    sonuc = {k: olc(k, rng) for k in TUM}
    print(f"{'kroki':<6}{'duvar':>6}{'ham ort':>9}{'ham≤½h':>8}{'oturt ort':>10}{'oturt≤½h':>10}{'tek/çift':>9}{'k hata':>8}")
    for k, r in sonuc.items():
        print(f"{k:<6}{r['duvar']:>6}{r['ham']['ort_h']:>9}{r['ham']['le_05h']:>8}{r['oturt']['ort_h']:>10}"
              f"{r['oturt']['le_05h']:>10}{r['tur_dogru']:>9}{str(r['cift_k_hata_h']):>8}")
    (KLASOR / "sonuclar" / "oturt.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
