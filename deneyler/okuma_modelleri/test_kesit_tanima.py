from decimal import Decimal

from kesit_tanima import degerlendir, kesit, yon


def test_kesit_uc_kat_en_az_192_ve_sinirda_kirpilir():
    assert kesit([100, 100, 140, 120], 1000, 1000) == [24, 14, 216, 206]      # 3×40=120 < 192 → 192
    assert kesit([0, 0, 100, 50], 1000, 1000) == [0, 0, 200, 121]             # sol üstte kırpılır


def test_yon_once_ekran_sonra_florence_sonra_bicim():
    kutu = [10, 10, 30, 80]
    assert yon(kutu, [{"kutu": [10, 10, 30, 80], "yon": 270}], []) == ("270", "ekran")
    f = [{"kutu": [10, 10, 30, 80], "aci": "90"}, {"kutu": [12, 12, 30, 80], "aci": "270"},
         {"kutu": [10, 10, 30, 78], "aci": "270"}]
    assert yon(kutu, [], f) == ("270", "florence")
    assert yon(kutu, [], []) == ("90", "biçim")                                # dik kutu
    assert yon([0, 0, 80, 20], [], []) == ("0", "biçim")


def test_degerlendir():
    assert degerlendir("175", Decimal("175")) == {"dogru": True, "tek_dogru": True, "bos": False,
                                                  "virgul_kaybi": False, "egik": False}
    r = degerlendir("94,5 120", Decimal("94.5"))
    assert r["dogru"] and not r["tek_dogru"]
    assert degerlendir("945", Decimal("94.5"))["virgul_kaybi"]
    assert degerlendir("0/15", Decimal("0.15"))["egik"]
    assert degerlendir("H=275", Decimal("275"))["dogru"]
    assert degerlendir("", Decimal("5"))["bos"]
