"""ekran_verisi: deney kayıtlarından ekranın ortak biçimine (A). Fotoğraf gerekmez.

    .venv/Scripts/python -m pytest deneyler/konum_florence/test_ekran_verisi.py -v
"""

from ekran_verisi import a_verisi

KODLAR = ("03", "04", "05", "06", "07")


def test_a_sayilari():
    veriler = [a_verisi(k) for k in KODLAR]
    yerler = [y for v in veriler for y in v.yerler]
    assert len(yerler) == 136
    assert sum(not y.emin for y in yerler) == 86
    assert all(1 <= len(y.adaylar) <= 3 and y.deger == y.adaylar[0] for y in yerler)
    assert all(y.yon in (0, 90, 180, 270) for y in yerler)
    assert all(v.kaynak == "A" and not v.plan_kurulabilir and v.fotograf.startswith("ornekler/0") for v in veriler)
    assert len({y.id for y in veriler[0].yerler}) == len(veriler[0].yerler)
