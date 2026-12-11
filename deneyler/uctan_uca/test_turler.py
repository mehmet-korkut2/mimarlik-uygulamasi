"""K0 işlem türleri (RAPOR 1.5 A): sahte duvar nedeni, eksik duvar nedeni, dağılımın toplamı."""

from deneyler.uctan_uca.turler import eksik_nedeni, ortu, sahte_nedeni
from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet

H = 28.0


def _dogru():
    """Üst duvar u (0→1000), sol duvar s, alt çizgisiz sınır y (kesikli), s üstünde kapı."""
    return Iskelet("t", [Duvar("u", (0, 0), (1000, 0)), Duvar("s", (0, 0), (0, 600)),
                         Duvar("y", (0, 600), (1000, 600), "yok")],
                   [Aciklik("k", "s", (0, 200), (0, 300))])


def test_ortu_paralel_tam_dik_sifir():
    assert ortu(((100, 10), (400, 10)), ((0, 0), (1000, 0)), H) == 1.0
    assert ortu(((500, -100), (500, 100)), ((0, 0), (1000, 0)), H) < 0.2
    assert ortu(((100, 60), (400, 60)), ((0, 0), (1000, 0)), H) == 0.0          # 60 px > 1 h


def test_sahte_nedeni_sirasi():
    d, olcu, kutu = _dogru(), [((0, -150), (1000, -150))], [(600, 300, 700, 340)]
    assert sahte_nedeni(Duvar("f", (100, 8), (300, 8)), d, olcu, kutu, H) == "gercek_parca"
    assert sahte_nedeni(Duvar("f", (100, 605), (500, 605)), d, olcu, kutu, H) == "cizgisiz_sinir"
    assert sahte_nedeni(Duvar("f", (200, -150), (600, -150)), d, olcu, kutu, H) == "olcu_cizgisi"
    assert sahte_nedeni(Duvar("f", (5, 220), (60, 290)), d, olcu, kutu, H) == "kapi_sembolu"
    assert sahte_nedeni(Duvar("f", (610, 320), (690, 320)), d, olcu, kutu, H) == "yazi"
    assert sahte_nedeni(Duvar("f", (400, 400), (800, 400)), d, olcu, kutu, H) == "diger"


def test_eksik_nedeni_birlesik_bolunmus_kacan():
    d = Iskelet("t", [Duvar("u1", (0, 0), (500, 0)), Duvar("u2", (500, 0), (1000, 0)), Duvar("s", (0, 0), (0, 600))])
    bul = Iskelet("t", [Duvar("b1", (0, 5), (1000, 5))])                       # tek uzun duvar u1 + u2'yi kapsıyor
    assert eksik_nedeni(d.duvar("u2"), bul, {"u1": "b1"}, H) == "birlesik"
    bul2 = Iskelet("t", [Duvar("p1", (500, 5), (700, 5)), Duvar("p2", (720, 5), (1000, 5))])
    assert eksik_nedeni(d.duvar("u2"), bul2, {}, H) == "bolunmus"
    assert eksik_nedeni(d.duvar("s"), bul2, {}, H) == "kacan"


def _bulunan_ve_dogru():
    d = Iskelet("t", [Duvar("u1", (0, 0), (500, 0)), Duvar("u2", (500, 0), (1000, 0)), Duvar("s", (0, 0), (0, 600))])
    bul = Iskelet("t", [Duvar("b1", (0, 4), (500, 4)), Duvar("p1", (500, 5), (700, 5)), Duvar("p2", (720, 5), (1000, 5)),
                        Duvar("o1", (0, -150), (900, -150))])
    return d, bul, {"u1": "b1"}


def test_dagilim_toplami_ve_sorular():
    from types import SimpleNamespace as Q
    from deneyler.uctan_uca.turler import dagilim
    d, bul, es = _bulunan_ve_dogru()
    kayit = [(Q(tur="boy", hedef="o1"), None), (Q(tur="aci", hedef="b1"), None), (Q(tur="baglama", hedef="y3"), None)]
    g = dagilim(bul, d, es, kayit, [((0, -150), (1000, -150))], [], H)
    assert g["sahte"] == {"p1": "gercek_parca", "p2": "gercek_parca", "o1": "olcu_cizgisi"}
    assert g["eksik"] == {"u2": "bolunmus", "s": "kacan"}
    t = g["tablo"]
    assert t["gercek_parca"]["sil"] == 2 and t["olcu_cizgisi"] == {"sil": 1, "ekle": 0, "soru": 1}
    assert t["bolunmus"]["ekle"] == 1 and t["kacan"]["ekle"] == 1
    assert t["gercek_duvar"]["soru"] == 1 and t["sayi"]["soru"] == 1
    assert g["toplam"] == 3 + 2 + 3


def test_karsi_olgusal_iskeletler():
    from deneyler.uctan_uca.turler import dagilim, kf_iskeletleri
    d, bul, es = _bulunan_ve_dogru()
    g = dagilim(bul, d, es, [], [((0, -150), (1000, -150))], [], H)
    kf = kf_iskeletleri(bul, d, es, g, H)
    ids = {k: {w.id for w in v.duvarlar} for k, v in kf.items()}
    assert ids["sil_olcu_cizgisi"] == {"b1", "p1", "p2"}
    assert ids["sil_gercek_parca"] == {"b1", "o1"}
    assert ids["bol_birles"] == {"b1", "o1", "d_u2"}              # p1, p2 (u2'yi örten) yerine doğru u2
    assert ids["kacan_ekle"] == {"b1", "p1", "p2", "o1", "d_s"}
