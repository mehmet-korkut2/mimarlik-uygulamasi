"""RAPOR 6: kural tabanlı temizlik (5a ölçü çizgisi, 5b dış zarf, 5c kesikli, 5d kapı/pencere/X)."""

import cv2
import numpy as np

from deneyler.uctan_uca import temizlik as T
from mimarlik.faz3.iskelet import Duvar, Iskelet

H = 20.0


def _ciz(ink, p, q, k=2):
    cv2.line(ink, tuple(map(int, p)), tuple(map(int, q)), 1, k)


def _oda():
    """400 × 300 px oda (100..500, 100..400) + üstte 3 h dışarıda paralel ölçü çizgisi (tikli), sayı onun üstünde."""
    ink = np.zeros((600, 700), np.uint8)
    ws = [Duvar("u", (100, 100), (500, 100)), Duvar("a", (100, 400), (500, 400)), Duvar("s", (100, 100), (100, 400)),
          Duvar("r", (500, 100), (500, 400)), Duvar("o", (100, 40), (500, 40))]
    for w in ws:
        _ciz(ink, w.a, w.b)
    for x in (100, 500):                                        # tikler (45°)
        _ciz(ink, (x - 6, 46), (x + 6, 34))
    return Iskelet("t", ws), ink


def test_olcu_cizgisi_uc_ipucu_birlikte():
    isk, ink = _oda()
    kutular = [[280, 10, 320, 30]]                              # "400" ölçü çizgisinin üstünde
    P = {"S": 1.5, "D": 4.0, "K": 2.0}
    assert T.olcu_cizgileri(isk, kutular, ink, H, P) == ["o"]


def test_sayi_duvarin_ustune_yazilmissa_duvar_silinmez():
    """Mimar: sayılar duvarın üstüne de yazılıyor; ölçü çizgisi yok (paralel ipucu yok) → silinmez."""
    isk, ink = _oda()
    isk = Iskelet("t", [w for w in isk.duvarlar if w.id != "o"])
    kutular = [[280, 90, 320, 110]]                             # sayı üst duvarın tam üstünde
    assert T.olcu_cizgileri(isk, kutular, ink, H, {"S": 1.5, "D": 4.0, "K": 2.0}) == []


def test_sayisiz_paralel_cizgi_silinmez():
    isk, ink = _oda()
    assert T.olcu_cizgileri(isk, [], ink, H, {"S": 1.5, "D": 4.0, "K": 2.0}) == []


def test_zarf_disi_paralel_cizgi_olcu_kapali_sekil_sorulur():
    isk, ink = _oda()
    m = np.zeros_like(ink)
    for w in isk.duvarlar[:4]:
        _ciz(m, w.a, w.b, 6)
    _ciz(m, (100, 40), (500, 40), 6)                            # ölçü çizgisi maskede de var
    bal = [Duvar("b1", (550, 150), (650, 150)), Duvar("b2", (650, 150), (650, 350)),
           Duvar("b3", (650, 350), (550, 350)), Duvar("b4", (550, 350), (550, 150))]   # dışarıda kapalı şekil (balkon)
    for w in bal:
        _ciz(m, w.a, w.b, 6)
    isk = Iskelet("t", isk.duvarlar + bal)
    sil, sor = T.zarf(isk, m, H, {"M": 1.0})
    assert sil == ["o"] and set(sor) == {"b1", "b2", "b3", "b4"}


def test_kesikli_cizgi_sorulur_duz_cizgi_sorulmaz():
    ink = np.zeros((200, 700), np.uint8)
    for x in range(50, 650, 40):                                # 20 px çizgi, 20 px boşluk (1 h)
        _ciz(ink, (x, 50), (x + 20, 50))
    _ciz(ink, (50, 150), (650, 150))
    isk = Iskelet("t", [Duvar("k", (50, 50), (650, 50)), Duvar("d", (50, 150), (650, 150))])
    assert T.kesikli(isk, ink, H, {"N": 3, "G": 0.4}) == ["k"]


def test_yayli_bosluk_kapi_ince_cizgili_pencere_bos_soru():
    ink = np.zeros((500, 900), np.uint8)
    # kapı: duvar 100–200 ve 260–400 (y = 100), menteşe 200'de, yay yarıçapı 60 aşağı doğru
    _ciz(ink, (100, 100), (200, 100)); _ciz(ink, (260, 100), (400, 100))
    cv2.ellipse(ink, (200, 100), (60, 60), 0, 0, 90, 1, 2)
    _ciz(ink, (200, 100), (200, 160))
    # pencere: duvar 500–600, 660–800; boşlukta üç ince paralel çizgi
    _ciz(ink, (500, 100), (600, 100)); _ciz(ink, (660, 100), (800, 100))
    for dy in (-6, 0, 6):
        _ciz(ink, (600, 100 + dy), (660, 100 + dy), 1)
    # boş: duvar 100–200, 260–400 (y = 400), işaretsiz
    _ciz(ink, (100, 400), (200, 400)); _ciz(ink, (260, 400), (400, 400))
    gaps = {"g0": ((200, 100), (260, 100)), "g1": ((600, 100), (660, 100)), "g2": ((200, 400), (260, 400))}
    out = {k: T.kapi_pencere(a, b, ink, H, {"C": 0.5}, []) for k, (a, b) in gaps.items()}
    assert out == {"g0": "kapi", "g1": "pencere", "g2": None}


def test_yay_var_ama_yakindaki_sayi_kapi_genisligi_degil_sorulur():
    ink = np.zeros((300, 500), np.uint8)
    _ciz(ink, (100, 100), (200, 100)); _ciz(ink, (260, 100), (400, 100))
    cv2.ellipse(ink, (200, 100), (60, 60), 0, 0, 90, 1, 2)
    assert T.kapi_pencere((200, 100), (260, 100), ink, H, {"C": 0.5}, [("300", [215, 60, 245, 80])]) is None
    assert T.kapi_pencere((200, 100), (260, 100), ink, H, {"C": 0.5}, [("90", [215, 60, 245, 80])]) == "kapi"


def test_x_ile_cizilmis_duvar():
    ink = np.zeros((300, 500), np.uint8)
    _ciz(ink, (50, 150), (450, 150)); _ciz(ink, (50, 50), (450, 50))
    _ciz(ink, (230, 130), (270, 170)); _ciz(ink, (230, 170), (270, 130))      # X (2 h)
    isk = Iskelet("t", [Duvar("x", (50, 150), (450, 150)), Duvar("d", (50, 50), (450, 50))])
    sil, sor = T.x_isaretli(isk, ink, H)
    assert sil == ["x"] and sor == []
