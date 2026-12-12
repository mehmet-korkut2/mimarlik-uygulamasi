from deneyler.uctan_uca.asama1 import aciklik_adaylari, odalari_bul
from mimarlik.faz3.iskelet import Duvar, Iskelet

H = 28.0


def _w(i, a, b):
    return Duvar(i, a, b)


def _iki_oda_kapili():
    """Dikdörtgen 1000×600, ortada dikey iç duvar; iç duvarda 100 px (≈3,6 h) kapı boşluğu."""
    return Iskelet("t", [
        _w("u1", (0, 0), (500, 0)), _w("u2", (500, 0), (1000, 0)), _w("a1", (0, 600), (500, 600)),
        _w("a2", (500, 600), (1000, 600)), _w("s", (0, 0), (0, 600)), _w("r", (1000, 0), (1000, 600)),
        _w("i1", (500, 0), (500, 250)), _w("i2", (500, 350), (500, 600))])


def test_bosluk_bir_aday_ve_iki_oda():
    isk = aciklik_adaylari(_iki_oda_kapili(), H)
    assert len(isk.acikliklar) == 1
    (o,) = isk.acikliklar
    g = isk.duvar(o.duvar)
    assert {tuple(g.a), tuple(g.b)} == {(500, 250), (500, 350)} and not o.emin and o.tur == "kapi"
    assert len(odalari_bul(isk, H).odalar) == 2


def test_kavsak_ucu_aday_olmaz():
    """Kavşakta biten uçlar (serbest değil) arasında boşluk aranmaz; boşluksuz planda aday yok."""
    isk = _iki_oda_kapili()
    isk.duvarlar[-1] = _w("i2", (500, 250), (500, 600))
    assert aciklik_adaylari(isk, H).acikliklar == []


def test_cok_uzun_bosluk_aday_olmaz():
    isk = Iskelet("t", [_w("x1", (0, 0), (300, 0)), _w("x2", (300 + 16 * H, 0), (1200, 0))])
    assert aciklik_adaylari(isk, H).acikliklar == []


def test_acik_uclu_iskelet_odasiz_hata_yok():
    isk = Iskelet("t", [_w("x1", (0, 0), (300, 0)), _w("x2", (0, 100), (0, 400))])
    assert odalari_bul(aciklik_adaylari(isk, H), H).odalar == []


def test_olasilik_model_secimi():
    """v4 geliştirme önbelleğinden, ince ayarlı model (a4ia_*) A4 ince ayar önbelleğinden (kroki dışarıda bırakılmış)."""
    import numpy as np
    from deneyler.uctan_uca.asama1 import olasilik_al
    from deneyler.uctan_uca.krokiler import REPO
    v4 = olasilik_al("i09", "unet24_v4")
    n5 = olasilik_al("i09", "a4ia_t1_n5_i09")
    assert np.array_equal(v4, np.load(REPO / "dataset/a4_gelistirme/i09_unet24_v4.npz")["p_d"].astype(np.float32))
    assert np.array_equal(n5, np.load(REPO / "dataset/a4_ince_ayar/a4ia_t1_n5_i09_i09.npz")["p_d"].astype(np.float32))
    assert v4.shape == n5.shape and not np.array_equal(v4, n5)


def test_son_islem_geometriyi_degistirmez_yalniz_kalinlik_etiketi():
    """RAPOR 5.1: seçilen ayarda paralel birleştirme yok, W = 0,5 h → aynı duvarlar, yalnız cizgi/kalınlık_px."""
    from deneyler.uctan_uca.asama1 import iskelet_cikar
    from deneyler.uctan_uca.paralel import ayar_oku
    assert ayar_oku() == {"P": None, "W": 0.5}
    a, h = iskelet_cikar("i09")
    b, h2 = iskelet_cikar("i09", son_islem=True)
    assert h == h2
    assert [(w.id, w.a, w.b) for w in a.duvarlar] == [(w.id, w.a, w.b) for w in b.duvarlar]
    assert all(w.cizgi == "tek" for w in a.duvarlar)
    cift = [w for w in b.duvarlar if w.cizgi == "cift"]
    assert all(w.kalinlik_px is not None and w.kalinlik_px >= 0.5 * h for w in cift)


def test_paralel_zorla_ayari_secimi_ezer():
    """RAPOR 6.3 b: son_islem sözlükse ("P" zorla) paralel birleştirme açılır: geometri değişir (seçimde P yok)."""
    from deneyler.uctan_uca.asama1 import iskelet_ham
    a, _, _ = iskelet_ham("i06", son_islem=True)
    b, _, _ = iskelet_ham("i06", son_islem={"P": {"aci": 6.0, "dik_h": 2.0}})
    assert [(w.a, w.b) for w in b.duvarlar] != [(w.a, w.b) for w in a.duvarlar]
