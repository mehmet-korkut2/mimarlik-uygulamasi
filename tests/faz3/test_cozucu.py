import math

from mimarlik.faz3.asama2.cozucu import Kisit, cozu
from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet, Oda


def _kutu(w=200, h=100, x0=0, y0=0, ad="O", on=""):
    p = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    ds = [Duvar(f"{on}{i}", p[i], p[(i + 1) % 4]) for i in range(4)]
    return ds, Oda(ad, [d.id for d in ds])


def test_dikdortgen_kapanir():
    ds, o = _kutu()
    c = cozu(Iskelet("x", ds, odalar=[o]), [Kisit([("0", None)], 400), Kisit([("1", None)], 300)])
    assert abs(c.ic_boy["2"] - 400) < 0.5 and abs(c.ic_boy["3"] - 300) < 0.5
    assert c.kapanma["O"] == (0.0, 0.0) and not c.belirsiz


def test_sayisi_eksik_duvar_belirsiz():
    ds, o = _kutu()
    c = cozu(Iskelet("x", ds, odalar=[o]), [Kisit([("0", None)], 400)])
    assert set(c.belirsiz) == {"1", "3"} and abs(c.ic_boy["2"] - 400) < 0.5


def test_celiski_kapanma_farki():
    ds, o = _kutu()
    k = [Kisit([("0", None)], 400), Kisit([("1", None)], 300), Kisit([("2", None)], 440), Kisit([("3", None)], 300)]
    c = cozu(Iskelet("x", ds, odalar=[o]), k)
    dx, dy = c.kapanma["O"]
    assert abs(math.hypot(dx, dy) - 40) < 1


def test_l_oda_ve_egik():
    p = [(0, 0), (300, 0), (300, 100), (150, 100), (150, 200), (0, 200)]
    ds = [Duvar(str(i), p[i], p[(i + 1) % 6]) for i in range(6)]
    k = [Kisit([("0", None)], 600), Kisit([("1", None)], 200), Kisit([("3", None)], 200), Kisit([("4", None)], 300)]
    c = cozu(Iskelet("x", ds, odalar=[Oda("L", [d.id for d in ds])]), k)
    assert abs(c.ic_boy["5"] - 400) < 0.5 and abs(c.ic_boy["2"] - 300) < 0.5
    q = [(0, 0), (200, 0), (200, 100), (40, 100)]        # sol duvar eğik (~22°), yakalanmaz
    ds = [Duvar(str(i), q[i], q[(i + 1) % 4]) for i in range(4)]
    c = cozu(Iskelet("x", ds, odalar=[Oda("E", [d.id for d in ds])]),
             [Kisit([("0", None)], 400), Kisit([("1", None)], 200), Kisit([("2", None)], 320)])
    assert abs(c.ic_boy["3"] - math.hypot(80, 200)) < 1


def test_iki_oda_ortak_duvar_ve_kalinlik():
    a, oa = _kutu(200, 100, ad="A", on="a")
    b, ob = _kutu(200, 100, x0=200, ad="B", on="b")
    b = [d for d in b if d.id != "b3"]                     # B'nin sol duvarı = A'nın sağ duvarı (a1)
    ob = Oda("B", ["b0", "b1", "b2", "a1"])
    isk = Iskelet("x", a + b, odalar=[oa, ob])
    k = [Kisit([("a0", None)], 390), Kisit([("a1", None)], 290), Kisit([("b0", None)], 390)]
    c = cozu(isk, k, {d.id: 10 for d in a + b})
    assert abs(c.boy["a0"] - 400) < 0.5 and abs(c.ic_boy["b2"] - 390) < 0.5 and not c.belirsiz
    assert isk.odalari("a1") == ["A", "B"]


def test_parca_zinciri_ve_kapi():
    ds, o = _kutu(200, 100)
    isk = Iskelet("x", ds, acikliklar=[Aciklik("k", "3", (0, 70), (0, 30), "kapi")], odalar=[o])
    k = [Kisit([("0", None)], 400), Kisit([("3", 0)], 60), Kisit([("3", 1)], 90), Kisit([("3", 2)], 50)]
    c = cozu(isk, k)
    assert abs(c.ic_boy["1"] - 200) < 0.5 and [round(v) for v in c.parca_boy["3"]] == [60, 90, 50]


def test_mesafe():
    ds, o = _kutu()
    c = cozu(Iskelet("x", ds, odalar=[o]), [Kisit([("0", None)], 400), Kisit([("0", None), ("2", None)], 250,
                                                                         tur="mesafe")])
    assert abs(c.ic_boy["1"] - 250) < 0.5 and not c.belirsiz
