"""RAPOR_A4 §8 Deney 1: yazı kutusuyla bastırma ve sahte duvar alt türleri."""

import numpy as np

from deneyler.asama1_seg.a4.yazi_bastir import alt_tur, cizgi_koyulugu, kutu_payi, kutulari_suz, yazi_bastir
from mimarlik.faz3.iskelet import Duvar, Iskelet


def _w(i, a, b):
    return Duvar(id=i, a=a, b=b)


def test_kutu_payi_yarisi():
    w = _w("a", (0.0, 0.0), (100.0, 0.0))
    assert abs(kutu_payi(w, [[-1, -5, 50, 5]]) - 0.5) < 0.03
    assert kutu_payi(w, []) == 0.0
    # iki kutunun birleşimi; üst üste binen kısım iki kez sayılmaz
    assert abs(kutu_payi(w, [[-1, -5, 60, 5], [40, -5, 80, 5]]) - 0.8) < 0.03


def test_kutulari_suz_bos_metin_ve_buyuk_kutu():
    t = [{"metin": "3,5m", "kutu": [10, 10, 30, 20]},
         {"metin": " .- ", "kutu": [10, 10, 30, 20]},          # harf/rakam yok
         {"metin": "salon", "kutu": [0, 0, 100, 100]},          # ölçekle kısa kenar 200 > 120
         {"metin": "uzun", "kutu": [0, 0, 400, 10]}]            # ölçekle uzun kenar 800 > 600
    k = kutulari_suz(t, 2.0)
    assert k == [[20.0, 20.0, 60.0, 40.0]]


def test_yazi_bastir_esik():
    isk = Iskelet("x", [_w("a", (0.0, 0.0), (100.0, 0.0)), _w("b", (0.0, 50.0), (100.0, 50.0))])
    kutu = [[-1, -5, 75, 5]]                                   # a'nın ~%75'i
    kalan, sil = yazi_bastir(isk, kutu, 0.7)
    assert sil == ["a"] and [w.id for w in kalan.duvarlar] == ["b"]
    _, sil = yazi_bastir(isk, [[-1, -5, 60, 5]], 0.7)          # %60 < %70
    assert sil == []
    _, sil = yazi_bastir(isk, [[-1, -5, 60, 5]], 0.5)
    assert sil == ["a"]


def test_alt_tur_sirasi():
    h = 10.0
    dogru = Iskelet("x", [_w("d1", (0.0, 0.0), (300.0, 0.0)), _w("d2", (300.0, 0.0), (300.0, 300.0))])
    koy = np.zeros((400, 400), np.float32)
    # gerçek duvarın artığı: d1'e paralel ve 5 px uzakta
    artik = _w("y1", (50.0, 5.0), (150.0, 5.0))
    assert alt_tur(artik, dogru, [], [], koy, 100.0, h) == "duvar_artigi"
    # yazı: kutunun içinde
    yazi = _w("y2", (100.0, 150.0), (140.0, 150.0))
    assert alt_tur(yazi, dogru, [], [[90, 140, 150, 160]], koy, 100.0, h) == "yazi"
    # tarama: 3 paralel kısa eğik çizgi
    tr = [_w(f"t{i}", (100.0 + 10 * i, 200.0), (130.0 + 10 * i, 230.0)) for i in range(3)]
    assert alt_tur(tr[1], dogru, tr, [], koy, 100.0, h) == "tarama"
    # kapı yayı: tek, eğik, kısa, bir ucu doğru duvarın ucunda (300, 300)
    kapi = _w("k", (300.0, 300.0), (330.0, 330.0))
    assert alt_tur(kapi, dogru, [kapi], [], koy, 100.0, h) == "kapi_yayi"
    # ızgara: eksene paralel, uzun, soluk
    koy[350, :] = 20.0
    iz = _w("iz", (10.0, 350.0), (390.0, 350.0))
    assert alt_tur(iz, dogru, [iz], [], koy, 100.0, h) == "izgara_soluk"
    # aynı çizgi koyu → diğer
    koy[350, :] = 90.0
    assert alt_tur(iz, dogru, [iz], [], koy, 100.0, h) == "diger"


def test_cizgi_koyulugu_bant_icinde_en_koyu():
    koy = np.zeros((50, 200), np.float32)
    koy[22, :] = 80.0                                          # çizginin 2 px yanında
    w = _w("a", (10.0, 20.0), (190.0, 20.0))
    assert cizgi_koyulugu(koy, w, 10.0) > 70
