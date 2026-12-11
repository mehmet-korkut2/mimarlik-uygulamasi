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
