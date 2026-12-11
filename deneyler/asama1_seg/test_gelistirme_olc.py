"""Geliştirme seti gerçek ölçümü (a4/gelistirme_olc.py): yardımcı kurallar."""

import numpy as np
import pytest

from mimarlik.faz3.iskelet import Duvar, Iskelet


def test_temkinli_bastir():
    from deneyler.asama1_seg.a4.gelistirme_olc import temkinli_bastir
    p = np.array([[0.9, 0.6, 0.6, 0.2]], np.float32)
    q = np.array([[0.95, 0.75, 0.85, 0.65]], np.float32)
    assert np.allclose(temkinli_bastir(p, q), [[0.9, 0.6, 0.0, 0.2]])
    #  0,95 > 0,7 ama fark 0,05;  0,75 − 0,6 = 0,15 ≤ 0,2;  0,85 − 0,6 = 0,25 → bastır;  q ≤ 0,7


def test_yoksay_suz_yarisindan_fazlasi_bolgede_olan_duser():
    from deneyler.asama1_seg.a4.gelistirme_olc import yoksay_suz
    isk = Iskelet("", [Duvar("a", (0, 0), (100, 0), "tek"), Duvar("b", (0, 50), (100, 50), "tek"),
                       Duvar("c", (60, 3), (200, 3), "tek")])
    kalan, dusen = yoksay_suz(isk, [{"a": (0, 2), "b": (100, 2)}], h=10.0)
    assert [w.id for w in kalan.duvarlar] == ["b", "c"] and dusen == ["a"]        # c'nin yalnız 40/140'ı bölgede


def test_birini_disarida_birak():
    from deneyler.asama1_seg.a4.gelistirme_olc import birini_disarida_birak
    r = birini_disarida_birak([0.1, 0.1, 0.1, -0.3])
    assert r["en_kucuk"] == pytest.approx((0.1 + 0.1 - 0.3) / 3)
    assert r["en_buyuk"] == pytest.approx(0.1)
    assert r["tutarli"] is False
    assert birini_disarida_birak([0.1, 0.2, 0.05])["tutarli"] is True


def test_soru_kurali():
    from deneyler.asama1_seg.a4.gelistirme_olc import soru_mu
    assert soru_mu(0.5, 0.4, 0.2) and soru_mu(0.4, 0.5, 0.2)
    assert not soru_mu(0.9, 0.2, 0.2)              # açık duvar
    assert not soru_mu(0.25, 0.2, 0.2)             # ölçü olasılığı düşük
    assert not soru_mu(0.6, 0.35, 0.2)             # fark 0,25
