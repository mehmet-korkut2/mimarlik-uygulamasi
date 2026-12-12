from deneyler.uctan_uca.calistir import butun_dogru_yerler, dogru_degerli_yerler
from mimarlik.faz3.asama2.akis import Yer

OLCU = {"sayilar": [("3,5", "B1", "", (90, 410, 137, 429), "3,5 m"), ("4", "L3", "", (21, 322, 31, 348), "4 m")]}


def test_k2_ortusen_yer_dogru_deger_alir_digerleri_cikar():
    ys = [Yer("y0", [92, 411, 135, 428], 0, "35", ["35"], False), Yer("y1", [91, 412, 136, 427], 0, "3", [], False),
          Yer("y2", [300, 50, 320, 60], 0, "7", [], False)]
    out, oz = dogru_degerli_yerler(ys, OLCU, 1.0, 5.0)
    assert [(y.id, y.deger, y.emin) for y in out] == [("y1", "3,5 m", True)] or \
           [(y.id, y.deger, y.emin) for y in out] == [("y0", "3,5 m", True)]
    assert oz["eslesen_yer"] == 1


def test_k3a_butun_sayilar_olcekli_ve_yonlu():
    ys = butun_dogru_yerler(OLCU, 2.0)
    assert [y.deger for y in ys] == ["3,5 m", "4 m"] and ys[0].kutu == [180, 820, 274, 858]
    assert ys[0].yon == 0 and ys[1].yon == 90 and all(y.emin for y in ys)


def test_olcum_disi_boy_sorusu_sayilmaz():
    """RAPOR 5.10: hedefi ölçüm dışı (doğru) duvar olan boy sorusu sayılır; K0'da bulunan id doğru id'ye çevrilir."""
    from deneyler.uctan_uca.calistir import olcum_disi_soru
    from mimarlik.faz3.asama2.akis import Soru
    kayit = [(Soru("boy:b1", "boy", "b1", [], 5.0, "?"), 78.0), (Soru("boy:b2", "boy", "b2", [], 5.0, "?"), 1.0),
             (Soru("okuma:y1", "okuma", "y1", [], 5.0, "?"), 1.0)]
    assert olcum_disi_soru(kayit, {"ST"}, {"ST": "b1", "W4": "b2"}) == 1
    assert olcum_disi_soru([(Soru("boy:ST", "boy", "ST", [], 5.0, "?"), 78.0)], {"ST"}, None) == 1
