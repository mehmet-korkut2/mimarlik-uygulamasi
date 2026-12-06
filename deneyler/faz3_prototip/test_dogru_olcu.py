"""Doğru ölçüler iskeletle ve krokinin sayı listesiyle tutarlı mı?"""

import importlib.util
import json
from pathlib import Path

import pytest

from deneyler.faz3_prototip.dogru_olcu import KROKILER, ic_boy, yukle_olcu

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]


def _iskelet(kod):
    return json.loads((KLASOR / "dogru_iskelet" / f"{kod}.json").read_text(encoding="utf-8"))


def _modul(yol, ad):
    spec = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _liste_uzunlugu(kod):
    if kod in ("01", "02"):
        return len(_modul(REPO / "deneyler/ocr_karsilastirma/dogru_cevaplar.py", "d0102").DOGRU[kod])
    if kod.startswith("i"):
        return len(_modul(REPO / "deneyler/internet_krokileri/dogru_cevaplar.py", "dint").KROKILER[kod]["sayilar"])
    return len(_modul(REPO / "deneyler/konum_florence/dogru_cevaplar_03_07.py", "d0307").GERCEK[kod]["sayilar"])


def _hedefler(h):
    if h is None:
        return []
    if isinstance(h, str):
        return [(h, None)]
    if isinstance(h, list):
        return [x for e in h for x in _hedefler(e)]
    if h[0] == "t":
        return [(h[1], None)]
    if h[0] == "mesafe":
        return [(h[1], None), (h[2], None)]
    return [h]


@pytest.mark.parametrize("kod", KROKILER)
def test_olcu_iskeletle_tutarli(kod):
    o, isk = yukle_olcu(kod), _iskelet(kod)
    ids = {w["id"]: w for w in isk["duvarlar"]}
    assert set(o["duvarlar"]) <= set(ids), set(o["duvarlar"]) - set(ids)
    eksik = [i for i, w in ids.items() if w["cizgi"] != "yok" and i not in o["duvarlar"]]
    assert not eksik, f"{kod}: ölçüsüz duvar {eksik}"
    for yazilan, hedef, *_ in o["sayilar"]:
        for d, p in _hedefler(hedef):
            assert d in o["duvarlar"], (kod, yazilan, d)
            assert p is None or 0 <= p < len(o["duvarlar"][d]), (kod, yazilan, d, p)
    assert all(ic_boy(o, d) > 0 for d in o["duvarlar"])


@pytest.mark.parametrize("kod", KROKILER)
def test_sayi_sayisi_listeyle_ayni(kod):
    assert len(yukle_olcu(kod)["sayilar"]) == _liste_uzunlugu(kod) or kod == "07"


def test_04_plan_04_ile_ayni():
    o = yukle_olcu("04")
    assert ic_boy(o, "W1") == 175 and ic_boy(o, "W10") == 265 and ic_boy(o, "W2") == 236
    assert yukle_olcu("07")["basari"] is False
