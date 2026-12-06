from decimal import Decimal

from okuma_v3 import birlestir, yaz


def test_glm_tek_sayi_florence_ile_ayni_ise_emin():
    assert birlestir(["175", "17", "125"], ["175"]) == ("175", ["175", "17", "125"], True)


def test_glm_tek_sayi_farkliysa_glm_degeri_emin_degil():
    assert birlestir(["162", "102"], ["102"]) == ("102", ["102", "162"], False)


def test_glm_cok_sayi_florence_degeri_glm_sayilari_aday():
    assert birlestir(["155"], ["155", "2,16", "25,5"]) == ("155", ["155", "2,16", "25,5"], False)
    assert birlestir(["69"], ["65", "115"]) == ("69", ["69", "65", "115"], False)


def test_glm_bos_florence_degeri_emin_degil():
    assert birlestir(["45,5", "4565"], []) == ("45,5", ["45,5", "4565"], False)


def test_florence_coklu_aday_tek_sayi_degil_emin_olmaz():
    assert birlestir(["105,5 83"], ["105,5"]) == ("105,5", ["105,5", "105,5 83"], False)


def test_ikisi_de_bos():
    assert birlestir([], []) == (None, [], False)


def test_yaz():
    assert yaz(Decimal("94.5")) == "94,5"
    assert yaz(Decimal("4E+1")) == "40"


def test_ipucu_suzgec_dongu_ve_tek_hane():
    from collections import Counter
    from ipucu import olc, suz
    D = Decimal
    assert suz(Counter({D("3"): 30, D("6"): 30, D("543"): 1})) == Counter({D("543"): 1})
    assert suz(Counter({D("145"): 2, D("5"): 1})) == Counter({D("145"): 2})
    r = olc(Counter({D("100"): 1, D("200"): 1}), Counter({D("100"): 1}), Counter({D("200"): 1, D("300"): 2}))
    assert r == {"eksik": 1, "ipucu": 3, "kapsam": 1, "gurultu": 2}
