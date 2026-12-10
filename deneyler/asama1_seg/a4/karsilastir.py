"""A4 Aşama 3: iki modelin ölçümlerini (`sonuclar/a4_olc_<model>.json`, test) yan yana markdown tablo olarak yazar.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.karsilastir unet24_v4 unet24_v5

Sahte duvar (eşleşmeyen bulunan duvar) türleri `olc.yp_nedeni`nden gruplanır:
ölçü çizgisi = duvar_olcu + cephe_olcu + uzatma; çerçeve = kagit_cercevesi + kenar; yazı = yazi; diğer = arsa + diger.
"""

import json
import sys
from pathlib import Path

SONUC = Path(__file__).resolve().parents[1] / "sonuclar"
SEVIYELER = ("yalin", "temiz", "el", "kagit", "foto", "gercekci")
GRUPLAR = {"ölçü çizgisi": ("duvar_olcu", "cephe_olcu", "uzatma"), "çerçeve": ("kagit_cercevesi", "kenar"),
           "yazı": ("yazi",), "diğer": ("arsa", "diger")}


def _f(x):
    return f"{x:.3f}".replace(".", ",")


def tablolar(m1: str, m2: str, kume: str = "test") -> str:
    r = {m: json.loads((SONUC / f"a4_olc_{m}.json").read_text(encoding="utf-8")) for m in (m1, m2)}
    sat = ["| Seviye | Model | Ana F1 | Kesinlik | Duyarlılık | duvar_2h F1 |", "|---|---|---|---|---|---|"]
    for s in SEVIYELER:
        for m in (m1, m2):
            v = r[m].get(f"{s}:{kume}")
            if v:
                d = v["duvar"]
                sat.append(f"| {s} | {m} | {_f(d['f1_ort'])} | {_f(d['kesinlik'])} | {_f(d['duyarlilik'])} | "
                           f"{_f(v['duvar_2h']['f1_ort'])} |")
    yp = ["", "| Seviye | Model | Sahte duvar | " + " | ".join(GRUPLAR) + " |", "|---|---|---|" + "---|" * len(GRUPLAR)]
    for s in SEVIYELER:
        for m in (m1, m2):
            v = r[m].get(f"{s}:{kume}")
            if v:
                n = v["yp_nedeni"]
                top = sum(n.values())
                hucre = [f"{sum(n.get(k, 0) for k in ks)} (%{100 * sum(n.get(k, 0) for k in ks) / max(1, top):.0f})"
                         for ks in GRUPLAR.values()]
                yp.append(f"| {s} | {m} | {top} | " + " | ".join(hucre) + " |")
    ince = ["", "| Seviye | Model | " + " | ".join(("<1.5", "1.5-2.5", "2.5-4", ">=4", "soluk")) + " |",
            "|---|---|" + "---|" * 5]
    for s in SEVIYELER:
        for m in (m1, m2):
            v = r[m].get(f"{s}:{kume}")
            if v:
                c = [("–" if v["ince"][k]["duyarlilik"] is None else
                      f"{_f(v['ince'][k]['duyarlilik'])} ({v['ince'][k]['dogru']})") for k in
                     ("<1.5", "1.5-2.5", "2.5-4", ">=4", "soluk")]
                ince.append(f"| {s} | {m} | " + " | ".join(c) + " |")
    return "\n".join(sat + yp + ince)


if __name__ == "__main__":
    print(tablolar(*sys.argv[1:3]))
