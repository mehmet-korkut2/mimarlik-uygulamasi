from deneyler.uctan_uca.kahin import UKahin, kapi_cevabi
from deneyler.uctan_uca.dogru import dogru_iskelet
from mimarlik.faz3.asama2.akis import Soru
from mimarlik.faz3.iskelet import Duvar

H = 28.26


def test_dogru_iskelette_boy_cevabi_ve_birim():
    k = UKahin("i09")
    assert k.cevapla(Soru("q", "boy", "R2")) == 500
    assert k.cevapla(Soru("q", "aci", "R2")) is True
    assert (350.0, ("B1", None)) in k._yazili()                 # "3,5" m → 350 cm


def test_sahte_duvar_sorusu_sayilir():
    d = dogru_iskelet("i09")
    k = UKahin("i09", eslesme={"R2": "x1"})
    assert k.cevapla(Soru("q", "boy", "x9")) is None and k.sahte_soru == 1
    assert k.cevapla(Soru("q", "boy", "x1")) == 500 and k.sahte_soru == 1


def test_kapi_cevabi_uc_secenek():
    d = dogru_iskelet("i09")
    a1 = next(a for a in d.acikliklar if a.id == "A1")         # mutfak kapısı
    assert kapi_cevabi(Duvar("g", a1.a, a1.b), d, H) == "kapi"
    r2 = d.duvar("R2")                                          # sağ duvarın ortasında bir boşluk: duvar
    m = ((r2.a[0] + r2.b[0]) / 2, (r2.a[1] + r2.b[1]) / 2)
    assert kapi_cevabi(Duvar("g", (m[0], m[1] - 60), (m[0], m[1] + 60)), d, H) == "duvar"
    assert kapi_cevabi(Duvar("g", (700, 1200), (800, 1200)), d, H) == "yok"   # salonun ortası


def test_birim_sorulari_kroki_ve_sayi():
    """RAPOR 5.2: doğru sayıların birimleri tekse o, birden çoksa "karisik"; sayı başına: en yakın doğru sayı."""
    assert UKahin("i09").cevapla(Soru("q", "birim", "kroki")) == "m"
    assert UKahin("i06").cevapla(Soru("q", "birim", "kroki")) == "cm"
    k = UKahin("i02")                                          # kutular 2048 çerçevesinde
    assert k.cevapla(Soru("q", "birim", "kroki")) == "karisik"
    assert k.cevapla(Soru("q", "birim_sayi", "y", baglam=[485, 1766, 557, 1812])) == "m"     # "3,5" (A1)
    assert k.cevapla(Soru("q", "birim_sayi", "y", baglam=[262, 170, 297, 308])) == "cm"      # "280cm" (L1)


def test_kalinlik_cevabi_dogru_plandan_sahte_duvarda_bilmiyorum():
    k = UKahin("i06")
    assert k.cevapla(Soru("q", "kalinlik", "L", baglam=45.0)) == 15.0
    assert k.cevapla(Soru("q", "kalinlik", "A1", baglam=20.0)) == 20.0
    k2 = UKahin("i06", eslesme={"L": "x1"})
    assert k2.cevapla(Soru("q", "kalinlik", "x9")) is None and k2.sahte_soru == 1


def test_dis_baglama_dogru_geometriyle():
    """i09: "8,5" sol zincirin toplamı = üst (U1) ile alt (B1) duvar arası (tek çizgi) → dış seçenek; i02 "1100"
    doğru planda tutmuyor (980) → hiçbiri."""
    k = UKahin("i09")
    q = Soru("q", "baglama", "y", [("L1", None), ("dis", "U1", "B1"), None], baglam=[850.0, 85.0])
    assert k.cevapla(q) == ("dis", "U1", "B1")
    k = UKahin("i02")
    q = Soru("q", "baglama", "y", [("L2", None), ("dis", "U1", "A1"), None], baglam=[1100.0, 110.0])
    assert k.cevapla(q) is None


def test_duvar_cevabi_cizgili_cizgisiz_ve_yok():
    from deneyler.uctan_uca.kahin import duvar_cevabi
    d = dogru_iskelet("i09")
    r2, b2 = d.duvar("R2"), d.duvar("B2")                       # R2 çizgili, B2 kesikli sınır ("yok")
    assert duvar_cevabi(Duvar("g", r2.a, r2.b), d, H) == "duvar"
    assert duvar_cevabi(Duvar("g", b2.a, b2.b), d, H) == "sinir"
    assert duvar_cevabi(Duvar("g", (700, 1200), (800, 1200)), d, H) == "hayir"


def test_kalinlik_genel_cevabi_dis_ic_en_sik():
    """RAPOR 5.9 madde 3: i06 doğru planında dış 15 (A1 20 istisna), iç 10 (M, W9 15 istisna)."""
    from mimarlik.faz3.asama2.akis import Soru
    k = UKahin("i06")
    assert k.cevapla(Soru("kalinlik_genel", "kalinlik_genel", "kroki", [], 80.0, "?", (25.0, 10.0))) == (15.0, 10.0)
