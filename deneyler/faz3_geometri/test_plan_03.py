"""03 doğru planı (dogru_planlar/plan_03.py) ve mimar soruları (sorular_03.md). Fotoğraf gerekmez.

    .venv/Scripts/python -m pytest deneyler/faz3_geometri/test_plan_03.py -v
"""

import re
from pathlib import Path

from mimarlik.cok_oda.cizim import ciz
from mimarlik.cok_oda.geometri import kur
from mimarlik.cok_oda.plan import Bilinmez, yukle

KLASOR = Path(__file__).resolve().parent / "dogru_planlar"


def plan():
    return yukle(KLASOR / "plan_03.py")


def bilinmezler(p):
    out = []
    for o in p.odalar.values():
        for k in o.kenarlar:
            out += [x for x in (k.donus, k.kalinlik, *(q.boy for q in k.parcalar)) if isinstance(x, Bilinmez)]
    return out


def test_plan_03_tek_oda_egik():
    p = plan()
    assert p.kroki == "03" and list(p.odalar) == ["Oda"]
    donusler = [k.donus for k in p.odalar["Oda"].kenarlar]
    assert any(isinstance(d, Bilinmez) for d in donusler)            # eğik duvar açısı yazılmamış: soru


def test_her_bilinmez_sorulu_ve_zamanlama_notu():
    metin = (KLASOR / "sorular_03.md").read_text(encoding="utf-8")
    sorular = re.findall(r"^### (S\d+):", metin, re.M)
    assert len(sorular) == len(set(sorular))
    for b in bilinmezler(plan()):
        assert b.soru in sorular, b
    for blok in re.split(r"^### ", metin, flags=re.M)[1:]:
        for alan in ("Fotoğrafta yer", "Seçenek A", "Seçenek B", "Şu an kullanılan"):
            assert alan in blok, (blok[:20], alan)
    giris = metin.split("### ")[0]
    assert "ölçüm" in giris and "SONRA" in giris and "AutoCAD" in giris


def test_03_ciziliyor():
    s = kur(plan())
    doc, notlar = ciz(s)
    assert not doc.audit().has_errors and s.odalar["Oda"].artik is not None


def test_kalinlik_notu_oda_basina_tek():
    # "kalınlık krokide yazmıyor" her duvar için ayrı değil, oda başına tek not (KONTROL okunur kalsın)
    _, notlar = ciz(kur(plan()))
    kalinlik = [n for n in notlar if "kalınlık krokide yazmıyor" in n]
    assert len(kalinlik) == 1 and "E1" in kalinlik[0] and "E14" in kalinlik[0] and "25 cm" in kalinlik[0]
    assert len(notlar) <= 13
