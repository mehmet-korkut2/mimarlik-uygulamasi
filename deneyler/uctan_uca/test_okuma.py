import json

import pytest

from deneyler.uctan_uca.okuma import yerler_yukle


def test_yerler_olcekle(tmp_path):
    y = tmp_path / "x.json"
    y.write_text(json.dumps({"yerler": [{"id": "y00", "kutu": [10, 20, 30, 40], "yon": 90, "deger": "3,5",
                                         "adaylar": ["3,5", "35"], "emin": True, "tur": "olcu"}]}), encoding="utf-8")
    (r,) = yerler_yukle(y, 2.0)
    assert r.kutu == [20, 40, 60, 80] and r.yon == 90 and r.deger == "3,5" and r.adaylar == ["3,5", "35"] and r.emin


def test_test_krokisi_okunmaz():
    from deneyler.uctan_uca.okuma import oku
    with pytest.raises(PermissionError):
        oku(["i03"])
