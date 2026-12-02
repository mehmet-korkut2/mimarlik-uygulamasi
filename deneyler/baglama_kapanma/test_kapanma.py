"""kapanma.py: sayı–duvar bağlamasını kapanmayla seçmek (seçici) ya da elemek (eleyici). Saf mantık, veri gerekmez.

    .venv/Scripts/python -m pytest deneyler/baglama_kapanma/test_kapanma.py -v
"""

import pytest

from kapanma import Kenar, Problem, Sayi, artik, eleyici, esik, kombinasyonlar, secici, tani

# 300 × 200 dikdörtgen: üst (→) 300, sağ (↓) 200, alt (←) 300, sol (↑) 200. Alt kenar iki parça: 100 + 200.
KENARLAR = [Kenar("U", (1, 0), ["U.1"]), Kenar("R", (0, 1), ["R.1"]),
            Kenar("A", (-1, 0), ["A.1", "A.2"]), Kenar("L", (0, -1), ["L.1"])]


def problem(sayilar):
    return Problem("t", KENARLAR, sayilar)


def test_artik_dogru_atamada_sifir():
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"), Sayi("200r", 200, ["R.1"], "R.1", "R.1"),
                 Sayi("100", 100, ["A.1"], "A.1", "A.1"), Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                 Sayi("200l", 200, ["L.1"], "L.1", "L.1")])
    assert artik(p, {s.ad: s.dogru for s in p.sayilar}) == (0, 0)


def test_artik_eksik_kenar_none():
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1")])
    assert artik(p, {"300": "U.1"}) is None          # bütün parçalar dolu değil: kapanma ölçülemez


def test_kombinasyonlar_bire_bir_ve_tam():
    # iki sayı aynı parçaya gidemez; yalnız bütün dış hat parçaları dolu atamalar
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"), Sayi("200r", 200, ["R.1", "L.1"], "R.1", "R.1"),
                 Sayi("100", 100, ["A.1"], "A.1", "A.1"), Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                 Sayi("200l", 200, ["L.1", "R.1"], "L.1", "L.1")])
    ks = kombinasyonlar(p)
    assert len(ks) == 2 and all(len(set(k.atama.values())) == 5 for k in ks)
    assert all(k.skor == 0 for k in ks)               # 200'ler yer değiştirse de kapanır: belirsiz


def _yanlis_tik_problemi():
    # 100 ile 200a'nın adayları: A.1 / R.1 karışık; doğru: 100 -> A.1. Bugünkü bağlama 100'ü R.1'e koymuş.
    return problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"),
                    Sayi("200r", 200, ["R.1", "A.1"], "A.1", "R.1"),
                    Sayi("100", 100, ["A.1", "R.1"], "R.1", "A.1"),
                    Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                    Sayi("200l", 200, ["L.1"], "L.1", "L.1")])


def test_secici_en_iyi_kapanan_ve_isaret():
    s = secici(_yanlis_tik_problemi())
    assert s.atama["100"] == "A.1" and s.atama["200r"] == "R.1"
    assert s.belirsiz == set() and s.tam_kapanmadi is False


def test_secici_esitlikte_belirsiz():
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"), Sayi("200r", 200, ["R.1", "L.1"], "R.1", "R.1"),
                 Sayi("100", 100, ["A.1"], "A.1", "A.1"), Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                 Sayi("200l", 200, ["L.1", "R.1"], "L.1", "L.1")])
    assert secici(p).belirsiz == {"200r", "200l"}


def test_secici_hatali_cizimde_en_az_fark_ve_isaret():
    # sol duvar 180 yazılmış (çizim hatası): tam kapanma yok
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"), Sayi("200r", 200, ["R.1"], "R.1", "R.1"),
                 Sayi("100", 100, ["A.1"], "A.1", "A.1"), Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                 Sayi("180", 180, ["L.1"], "L.1", "L.1")])
    s = secici(p)
    assert s.tam_kapanmadi and s.skor == 20


def test_esik_cevrenin_yuzde_5_en_az_50():
    assert esik(800) == 50 and esik(2000) == 100


def test_eleyici_bugunku_korunur_eleneni_duzeltir_coklu_kalani_sorar():
    e = eleyici(_yanlis_tik_problemi())
    # bugünkü atama 100 cm fark (eşik 50): elenir; kalan tek kombinasyon 100 -> A.1, 200r -> R.1
    assert e.atama["100"] == "A.1" and e.atama["200r"] == "R.1" and e.sor == set()
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"), Sayi("200r", 200, ["R.1", "L.1"], "R.1", "R.1"),
                 Sayi("100", 100, ["A.1"], "A.1", "A.1"), Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                 Sayi("200l", 200, ["L.1", "R.1"], "R.1", "L.1")])     # bugünkü: iki 200 de R.1 (çakışma)
    e = eleyici(p)
    # kalan iki kombinasyonun ikisi de bugünküyle birer sayıda uyuşuyor (bugünkü çelişkili): ikisi de sorulur
    assert e.sor == {"200r", "200l"}
    assert e.atama["300"] == "U.1" and e.atama["100"] == "A.1"   # her kalanda aynı olanlar korunur


def test_eleyici_hic_kalan_yoksa_bugunku_ve_isaret():
    p = problem([Sayi("300", 300, ["U.1"], "U.1", "U.1"), Sayi("200r", 200, ["R.1"], "R.1", "R.1"),
                 Sayi("100", 100, ["A.1"], "A.1", "A.1"), Sayi("200a", 200, ["A.2"], "A.2", "A.2"),
                 Sayi("90", 90, ["L.1"], "L.1", "L.1")])             # 110 cm fark > eşik
    e = eleyici(p)
    assert e.hicbiri_kalmadi and e.atama == {s.ad: s.bugunku for s in p.sayilar}


def test_tani_dogru_atamanin_sirasi():
    t = tani(_yanlis_tik_problemi())
    assert t["dogru_skor"] == 0 and t["dogru_sira"] == 1 and t["daha_iyi_yanlis"] == 0
    assert t["dogru_adaylarda"] is True
