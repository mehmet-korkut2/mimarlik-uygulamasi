"""A4 testleri (plan `docs/superpowers/plans/2026-12-09-a4-kolaydan-zora.md`)."""

import pytest

from deneyler.asama1_seg.a4.dogru import dogru_iskelet

H = 10.0


def _w(i, a, b, cizgi="tek", k=0.0):
    return {"id": i, "a": list(a), "b": list(b), "cizgi": cizgi, "kalinlik_px": k, "kalem_px": 2.0}


def _etiket(duvarlar, acikliklar=(), boyut=(400, 300)):
    return {"h": H, "boyut": list(boyut), "duvarlar": list(duvarlar), "acikliklar": list(acikliklar), "kolonlar": []}


ODA = [_w("w1", (50, 50), (250, 50)), _w("w2", (250, 50), (250, 200)), _w("w3", (250, 200), (50, 200)),
       _w("w4", (50, 200), (50, 50))]


def _boylar(isk):
    return sorted(round(w.boy_px, 1) for w in isk.duvarlar)


def test_dogru_iskelet_kapi_boler():
    e = _etiket(ODA, [{"duvar": "w1", "tur": "kapi", "a": [120, 50], "b": [160, 50]}])
    isk = dogru_iskelet(e)
    assert len(isk.duvarlar) == 5
    parca = sorted((w for w in isk.duvarlar if w.a[1] == 50 and w.b[1] == 50), key=lambda w: min(w.a[0], w.b[0]))
    assert [(min(w.a[0], w.b[0]), max(w.a[0], w.b[0])) for w in parca] == [(50, 120), (160, 250)]
    assert all(hasattr(w, "kalem_px") and w.kalem_px == 2.0 for w in isk.duvarlar)


def test_dogru_iskelet_t_birlesim():
    e = _etiket(ODA + [_w("w5", (150, 50), (150, 200))])          # üst ve alt duvarlara T
    isk = dogru_iskelet(e)
    assert len(isk.duvarlar) == 7                                   # w1, w3 ikişer parça
    assert _boylar(isk).count(100.0) == 4


def test_dogru_iskelet_t_birlesim_yakin_uc():
    """Uç, duvarın 0,5 h yakınında (tam üstünde değil) → yine bölünür; 0,5 h'den uzaksa bölünmez."""
    e = _etiket(ODA + [_w("w5", (150, 54), (150, 120))])
    assert len(dogru_iskelet(e).duvarlar) == 6
    e = _etiket(ODA + [_w("w5", (150, 57), (150, 120))])
    assert len(dogru_iskelet(e).duvarlar) == 5


def test_dogru_iskelet_kisa_parca_ve_kirpma():
    e = _etiket(ODA, [{"duvar": "w1", "tur": "kapi", "a": [56, 50], "b": [100, 50]}])   # solda 0,6 h kalır
    isk = dogru_iskelet(e)
    assert len(isk.duvarlar) == 4
    assert all(w.boy_px >= H for w in isk.duvarlar)
    e = _etiket([_w("d1", (300, 100), (500, 100)), _w("d2", (450, 20), (450, 250)), _w("d3", (-50, 10), (-10, 10))])
    isk = dogru_iskelet(e)
    assert len(isk.duvarlar) == 1                                    # d2 tamamen dışarıda, d3 de
    w = isk.duvarlar[0]
    assert sorted([w.a[0], w.b[0]]) == pytest.approx([300, 400])


def test_dogru_iskelet_cizgi_turu():
    e = _etiket([_w("a", (50, 50), (250, 50), "tarali", 8.0), _w("b", (50, 100), (250, 100), "cift", 6.0),
                 _w("c", (50, 150), (250, 150), "yok")])
    isk = dogru_iskelet(e)
    assert [(w.cizgi, w.kalinlik_px) for w in isk.duvarlar] == [("cift", 8.0), ("cift", 6.0)]


def test_dogru_iskelet_kendisiyle_f1_bir():
    from deneyler.asama1_seg.sentetik import uret
    from deneyler.faz3_prototip.olc import asama1_olc
    for p in range(5):
        o = uret(p, 0, seviye="temiz")
        d = dogru_iskelet(o["etiket"])
        assert d.duvarlar
        assert asama1_olc(d, d, o["etiket"]["h"], o["maske"].shape)["duvar"]["f1"] == 1.0


# ---- Görev 3: morfoloji ve iskelet ----
import cv2  # noqa: E402
import numpy as np  # noqa: E402

from deneyler.asama1_seg.a4 import morfoloji as mf  # noqa: E402

AYAR0 = {"acma_h": 0.0, "kapama_h": 0.0, "en_kucuk_alan_h2": 0.0, "delik_h2": 0.0}


def _say(m):
    return cv2.connectedComponents(m.astype(np.uint8), connectivity=8)[0] - 1


def test_kapama_kirik_duvari_birlestirir():
    h = 20.0
    p = np.zeros((100, 300), np.float32)
    p[45:51, 20:140] = 0.9
    p[45:51, 146:280] = 0.9                                         # 0,3 h boşluk
    assert _say(mf.maske_temizle(p, h, AYAR0)) == 2
    assert _say(mf.maske_temizle(p, h, {**AYAR0, "kapama_h": 0.5})) == 1


def test_kucuk_bilesen_silinir():
    h = 20.0
    p = np.zeros((100, 300), np.float32)
    p[45:51, 20:280] = 0.9
    p[10:13, 100:103] = 0.9                                         # 9 px ≈ 0,02 h²
    m = mf.maske_temizle(p, h, {**AYAR0, "en_kucuk_alan_h2": 0.2})
    assert _say(m) == 1 and m[47, 150] == 1 and m[11, 101] == 0


def test_esik_yarim():
    p = np.full((10, 10), 0.49, np.float32)
    p[5, 5] = 0.51
    m = mf.maske_temizle(p, 10.0, AYAR0)
    assert m.sum() == 1 and m.dtype == np.uint8


def test_iskelet_tek_piksel_ve_baglanti():
    h = 20.0
    m = np.zeros((200, 200), np.uint8)
    m[40:50, 40:160] = 1
    m[40:160, 40:50] = 1                                            # L
    for yontem in ("zhang", "lee"):
        s = mf.iskelet(m, yontem)
        assert _say(s) == 1
        assert s.dtype == np.uint8 and set(np.unique(s)) <= {0, 1}
        # 1 px kalınlık: hiçbir 2×2 blok tamamen dolu değil
        assert not (s[:-1, :-1] & s[1:, :-1] & s[:-1, 1:] & s[1:, 1:]).any()
        ys, xs = np.nonzero(s)
        assert xs.max() >= 160 - 0.5 * h - 1 and ys.max() >= 160 - 0.5 * h - 1


def test_on_morfoloji_aydinlik():
    h = 20.0
    yy, xx = np.mgrid[0:300, 0:400]
    kagit = (150 + 90 * xx / 400 + 0 * yy).astype(np.float32)       # eğimli aydınlatma
    img = kagit.copy()
    img[100:104, 50:350] = 30                                       # çizgi
    bgr = np.repeat(img[..., None], 3, 2).clip(0, 255).astype(np.uint8)
    out = mf.on_morfoloji(bgr, h, {"on_isleme": "aydinlik"})
    assert out.shape == bgr.shape and out.dtype == np.uint8
    alan = np.ones((300, 400), bool)
    alan[90:115, :] = False
    assert bgr[..., 0][alan].std() >= 3 * out[..., 0][alan].std()
    assert out[102, 200, 0] < 100                                   # çizgi koyu kalır
    assert (mf.on_morfoloji(bgr, h, {"on_isleme": "yok"}) == bgr).all()
