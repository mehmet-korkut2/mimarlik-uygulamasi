"""Görev 5: doğru iskelet + okuma v3 + kâhin cevaplarıyla Aşama 2 → çok odalı DXF / DWG / PNG (output/faz3/, git'e
girmez). Aşama 1 yok; çizimi AutoCAD'de denetlemek için.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_prototip.ciz_dogru 04 03
"""

import sys

from deneyler.faz3_prototip.asama2_okuma import okuma_yerleri
from deneyler.faz3_prototip.kahin import Kahin
from deneyler.faz3_prototip.olc import REPO, dogru_iskelet, h_degeri
from mimarlik.faz3.asama2.akis import Aşama2
from mimarlik.faz3.asama2.kalinlik import kalinliklar, varsayilanlar
from mimarlik.faz3.cizim import ciz


def main(kodlar):
    for kod in kodlar:
        isk = dogru_iskelet(kod)
        h, _ = h_degeri(kod)
        t = kalinliklar(isk)
        a = Aşama2(isk, okuma_yerleri(kod), h, t)
        c, kayit = a.akis(Kahin(kod).cevapla)
        notlar = [f"Kalınlık varsayım: {', '.join(varsayilanlar(isk))} (dış 25 / iç 10 cm)"] if varsayilanlar(isk) else []
        notlar += [f"Boyu belirsiz: {w}" for w in c.belirsiz if isk.duvar(w).cizgi != "yok"]
        r = ciz(isk, c, t, REPO / "output" / "faz3", f"{kod}_dogru_iskelet", notlar)
        print(kod, len(kayit), "soru →", r["dwg"] or r["dxf"])


if __name__ == "__main__":
    main(sys.argv[1:])
