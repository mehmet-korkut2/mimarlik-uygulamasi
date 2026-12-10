"""A2 sürüm 2: sentetik üretici ve veri seti testleri (.venv-deney: Pillow gerekli)."""

import math

import numpy as np
import pytest

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.sentetik import SINIFLAR, uret
from deneyler.asama1_seg.sentetik.maske import maske_ciz
from deneyler.asama1_seg.sentetik.plan import ODA_TR, ODA_YABANCI, plan_uret

ORNEKLER = [(p, 0) for p in range(6)] + [(0, 1), (0, 2)]


@pytest.fixture(scope="module")
def ornekler():
    return {k: uret(*k) for k in ORNEKLER}


def test_ayni_tohum_ayni_ornek(ornekler):
    a = uret(3, 0)
    assert np.array_equal(a["goruntu"], ornekler[(3, 0)]["goruntu"]) and np.array_equal(a["maske"], ornekler[(3, 0)]["maske"])


def test_ayni_plan_farkli_gorunum(ornekler):
    a, b = ornekler[(0, 1)], ornekler[(0, 2)]
    assert a["etiket"]["parametreler"]["plan"] == b["etiket"]["parametreler"]["plan"]
    assert len(a["etiket"]["duvarlar"]) == len(b["etiket"]["duvarlar"])
    assert a["goruntu"].shape != b["goruntu"].shape or not np.array_equal(a["goruntu"], b["goruntu"])


def test_maske_boyut_sinif_ve_duvar(ornekler):
    for o in ornekler.values():
        assert o["goruntu"].shape[:2] == o["maske"].shape
        assert set(np.unique(o["maske"])) <= set(SINIFLAR)
        assert (o["maske"] == 1).mean() > 0.001


def test_maske_ortak_tanimla_ayni(ornekler):
    """Üreticinin maskesi, etiketten ortak tanımla çizilen maskeyle birebir aynı (eğitim = test kuralı)."""
    for o in ornekler.values():
        e = o["etiket"]
        m = maske_ciz(o["maske"].shape, e["duvarlar"], e["h"], e["acikliklar"], e["kolonlar"], olcu=e["olcu_ogeleri"])
        assert np.array_equal(m, o["maske"])


def test_orta_cizgi_maskede(ornekler):
    """Etiket koordinatları son görüntüyle hizalı: duvar orta çizgisi (açıklıklar hariç) maskede duvar."""
    for o in ornekler.values():
        m, e = o["maske"], o["etiket"]
        ic = top = 0
        for w in e["duvarlar"]:
            for t in np.linspace(0.05, 0.95, 25):
                x = int(round(w["a"][0] + (w["b"][0] - w["a"][0]) * t))
                y = int(round(w["a"][1] + (w["b"][1] - w["a"][1]) * t))
                if 0 <= y < m.shape[0] and 0 <= x < m.shape[1]:
                    top += 1
                    ic += m[y, x] in (1, 2, 3, 4)
        assert ic / top >= 0.98


def test_sayilar_cogunlukla_arka_plan(ornekler):
    oran = []
    for o in ornekler.values():
        for s in o["etiket"]["sayilar"]:
            x0, y0, x1, y1 = (int(v) for v in s["kutu"])
            b = o["maske"][max(0, y0):y1 + 1, max(0, x0):x1 + 1]
            if b.size:
                oran.append((b == 0).mean())
    assert np.mean(oran) >= 0.75


def test_dagilimlar_kullanici_istekleri():
    """40 plan × 1 görünüm: çözünürlük çoğunlukla 1500–4000, düşük azınlık; plan kâğıdın %40–90'ı; kâğıt rengi gerçekçi;
    oda adları ağırlıkla Türkçe; mavi mürekkep baskın; üç duvar stili."""
    uz, kap, renk, mur, stil = [], [], set(), [], set()
    for p in range(100, 140):
        e = uret(p, 0)["etiket"]["parametreler"]
        uz.append(e["fotograf"]["cikis_uzun_kenar"])
        kap.append(e["cizim"]["plan_kaplama"])
        renk.add(e["kagit"]["renk"])
        mur.append(e["cizim"]["duvar_kalemi"]["renk"])
        stil.add(e["cizim"]["duvar_stili"])
    uz = np.array(uz)
    assert ((uz >= 1500) & (uz <= 4000)).mean() >= 0.65 and (uz < 1100).mean() > 0
    assert min(kap) >= 0.4 and max(kap) <= 0.9
    assert renk <= {"beyaz", "krem", "sararmis"}
    mavi_aile = (mur.count("mavi") + mur.count("koyu_mavi")) / len(mur)   # mavi tükenmez tonları ağırlıklı
    assert mavi_aile >= 0.5 and stil == {"tek", "cift", "tarali"}
    tr = yab = 0
    for p in range(300):
        for et in plan_uret(p)["etiketler"]:
            if et["tur"] == "oda":
                tr += et["metin"] in ODA_TR
                yab += et["metin"] in ODA_YABANCI
    assert tr / (tr + yab) >= 0.8


def test_kume_plan_duzeyinde_ve_sabit():
    assert veri_seti.kume(42) == veri_seti.kume(42)
    kumeler = [veri_seti.kume(p) for p in range(2000)]
    assert abs(kumeler.count("egitim") / 2000 - 0.8) < 0.04 and kumeler.count("test") > 100


def test_veri_seti_yaz_oku_olcekle(tmp_path):
    d = veri_seti.sentetik_uret("deneme", 2, gorunum=2, tohum=10, kok=tmp_path, uzun_kenar=512)
    assert {p.name for p in d.iterdir()} >= {"annotations", "cad", "images", "masks", "bolunme.csv", "istatistik.json"}
    ids = veri_seti.kimlikler(d)
    assert ids == ["p000010_g0", "p000010_g1", "p000011_g0", "p000011_g1"]
    b = veri_seti.bolunme(d)
    assert b["p000010_g0"] == b["p000010_g1"] == veri_seti.kume(10)     # aynı plan aynı kümede
    o = veri_seti.oku(d, ids[0])
    assert max(o["goruntu"].shape[:2]) == 512 and o["goruntu"].shape[:2] == o["maske"].shape
    e = o["etiket"]
    m = maske_ciz(o["maske"].shape, e["duvarlar"], e["h"], e["acikliklar"], e["kolonlar"], olcu=e["olcu_ogeleri"])
    assert np.array_equal(m, o["maske"]) and e["plan_tohumu"] == 10 and "parametreler" in e
    with pytest.raises(ValueError):
        veri_seti.yaz(d, "bozuk", np.zeros((10, 10, 3), np.uint8), np.zeros((9, 10), np.uint8), {})


def test_acili_duvar_ve_aciklik_var():
    egik = aciklik = 0
    for p in range(60):
        pl = plan_uret(p)
        aciklik += bool(pl["acikliklar"])
        for w in pl["duvarlar"]:
            a = abs(math.degrees(math.atan2(w["b"][1] - w["a"][1], w["b"][0] - w["a"][0]))) % 90
            egik += 10 < a < 80
    assert aciklik >= 45 and egik >= 10


def test_soluk_murekkep_azinlik():
    """Kullanıcı isteği (2026-12-08): soluk / gri çizim ~%10; çoğunluk koyu tükenmez."""
    from deneyler.asama1_seg.sentetik.kalem import kalem_sec
    rng = np.random.default_rng(0)
    k = [kalem_sec(rng, 20) for _ in range(4000)]
    soluk = np.mean([x.soluk for x in k])
    assert 0.06 <= soluk <= 0.12
    assert np.mean([x.yogunluk >= 0.88 for x in k if not x.soluk]) == 1.0


def test_duzensiz_geometri_koridor_girinti():
    """Kullanıcı isteği (2026-12-08): koridor ve girinti daha sık (geliştirme seti i01, i02, i07)."""
    kor = gir = duzensiz = 0
    for t in range(300):
        p = plan_uret(t)["parametreler"]
        kor += bool(p.get("koridor"))
        gir += bool(p.get("girinti"))
        duzensiz += any(p.get(k) for k in ("koridor", "girinti", "l_bicimi", "cumba", "pah"))
    assert kor >= 50 and gir >= 90 and duzensiz / 300 >= 0.7


def test_negatif_secim_paylari():
    """Sürüm 3: cephe ölçüsü çoğunlukla duvar kalemiyle; yakın ölçü, uzatma, çerçeve, arsa azınlık ama var."""
    from deneyler.asama1_seg.sentetik import negatif as ng
    rng = np.random.default_rng(5)
    s = [ng.secim(rng) for _ in range(4000)]
    cephe = [x for x in s if x["cephe_kenarlari"]]
    assert 0.45 <= len(cephe) / len(s) <= 0.65
    assert np.mean([x["ayni_kalem"] for x in cephe]) >= 0.55
    assert all(x["sira"] in (1, 2, 3) for x in cephe)
    assert np.mean([x["sira"] >= 2 for x in cephe]) >= 0.6          # zincir + toplam
    assert 0.2 <= np.mean([x["yakin"] for x in s]) <= 0.4
    assert 0.18 <= np.mean([x["kagit_cercevesi"] for x in s]) <= 0.32   # istenen; yer yoksa çizilmez
    assert 0.22 <= np.mean([x["arsa"] for x in s]) <= 0.38


HEPSI = {"cephe_kenarlari": ["ust", "alt", "sol", "sag"], "ayni_kalem": True, "yakin": True, "sira": 3,
         "uzatma": True, "tek_olcu_ayni_kalinlik": True, "kagit_cercevesi": True, "cift_cerceve": True, "arsa": True,
         "arsa_cift": True, "arsa_kesikli": False}


@pytest.mark.parametrize("plan", [0, 6, 7])
def test_negatifler_maskede_arka_plan(plan):
    """Zorlanmış negatifler: ölçü, uzatma ve çerçeve çizgileri çizildi, etikette var; maskede ölçü ve uzatma sınıf 5
    (A4 ölçü sınıfı, 2026-12-10; önce 0), çerçeve arka plan; hiçbiri duvar değil."""
    o = uret(plan, 0, negatif=HEPSI)
    m, e = o["maske"], o["etiket"]
    turler = {c["tur"] for c in e["olcu_cizgileri"]} | {c["tur"] for c in e["cerceve_cizgileri"]}
    assert {"cephe_olcu", "uzatma"} <= turler
    assert ("arsa" in turler) == e["parametreler"]["negatif"]["arsa"]
    assert ("kagit_cercevesi" in turler) == e["parametreler"]["negatif"]["kagit_cercevesi"]
    assert e["parametreler"]["negatif"]["cephe_cizgi"] >= 4

    def arka_pay(cizgiler, degerler=(0,)):
        ic = top = 0
        for c in cizgiler:
            for t in np.linspace(0.1, 0.9, 20):
                x = int(round(c["a"][0] + (c["b"][0] - c["a"][0]) * t))
                y = int(round(c["a"][1] + (c["b"][1] - c["a"][1]) * t))
                if 0 <= y < m.shape[0] and 0 <= x < m.shape[1]:
                    top += 1
                    ic += m[y, x] in degerler
        return ic / max(1, top)
    assert arka_pay([c for c in e["olcu_cizgileri"] if c["tur"] != "uzatma"], (5,)) >= 0.97
    assert arka_pay([c for c in e["olcu_cizgileri"] if c["tur"] == "uzatma"], (5,)) >= 0.8   # duvara değen uç duvar
    if e["cerceve_cizgileri"]:
        assert arka_pay(e["cerceve_cizgileri"], (0, 5)) >= 0.95   # zorlanmış dış cephe sırası çerçeveyle çakışabilir


def test_negatif_cizgiler_goruntude_murekkep():
    """Cephe ölçü çizgisi gerçekten çizildi: çizgi boyunca görüntü çevresinden koyu."""
    o = uret(3, 0, negatif=HEPSI)
    g = o["goruntu"].astype(np.float32).mean(2)
    fark = []
    for c in o["etiket"]["olcu_cizgileri"]:
        if c["tur"] != "cephe_olcu":
            continue
        for t in np.linspace(0.2, 0.8, 10):
            x = int(round(c["a"][0] + (c["b"][0] - c["a"][0]) * t))
            y = int(round(c["a"][1] + (c["b"][1] - c["a"][1]) * t))
            if 12 <= y < g.shape[0] - 12 and 12 <= x < g.shape[1] - 12:   # arka plan geniş pencereden (kalın kalem
                fark.append(np.median(g[y - 12:y + 13, x - 12:x + 13]) - g[y - 3:y + 4, x - 3:x + 4].min())  # 7×7'yi doldurur)
    assert np.mean(fark) > 15


def test_sahne_dokulu_zemin_sayfa_kenari():
    from deneyler.asama1_seg.sentetik import sahne as sh
    assert sum(sh.ZEMIN[z] for z in sh.DOKULU_ZEMINLER) / sum(sh.ZEMIN.values()) >= 0.4
    turler = set()
    for i in range(60):
        rng = np.random.default_rng(i)
        img, tur = sh.zemin_uret(rng, 160, 120)
        assert img.shape == (120, 160, 3) and np.isfinite(img).all()
        turler.add(tur)
        if tur in ("dokulu", "desenli"):
            assert img.std() > 3
    assert {"dokulu", "desenli"} <= turler


def test_istatistik_negatif_paylari(tmp_path):
    d = veri_seti.sentetik_uret("v", 3, kok=tmp_path, uzun_kenar=512)
    import json
    s = json.loads((d / "istatistik.json").read_text(encoding="utf-8"))
    for k in ("cephe_olcu", "cephe_ayni_kalem", "olcu_yakin", "uzatma", "kagit_cercevesi", "arsa", "sayfa_kenari",
              "kirpik", "dokulu_zemin"):
        assert k in s["negatif"] and 0 <= s["negatif"][k] <= 1


def test_olcekle_negatif_cizgileri():
    """Ölçekleme ölçü / çerçeve çizgilerini de taşır (yeni etiketler `cizgiler_olcekli`)."""
    o = uret(6, 0, negatif=HEPSI)
    k = veri_seti.olcekle(o, 512)
    f = 512 / max(o["goruntu"].shape[:2])
    for ad in ("olcu_cizgileri", "cerceve_cizgileri"):
        assert o["etiket"][ad]
        for c0, c1 in zip(o["etiket"][ad], k["etiket"][ad]):
            assert np.allclose(c1["a"], np.array(c0["a"]) * f) and np.allclose(c1["b"], np.array(c0["b"]) * f)
    assert k["etiket"]["cizgiler_olcekli"] is True


# ---- A4 Görev 1: zorluk seviyeleri (eşli veri) ----
SEVIYE_ADLARI = ("yalin", "temiz", "el", "kagit", "foto", "gercekci")


@pytest.fixture(scope="module")
def seviyeli():
    return {(p, s): uret(p, 0, seviye=s) for p in range(3) for s in SEVIYE_ADLARI}


def test_seviyeler_ayni_dogru_cevap(seviyeli):
    """Aynı plan, her seviyede aynı doğru cevap: duvarların kâğıt koordinatı ve açıklıklar; fotoğrafsız seviyelerde
    maske birebir aynı."""
    for p in range(3):
        ref = seviyeli[(p, "temiz")]["etiket"]
        for s in SEVIYE_ADLARI:
            e = seviyeli[(p, s)]["etiket"]
            assert e["seviye"] == s
            assert [(w["id"], w["a"], w["b"], w["cizgi"], w["kalinlik_px"]) for w in e["duvarlar_kagit"]] == \
                [(w["id"], w["a"], w["b"], w["cizgi"], w["kalinlik_px"]) for w in ref["duvarlar_kagit"]]
            assert [(o["duvar"], o["tur"]) for o in e["acikliklar"]] == [(o["duvar"], o["tur"]) for o in ref["acikliklar"]]
        for s in ("yalin", "el", "kagit"):
            d4 = lambda x: np.where(x == 5, 0, x)  # noqa: E731  (ölçü sınıfı içerikle gelir; yalında yok)
            assert np.array_equal(d4(seviyeli[(p, s)]["maske"]), d4(seviyeli[(p, "temiz")]["maske"]))


def test_temiz_seviye_bozulmasiz(seviyeli):
    import cv2
    for p in range(3):
        o = seviyeli[(p, "temiz")]
        g = o["goruntu"].astype(int)
        assert (g[..., 0] == g[..., 1]).all() and (g[..., 1] == g[..., 2]).all()      # yalnız gri: siyah kalem
        murekkep = (g[..., 0] < 250).astype(np.uint8)
        uzak = cv2.dilate(murekkep, np.ones((7, 7), np.uint8)) == 0
        assert (g[..., 0][uzak] == 255).all()                                        # kâğıt düz beyaz
        y = seviyeli[(p, "yalin")]["etiket"]
        assert y["sayilar"] == [] and y["olcu_cizgileri"] == [] and y["cerceve_cizgileri"] == [] and y["yazilar"] == []
        assert o["etiket"]["sayilar"]                                                # temizde içerik var


def test_seviye_yalniz_kendi_bozulmasi(seviyeli):
    for p in range(3):
        par = {s: seviyeli[(p, s)]["etiket"]["parametreler"]["seviye"] for s in SEVIYE_ADLARI}
        assert par["el"] == {"icerik": True, "el": True, "kagit": False, "foto": False}
        assert par["kagit"] == {"icerik": True, "el": False, "kagit": True, "foto": False}
        assert par["foto"] == {"icerik": True, "el": False, "kagit": False, "foto": True}
        assert par["gercekci"] == {"icerik": True, "el": True, "kagit": True, "foto": True}
        for s in ("el", "temiz"):                                                    # kâğıt ve foto yok: beyaz kenar
            g = seviyeli[(p, s)]["goruntu"]
            assert seviyeli[(p, s)]["goruntu"].shape[:2] == seviyeli[(p, "temiz")]["goruntu"].shape[:2]
        gk = seviyeli[(p, "kagit")]["goruntu"].astype(int)
        assert not ((gk[..., 0] == gk[..., 1]) & (gk[..., 1] == gk[..., 2])).all()   # kâğıt rengi / deseni var
        # el kapalı: tek çizgili duvarın mürekkebi orta çizgisinden < 1,5 px sapar (titreme yok)
        e = seviyeli[(p, "kagit")]["etiket"]
        if e["parametreler"]["cizim"]["duvar_stili"] == "tek":
            g = seviyeli[(p, "temiz")]["goruntu"][..., 0]
            for w in e["duvarlar"][:3]:
                (xa, ya), (xb, yb) = w["a"], w["b"]
                if abs(ya - yb) < 1e-6 and abs(xb - xa) > 40:                        # yatay duvar
                    x = int((xa + xb) / 2)
                    kol = np.nonzero(g[int(ya) - 8:int(ya) + 9, x] < 128)[0]
                    if kol.size:
                        assert abs(kol.mean() - 8 - (ya - int(ya))) < 1.5


def test_kagit_koseleri(seviyeli):
    import cv2
    for p in range(3):
        for s in ("foto", "gercekci", "temiz"):
            o = seviyeli[(p, s)]
            k = np.array(o["etiket"]["kagit_koseleri"], np.float32)
            assert k.shape == (4, 2)
            H, W = o["maske"].shape
            if s == "temiz":
                assert np.allclose(k, [[0, 0], [W, 0], [W, H], [0, H]], atol=1)
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [np.round(k).astype(np.int32)], 1)
            assert np.isin(o["maske"][m == 0], (0, 5)).all()                                   # duvarlar kâğıdın içinde


def test_olcekle_yeni_alanlar(seviyeli):
    from deneyler.asama1_seg.veri_seti import olcekle
    o = seviyeli[(0, "foto")]
    f = 1024 / max(o["goruntu"].shape[:2])
    k = olcekle(o, 1024)["etiket"]
    assert np.allclose(k["kagit_koseleri"], np.array(o["etiket"]["kagit_koseleri"]) * f)
    assert np.isclose(k["duvarlar"][0]["kalem_px"], o["etiket"]["duvarlar"][0]["kalem_px"] * f)
