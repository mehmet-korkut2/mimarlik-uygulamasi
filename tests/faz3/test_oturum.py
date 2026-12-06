import math

import ezdxf
import pytest

from mimarlik.faz3.asama2.akis import Yer
from mimarlik.faz3.iskelet import koyuluk
from mimarlik.faz3.oturum import Oturum
from tests.faz3.test_asama1 import _resim

H = 16.0


def _oturum(yerler=()):
    return Oturum(koyuluk(_resim()), H, list(yerler), kroki="t")


def _iki_oda(o, ustte=800):
    """Dış dikdörtgen (tıklamalar 2–3 px kayık) + ara duvar (üst ve alt duvarı böler) + kapı."""
    zincir = [(102, 98), (898, 103), (902, 597), (99, 602), (101, 101)]
    for a, b in zip(zincir, zincir[1:]):
        o.duvar_ekle(a, b)
    if ustte is not None:
        o.ata((100, 100), (900, 100), ustte, kaynak="yaz")      # ara duvardan ÖNCE: bölünmeden sonra da geçerli
    o.duvar_ekle((501, 102), (499, 598))
    ara = next(w for w in o.isk.duvarlar if abs(w.a[0] - 500) < 5 and abs(w.b[0] - 500) < 5)
    o.aciklik_ekle(ara.id, (500, 300), (500, 380), "kapi")
    return ara


def test_zincir_kapanir_ve_t_birlesimi_boler():
    o = _oturum()
    ara = _iki_oda(o)
    assert len(o.isk.duvarlar) == 7                                    # 4 dış (üst ve alt ikiye bölündü) + ara
    uclar = [p for w in o.isk.duvarlar for p in (w.a, w.b)]
    for p in uclar:                                                    # her uç bir başka uçla tam aynı (düğüm)
        assert sum(math.dist(p, q) < 1e-6 for q in uclar) >= 2, p
    assert abs(ara.a[1] - 100) < 3 and abs(ara.b[1] - 600) < 3
    assert len(o.isk.acikliklar) == 1
    o.cizim_tamam()
    assert len(o.isk.odalar) == 2


def test_sayi_bolunen_duvarda_toplam_kisit_olur():
    o = _oturum()
    _iki_oda(o)
    k = o.kisitlar()
    assert len(k) == 1 and len(k[0].hedefler) == 2 and k[0].deger_cm == 800


def test_boy_sorusu_sonra_dxf(tmp_path):
    o = _oturum()
    _iki_oda(o)
    o.ata((100, 100), (100, 600), 500, kaynak="yaz")
    o.cizim_tamam()
    sorular = []
    q = o.soru()
    while q is not None and len(sorular) < 10:
        sorular.append(q)
        assert q.tur == "boy"                                          # ara duvarın yeri bilinmiyor
        o.cevapla(q, 400.0)
        q = o.soru()
    assert 1 <= len(sorular) <= 2
    r = o.bitir(tmp_path, "t")
    c = o.coz()
    assert all(math.hypot(*f) <= 2 for f in c.kapanma.values())
    assert ezdxf.readfile(r["dxf"]).audit().has_errors is False


def test_kapanmayan_oda_sorusu_kapatan_degeri_onerir():
    o = _oturum()
    _iki_oda(o, ustte=None)
    o.ata((100, 100), (500, 100), 400, kaynak="kabul", yer="y1")
    o.ata((500, 100), (900, 100), 400, kaynak="kabul", yer="y2")
    o.ata((100, 600), (900, 600), 790, kaynak="kabul", yer="y3")      # yanlış: 800 olmalı
    o.ata((100, 100), (100, 600), 500, kaynak="kabul", yer="y4")
    o.ata((500, 600), (900, 600), 400, kaynak="kabul", yer="y5")
    o.cizim_tamam()
    q = o.soru()
    while q is not None and q.tur != "kapanma":
        o.cevapla(q, q.secenekler[0])
        q = o.soru()
    assert q is not None and q.tur == "kapanma"
    sec = next(s for s in q.secenekler if s != "kroki")
    assert any(abs(s[1] - 800) < 1 or abs(s[1] - 390) < 1 for s in q.secenekler if s != "kroki")
    o.cevapla(q, sec)
    assert o.soru() is None
    assert max(abs(e) for _, e in o.coz().artik) <= 1.0


def test_kroki_boyle_cevabi_isaretlenir(tmp_path):
    o = _oturum()
    _iki_oda(o, ustte=None)
    for P, Q, v in [((100, 100), (500, 100), 400), ((500, 100), (900, 100), 400), ((100, 600), (900, 600), 790),
                    ((100, 100), (100, 600), 500), ((500, 600), (900, 600), 400)]:
        o.ata(P, Q, v, kaynak="kabul")
    o.cizim_tamam()
    q = o.soru()
    while q is not None:
        o.cevapla(q, "kroki" if q.tur == "kapanma" else q.secenekler[0])
        q = o.soru()
    r = o.bitir(tmp_path, "t")
    yazilar = " ".join(e.plain_text() if hasattr(e, "plain_text") else e.dxf.text
                       for e in ezdxf.readfile(r["dxf"]).modelspace().query("TEXT MTEXT"))
    assert "Tutmayan sayı" in yazilar and "krokide böyle" in yazilar


def test_geri_al_ve_oneri_kullanilan_yeri_atlar():
    o = _oturum([Yer("y1", [480, 30, 520, 56], 0, "800"), Yer("y2", [480, 70, 520, 90], 0, "810")])
    o.duvar_ekle((100, 100), (900, 100))
    assert [x.yer_id for x in o.oneriler((100, 100), (900, 100))][:1] == ["y2"]
    o.ata((100, 100), (900, 100), 810, yer="y2", kaynak="kabul")
    assert [x.yer_id for x in o.oneriler((100, 100), (900, 100))] == ["y1"]
    o.duvar_ekle((900, 100), (900, 600))
    o.geri_al()
    assert len(o.isk.duvarlar) == 1 and len(o.atamalar) == 1
    o.geri_al()
    assert o.atamalar == []


def test_kisa_duvar_reddedilir_ve_asama_korunur():
    o = _oturum()
    with pytest.raises(ValueError):
        o.duvar_ekle((100, 100), (103, 101))
    for a, b in [((100, 100), (900, 100)), ((900, 100), (900, 600)), ((900, 600), (100, 600)), ((100, 600), (100, 100))]:
        o.duvar_ekle(a, b, otur=False)
    o.cizim_tamam()
    with pytest.raises(RuntimeError):
        o.duvar_ekle((100, 100), (100, 600))


def test_koseye_yakin_uc_duvari_bolmez_koseye_yapisir():
    o = _oturum()
    o.duvar_ekle((100, 100), (900, 100), otur=False)
    pay = o.pay
    o.duvar_ekle((100 + 1.3 * pay, 100), (100 + 1.3 * pay, 600), otur=False)   # köşeye 1,3·pay: bölme yok
    assert len([w for w in o.isk.duvarlar if abs(w.a[1] - 100) < 1 and abs(w.b[1] - 100) < 1]) == 1
    assert any(math.dist(w.a, (100, 100)) < 1e-6 for w in o.isk.duvarlar if w.id != "d1")


def test_hicbir_duvara_dusmeyen_sayi_kontrolde():
    o = _oturum()
    _iki_oda(o)
    o.ata((100, 300), (900, 330), 777, kaynak="yaz")              # duvar doğrusunda değil
    o.cizim_tamam()
    assert any("Kullanılmayan sayı 777" in n for n in o.notlar(o.coz()))


def test_once_cizilen_kolun_ucu_sonra_cizilen_duvari_boler():
    o = _oturum()
    o.duvar_ekle((300, 300), (500, 303), otur=False)                 # kol: ucu (500, 303)
    o.duvar_ekle((500, 100), (500, 600), otur=False)                 # gövde sonra, kolun ucundan geçiyor
    dikey = [w for w in o.isk.duvarlar if abs(w.a[0] - 500) < 1 and abs(w.b[0] - 500) < 1]
    assert len(dikey) == 2                                           # gövde bölündü
    kol = o.isk.duvarlar[0]
    assert any(math.dist(kol.b, u) < 1e-6 for w in dikey for u in (w.a, w.b))


def test_ayni_ya_da_ust_uste_duvar_eklenmez():
    o = _oturum()
    o.duvar_ekle((100, 100), (900, 100), otur=False)
    with pytest.raises(ValueError, match="zaten"):
        o.duvar_ekle((102, 101), (899, 99), otur=False)
    with pytest.raises(ValueError, match="zaten"):
        o.duvar_ekle((300, 101), (700, 100), otur=False)               # üst üste binen
    assert len(o.isk.duvarlar) == 1


def test_kisa_duvar_en_yakin_duvara_kadar_uzar():
    o = _oturum()
    o.duvar_ekle((100, 100), (100, 600), otur=False)                   # sol
    o.duvar_ekle((900, 100), (900, 600), otur=False)                   # sağ
    w = o.duvar_ekle((300, 100), (700, 100), otur=False, uzat=True)    # üst, yarım öneri
    assert math.dist(w.a, (100, 100)) < 1e-6 and math.dist(w.b, (900, 100)) < 1e-6


def test_elle_tiklanan_duvar_uzamaz():
    o = _oturum()
    o.duvar_ekle((100, 100), (100, 600), otur=False)
    w = o.duvar_ekle((300, 100), (700, 100), otur=False)                # kullanıcı köşeye tıkladı: orada biter
    assert math.dist(w.a, (300, 100)) < 1e-6


def test_sarkan_uc_sonra_cizilen_duvara_uzar():
    o = _oturum()
    yarim = o.duvar_ekle((100, 200), (500, 200), otur=False, uzat=True)   # öneri, sağ ucu boşta
    o.duvar_ekle((560, 100), (560, 600), otur=False)                   # 60 px ötede dikey duvar
    assert abs(yarim.b[0] - 560) < 1e-6
    assert len([w for w in o.isk.duvarlar if abs(w.a[0] - 560) < 1 and abs(w.b[0] - 560) < 1]) == 2   # bölündü


def test_uc_surukleme_ve_bagli_olmayan_koseler():
    o = _oturum()
    o.duvar_ekle((100, 100), (900, 100), otur=False)
    o.duvar_ekle((900, 100), (900, 600), otur=False)
    o.duvar_ekle((900, 600), (100, 600), otur=False)
    o.duvar_ekle((100, 600), (100, 300), otur=False)                   # sol duvar eksik: (100,300) ve (100,100) açık
    assert sorted(o.acik_uclar()) == [(100.0, 100.0), (100.0, 300.0)]
    with pytest.raises(ValueError, match="bağlı değil"):
        o.cizim_tamam()
    sol = o.isk.duvarlar[-1]
    o.uc_tasi(sol.id, "b", (101, 104))                                  # sürükle: köşeye yapışır
    assert o.acik_uclar() == []
    o.cizim_tamam()
    assert len(o.isk.odalar) == 1


def test_oda_yoksa_bitirilemez_acik_uc_bilerek_bitirilebilir():
    o = _oturum()
    o.duvar_ekle((100, 100), (900, 100), otur=False)
    with pytest.raises(ValueError):
        o.cizim_tamam(acik_uc_kabul=True)                               # oda yok: hiç bitmez
    for a, b in [((900, 100), (900, 600)), ((900, 600), (100, 600)), ((100, 600), (100, 100)),
                 ((500, 600), (500, 450))]:                             # odanın içinde serbest duvar ucu
        o.duvar_ekle(a, b, otur=False)
    with pytest.raises(ValueError, match="bağlı değil"):
        o.cizim_tamam()
    o.cizim_tamam(acik_uc_kabul=True)
    assert o.asama == "denetim"


def test_cizgisiz_egik_duvar_da_aci_sorusu_alir():
    """i04 sessiz hatası: çizgisiz (açıklık) sınır 9° eğik çizilince sorulmadan eğik kalıyordu."""
    o = _oturum()
    for a, b in [((100, 100), (500, 100)), ((500, 100), (500, 500)), ((500, 500), (163, 500))]:
        o.duvar_ekle(a, b, otur=False)
    acik = o.duvar_ekle((163, 500), (100, 100), otur=False)            # ~9° eğik çizgisiz sınır
    o.tur_degistir(acik.id, "yok")
    o.cizim_tamam()
    q = o.soru()
    assert q is not None and q.tur == "aci" and q.hedef == acik.id
