"""İnternet krokileri (i01–i09): Florence-2 karolu okuma (03–07'deki ayarın aynısı: 640 px, %30 örtüşen karo × 0/90/180/270°).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -u deneyler/internet_krokileri/oku.py
Çıktı: sonuclar/karo.json  {kod: {"karolar", "tespitler": [{"metin", "kutu" (özgün), "aci", "karo"}], "sure_s", "boyut"}}

Yalnız yerel deney (CLAUDE.md 5.1): görseller `ornekler/internet/` içinde, git'e girmez; burada yalnız bellekte.
Ürün koduna ve ayarlara dokunulmaz. Puanlama `puanla.py`'de (model çağırmaz).
"""

import json
import sys
import time
from pathlib import Path

import cv2

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))

from karo_dondurme_03_07 import ACILAR, KARO, geri_cevir, konumlar  # noqa: E402

GORSELLER = REPO / "ornekler" / "internet"
CIKTI = KLASOR / "sonuclar" / "karo.json"


def dosyalar() -> dict[str, Path]:
    """i01… → dosya (kullanilmayan/ alt klasörü yok sayılır)."""
    return {p.name[:3]: p for p in sorted(GORSELLER.glob("i[0-9][0-9]_*")) if p.suffix.lower() in (".jpg", ".png")}


def main():
    from calistir import Florence
    model, sonuc = Florence(), {}
    for kod, yol in dosyalar().items():
        bgr = cv2.imread(str(yol))
        yuk, gen = bgr.shape[:2]
        karolar = [[x, y, min(gen, x + KARO), min(yuk, y + KARO)] for y in konumlar(yuk) for x in konumlar(gen)]
        tespitler, t0 = [], time.perf_counter()
        for i, (x0, y0, x1, y1) in enumerate(karolar):
            parca = bgr[y0:y1, x0:x1]
            for aci, kod_cv in ACILAR.items():
                g = parca if kod_cv is None else cv2.rotate(parca, kod_cv)
                for t in model.oku(g):
                    k = geri_cevir(t["kutu"], aci, x1 - x0, y1 - y0)
                    tespitler.append({"metin": t["metin"], "kutu": [k[0] + x0, k[1] + y0, k[2] + x0, k[3] + y0],
                                      "aci": aci, "karo": i})
        s = round(time.perf_counter() - t0, 1)
        sonuc[kod] = {"karolar": karolar, "tespitler": tespitler, "sure_s": s, "boyut": [gen, yuk]}
        print(f"florence {kod}: {gen}x{yuk}, {len(karolar)} karo × 4 açı, {len(tespitler)} tespit, {s} s", flush=True)
        CIKTI.parent.mkdir(exist_ok=True)
        CIKTI.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
