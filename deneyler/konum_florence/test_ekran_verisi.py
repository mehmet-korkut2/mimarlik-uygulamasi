"""ekran_verisi: deney kayıtlarından ekranın ortak biçimine (A). Fotoğraf gerekmez.

    .venv/Scripts/python -m pytest deneyler/konum_florence/test_ekran_verisi.py -v
"""

from ekran_verisi import a_verisi, b_verisi

KODLAR = ("03", "04", "05", "06", "07")


def test_a_sayilari():
    veriler = [a_verisi(k) for k in KODLAR]
    yerler = [y for v in veriler for y in v.yerler]
    assert len(yerler) == 136
    assert sum(not y.emin for y in yerler) == 86
    assert all(1 <= len(y.adaylar) <= 3 and y.deger == y.adaylar[0] for y in yerler)
    assert all(y.yon in (0, 90, 180, 270) for y in yerler)
    assert all(v.kaynak == "A" and not v.plan_kurulabilir and v.fotograf.startswith("ornekler/0") for v in veriler)
    assert len({y.id for y in veriler[0].yerler}) == len(veriler[0].yerler)


def test_yukseklik_turu():
    # Florence 03'te "h1"/"h2" önekini hiçbir yerde okumamış; 04–07'deki yükseklik notları (liste: 248, 244, 260, 221)
    tur = {(k, y.id): y.tur for k in KODLAR for y in a_verisi(k).yerler}
    for anahtar in (("04", "y21"), ("05", "y03"), ("06", "y04"), ("07", "y16")):
        assert tur[anahtar] == "yukseklik", anahtar
    assert sum(t == "yukseklik" for t in tur.values()) == 7   # 04: 2, 05: 3, 06: 1, 07: 1
    assert all(t in ("olcu", "yukseklik") for t in tur.values())
    assert not any(t == "yukseklik" for (k, _), t in tur.items() if k == "03")


def test_b_sayilari():
    # RAPOR_03_07 bölüm 14 (3×): düşük destekli 86 yerin 13'ünde Qwen Florence'la uyuşuyor (9 doğru, 3 yanlış, 1 "?")
    toplam_emin_dusuk = toplam_soru = 0
    for k in KODLAR:
        a, b = a_verisi(k), b_verisi(k)
        assert b.kaynak == "B" and [y.id for y in b.yerler] == [y.id for y in a.yerler]
        assert [y.kutu for y in b.yerler] == [y.kutu for y in a.yerler]
        for ya, yb in zip(a.yerler, b.yerler):
            assert yb.tur == ya.tur and yb.yon == ya.yon and 1 <= len(yb.adaylar) <= 3
            assert len(set(yb.adaylar)) == len(yb.adaylar) and yb.deger == yb.adaylar[0]
            if ya.emin:
                assert yb.emin and yb.adaylar == ya.adaylar      # yüksek destekli yerlere Qwen bakmadı
            else:
                toplam_emin_dusuk += yb.emin
                toplam_soru += not yb.emin
                if yb.emin:
                    assert yb.deger == ya.deger                  # uyuşma: Qwen = Florence'ın 1. adayı
    assert toplam_emin_dusuk == 13
    assert toplam_soru == 73
