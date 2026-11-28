"""Deney kayıtlarından düzeltme ekranının ortak biçimine (`mimarlik.ekran.veri`). Model çağırmaz.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/ekran_verisi.py
Çıktı: veri/ekran/<kod>_A.json ve <kod>_B.json (03–07). `veri/` .gitignore'da ve gizlilik hook'unda.

A: Florence-2 karolama kaydı, bölüm 13–14'ün birleştirmesi (`hafif_b_03_07.f_yerler`). Emin = destek ≥ 2,5;
adaylar = ilk 3 aday; yön = kazanan okumaların en sık açısı (`kesit_b_03_07.yon`).
Tür: yerle örtüşen ve aynı değeri veren ham okumalardan biri yükseklik öneki taşıyorsa ("H=248", "K.H=24",
"h2:221") `yukseklik` (duvar ölçüsü değil). Florence 03'ün h1/h2 notlarını önekle okumamış: 03'te yakalanmıyor.

B: A'nın aynı yerleri + kesit B'nin Qwen kaydı (`kesit_b_qwen_3x.json`, bölüm 14). Düşük destekli yerde Qwen'in
hedefteki değerleri (`puanla_kesit_b.hedefte` + aynı süzme); emin = destek ≥ 2,5 ya da Qwen değeri Florence'ın
1. adayıyla aynı; adaylar = Qwen değerleri + Florence adayları, tekrarsız, en çok 3.
"""

import json
import re
import sys
from pathlib import Path

from hafif_b_03_07 import ESIK, f_yerler
from kesit_b_03_07 import yon
from okuma_03_07 import ADLAR, REPO
from puanla_03_07 import sayilar
from puanla_karo import KAYIT as F_KAYIT
from puanla_karo_qwen import ortusur, tespitler
from puanla_kesit_b import hedefte

sys.path.insert(0, str(REPO))
from mimarlik.ekran.veri import KrokiVerisi, Yer, kaydet  # noqa: E402

CIKTI = REPO / "veri" / "ekran"
Q_KESIT = Path(__file__).resolve().parent / "sonuclar" / "kesit_b_qwen_3x.json"
YUKSEKLIK = re.compile(r"[hH]\s*\d{0,2}\s*[.:=]")   # puanla_03_07.ONEK ile aynı
_F = None


def _florence():
    global _F
    if _F is None:
        _F = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    return _F


def _metin(aday) -> str:
    return " ".join(aday)


def tur(kutu, deger: str, ham: list[dict]) -> str:
    for t in ham:
        if YUKSEKLIK.search(t["metin"]) and ortusur(t["kutu"], kutu) and " ".join(sayilar(t["metin"])) == deger:
            return "yukseklik"
    return "olcu"


def a_verisi(kod: str) -> KrokiVerisi:
    yerler = []
    ham = _florence()[kod]["tespitler"]
    for i, y in enumerate(f_yerler(_florence()[kod])):
        adaylar = [_metin(a) for a in y["aday"][:3]]
        yerler.append(Yer(id=f"y{i:02d}", kutu=[round(float(v), 1) for v in y["kutu"]], yon=int(yon(y)),
                          deger=adaylar[0], adaylar=adaylar, emin=y["destek"] >= ESIK,
                          tur=tur(y["kutu"], adaylar[0], ham)))
    return KrokiVerisi(kroki=kod, kaynak="A", fotograf=f"ornekler/{ADLAR[kod]}.jpg", plan_kurulabilir=False,
                       yerler=yerler)


_Q = None


def _qwen():
    global _Q
    if _Q is None:
        _Q = json.loads(Q_KESIT.read_text(encoding="utf-8"))
    return _Q


def b_verisi(kod: str) -> KrokiVerisi:
    a = a_verisi(kod)
    fy = f_yerler(_florence()[kod])
    for r in _qwen()[kod]["yerler"]:
        y, yer = fy[r["i"]], a.yerler[r["i"]]
        isabet = [dict(t, aci=r["aci"], cagri="0") for t in r["okunan"] if hedefte(t["kutu"], y["kutu"])]
        qdeger = [_metin(d[0]) for d in tespitler({"tespitler": isabet}, True)]
        if yer.deger in qdeger:
            yer.emin = True
        yer.adaylar = list(dict.fromkeys(qdeger + yer.adaylar))[:3]
        if yer.emin:
            yer.adaylar = list(dict.fromkeys([yer.deger] + yer.adaylar))[:3]
        yer.deger = yer.adaylar[0]
    a.kaynak = "B"
    return a


def main():
    for kod in ADLAR:
        for ad, uret in (("A", a_verisi), ("B", b_verisi)):
            v = uret(kod)
            kaydet(v, CIKTI / f"{kod}_{ad}.json")
            print(f"{kod}_{ad}: {len(v.yerler)} yer, {sum(not y.emin for y in v.yerler)} soru, "
                  f"{sum(y.tur == 'yukseklik' for y in v.yerler)} yükseklik notu")


if __name__ == "__main__":
    main()
