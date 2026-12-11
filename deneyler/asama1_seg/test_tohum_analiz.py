"""RAPOR_A4 §12: tohumlu ince ayar kazanç özeti (a4/tohum_analiz.py)."""

import pytest

from deneyler.asama1_seg.a4.tohum_analiz import kazanc_ozeti

K = ("a", "b", "c")


def test_tohum_basina_ortalama_ve_tutarlilik():
    n5 = {1: {"a": 0.6, "b": 0.5, "c": 0.4}, 2: {"a": 0.7, "b": 0.4, "c": 0.5}}
    ref = {"a": 0.5, "b": 0.45, "c": 0.45}                     # tohumdan bağımsız (v4)
    o = kazanc_ozeti(n5, ref, K, tekrar=2000)
    assert o["tohum"][1] == pytest.approx((0.1 + 0.05 - 0.05) / 3)
    assert o["tohum"][2] == pytest.approx((0.2 - 0.05 + 0.05) / 3)
    assert o["ortalama"] == pytest.approx((o["tohum"][1] + o["tohum"][2]) / 2)
    assert o["tutarli_iyilesen"] == 1                         # yalnız "a" iki tohumda da > 0
    assert o["tutarli_kotulesen"] == 0
    lo, hi = o["ga_bootstrap"]
    assert lo <= o["ortalama"] <= hi


def test_tohuma_bagli_referans():
    n5 = {1: {"a": 0.6, "b": 0.5, "c": 0.4}}
    n0 = {1: {"a": 0.6, "b": 0.4, "c": 0.5}}
    o = kazanc_ozeti(n5, n0, K, tekrar=100)
    assert o["tohum"][1] == pytest.approx(0.0)
    assert o["ga_t"] is None                                   # tek tohumda t aralığı yok
