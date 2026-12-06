"""A2: sentetik üretici ve veri seti yazıcısı testleri."""

import math

import numpy as np
import pytest

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.sentetik import SINIFLAR, uret


@pytest.mark.parametrize("tohum", [0, 3, 6])
def test_ayni_tohum_ayni_ornek(tohum):
    a, b = uret(tohum), uret(tohum)
    assert np.array_equal(a["goruntu"], b["goruntu"]) and np.array_equal(a["maske"], b["maske"])


@pytest.mark.parametrize("tohum", range(8))
def test_maske_gorunutuyle_ayni_boyda_ve_siniflar_gecerli(tohum):
    o = uret(tohum)
    assert o["goruntu"].shape[:2] == o["maske"].shape
    assert set(np.unique(o["maske"])) <= set(SINIFLAR)
    assert (o["maske"] == 1).mean() > 0.002                   # duvar var


@pytest.mark.parametrize("tohum", range(8))
def test_etiketteki_duvar_orta_cizgisi_maskede_duvar(tohum):
    """Etiket koordinatları son görüntüyle hizalı: orta çizgi noktalarının çoğu duvar (ya da açıklık) maskesinde."""
    o = uret(tohum)
    m = o["maske"]
    H, W = m.shape
    ic, top = 0, 0
    for w in o["etiket"]["duvarlar"]:
        for t in np.linspace(0.1, 0.9, 15):
            x = int(round(w["a"][0] + (w["b"][0] - w["a"][0]) * t))
            y = int(round(w["a"][1] + (w["b"][1] - w["a"][1]) * t))
            if 0 <= x < W and 0 <= y < H:
                top += 1
                ic += m[max(0, y - 2):y + 3, max(0, x - 2):x + 3].max() > 0
    assert ic / top >= 0.9


@pytest.mark.parametrize("tohum", range(8))
def test_sayilar_duvar_maskesinde_degil(tohum):
    """Sayılar karıştırıcı: kutularının büyük kısmı arka plan (duvara değen sayılar hariç, ortalama)."""
    o = uret(tohum)
    m = o["maske"]
    oran = []
    for s in o["etiket"]["sayilar"]:
        x0, y0, x1, y1 = (int(v) for v in s["kutu"])
        bolge = m[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
        if bolge.size:
            oran.append((bolge == 0).mean())
    assert not oran or np.mean(oran) >= 0.7


def test_zorluk_listesi_cesitliligi():
    """İstenen zorluklar örneklerde görülüyor (60 örnek): üç duvar stili, dört kâğıt türü, dört zemin, açıklık,
    açılı duvar, ölçü sayısı."""
    stil, kagit, zemin, egik, aciklik = set(), set(), set(), 0, 0
    for t in range(60):
        e = uret(t)["etiket"]
        stil.add(e["duvar_stili"]), kagit.add(e["kagit"]), zemin.add(e["zemin"])
        aciklik += bool(e["acikliklar"])
        for w in e["duvarlar"]:
            a = abs(math.degrees(math.atan2(w["b"][1] - w["a"][1], w["b"][0] - w["a"][0]))) % 90
            egik += 15 < a < 75
    assert stil == {"tek", "cift", "tarali"} and kagit == {"duz", "cizgili", "kareli", "noktali"}
    assert zemin == {"ahsap", "kumas", "koyu", "acik_masa"} and aciklik >= 40 and egik >= 5


def test_veri_seti_yaz_oku(tmp_path):
    d = veri_seti.sentetik_uret("deneme", 3, tohum=10, kok=tmp_path)
    assert sorted(p.name for p in d.iterdir()) == ["annotations", "cad", "images", "masks"]
    ids = veri_seti.kimlikler(d)
    assert ids == ["s000010", "s000011", "s000012"]
    o = veri_seti.oku(d, ids[0])
    assert np.array_equal(o["maske"], uret(10)["maske"]) and o["etiket"]["tohum"] == 10
    with pytest.raises(ValueError):
        veri_seti.yaz(d, "bozuk", np.zeros((10, 10, 3), np.uint8), np.zeros((9, 10), np.uint8), {})
