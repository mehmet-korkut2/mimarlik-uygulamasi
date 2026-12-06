"""A1 ön işleme: sentetik görüntülerle davranış testleri (gerçek krokiler kullanılmaz)."""

import cv2
import numpy as np

from deneyler.asama1_seg.on_isleme import kagit_aileleri, on_isle

H_KAR = 16


def _defter(murekkep=(150, 60, 20), cizgi_rengi=(230, 200, 170), aralik=30):
    img = np.full((900, 700, 3), (235, 240, 245), np.uint8)
    for y in range(40, 900, aralik):                            # açık mavi, kenardan kenara, düzenli
        cv2.line(img, (0, y), (699, y + 3), cizgi_rengi, 2)
    duvarlar = [((100, 160), (600, 163)), ((600, 163), (600, 700)), ((600, 700), (100, 703)), ((100, 703), (100, 160)),
                ((100, 400), (600, 403))]                       # y=160/400/700 defter çizgisinin üstünde
    for a, b in duvarlar:
        cv2.line(img, a, b, murekkep, 4)
    return img, duvarlar


def _korunan(m, duvarlar):
    ok = 0
    for a, b in duvarlar:
        n = 40
        say = sum(m[int(a[1] + (b[1] - a[1]) * t), int(a[0] + (b[0] - a[0]) * t)] for t in np.linspace(0.05, 0.95, n))
        ok += say / n
    return ok / len(duvarlar)


def test_orijinal_degismez():
    img, _ = _defter()
    kopya = img.copy()
    on_isle(img, H_KAR)
    assert np.array_equal(img, kopya)


def test_defter_cizgisi_silinir_ustundeki_duvar_korunur():
    img, duvarlar = _defter()
    r = on_isle(img, H_KAR)
    assert r["bilgi"]["kagit_aileleri"], r["bilgi"]
    m = r["maske"]
    assert _korunan(m, duvarlar) >= 0.95                      # duvarlar (defter çizgisi üstündekiler dahil) korunur
    cizgi = m[548:556, 200:500]                               # y = 550 defter çizgisinin üstü (duvar yok)
    assert cizgi.mean() < 0.02
    assert r["ara"]["adaptif"][548:556, 200:500].mean() > 0.05   # silinmeden önce oradaydı


def test_siyah_murekkep_korunur():
    img, duvarlar = _defter(murekkep=(30, 30, 30))
    r = on_isle(img, H_KAR)
    assert _korunan(r["maske"], duvarlar) >= 0.95
    assert r["bilgi"]["murekkep_renkleri"].get("siyah/gri", 0) > 0


def test_duzensiz_uzun_cizgiler_kagit_sayilmaz():
    img = np.full((900, 700, 3), 245, np.uint8)
    for y in (100, 130, 400, 410, 800):                       # düzensiz aralık: duvar / ölçü çizgisi gibi
        cv2.line(img, (0, y), (699, y), (40, 40, 40), 3)
    from deneyler.asama1_seg.on_isleme import adaptif
    m = adaptif(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), H_KAR)
    assert kagit_aileleri(m, H_KAR) == []


def test_sayi_kutusu_yalniz_icindeki_bilesenleri_siler():
    """Kutunun içine tamamen düşen rakam silinir; kutu sınırını kesen duvar kalır (alternatif a)."""
    img = np.full((600, 600, 3), 245, np.uint8)
    cv2.line(img, (100, 300), (500, 300), (150, 60, 20), 4)                 # duvar, kutuyu kesiyor
    cv2.putText(img, "45", (260, 285), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (150, 60, 20), 2)   # duvarın üstünde rakam
    kutu = [250, 255, 310, 310]                                             # rakamı ve duvarın bir parçasını kapsar
    r = on_isle(img, H_KAR, [kutu])
    m = r["maske"]
    assert m[296:305, 255:305].mean() > 0.3                                 # duvar parçası korundu
    assert m[262:285, 262:300].mean() < 0.05                                # rakam silindi


def test_kagit_disi_masa_dokusu_silinir_kagittaki_duvar_kalir():
    rng = np.random.default_rng(0)
    img = np.full((900, 900, 3), (40, 70, 110), np.uint8)                   # koyu masa
    for x in range(0, 900, 14):                                             # düzenli ahşap damarı (kenardan kenara)
        cv2.line(img, (x, 0), (x + 40, 899), (25, 45, 80), 3)
    img = np.clip(img.astype(int) + rng.integers(-15, 15, img.shape), 0, 255).astype(np.uint8)
    cv2.rectangle(img, (150, 150), (750, 750), (235, 240, 245), -1)         # kâğıt
    duvarlar = [((250, 250), (650, 250)), ((650, 250), (650, 650)), ((650, 650), (250, 650)), ((250, 650), (250, 250))]
    for a, b in duvarlar:
        cv2.line(img, a, b, (30, 30, 30), 4)
    r = on_isle(img, H_KAR)
    m = r["maske"]
    assert _korunan(m, duvarlar) >= 0.95
    assert m[:120, :].mean() < 0.01 and m[:, 780:].mean() < 0.01           # masa dokusu silindi
    assert r["bilgi"]["kagit_bolgesi"].startswith("uygulandı")
    assert r["bilgi"]["kagit_aileleri"] == []                               # ahşap damarı kâğıt çizgisi sayılmadı
