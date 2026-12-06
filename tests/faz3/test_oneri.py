from mimarlik.faz3.asama2.akis import Yer
from mimarlik.faz3.oneri import oneriler


def test_en_yakin_sayi_onerilir_kullanilan_atlanir():
    yerler = [Yer("y1", [180, 60, 220, 80], 0, "300"), Yer("y2", [180, 150, 220, 170], 0, "120"),
              Yer("y3", [30, 150, 60, 170], 90, "250")]
    o = oneriler((100, 100), (400, 100), yerler, h=16, birim="cm")
    assert [x.yer_id for x in o][:2] == ["y1", "y2"] and o[0].deger_cm == 300
    o = oneriler((100, 100), (400, 100), yerler, h=16, birim="cm", kullanilan={"y1"})
    assert o[0].yer_id == "y2"


def test_yazi_yonu_uymayan_geride():
    yerler = [Yer("dik", [190, 70, 210, 90], 90, "300"), Yer("yatay", [190, 60, 230, 76], 0, "310")]
    assert oneriler((100, 100), (400, 100), yerler, h=16, birim="cm")[0].yer_id == "yatay"


def test_cok_sayili_okuma_secenekli_ama_dogrudan_kabul_yok():
    o = oneriler((100, 100), (400, 100), [Yer("y", [180, 70, 240, 86], 0, "39 56")], h=16, birim="cm")
    assert o[0].deger_cm is None and o[0].alternatifler[:2] == [39.0, 56.0]


def test_metre_birimi_ve_uzak_sayi_onerilmez():
    yerler = [Yer("m", [180, 70, 240, 86], 0, "4,5"), Yer("uzak", [180, 380, 240, 396], 0, "200")]
    o = oneriler((100, 100), (400, 100), yerler, h=16, birim="m")
    assert [x.yer_id for x in o] == ["m"] and o[0].deger_cm == 450
