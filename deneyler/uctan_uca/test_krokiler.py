import pytest

from deneyler.uctan_uca.krokiler import GELISTIRME, kroki_yolu


@pytest.mark.parametrize("kod", ["i03", "i04", "i05", "01", "07", "m01", "i10"])
def test_test_krokileri_reddedilir(kod):
    with pytest.raises(PermissionError):
        kroki_yolu(kod)


def test_gelistirme_krokisi_yolu():
    assert GELISTIRME == ("i01", "i02", "i06", "i07", "i08", "i09")
    y = kroki_yolu("i09")
    assert y.name.startswith("i09_") and y.parent.name == "internet"
