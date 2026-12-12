"""Saha krokisi etiketleme düzeni (a4/saha_etiket.py, RAPOR_A4 §17)."""

import math

import numpy as np
import pytest

from deneyler.asama1_seg.a4.saha_etiket import (cad_duvarlari, cad_taslak, cevap_ayristir, hizala, kayit_ekle,
                                                kontrol_listesi, yasak_yol, yeni_kod)

H = 28.0


def test_yeni_kod():
    assert yeni_kod([]) == "k01"
    assert yeni_kod(["k01", "k03"]) == "k04"


def test_kayit_cizen_ve_dosya_adi_yok():
    k = kayit_ekle({}, "k01", "ic_mimar", True, "abc123")
    assert k["k01"]["cizen"] == "ic_mimar" and k["k01"]["cad"] is True
    assert set(k["k01"]) == {"cizen", "cad", "ozet", "tarih"}            # kaynak dosya adı tutulmaz
    with pytest.raises(ValueError):
        kayit_ekle({}, "k02", "ahmet", False, "x")


def test_yasak_yol():
    assert yasak_yol("ornekler/03_orta_egik_duvar.jpg")
    assert yasak_yol(r"C:\x\ornekler\mimar_evi\m01.jpg")
    assert not yasak_yol("indirilenler/kroki.jpg")


def test_cevap_ayristir():
    c = cevap_ayristir("sil 3 5; ölçü 7\nduvar B; emin değil 2; yoksay 9 C; teras 11; üslup çift; kalan sil; sil D")
    assert c == {"sil": ["3", "5"], "olcuye": ["7"], "duvara": ["B"], "emin_degil": ["2"], "yoksay": ["9"],
                 "olcu_yoksay": ["C"], "cerceveye": ["11"], "uslup": "cift", "kalan": "sil", "olcu_sil": ["D"]}
    assert cevap_ayristir("tamam") == {}
    with pytest.raises(ValueError):
        cevap_ayristir("uçur 3")


def test_cad_duvarlari(tmp_path):
    import ezdxf
    d = ezdxf.new()
    d.header["$INSUNITS"] = 5
    d.layers.add("DUVAR")
    d.layers.add("OLCU")
    m = d.modelspace()
    m.add_lwpolyline([(0, 0), (500, 0), (500, 400), (0, 400)], close=True, dxfattribs={"layer": "DUVAR"})
    m.add_line((200, 0), (200, 400), dxfattribs={"layer": "DUVAR"})
    m.add_line((0, -50), (500, -50), dxfattribs={"layer": "OLCU"})
    f = tmp_path / "a.dxf"
    d.saveas(f)
    ws, birim = cad_duvarlari(f)
    assert birim == "cm" and len(ws) == 5
    assert len(cad_duvarlari(f, ["OLCU"])[0]) == 1


def _cad():
    return [((0, 0), (500, 0)), ((500, 0), (500, 400)), ((500, 400), (0, 400)), ((0, 400), (0, 0)),
            ((200, 0), (200, 400))]


def _goruntuye(ws, sx=3.1, sy=2.9, tx=300, ty=1500):
    return [((a[0] * sx + tx, -a[1] * sy + ty), (b[0] * sx + tx, -b[1] * sy + ty)) for a, b in ws]


def test_hizala_bilinen_donusumu_bulur():
    rng = np.random.default_rng(0)
    goruntu = _goruntuye(_cad())
    taslak = [((a[0] + rng.normal(0, 2), a[1] + rng.normal(0, 2)), (b[0] + rng.normal(0, 2), b[1] + rng.normal(0, 2)))
              for a, b in goruntu[:4]]                                   # iç duvar taslakta yok
    taslak.append(((900.0, 100.0), (1100.0, 100.0)))                     # sahte parça
    A, skor = hizala(_cad(), taslak, H)
    for (a, b), (ga, gb) in zip(_cad(), goruntu):
        for p, q in ((a, ga), (b, gb)):
            x = A @ np.array([p[0], p[1], 1.0])
            assert math.dist(x, q) < 0.5 * H
    assert skor > 0.6


def test_cad_taslak_destek_ve_artan():
    goruntu = _goruntuye(_cad())
    taslak = goruntu[:4] + [((900.0, 100.0), (1100.0, 100.0))]
    e = cad_taslak(goruntu, taslak, H)
    durum = [w["durum"] for w in e["duvarlar"]]
    assert durum.count("emin") == 4 and durum.count("emin_degil") == 1   # iç duvar mürekkepte yok
    assert len(e["olcu_cizgileri"]) == 1                                  # CAD'de karşılığı olmayan parça


def test_kontrol_listesi_numaralari_icerir():
    e = {"duvarlar": [{"id": "1", "a": (0, 0), "b": (100, 0), "durum": "emin"},
                      {"id": "2", "a": (0, 0), "b": (0, 100), "durum": "emin_degil"}],
         "olcu_cizgileri": [{"id": "A", "a": (0, 50), "b": (100, 50)}]}
    t = kontrol_listesi("k01", e)
    assert "k01" in t and "2" in t and "A" in t and "üslup" in t


def test_internet_kaynagi_yalniz_baglanti_olarak_kaydedilir():
    k = kayit_ekle({}, "k01", "diger", False, "abc", kaynak="https://ornek.org/plan")
    assert k["k01"]["kaynak"] == "https://ornek.org/plan"
    with pytest.raises(ValueError):                                     # dosya adı (kişisel olabilir) kaynak olamaz
        kayit_ekle({}, "k02", "diger", False, "x", kaynak="C:/Users/ali/IMG_0001.jpg")


def test_okunamayan_bicim_acik_hata_ve_kayit_yok(tmp_path, monkeypatch):
    """Telefon HEIC'i ya da bozuk dosya: anlaşılır hata, hiçbir şey kaydedilmez."""
    from deneyler.asama1_seg.a4 import saha_etiket as s
    monkeypatch.setattr(s, "SAHA", tmp_path / "saha")
    f = tmp_path / "IMG_0001.heic"
    f.write_bytes(b"\x00\x00\x00\x18ftypheic" + b"\x00" * 64)
    with pytest.raises(ValueError, match="JPG"):
        s.ekle(str(f), "ic_mimar")
    assert not (tmp_path / "saha" / "kayit.json").exists() and not (tmp_path / "saha" / "kroki").exists()
