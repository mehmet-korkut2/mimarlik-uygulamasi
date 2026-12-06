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


def test_ayni_dogrudaki_oneri_parcalari_birlesir():
    from mimarlik.faz3.oneri import oneri_duvarlari
    parcalar = [((100, 100), (300, 101)), ((330, 101), (600, 102)), ((100, 300), (100, 500)),   # 30 px boşluk
                ((100, 520), (100, 600))]
    out = oneri_duvarlari(parcalar, h=16)
    assert len(out) == 2
    yatay = next(s for s in out if abs(s[0][1] - s[1][1]) < 5)
    assert abs(min(yatay[0][0], yatay[1][0]) - 100) < 1 and abs(max(yatay[0][0], yatay[1][0]) - 600) < 1


def test_uzak_paralel_oneriler_birlesmez():
    from mimarlik.faz3.oneri import oneri_duvarlari
    out = oneri_duvarlari([((100, 100), (300, 100)), ((100, 140), (300, 140)), ((500, 100), (700, 100))], h=16)
    assert len(out) == 3                                    # 40 px yan yana; 200 px boşluk (> 3 h)


def test_birlesen_oneri_parcalarin_ortasinda():
    from mimarlik.faz3.oneri import oneri_duvarlari
    (a, b), = oneri_duvarlari([((100, 100), (400, 100)), ((420, 106), (500, 106))], h=16)   # 6 px kayık kısa parça
    assert 100 <= a[1] <= 102 and 100 <= b[1] <= 102                                    # uzun parçaya yakın
