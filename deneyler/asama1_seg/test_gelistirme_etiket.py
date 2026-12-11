"""Geliştirme seti etiket taslağı (a4/gelistirme_etiket.py): birleştirme, durum, inceleme, numaralama."""

import pytest

H = 10.0


def _p(a, b, k):
    return {"a": a, "b": b, "kaynak": k}


def test_grupla_ayni_cizgideki_parcalari_birlestirir():
    from deneyler.asama1_seg.a4.gelistirme_etiket import grupla
    g = grupla([_p((0, 0), (100, 0), "v4"), _p((105, 1), (200, 1), "v4"), _p((0, 2), (190, 2), "v6")], H)
    assert len(g) == 1
    assert g[0]["a"][0] == pytest.approx(0, abs=1) and g[0]["b"][0] == pytest.approx(200, abs=1)
    assert g[0]["kapsam"]["v4"] == pytest.approx(195 / 200, abs=0.02)
    assert g[0]["kapsam"]["v6"] == pytest.approx(190 / 200, abs=0.02)


def test_grupla_kapi_boslugunu_ve_paraleli_ayri_tutar():
    from deneyler.asama1_seg.a4.gelistirme_etiket import grupla
    g = grupla([_p((0, 0), (100, 0), "v4"), _p((130, 0), (200, 0), "v4"),      # 3 h boşluk (kapı)
                _p((0, 20), (100, 20), "v4"),                                   # 2 h paralel
                _p((50, -40), (50, 60), "v6")], H)                              # dik
    assert len(g) == 4


def test_taslak_durumu_iki_model_ve_olcu_kanali():
    from deneyler.asama1_seg.a4.gelistirme_etiket import taslak_olustur
    v4 = [((0, 0), (200, 0)), ((0, 100), (200, 100)), ((0, 200), (200, 200))]
    v6 = [((0, 0), (200, 0)), ((0, 200), (200, 200))]
    o6 = [((0, 201), (200, 201)), ((0, 300), (200, 300))]
    t = taslak_olustur(v4, v6, o6, H)
    durum = {round(w["a"][1]): w["durum"] for w in t["duvarlar"]}
    assert durum == {0: "emin", 100: "emin_degil", 200: "emin_degil"}       # 200: v6 ölçü de diyor
    assert [round(o["a"][1]) for o in t["olcu_cizgileri"]] == [300]          # duvarla çakışan ölçü taslağa girmez


def test_inceleme_uygula_sil_tasi_ekle():
    from deneyler.asama1_seg.a4.gelistirme_etiket import inceleme_uygula
    t = {"duvarlar": [{"id": "t1", "a": (0, 0), "b": (9, 0), "durum": "emin"},
                      {"id": "t2", "a": (0, 5), "b": (9, 5), "durum": "emin_degil"},
                      {"id": "t3", "a": (0, 9), "b": (9, 9), "durum": "emin_degil"}],
         "olcu_cizgileri": [{"id": "o1", "a": (0, 20), "b": (9, 20)}]}
    e = inceleme_uygula(t, {"sil": ["t1"], "olcuye": ["t2"], "emin": ["t3"], "olcu_sil": ["o1"],
                            "ekle": [{"a": [1, 1], "b": [2, 2]}],
                            "olcu_ekle": [{"a": [3, 3], "b": [4, 4]}]})
    assert [(w["a"], w["durum"]) for w in e["duvarlar"]] == [((0, 9), "emin"), ((1, 1), "emin")]
    assert [o["a"] for o in e["olcu_cizgileri"]] == [(0, 5), (3, 3)]


def test_inceleme_bilinmeyen_kimlik_hata():
    from deneyler.asama1_seg.a4.gelistirme_etiket import inceleme_uygula
    with pytest.raises(KeyError):
        inceleme_uygula({"duvarlar": [], "olcu_cizgileri": []}, {"sil": ["t9"]})


def test_numarala_yukaridan_asagi_soldan_saga():
    from deneyler.asama1_seg.a4.gelistirme_etiket import numarala
    e = numarala({"duvarlar": [{"a": (500, 500), "b": (600, 500)}, {"a": (0, 10), "b": (100, 10)},
                               {"a": (300, 12), "b": (400, 12)}],
                  "olcu_cizgileri": [{"a": (0, 0), "b": (1, 1)}] * 28}, H)
    assert [w["id"] for w in e["duvarlar"]] == ["1", "2", "3"]
    assert [w["a"][0] for w in e["duvarlar"]] == [0, 300, 500]
    assert e["olcu_cizgileri"][0]["id"] == "A" and e["olcu_cizgileri"][27]["id"] == "AB"


def test_inceleme_kalan_olcu_ve_eklenen_duvar_ustundekiler_duser():
    from deneyler.asama1_seg.a4.gelistirme_etiket import inceleme_uygula
    t = {"h": 10.0,
         "duvarlar": [{"id": "t1", "a": (0, 1), "b": (100, 2), "durum": "emin"},        # eklenen duvarın üstünde
                      {"id": "t2", "a": (0, 50), "b": (100, 50), "durum": "emin"},      # adı geçmiyor → ölçü
                      {"id": "t3", "a": (0, 80), "b": (100, 80), "durum": "emin_degil"}],
         "olcu_cizgileri": [{"id": "o1", "a": (20, 0), "b": (80, 0)},                   # eklenen duvarın üstünde
                            {"id": "o2", "a": (0, 200), "b": (100, 200)}]}
    e = inceleme_uygula(t, {"kalan": "olcu", "sil": ["t3"],
                            "ekle": [{"a": [0, 0], "b": [100, 0], "not": "dış duvar"}]})
    assert [(w["a"], w.get("not")) for w in e["duvarlar"]] == [((0, 0), "dış duvar")]
    assert sorted(o["a"][1] for o in e["olcu_cizgileri"]) == [50, 200]
    assert all(o["tur"] == "olcu" for o in e["olcu_cizgileri"])
    e2 = inceleme_uygula(t, {"kalan": "sil", "ekle": [{"a": [0, 0], "b": [100, 0]}]})
    assert [o["a"][1] for o in e2["olcu_cizgileri"]] == [200]


def test_inceleme_not_ve_olcu_turu():
    from deneyler.asama1_seg.a4.gelistirme_etiket import inceleme_uygula
    t = {"duvarlar": [{"id": "t1", "a": (0, 0), "b": (9, 0), "durum": "emin"}], "olcu_cizgileri": []}
    e = inceleme_uygula(t, {"emin_degil": ["t1"], "not": {"t1": "ölçü olabilir"},
                            "olcu_ekle": [{"a": [0, 5], "b": [9, 5], "tur": "alt_cizgi"}]})
    assert e["duvarlar"][0]["durum"] == "emin_degil" and e["duvarlar"][0]["not"] == "ölçü olabilir"
    assert e["olcu_cizgileri"][0]["tur"] == "alt_cizgi"


def test_ilk_durum_olcuye_tasinca_korunur():
    from deneyler.asama1_seg.a4.gelistirme_etiket import ilk_durum_isle, inceleme_uygula
    e = ilk_durum_isle({"duvarlar": [{"id": "1", "a": (0, 0), "b": (9, 0), "durum": "emin_degil"},
                                     {"id": "2", "a": (0, 5), "b": (9, 5), "durum": "emin"}],
                        "olcu_cizgileri": []})
    s = inceleme_uygula(e, {"olcuye": ["1"]})
    assert s["olcu_cizgileri"][0]["ilk_durum"] == "emin_degil"
    assert s["duvarlar"][0]["ilk_durum"] == "emin"


def test_cevap_yoksay_cerceve_isaret():
    from deneyler.asama1_seg.a4.gelistirme_etiket import inceleme_uygula
    e = {"duvarlar": [{"id": "1", "a": (0, 0), "b": (90, 0), "durum": "emin_degil"},
                      {"id": "2", "a": (0, 50), "b": (90, 50), "durum": "emin_degil"},
                      {"id": "3", "a": (0, 99), "b": (90, 99), "durum": "emin"}],
         "olcu_cizgileri": [{"id": "A", "a": (0, 200), "b": (90, 200), "tur": "olcu"}]}
    s = inceleme_uygula(e, {"yoksay": ["1"], "olcu_yoksay": ["A"], "cerceveye": ["2"],
                            "yoksay_ekle": [{"a": [5, 5], "b": [6, 6]}],
                            "ekle": [{"a": [0, 300], "b": [90, 300], "isaret": "kesikli_cizim"}]})
    assert [w["id"] for w in s["duvarlar"] if "id" in w] == ["3"]
    assert s["duvarlar"][-1]["isaret"] == "kesikli_cizim"
    assert sorted(y["a"][1] for y in s["yoksay"]) == [0, 5, 200]
    assert s["cerceve_cizgileri"] == [{"a": (0.0, 50.0), "b": (90.0, 50.0), "tur": "teras_siniri"}]
    assert s["olcu_cizgileri"] == []
