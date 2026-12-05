"""mimarlik.cok_oda: dış yüz, tek oda DXF (iki yüzlü taralı duvar, kapı, ölçü, KONTROL) ve komut satırı."""

import json

import ezdxf
import pytest

from mimarlik.cok_oda.__main__ import main
from mimarlik.cok_oda.cizim import ciz
from mimarlik.cok_oda.geometri import dis_yuz, kur
from mimarlik.cok_oda.plan import plandan
from mimarlik.dxf_yazici import kaydet
from mimarlik.standartlar import KATMAN_DUVAR, KATMAN_KAPI, KATMAN_KONTROL, KATMAN_OLCU


def tek_oda(boylar=(300, 200, 300, 200), ad="A", parcalar=None, kalinlik=None):
    kenarlar = [{"id": f"{ad}.{i + 1}", "parcalar": [(b, "duvar")], "kalinlik": kalinlik} for i, b in enumerate(boylar)]
    if parcalar:
        for i, p in parcalar.items():
            kenarlar[i]["parcalar"] = p
    return {"kroki": "99", "odalar": {ad: {"kenarlar": kenarlar}}}


def varliklar(doc, tur, katman):
    return [e for e in doc.modelspace() if e.dxftype() == tur and e.dxf.layer == katman]


def test_dis_yuz_dikdortgen():
    d = dis_yuz([(0, 0), (300, 0), (300, -200), (0, -200)], [25, 25, 25, 25])
    assert [c for n in d for c in n] == pytest.approx([-25, 25, 325, 25, 325, -225, -25, -225])


def test_dis_yuz_farkli_kalinlik():
    d = dis_yuz([(0, 0), (300, 0), (300, -200), (0, -200)], [10, 25, 10, 25])
    assert d[0] == pytest.approx((-25, 10)) and d[1] == pytest.approx((325, 10))


def test_dxf_katmanlar_ve_audit():
    doc, notlar = ciz(kur(plandan(tek_oda())))
    katmanlar = {e.dxf.layer for e in doc.modelspace()}
    assert {KATMAN_DUVAR, KATMAN_OLCU, KATMAN_KONTROL} <= katmanlar
    assert len(varliklar(doc, "DIMENSION", KATMAN_OLCU)) == 4
    assert len(varliklar(doc, "HATCH", KATMAN_DUVAR)) == 4
    assert not doc.audit().has_errors
    assert any("kalınlık krokide yazmıyor" in n for n in notlar)


def test_kapi_boslugu():
    p = tek_oda((300, 236, 300, 236), parcalar={3: [(74, "duvar"), (88, "kapi"), (74, "duvar")]})
    doc, _ = ciz(kur(plandan(p)))
    assert len(varliklar(doc, "ARC", KATMAN_KAPI)) == 1
    assert len(varliklar(doc, "HATCH", KATMAN_DUVAR)) == 5      # 3 tek parçalı kenar + 2 duvar parçası
    yay = varliklar(doc, "ARC", KATMAN_KAPI)[0]
    assert yay.dxf.radius == pytest.approx(88)


def test_koseye_bitisik_kapi():
    p = tek_oda((238, 200, 238, 200), parcalar={0: [(88, "kapi"), (150, "duvar")]}, kalinlik=10)
    doc, _ = ciz(kur(plandan(p)))
    assert len(varliklar(doc, "HATCH", KATMAN_DUVAR)) == 4 and len(varliklar(doc, "ARC", KATMAN_KAPI)) == 1
    assert not doc.audit().has_errors


def test_kapanmayan_oda_cizilir_ve_isaretlenir():
    doc, notlar = ciz(kur(plandan(tek_oda((300, 200, 200, 200)))))
    assert any("kapanmıyor" in n and "100" in n for n in notlar)
    assert varliklar(doc, "CIRCLE", KATMAN_KONTROL)


def test_turkce_oda_adi(tmp_path):
    doc, _ = ciz(kur(plandan(tek_oda(ad="Çalışma Odası"))))
    yol = kaydet(doc, tmp_path / "çalışma.dxf")
    yazilar = [e.dxf.text for e in ezdxf.readfile(str(yol)).modelspace() if e.dxftype() == "TEXT"]
    assert "Çalışma Odası" in yazilar


def test_iki_oda_iliskisiz_yan_yana():
    d = tek_oda()
    d["odalar"]["B"] = tek_oda(ad="B")["odalar"]["B"]
    s = kur(plandan(d))
    assert min(x for x, _ in s.odalar["B"].koseler) >= 300 + 200
    s1 = kur(plandan(d), odalar=["B"])
    assert list(s1.odalar) == ["B"]


def test_komut_satiri(tmp_path, capsys):
    yol = tmp_path / "plan_99.py"
    yol.write_text("PLAN = " + repr(tek_oda((300, 200, 300, 180))), encoding="utf-8")
    assert main([str(yol), "--dwgsiz", "--cikti", str(tmp_path)]) == 0
    j = json.loads((tmp_path / "99_cok_oda.json").read_text(encoding="utf-8"))
    assert (tmp_path / "99_cok_oda.dxf").exists()
    assert j["odalar"]["A"]["kapali"] is False and "20 cm dikey" in j["odalar"]["A"]["kapanma"]
    assert len(j["varsayimlar"]) == 4
    assert "A" in capsys.readouterr().out


def test_pencere():
    # 04'te WC solundaki 88 ve Oda 2 sağındaki 144 pencere: duvarda boşluk + PENCERE katmanında iki çizgi
    from mimarlik.standartlar import KATMAN_PENCERE
    p = tek_oda((300, 236, 300, 236), parcalar={3: [(74, "duvar"), (88, "pencere"), (74, "duvar")]})
    doc, _ = ciz(kur(plandan(p)))
    assert len(varliklar(doc, "HATCH", KATMAN_DUVAR)) == 5
    assert len(varliklar(doc, "LINE", KATMAN_PENCERE)) == 2
    assert not varliklar(doc, "ARC", KATMAN_KAPI)


def test_bosluk():
    # 04 koridorunun iki ucu açık: "bosluk" parçası duvarsız, kapı kanadı ve söve yok
    p = tek_oda((106, 382.5, 106, 382.5), parcalar={0: [(106, "bosluk")], 2: [(106, "bosluk")]})
    doc, _ = ciz(kur(plandan(p)))
    assert len(varliklar(doc, "HATCH", KATMAN_DUVAR)) == 2
    assert not varliklar(doc, "ARC", KATMAN_KAPI)
    assert len(varliklar(doc, "DIMENSION", KATMAN_OLCU)) == 4
