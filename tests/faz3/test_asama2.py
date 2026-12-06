from mimarlik.faz3.asama2.akis import Aşama2, Yer
from mimarlik.faz3.asama2.baglama import adaylar
from mimarlik.faz3.asama2.sayilar import akla_yatkin, alternatifler, birim_tahmini
from mimarlik.faz3.iskelet import Duvar, Iskelet, Oda

H = 10.0


def _kutu():
    p = [(0, 0), (400, 0), (400, 200), (0, 200)]
    ds = [Duvar(str(i), p[i], p[(i + 1) % 4]) for i in range(4)]
    return Iskelet("x", ds, odalar=[Oda("O", [d.id for d in ds])])


def test_virgul_kaybi_ve_birim():
    a = dict(alternatifler("35m", "m"))
    assert a[350.0] == 1.0 and 3500.0 not in a          # 35 m duvar akla yatkın değil
    assert dict(alternatifler("1645", "cm"))[164.5] == 1.0
    assert birim_tahmini(["3,5", "4", "2"]) == "m" and birim_tahmini(["425", "175"]) == "cm"


def test_akla_yatkinlik_eler():
    assert not akla_yatkin(3500 * 10) and akla_yatkin(5)
    assert 35000.0 not in dict(alternatifler("350m", "m"))


def test_baglama_en_yakin_paralel_duvar():
    isk = _kutu()
    ad = adaylar([180, -30, 220, -10], 0, isk, H)          # üst duvarın üstünde yatay yazı
    assert ad[0][0] == ("0", None)
    ad = adaylar([405, 90, 425, 110], 90, isk, H)           # sağ duvarın yanında dik yazı
    assert ad[0][0] == ("1", None)


def _yerler(sag="200", sag_emin=False):
    return [Yer("y0", [180, -30, 220, -10], 0, "400", emin=True), Yer("y1", [405, 90, 425, 110], 90, sag, emin=sag_emin),
            Yer("y2", [180, 210, 220, 230], 0, "400", emin=True), Yer("y3", [-25, 90, -5, 110], 90, "200", emin=True)]


def test_kisitla_dogrulanan_okuma_sorulmaz():
    a = Aşama2(_kutu(), _yerler(), H, {})
    a.ara()
    assert [q for q in a.sorular() if q.tur == "okuma"] == []


def test_celisen_okuma_ve_virgul():
    a = Aşama2(_kutu(), _yerler("2000", True), H, {})       # emin ama 10 kat: virgül kaybı alternatifiyle çözülür
    a.ara()
    assert a.secim["y1"][0] == 200.0


def test_cozulemeyen_soru_olur_ve_akis_dogruya_varir():
    yer = [y for y in _yerler() if y.id != "y3"]
    yer[1] = Yer("y1", [405, 90, 425, 110], 90, "260", emin=False)   # yanlış okuma, karşısında sayı yok
    a = Aşama2(_kutu(), yer, H, {})
    a.ara()
    qs = a.sorular()
    assert any(q.tur == "okuma" and q.hedef == "y1" for q in qs)
    c, kayit = a.akis(lambda q: 200.0 if q.tur == "okuma" else None)
    assert abs(c.ic_boy["3"] - 200) < 0.5 and len(kayit) == 1
