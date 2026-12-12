"""Doğru planlar: iskelet ve ölçü tutarlı, doğru plan kendi kendine kapanıyor, dondurma özetleri değişmemiş."""

import hashlib
import json
import math

import pytest

from deneyler.uctan_uca.dogru import DOGRU, deger, dogru_coz, dogru_iskelet, kisitlar, sayi_degeri, yukle_olcu
from mimarlik.faz3.asama2.cozucu import parcalar

HAZIR = ["i09", "i02", "i06"]


def test_deger_birim():
    assert deger("3,5", "m") == 350 and deger("1,5", "m") == 150 and deger("120", "cm") == 120
    assert deger("H=2,6", "m") is None


def test_sayi_basina_birim_karisik_kroki():
    """Karışık birimli krokide (i02) sayının 6. alanı birimi verir; yoksa krokinin birimi."""
    o = {"birim": "cm"}
    assert sayi_degeri(("3,5", "W1", "", (0, 0, 1, 1), "3,5", "m"), o) == 350
    assert sayi_degeri(("300", "W1", "", (0, 0, 1, 1), "300cm"), o) == 300


@pytest.mark.parametrize("kod", HAZIR)
def test_olcu_iskeletle_tutarli(kod):
    isk, o = dogru_iskelet(kod), yukle_olcu(kod)
    ids = {w.id for w in isk.duvarlar}
    assert set(o["duvarlar"]) <= ids
    assert not [w.id for w in isk.duvarlar if w.cizgi != "yok" and w.id not in o["duvarlar"]]
    par = parcalar(isk)
    for w, ps in o["duvarlar"].items():                       # parça sayısı çözücünün parçalarıyla aynı
        assert len([p for p in ps if p[1] != "kesisim"]) == len(par[w]), (w, ps, par[w])
    for a in isk.acikliklar:
        assert a.duvar in ids
    ks, yt = kisitlar(isk, o)
    kal = [s for s in o["sayilar"] if isinstance(s[1], tuple) and s[1][0] == "t"]
    assert len(ks) == len([s for s in o["sayilar"] if s[1] is not None]) - len(kal)   # her yazılı ölçü bir kısıt
    assert {s[1][1] for s in kal} <= set(yt) and set(yt) <= ids                          # kalınlıklar duvarlara


@pytest.mark.parametrize("kod", HAZIR)
def test_dogru_plan_kapanir_ve_boylar_tutar(kod):
    from deneyler.faz3_prototip.olc import geometri_olc
    c = dogru_coz(kod)
    assert all(math.hypot(*v) <= 2.0 for v in c.kapanma.values()), c.kapanma
    g = geometri_olc(c.ic_boy, yukle_olcu(kod))
    assert g["eksik"] == 0 and g["ayni"] == g["duvar"], g["hatalar"]


@pytest.mark.parametrize("kod", HAZIR)
def test_dondurma(kod):
    d = json.loads((DOGRU / "dondurma.json").read_text(encoding="utf-8"))
    for ad in (f"{kod}.json", f"o{kod}.py"):
        assert hashlib.sha256((DOGRU / ad).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == d["dosyalar"][ad], ad


def test_olcum_disi_duvarlar_onaydan():
    """RAPOR 5.10: i06 ST kullanıcı onayında ölçüm dışı; diğerlerinde yok."""
    from deneyler.uctan_uca.dogru import olcum_disi
    assert olcum_disi("i06") == {"ST"} and olcum_disi("i09") == set() and olcum_disi("i02") == set()
