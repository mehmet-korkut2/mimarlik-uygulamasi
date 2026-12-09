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


# ---- Görev 4: iskelet → duvar çizgileri, ölçüm ----
from deneyler.asama1_seg.sentetik.maske import maske_ciz  # noqa: E402

AYAR_C = {"iskelet": "zhang", "dp_h": 0.3, "dal_h": 1.0, "bosluk_h": 0.5, "en_kisa_h": 1.0}


def _maske(duvarlar, h=20.0, sekil=(400, 500), acikliklar=()):
    return (maske_ciz(sekil, duvarlar, h, acikliklar) == 1).astype(np.uint8)


def test_maske_iskelet_dikdortgen_oda():
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.olc import duvar_olc
    h = 20.0
    e = _etiket([_w("w1", (100, 100), (400, 100)), _w("w2", (400, 100), (400, 300)), _w("w3", (400, 300), (100, 300)),
                 _w("w4", (100, 300), (100, 100))], boyut=(500, 400))
    e["h"] = h
    b = maske_iskelet(_maske(e["duvarlar"], h), h, AYAR_C)
    assert sum(w.cizgi != "yok" for w in b.duvarlar) == 4
    assert duvar_olc(b, dogru_iskelet(e), h, (400, 500), e)["duvar"]["f1"] == 1.0


def test_maske_iskelet_kapi_ve_t():
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.olc import duvar_olc
    h = 20.0
    ws = [_w("w1", (100, 100), (400, 100)), _w("w2", (400, 100), (400, 300)), _w("w3", (400, 300), (100, 300)),
          _w("w4", (100, 300), (100, 100)), _w("w5", (250, 100), (250, 300))]
    ac = [{"duvar": "w3", "tur": "kapi", "a": [300, 300], "b": [360, 300]}]
    e = _etiket(ws, ac, boyut=(500, 400))
    e["h"] = h
    b = maske_iskelet(_maske(ws, h, acikliklar=ac), h, AYAR_C)
    d = dogru_iskelet(e)
    assert len(d.duvarlar) == 8
    assert duvar_olc(b, d, h, (400, 500), e)["duvar"]["f1"] == 1.0


def test_maske_iskelet_cift_duvar_orta_cizgi():
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    h = 20.0
    w = _w("w1", (100, 200), (400, 200), "cift", 16.0)
    b = maske_iskelet(_maske([w], h), h, AYAR_C)
    ws = [x for x in b.duvarlar if x.cizgi != "yok"]
    assert len(ws) == 1
    xs = sorted([ws[0].a[0], ws[0].b[0]])
    assert abs(ws[0].a[1] - 200) <= 1.5 and abs(ws[0].b[1] - 200) <= 1.5
    assert abs(xs[0] - 100) <= 0.5 * h and abs(xs[1] - 400) <= 0.5 * h


def test_bos_tahmin():
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.olc import duvar_olc
    h = 20.0
    e = _etiket(ODA, boyut=(400, 300))
    d = dogru_iskelet(e)
    for m in (np.zeros((300, 400), np.uint8), np.pad(np.ones((1, 1), np.uint8), ((150, 149), (200, 199)))):
        b = maske_iskelet(m, h, AYAR_C)
        r = duvar_olc(b, d, h, (300, 400), e)
        assert r["duvar"]["f1"] == 0.0 and r["duvar_2h"]["f1"] == 0.0


def test_duvar_2h_ikincil():
    from deneyler.asama1_seg.a4.olc import duvar_olc
    from mimarlik.faz3.iskelet import Duvar, Iskelet
    e = _etiket(ODA + [_w("k", (300, 50), (315, 50))], boyut=(400, 300))   # 1,5 h'lik kısa doğru parça
    d = dogru_iskelet(e)
    b = Iskelet("", [Duvar(w.id, w.a, w.b) for w in d.duvarlar if w.boy_px >= 2 * H])
    r = duvar_olc(b, d, H, (300, 400), e)
    assert r["duvar"]["duyarlilik"] == pytest.approx(4 / 5, abs=1e-3)
    assert r["duvar_2h"]["f1"] == 1.0


def test_yp_nedeni_olcu_cizgisi():
    from deneyler.asama1_seg.a4.olc import duvar_olc
    from mimarlik.faz3.iskelet import Duvar, Iskelet
    e = _etiket(ODA, boyut=(400, 300))
    e["olcu_cizgileri"] = [{"a": [40, 30], "b": [260, 30], "tur": "cephe_olcu"}]
    e["cerceve_cizgileri"] = []
    d = dogru_iskelet(e)
    b = Iskelet("", [Duvar(w.id, w.a, w.b) for w in d.duvarlar] +
                [Duvar("y1", (60, 31), (200, 31)), Duvar("y2", (150, 120), (200, 160)), Duvar("y3", (395, 20), (395, 280))])
    r = duvar_olc(b, d, H, (300, 400), e)
    assert r["yp_nedeni"] == {"cephe_olcu": 1, "diger": 1, "kenar": 1}


def test_yp_nedeni_yazi():
    """Orta noktası bir yazı ya da sayı kutusunda (0,5 h genişletilmiş) olan sahte duvar `yazi`."""
    from deneyler.asama1_seg.a4.olc import yp_nedeni
    from mimarlik.faz3.iskelet import Duvar
    e = _etiket(ODA, boyut=(400, 300))
    e["yazilar"] = [{"metin": "SALON", "kutu": [100, 100, 160, 120]}]
    e["sayilar"] = [{"metin": "250", "kutu": [100, 150, 130, 165]}]
    assert yp_nedeni(Duvar("a", (105, 110), (150, 110)), e, H) == "yazi"
    assert yp_nedeni(Duvar("b", (100, 160), (120, 168)), e, H) == "yazi"
    assert yp_nedeni(Duvar("c", (180, 110), (220, 110)), e, H) == "diger"


def test_ince_duvar_kovalari():
    from deneyler.asama1_seg.a4.olc import duvar_olc
    from mimarlik.faz3.iskelet import Duvar, Iskelet
    w1, w2 = _w("a", (50, 50), (250, 50)), _w("b", (50, 150), (250, 150))
    w1["kalem_px"], w2["kalem_px"] = 1.0, 5.0
    e = _etiket([w1, w2], boyut=(400, 300))
    d = dogru_iskelet(e)
    b = Iskelet("", [Duvar("x", (50, 150), (250, 150))])
    r = duvar_olc(b, d, H, (300, 400), e)
    assert r["ince"]["<1.5"] == {"dogru": 1, "bulunan": 0, "duyarlilik": 0.0}
    assert r["ince"][">=4"] == {"dogru": 1, "bulunan": 1, "duyarlilik": 1.0}
    r = duvar_olc(b, d, H, (300, 400), e, olcek=0.5)                 # model girişinde yarı kalınlık
    assert r["ince"]["2.5-4"]["dogru"] == 1 and r["ince"]["<1.5"]["dogru"] == 1


# ---- Görev 5: çok ölçekli tahmin, ayar dosyası ----
def _kucuk_model():
    import torch
    from deneyler.asama1_seg.model import HafifUNet
    torch.manual_seed(0)
    return HafifUNet(4).eval()


def _goruntu(H=160, W=200):
    rng = np.random.default_rng(0)
    g = np.full((H, W, 3), 240, np.uint8)
    for _ in range(12):
        x0, y0 = rng.integers(0, W), rng.integers(0, H)
        cv2.line(g, (int(x0), int(y0)), (int(rng.integers(0, W)), int(rng.integers(0, H))), (20, 20, 20), 3)
    return g


def test_olasilik_tek_olcek_ayni():
    from deneyler.asama1_seg.a4.cok_olcek import olasilik
    from deneyler.asama1_seg.egit import tahmin
    m, g = _kucuk_model(), _goruntu()
    p = olasilik(m, g, (200,), cihaz="cpu")
    assert p.shape == (160, 200) and p.dtype == np.float32
    assert np.abs(p - tahmin(m, g, "cpu")).max() < 1e-5


def test_karolu_ayni():
    from deneyler.asama1_seg.a4.cok_olcek import olasilik
    m, g = _kucuk_model(), _goruntu()
    a = olasilik(m, g, (200,), cihaz="cpu")
    b = olasilik(m, g, (200,), karo=64, cihaz="cpu")
    assert np.abs(a - b).max() < 1e-3


def test_cok_olcek_birlestir():
    from deneyler.asama1_seg.a4.cok_olcek import olasilik
    m, g = _kucuk_model(), _goruntu()
    p1, p2 = olasilik(m, g, (100,), cihaz="cpu"), olasilik(m, g, (200,), cihaz="cpu")
    assert np.allclose(olasilik(m, g, (100, 200), "ort", cihaz="cpu"), (p1 + p2) / 2, atol=1e-6)
    assert np.allclose(olasilik(m, g, (100, 200), "max", cihaz="cpu"), np.maximum(p1, p2), atol=1e-6)


def test_ayar_json_yuvarlak(tmp_path):
    from deneyler.asama1_seg.a4.calistir import ayar_oku, ayar_yaz
    a = {"on_isleme": "aydinlik", "uzunlar": [1024, 1536], "birlestir": "ort", "acma_h": 0.1, "kapama_h": 0.3,
         "en_kucuk_alan_h2": 0.5, "iskelet": "zhang", "dp_h": 0.2, "dal_h": 1.0, "bosluk_h": 0.5, "en_kisa_h": 0.75}
    f = tmp_path / "a.json"
    ayar_yaz(a, f, {"not": "x"})
    assert ayar_oku(f) == a


def test_karisik_planlar_egitim_ve_dengeli():
    """v5 ek verisi: yalnız eğitim kümesi planları, seviye başına eşit, her plan bir kez."""
    from deneyler.asama1_seg.seviye_veri import karisik_planlar
    from deneyler.asama1_seg.veri_seti import kume
    sv = ("yalin", "temiz", "el", "kagit")
    ps = karisik_planlar(25, sv)
    assert len(ps) == 100 and len({p for p, _ in ps}) == 100
    assert all(kume(p) == "egitim" for p, _ in ps)
    assert {s: sum(1 for _, x in ps if x == s) for s in sv} == {s: 25 for s in sv}


def test_karisik_kimlik_cakismaz():
    from deneyler.asama1_seg.seviye_veri import karisik_kimlik
    assert karisik_kimlik(12, "temiz") == "p000012_g0_temiz"
