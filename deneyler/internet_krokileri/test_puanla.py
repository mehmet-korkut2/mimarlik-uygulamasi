"""puanla.ayristir: birimli ve 0,xx değerler (internet krokileri).

    .venv/Scripts/python -m pytest deneyler/internet_krokileri -q
"""

import pytest

from puanla import ayristir, sayi
from dogru_cevaplar import KROKILER, cm


@pytest.mark.parametrize("metin,beklenen", [
    ("3M", [("3", "m")]),
    ("7,5M TOTAL", [("7,5", "m")]),
    ("9 M TOTAL", [("9", "m")]),
    ("8,75m", [("8,75", "m")]),
    ("8.75m", [("8,75", "m")]),
    ("0,15", [("0,15", None)]),
    ("350cm", [("350", "cm")]),
    ("63 m²", [("63", "m2")]),
    ("3 Mo", [("3", None)]),            # birimden sonra harf: birim değil
    ("1310", [("1310", None)]),
    ("٣٥٠", []),                         # ASCII olmayan rakam
])
def test_ayristir(metin, beklenen):
    assert ayristir(metin) == beklenen


def test_sayisal_esitlik():
    assert sayi("7,00") == sayi("7") and sayi("0,15") != sayi("15")


def test_dogru_cevap_dosyasi():
    for kod, k in KROKILER.items():
        for s in k["sayilar"]:
            assert len(s) == 6 and s[1] in ("cm", "m", "m2") and s[3] in ("duz", "yan", "ters"), (kod, s)
            assert isinstance(s[4], bool)
    assert cm("8,75", "m") == 875 and cm("0,15", "m") == 15 and cm("63", "m2") is None
