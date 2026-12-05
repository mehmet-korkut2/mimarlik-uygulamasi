"""mimarlik.cok_oda: odalar arası ilişki (ortak duvar, kalınlık, kayma) ve sıralı yerleştirme."""

import pytest

from mimarlik.cok_oda.cizim import ciz
from mimarlik.cok_oda.geometri import kur
from mimarlik.cok_oda.plan import Bilinmez, plandan
from mimarlik.standartlar import KATMAN_DUVAR


def oda(ad, boylar, parcalar=None):
    k = [{"id": f"{ad}.{i + 1}", "parcalar": [(b, "duvar")]} for i, b in enumerate(boylar)]
    for i, p in (parcalar or {}).items():
        k[i]["parcalar"] = p
    return {"kenarlar": k}


def plan(odalar, iliskiler):
    return plandan({"kroki": "99", "odalar": odalar, "iliskiler": iliskiler})


def iki_oda(kalinlik=10, kayma=0, b_boy=200, sira=("A", "B")):
    odalar = {"A": oda("A", [300, 200, 300, 200]), "B": oda("B", [200, b_boy, 200, b_boy])}
    return plan({k: odalar[k] for k in sira},
                [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": kalinlik,
                  "kayma": kayma}])


def kose(s, ad, i):
    return tuple(round(v, 6) for v in s.odalar[ad].koseler[i])


def test_iki_oda_yerlesim():
    s = kur(iki_oda())
    assert kose(s, "A", 0) == (0, 0)
    assert kose(s, "B", 0) == (310, 0)                      # B'nin sol üst köşesi
    assert kose(s, "B", 2) == (510, -200) and s.uyusmazliklar == []


def test_kayma():
    s = kur(iki_oda(kayma=50))
    assert kose(s, "B", 0) == (310, -50) and kose(s, "B", 2) == (510, -250)


def test_ters_sira_ayni_sonuc():
    a, b = kur(iki_oda(kayma=30)), kur(iki_oda(kayma=30, sira=("B", "A")))
    fark = (a.odalar["B"].koseler[0][0] - a.odalar["A"].koseler[0][0],
            a.odalar["B"].koseler[0][1] - a.odalar["A"].koseler[0][1])
    fark2 = (b.odalar["B"].koseler[0][0] - b.odalar["A"].koseler[0][0],
             b.odalar["B"].koseler[0][1] - b.odalar["A"].koseler[0][1])
    assert fark == pytest.approx(fark2)


def test_ortak_duvar_kismen():
    s = kur(iki_oda(b_boy=100))
    assert len(s.ortak_duvarlar) == 1
    o = s.ortak_duvarlar[0]
    assert o.bas == pytest.approx((300, 0)) and o.bit == pytest.approx((300, -100)) and o.kalinlik == 10
    doc, _ = ciz(s)
    # A: 3 dış kenar + sağ kenarın ortak olmayan 100'ü; B: 3 dış kenar; + 1 ortak gövde
    taramalar = [e for e in doc.modelspace() if e.dxftype() == "HATCH" and e.dxf.layer == KATMAN_DUVAR]
    assert len(taramalar) == 4 + 3 + 1
    assert not doc.audit().has_errors


def test_ortak_duvarda_kapi_boslugu():
    odalar = {"A": oda("A", [300, 200, 300, 200], {1: [(50, "duvar"), (90, "kapi"), (60, "duvar")]}),
              "B": oda("B", [200, 200, 200, 200])}
    s = kur(plan(odalar, [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": 10}]))
    doc, _ = ciz(s)
    ortak = [e for e in doc.modelspace() if e.dxftype() == "HATCH" and e.dxf.layer == KATMAN_DUVAR]
    assert len(ortak) == 3 + 3 + 2            # ortak duvar kapının iki yanında iki gövde


def test_fazla_iliski_uyusmazlik():
    odalar = {"A": oda("A", [300, 200, 300, 200]), "B": oda("B", [200, 200, 200, 200]),
              "C": oda("C", [510, 100, 510, 100])}
    il = [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": 10},
          {"oda_a": "A", "kenar_a": "A.3", "oda_b": "C", "kenar_b": "C.1", "kalinlik": 10},
          {"oda_a": "B", "kenar_a": "B.3", "oda_b": "C", "kenar_b": "C.1", "kalinlik": 10, "kayma": 30}]
    s = kur(plan(odalar, il))
    assert len(s.uyusmazliklar) == 1 and "B" in s.uyusmazliklar[0] and "C" in s.uyusmazliklar[0]


def test_iliski_kalinligi_varsayim():
    s = kur(iki_oda(kalinlik=None, kayma=Bilinmez("S4", 0)))
    v = [(x.ne, x.deger, x.soru) for x in s.varsayimlar if x.yer == "A–B"]
    assert ("kalinlik", 10, None) in v and ("kayma", 0, "S4") in v
    _, notlar = ciz(s)
    assert any("A–B" in n for n in notlar)


def test_iliskisiz_oda_yan_yana_ve_not():
    odalar = {"A": oda("A", [300, 200, 300, 200]), "B": oda("B", [200, 200, 200, 200]),
              "D": oda("D", [100, 100, 100, 100])}
    s = kur(plan(odalar, [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": 10}]))
    assert s.iliskisiz == ["D"] and min(x for x, _ in s.odalar["D"].koseler) > 510


def test_tamami_ortak_kenarin_kalinligi_ortak_duvar():
    # B'nin sol kenarı (B.4) tamamen ortak: dış yüzü ortak duvar kalınlığında, "dış duvar varsayılanı" notu yok
    s = kur(iki_oda())
    assert s.odalar["B"].kalinliklar[3] == 10
    assert not [v for v in s.varsayimlar if v.yer == "B.4" and v.ne == "kalinlik"]
    assert s.odalar["A"].kalinliklar[1] == 10                # A.2 de tamamen ortak (B 200 boyunda)
    k = kur(iki_oda(b_boy=100))                              # A.2 kısmen ortak: kendi kalınlığı kalır
    assert k.odalar["A"].kalinliklar[1] == 25 and k.odalar["B"].kalinliklar[3] == 10


def test_dondurulmus_odada_tolerans_ve_kirinti_govde_yok():
    # B döndürülerek yerleşir; 1 cm fark (106/107) kayan nokta yüzünden 1,0000001 olup "kapanmıyor" çıkmamalı;
    # kapı kenarında kayan nokta kırıntısı (0,001 cm) ortak duvar gövdesi olmamalı
    odalar = {"A": oda("A", [175, 236, 173, 236], {1: [(82, "duvar"), (86.5, "kapi"), (67.5, "duvar")]}),
              "B": oda("B", [106, 382.5, 107, 382.5], {3: [(296, "duvar"), (86.5, "duvar")]})}
    s = kur(plan(odalar, [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": 10,
                           "kayma": 82}]))
    assert s.odalar["B"].kapali
    assert all(s1 - s0 > 0.01 for s0, s1 in s.ortak_duvarlar[0].govdeler)
