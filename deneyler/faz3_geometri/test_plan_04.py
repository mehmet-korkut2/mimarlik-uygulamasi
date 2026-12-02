"""04 doğru planı (dogru_planlar/plan_04.py) ve mimar soruları (sorular_04.md). Fotoğraf gerekmez.

    .venv/Scripts/python -m pytest deneyler/faz3_geometri/test_plan_04.py -v
"""

import re
from pathlib import Path

from mimarlik.cok_oda.cizim import ciz
from mimarlik.cok_oda.geometri import kur
from mimarlik.cok_oda.plan import Bilinmez, yukle

KLASOR = Path(__file__).resolve().parent / "dogru_planlar"


def plan():
    return yukle(KLASOR / "plan_04.py")


def bilinmezler(p):
    out = []
    for o in p.odalar.values():
        for k in o.kenarlar:
            out += [x for x in (k.donus, k.kalinlik, *(q.boy for q in k.parcalar)) if isinstance(x, Bilinmez)]
    for i in p.iliskiler:
        out += [x for x in (i.kalinlik, i.kayma) if isinstance(x, Bilinmez)]
    return out


def test_plan_04_yuklenir():
    p = plan()
    assert p.kroki == "04" and {"WC", "Oda 2"} <= set(p.odalar) and "Oda 3" not in p.odalar


def test_her_bilinmez_sorulu():
    metin = (KLASOR / "sorular_04.md").read_text(encoding="utf-8")
    sorular = re.findall(r"^### (S\d+):", metin, re.M)
    assert len(sorular) == len(set(sorular))
    for b in bilinmezler(plan()):
        assert b.soru in sorular, b
    for blok in re.split(r"^### ", metin, flags=re.M)[1:]:
        for alan in ("Fotoğrafta yer", "Seçenek A", "Seçenek B", "Şu an kullanılan"):
            assert alan in blok, (blok[:20], alan)
    assert "AutoCAD" in metin.split("### ")[0]


def test_wc_ve_oda2_ciziliyor():
    s = kur(plan(), odalar=["WC", "Oda 2"])
    doc, notlar = ciz(s)
    assert set(s.odalar) == {"WC", "Oda 2"}
    assert not doc.audit().has_errors
    for ad in ("WC", "Oda 2"):
        assert s.odalar[ad].artik is not None


def test_plan_04_uc_oda():
    assert set(plan().odalar) == {"WC", "Koridor", "Oda 2"}


def test_04_yerlesim():
    s = kur(plan())
    assert s.iliskisiz == [] and len(s.ortak_duvarlar) == 2
    for m in s.uyusmazliklar:
        assert re.search(r"S\d+", m), m
    # WC solda, koridor ortada, Oda 2 sağda (iç yüzlerin x aralıkları)
    xs = {ad: (min(x for x, _ in g.koseler), max(x for x, _ in g.koseler)) for ad, g in s.odalar.items()}
    assert xs["WC"][1] < xs["Koridor"][0] and xs["Koridor"][1] < xs["Oda 2"][0]
    doc, _ = ciz(s)
    assert not doc.audit().has_errors
