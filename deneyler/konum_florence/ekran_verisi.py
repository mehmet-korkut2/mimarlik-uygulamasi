"""Deney kayıtlarından düzeltme ekranının ortak biçimine (`mimarlik.ekran.veri`). Model çağırmaz.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/ekran_verisi.py
Çıktı: veri/ekran/<kod>_A.json (03–07). `veri/` .gitignore'da ve gizlilik hook'unda.

A: Florence-2 karolama kaydı, bölüm 13–14'ün birleştirmesi (`hafif_b_03_07.f_yerler`). Emin = destek ≥ 2,5;
adaylar = ilk 3 aday; yön = kazanan okumaların en sık açısı (`kesit_b_03_07.yon`).
"""

import json
import sys

from hafif_b_03_07 import ESIK, f_yerler
from kesit_b_03_07 import yon
from okuma_03_07 import ADLAR, REPO
from puanla_karo import KAYIT as F_KAYIT

sys.path.insert(0, str(REPO))
from mimarlik.ekran.veri import KrokiVerisi, Yer, kaydet  # noqa: E402

CIKTI = REPO / "veri" / "ekran"
_F = None


def _florence():
    global _F
    if _F is None:
        _F = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    return _F


def _metin(aday) -> str:
    return " ".join(aday)


def a_verisi(kod: str) -> KrokiVerisi:
    yerler = []
    for i, y in enumerate(f_yerler(_florence()[kod])):
        adaylar = [_metin(a) for a in y["aday"][:3]]
        yerler.append(Yer(id=f"y{i:02d}", kutu=[round(float(v), 1) for v in y["kutu"]], yon=int(yon(y)),
                          deger=adaylar[0], adaylar=adaylar, emin=y["destek"] >= ESIK))
    return KrokiVerisi(kroki=kod, kaynak="A", fotograf=f"ornekler/{ADLAR[kod]}.jpg", plan_kurulabilir=False,
                       yerler=yerler)


def main():
    for kod in ADLAR:
        v = a_verisi(kod)
        kaydet(v, CIKTI / f"{kod}_A.json")
        print(f"{kod}_A: {len(v.yerler)} yer, {sum(not y.emin for y in v.yerler)} soru")


if __name__ == "__main__":
    main()
