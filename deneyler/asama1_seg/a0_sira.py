"""A0 (tek seferlik): v1 Aşama 1'de çift çizgi eşlemeyi ince çizgi elemesinden ÖNCE yapmak.

ÖNCEDEN YAZILDI (2026-12-06, çalıştırmadan önce commit'lendi). Değişiklik yalnız sıra; hiçbir eşik değişmez
(`mimarlik/faz3/asama1/iskelet_bul.py` aynen; ürün kodu değişmez, deney aynı işlevleri farklı sırayla çağırır).

Gerekçe (analiz, 2026-12-06): ince çizgi elemesi (kalınlık × koyuluk, Otsu) 9 krokide kapsanan duvarı 109'dan 56'ya
indiriyor; en çok çift çizgili / taralı krokilerde (04: 9 → 0, i03: 10 → 1, 05: 16 → 6). Çift duvarın her yüzü tek
başına ince bir çizgi; ölçü çizgisiyle aynı kümeye düşüyor. Çift eşleme önce yapılırsa eşlenen duvarın kalınlığı iki
yüz arasındaki mesafe olur (`cift_eslestir`), puanı büyür ve elemeden kurtulması beklenir. Beklenen risk: ölçü
çizgisi + duvar yüzü yanlış eşlenip "çift duvar" olabilir (yanlış pozitif artabilir).

Bir kez çalıştırılır; sonuca bakılıp tekrar ayarlanmaz. Ölçü: adım adım kapsanan duvar, duvar F1 (v1 ölçütü), oda.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.asama1_seg.a0_sira
"""

import json
from pathlib import Path

import cv2
import numpy as np

import mimarlik.faz3.asama1.iskelet_bul as ib
from deneyler.asama1_seg.olcum import v1_asamalari
from deneyler.faz3_prototip.olc import BASARI_KUMESI, FOTO, REPO, dogru_iskelet, h_degeri
from mimarlik.faz3.iskelet import koyuluk

KLASOR = Path(__file__).resolve().parent


def main():
    sonuc = {}
    print(f"{'kroki':<6}{'doğru':>6} | {'v1: birl→ince→çift→grafik':>26}{'F1':>7}{'oda':>6} | "
          f"{'A0: birl→çift→ince→grafik':>26}{'F1':>7}{'oda':>6}")
    for kod in BASARI_KUMESI + ["07"]:
        bgr = cv2.imread(str(REPO / FOTO[kod]))
        h, sekil = h_degeri(kod)
        d = dogru_iskelet(kod)
        yer = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))["yerler"]
        m = ib.maske(bgr, [y["kutu"] for y in yer], h)
        k = koyuluk(bgr)
        v1 = v1_asamalari(m, k, h, d, sekil, "v1", kod)
        a0 = v1_asamalari(m, k, h, d, sekil, "a0", kod)
        nd = sum(w.cizgi != "yok" for w in d.duvarlar)
        sonuc[kod] = {"dogru_duvar": nd, "v1": v1, "a0": a0}
        kv, ka = v1["kapsanan"], a0["kapsanan"]
        print(f"{kod:<6}{nd:>6} | {kv['birlestirme']:>8}{kv['ince_ele']:>6}{kv['cift']:>6}{kv['grafik']:>6}"
              f"{v1['f1']:>7}{v1['oda']:>6} | {ka['birlestirme']:>8}{ka['cift']:>6}{ka['ince_ele']:>6}{ka['grafik']:>6}"
              f"{a0['f1']:>7}{a0['oda']:>6}", flush=True)
    ort = {s: round(float(np.mean([sonuc[k][s]["f1"] for k in BASARI_KUMESI])), 3) for s in ("v1", "a0")}
    top = {s: sum(sonuc[k][s]["kapsanan"]["grafik"] for k in BASARI_KUMESI) for s in ("v1", "a0")}
    oda = {s: round(float(np.mean([sonuc[k][s]["oda_duyarlilik"] for k in BASARI_KUMESI])), 3) for s in ("v1", "a0")}
    sonuc["_ozet"] = {"ortalama_f1": ort, "kapsanan_grafik_toplam": top,
                      "dogru_toplam": sum(sonuc[k]["dogru_duvar"] for k in BASARI_KUMESI), "oda_duyarlilik": oda}
    print("9 kroki:", sonuc["_ozet"])
    (KLASOR / "sonuclar" / "a0.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=int),
                                                encoding="utf-8")


if __name__ == "__main__":
    main()
