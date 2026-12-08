"""Ortak duvar maskesi tanımı (eğitim = test): sentetik veriye bakılmadan, geometriden."""

import numpy as np

from deneyler.asama1_seg.sentetik.maske import maske_ciz, tek_genislik


def _genislik(m, x):
    return int((m[:, x] == 1).sum())


def test_tek_cizgi_genisligi_G():
    m = maske_ciz((200, 400), [{"id": "w", "a": (50, 100), "b": (350, 100), "cizgi": "tek"}], h=20)
    assert abs(_genislik(m, 200) - tek_genislik(20)) <= 1          # 0,3 h = 6 px


def test_g_en_az_3_px():
    assert tek_genislik(5) == 3.0
    m = maske_ciz((100, 200), [{"id": "w", "a": (20, 50), "b": (180, 50), "cizgi": "tek"}], h=5)
    assert 2 <= _genislik(m, 100) <= 4


def test_cift_cizgi_govde_dahil_k_arti_G():
    m = maske_ciz((200, 400), [{"id": "w", "a": (50, 100), "b": (350, 100), "cizgi": "cift", "kalinlik_px": 16}], h=20)
    assert abs(_genislik(m, 200) - (16 + 6)) <= 1
    assert (m[100 - 7:100 + 8, 200] == 1).all()                    # gövde boşluksuz


def test_l_kosesi_bosluksuz_ve_cizgisiz_duvar_yok():
    ds = [{"id": "a", "a": (50, 50), "b": (300, 50), "cizgi": "cift", "kalinlik_px": 12},
          {"id": "b", "a": (300, 50), "b": (300, 250), "cizgi": "cift", "kalinlik_px": 12},
          {"id": "c", "a": (300, 250), "b": (50, 250), "cizgi": "yok"}]
    m = maske_ciz((300, 400), ds, h=20)
    assert m[50, 300] == 1 and m[44, 306] == 1                     # dış köşe dolu
    assert (m[250, 60:290] == 0).all()                             # çizgisiz duvar maskede yok


def test_aciklik_duvari_keser_kapi_pencere_bosluk():
    ds = [{"id": "w", "a": (0, 100), "b": (400, 100), "cizgi": "tek"}]
    for tur, deger in (("kapi", 2), ("pencere", 3), ("bosluk", 0)):
        m = maske_ciz((200, 400), ds, h=20, acikliklar=[{"duvar": "w", "a": (150, 100), "b": (250, 100), "tur": tur}])
        assert m[100, 200] == deger and m[100, 100] == 1 and m[100, 300] == 1


def test_nesne_ile_de_calisir():
    """A5'te doğru iskeletin Duvar nesneleri (sözlük değil) aynı işleve verilir."""
    from mimarlik.faz3.iskelet import Duvar
    m1 = maske_ciz((200, 400), [Duvar("w", (50, 100), (350, 100), "cift", 16.0)], h=20)
    m2 = maske_ciz((200, 400), [{"id": "w", "a": (50, 100), "b": (350, 100), "cizgi": "cift", "kalinlik_px": 16}], h=20)
    assert np.array_equal(m1, m2)
