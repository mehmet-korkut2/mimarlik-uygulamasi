"""RAPOR 5.2–5.4: birim (b), dış ölçü + sessiz bağlama yok (c), yazılı kalınlık (d)."""

from deneyler.uctan_uca.asama2_ek import Aşama2E, birim_formu, birimli, dis_adaylari
from mimarlik.faz3.asama2.akis import Yer
from mimarlik.faz3.iskelet import Duvar, Iskelet

H = 20.0


def _iki_oda(cizgi="tek"):
    """800 × 600 px, ortada yatay iç duvar m (y = 300): üst oda ve alt oda; sol/sağ duvarlar m'de bölünmüş."""
    w = lambda i, a, b: Duvar(i, a, b, cizgi)  # noqa: E731
    return Iskelet("t", [w("u", (0, 0), (800, 0)), w("a", (0, 600), (800, 600)), w("m", (0, 300), (800, 300)),
                         w("s1", (0, 0), (0, 300)), w("s2", (0, 300), (0, 600)),
                         w("r1", (800, 0), (800, 300)), w("r2", (800, 300), (800, 600))])


def _y(i, deger, cx, cy, yon=0, emin=True, adaylar=()):
    return Yer(i, [cx - 20, cy - 10, cx + 20, cy + 10], yon, deger, list(adaylar) or [deger], emin)


def test_birim_formu():
    assert birim_formu("280cm") == "cm" and birim_formu("3,5m") == "m" and birim_formu("4 M") == "m"
    assert birim_formu("280") == "cm" and birim_formu("30") == "cm"
    assert birim_formu("3,5") == "m" and birim_formu("2") == "m" and birim_formu("0,15") == "m"
    assert birim_formu("7") is None and birim_formu("12,5") is None


def test_birimli_metin():
    assert birimli("3,5", "m") == "3,5m" and birimli("280", "cm") == "280cm" and birimli("280cm", "m") == "280cm"


def test_oran_sinamasi_kucuk_sayiya_birim_verir():
    """R = 1 cm/px (kesin 800, 300); "6" sağ alt duvarın (300 px) yanında: m yorumu 600 cm → oran 2 ≤ 3 → m."""
    ys = [_y("y0", "800", 400, 30), _y("y1", "300", 30, 150, 90), _y("y2", "6", 770, 450, 90)]
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"b"})
    assert a.birimler == {"y0": "cm", "y1": "cm", "y2": "m"}
    assert not [q for q in a.sorular() if q.tur == "birim"]


def test_emin_olunamayan_birim_tek_soru_sonra_uygulanir():
    ys = [_y("y0", "7", 400, 30), _y("y1", "8", 30, 150, 90)]        # kesin sayı yok → R yok
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"b"})
    a.ara()
    qs = a.sorular()
    assert qs[0].tur == "birim" and qs[0].secenekler == ["m", "cm", "karisik"]
    assert sum(q.tur == "birim" for q in qs) == 1
    a.cevapla(qs[0], "m")
    assert a.birimler == {"y0": "m", "y1": "m"} and a.alt["y0"][0] == (700.0, 0.0)
    assert not [q for q in a.sorular() if q.tur.startswith("birim")]


def test_karisik_cevabi_sayi_basina_soru():
    ys = [_y("y0", "7", 400, 30), _y("y1", "8", 30, 150, 90)]
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"b"})
    a.ara()
    a.cevapla(a.sorular()[0], "karisik")
    qs = [q for q in a.sorular() if q.tur == "birim_sayi"]
    assert {q.hedef for q in qs} == {"y0", "y1"}
    a.cevapla(qs[0], "cm")
    assert a.birimler[qs[0].hedef] == "cm"


def test_dis_ölçü_adayi_iki_dik_dis_duvar():
    """Solda (x = −80) dikey yazılmış 600: yatay duvar çiftleri; oran 1 olan (u, a), 2 olan (u, m) elenir."""
    y = _y("y9", "600", -80, 300, 90)
    out = dis_adaylari(y, _iki_oda(), H, 1.0, 600.0)
    assert out[0] == ("dis", "u", "a") and ("dis", "u", "m") not in out


def test_dis_adayi_icerdeki_sayiya_yok():
    y = _y("y9", "300", 400, 150, 90)                                # oda içinde: duvar uçlarının ötesinde değil
    assert dis_adaylari(y, _iki_oda(), H, 1.0, 300.0) == []


def test_dis_kisit_kalinlik_dusulur_ve_cozum_dis_yuzu_tutar():
    isk = _iki_oda("cift")
    kal = {w.id: 20.0 for w in isk.duvarlar}
    ys = [_y("y0", "800", 400, 30), _y("y1", "300", 30, 150, 90), _y("y2", "300", 770, 450, 90)]
    a = Aşama2E(isk, ys, H, kal, duzeltme={"c"})
    ks = a.kisitlar({"y9": (640.0, ("dis", "u", "a"), 0.0)})
    (k,) = [k for k in ks if k.kaynak == "y9"]
    assert k.tur == "mesafe" and k.deger_cm == 600.0 and k.hedefler == [("u", None), ("a", None)]


def test_okuma_sorusundan_sonra_dogrulanmayan_baglama_sorulur():
    """Tek sayı, emin değil: ürün önce okumayı sorar; cevaptan sonra bağlama doğrulanmıyorsa bağlama sorusu."""
    ys = [_y("y0", "800", 400, 30, emin=False)]
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"c"})
    a.ara()
    q = [q for q in a.sorular() if q.hedef == "y0"][0]
    assert q.tur == "okuma"
    a.cevapla(q, 800.0)
    a.ara()
    assert [q.tur for q in a.sorular() if q.hedef == "y0"] == ["baglama"]


def test_akla_yatkin_olmayan_ic_baglama_secilmez():
    """R = 1 cm/px; "1100" sol üst duvarın (300 px) yanında: oran 3,7 > 3 → iç seçenek yok."""
    ys = [_y("y0", "800", 400, 30), _y("y1", "300", 770, 150, 90), _y("y2", "300", 770, 450, 90),
          _y("y3", "1100", 30, 150, 90)]
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"c"})
    assert all(s is None or s[0] != 1100.0 or s[1][0] == "dis" for s in a.secenekler(ys[3]))
    assert any(s is not None and s[0] == 1100.0 for s in Aşama2E(_iki_oda(), ys, H, {}, duzeltme=set()).secenekler(ys[3]))


def test_yazili_kalinlik_okunur_boydan_cikar_emin_degilse_sorulur():
    isk = _iki_oda("cift")
    ys = [_y("y0", "800", 400, 150), _y("k0", "15", 0, 450, 0, emin=False), _y("k1", "10", 400, 300, 90)]
    a = Aşama2E(isk, ys, H, {w.id: 25.0 for w in isk.duvarlar}, duzeltme={"d"})
    assert "k0" not in {y.id for y in a.yerler} and "k1" not in {y.id for y in a.yerler}
    assert a.kalinlik["s2"] == 15.0 and a.kalinlik["m"] == 10.0
    a.ara()
    q = a.sorular()[0]
    assert q.tur == "kalinlik" and q.hedef == "s2"
    a.cevapla(q, 20.0)
    assert a.kalinlik["s2"] == 20.0
    assert set(a.ek_rapor()["kalinlik_varsayilan"]) == {"u", "a", "s1", "r1", "r2"}


def test_e_baglamasi_sorulan_sayinin_degeri_dogrulanmiyorsa_okuma_sorulur():
    """RAPOR 5.7 madde 1: bağlama cevaplandı, değer başka kaynakla doğrulanmıyor → okuma sorusu (ürün sormuyordu)."""
    ys = [_y("y0", "800", 400, 30, emin=False)]
    for duz, beklenen in (({"c"}, []), ({"c", "e"}, ["okuma"])):
        a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme=duz)
        a.ara()
        a.durum.sorulan.add("baglama:y0")
        a.durum.hedef["y0"] = ("u", None)
        a.ara()
        assert [q.tur for q in a.sorular() if q.hedef == "y0"] == beklenen


def test_e_ayni_hedefteki_emin_olmayan_iki_okuma_birbirini_dogrulamaz():
    """RAPOR 5.7 madde 2: üst duvara iki emin olmayan "800": ürün birini ötekiyle doğruluyor, (e) ile doğrulanmaz;
    emin bir okuma ise doğrular."""
    ys = [_y("y0", "800", 400, 30, emin=False), _y("y1", "800", 400, 60, emin=False)]
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"c"})
    a.ara()
    s = a.secim["y0"]
    assert s is not None and s[1] == ("u", None) and a.secim["y1"][1] == ("u", None)
    assert a._dogrulaniyor(ys[0], s)
    e = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"c", "e"})
    e.ara()
    assert not e._dogrulaniyor(ys[0], e.secim["y0"])
    ys2 = [ys[0], _y("y1", "800", 400, 60, emin=True)]
    e2 = Aşama2E(_iki_oda(), ys2, H, {}, duzeltme={"c", "e"})
    e2.ara()
    assert e2._dogrulaniyor(ys2[0], e2.secim["y0"])


def _iki_oda_odali(sol_bolunmez=False):
    from mimarlik.faz3.iskelet import Oda
    w = lambda i, a, b: Duvar(i, a, b, "cift")  # noqa: E731
    ws = [w("u", (0, 0), (800, 0)), w("a", (0, 600), (800, 600)), w("m", (0, 300), (800, 300)),
          w("r1", (800, 0), (800, 300)), w("r2", (800, 300), (800, 600))]
    if sol_bolunmez:
        ws.append(w("s", (0, 0), (0, 600)))
        oda = [Oda("ust", ["u", "r1", "m", "s"]), Oda("alt", ["m", "r2", "a", "s"])]
    else:
        ws += [w("s1", (0, 0), (0, 300)), w("s2", (0, 300), (0, 600))]
        oda = [Oda("ust", ["u", "r1", "m", "s1"]), Oda("alt", ["m", "r2", "a", "s2"])]
    return Iskelet("t", ws, odalar=oda)


def test_f_dis_ic_ayrimi_bolunmemis_dis_duvar_da_dis():
    """RAPOR 5.9 madde 2: iki odaya değen ama bir yanı dışarı bakan duvar dış (ürün onu iç sayıyor)."""
    from deneyler.uctan_uca.asama2_ek import dis_ic
    from mimarlik.faz3.asama2.kalinlik import kalinliklar
    assert dis_ic(_iki_oda_odali(), H) == {"u": "dis", "a": "dis", "m": "ic", "r1": "dis", "r2": "dis",
                                           "s1": "dis", "s2": "dis"}
    isk = _iki_oda_odali(sol_bolunmez=True)
    assert dis_ic(isk, H)["s"] == "dis" and kalinliklar(isk)["s"] == 10.0


def test_f_tek_kalinlik_sorusu_bir_kez_cevap_dis_ice_uygulanir():
    isk = _iki_oda_odali()
    from mimarlik.faz3.asama2.kalinlik import kalinliklar
    ys = [_y("y0", "800", 400, 30)]
    a = Aşama2E(isk, ys, H, kalinliklar(isk), duzeltme={"f"})
    a.ara()
    q = a.sorular()[0]
    assert q.tur == "kalinlik_genel" and q.baglam == (25.0, 10.0)
    a.cevapla(q, (15.0, 12.0))
    assert a.kalinlik["u"] == 15.0 and a.kalinlik["s2"] == 15.0 and a.kalinlik["m"] == 12.0
    a.ara()
    assert not [q for q in a.sorular() if q.tur == "kalinlik_genel"]
    assert a.ek_rapor()["kalinlik_genel"] == [15.0, 12.0]


def test_f_cift_duvar_yoksa_ya_da_bayrak_kapaliysa_sorulmaz():
    ys = [_y("y0", "800", 400, 30)]
    a = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"f"})
    a.ara()
    assert not [q for q in a.sorular() if q.tur == "kalinlik_genel"]
    b = Aşama2E(_iki_oda_odali(), ys, H, {}, duzeltme=set())
    b.ara()
    assert not [q for q in b.sorular() if q.tur == "kalinlik_genel"]


def test_g_ayni_degerli_okumalar_farkli_hedefte_de_birbirini_dogrulamaz():
    """RAPOR 5.11: üst ve alt duvara iki emin olmayan "800": kapanma üzerinden birbirini doğruluyor (e ile bile);
    (g) ile doğrulanmaz, biri emin ise doğrular."""
    ys = [_y("y0", "800", 400, 30, emin=False), _y("y1", "800", 400, 570, emin=False)]
    e = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"c", "e"})
    e.ara()
    assert e.secim["y0"][1] == ("u", None) and e.secim["y1"][1] == ("a", None)
    assert e._dogrulaniyor(ys[0], e.secim["y0"])
    g = Aşama2E(_iki_oda(), ys, H, {}, duzeltme={"c", "e", "g"})
    g.ara()
    assert not g._dogrulaniyor(ys[0], g.secim["y0"])
    ys2 = [ys[0], _y("y1", "800", 400, 570, emin=True)]
    g2 = Aşama2E(_iki_oda(), ys2, H, {}, duzeltme={"c", "e", "g"})
    g2.ara()
    assert g2._dogrulaniyor(ys2[0], g2.secim["y0"])
