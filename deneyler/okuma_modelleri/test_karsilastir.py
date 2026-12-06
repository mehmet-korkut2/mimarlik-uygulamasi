"""karsilastir.paddle_ayristir: PaddleOCR-VL "Spotting:" çıktısı (sentetik görseldeki gerçek çıktı, 640×480).

    .venv-deney/Scripts/python -m pytest deneyler/okuma_modelleri -q
"""

import pytest

from karsilastir import paddle_ayristir

HAM = ("350<|LOC_438|><|LOC_160|><|LOC_542|><|LOC_160|><|LOC_542|><|LOC_225|><|LOC_438|><|LOC_225|>\n"
       "0,15<|LOC_61|><|LOC_494|><|LOC_161|><|LOC_494|><|LOC_161|><|LOC_556|><|LOC_61|><|LOC_556|>\n"
       "3,5m<|LOC_453|><|LOC_823|><|LOC_575|><|LOC_823|><|LOC_575|><|LOC_890|><|LOC_453|><|LOC_890|></s>")


def test_kutulu_ayristirma():
    t = paddle_ayristir(HAM, 640, 480)
    assert [x["metin"] for x in t] == ["350", "0,15", "3,5m"]
    assert t[0]["kutu"] == pytest.approx([438 * 0.64, 160 * 0.48, 542 * 0.64, 225 * 0.48])


def test_kutusuz_kalan_metin():
    t = paddle_ayristir("350<|LOC_1|><|LOC_2|><|LOC_3|><|LOC_4|><|LOC_5|><|LOC_6|><|LOC_7|><|LOC_8|>\n410 kesik", 1000, 1000)
    assert t[-1] == {"metin": "410 kesik", "kutu": None} and t[0]["kutu"] == [1, 2, 7, 8]
