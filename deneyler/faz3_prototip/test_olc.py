import copy

from deneyler.faz3_prototip.olc import TUM, asama1_olc, dogru_iskelet, geometri_olc
from deneyler.faz3_prototip.dogru_olcu import yukle_olcu
from mimarlik.faz3.iskelet import Duvar

H, SEKIL = 20.0, (2048, 2048)


def test_kendisiyle_tam_puan():
    for kod in TUM:
        d = dogru_iskelet(kod)
        r = asama1_olc(d, d, H, SEKIL)
        assert r["duvar"]["f1"] == 1.0 and r["oda"]["f1"] == 1.0 and r["aciklik"]["f1"] in (1.0, 0.0), kod


def test_bir_duvar_silinince_duyarlilik_duser():
    d = dogru_iskelet("04")
    b = copy.deepcopy(d)
    b.duvarlar = [w for w in b.duvarlar if w.id != "W1"]
    b.odalar = []
    r = asama1_olc(b, d, H, SEKIL)
    assert r["duvar"]["eslesen"] == 9 and r["duvar"]["dogru"] == 10 and r["duvar"]["kesinlik"] == 1.0


def test_kaydirilmis_duvar_esik():
    d = dogru_iskelet("01")
    for kay, beklenen in ((2 * H, 8), (4 * H, 7)):
        b = copy.deepcopy(d)
        w = b.duvarlar[0]
        b.duvarlar[0] = Duvar(w.id, (w.a[0], w.a[1] + kay), (w.b[0], w.b[1] + kay), w.cizgi)
        assert asama1_olc(b, d, H, SEKIL)["duvar"]["eslesen"] == beklenen


def test_geometri_kendisi():
    o = yukle_olcu("01")
    boy = {"D1": 180, "D2": 50, "D3": 40, "D4": 120, "D5": 140, "D6": 115, "D7": 120, "D8": 111}
    r = geometri_olc(boy, o)
    assert r["ayni"] == 7 and r["en_buyuk_cm"] == 3
