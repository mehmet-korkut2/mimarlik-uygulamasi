"""mimarlik.cok_oda.plan: doğru plan dosyası (iç ölçüler, kenar sırası, açılar, kalınlıklar, ilişkiler)."""

import pytest

from mimarlik import varsayimlar
from mimarlik.cok_oda.plan import Bilinmez, Kenar, Parca, deger, plandan, yukle


def oda(ad, boylar, **kw):
    return {"kenarlar": [{"id": f"{ad}.{i + 1}", "parcalar": [(b, "duvar")], **kw} for i, b in enumerate(boylar)]}


def plan_sozlugu(**ek):
    d = {"kroki": "99", "odalar": {"A": oda("A", [300, 200, 300, 200]), "B": oda("B", [200, 200, 200, 200])},
         "iliskiler": [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4"}]}
    d.update(ek)
    return d


def test_varsayimlar_eklendi():
    assert varsayimlar.ODALAR_ARASI_DUVAR_KALINLIGI == varsayimlar.IC_DUVAR_KALINLIGI == 10
    assert varsayimlar.KAPANMA_TOLERANSI_CM == 1.0


def test_dikdortgen_yuklenir():
    p = plandan(plan_sozlugu())
    assert p.kroki == "99" and list(p.odalar) == ["A", "B"]
    a = p.odalar["A"]
    assert [k.id for k in a.kenarlar] == ["A.1", "A.2", "A.3", "A.4"]
    assert a.kenarlar[0].boy == 300 and a.kenarlar[0].donus == 90 and a.kenarlar[0].kalinlik is None
    assert a.kenarlar[0].parcalar == [Parca(300, "duvar")]
    assert p.iliskiler[0].kayma is None and p.iliskiler[0].kalinlik is None and p.notlar == {}   # yazılmamış


def test_parca_kaynakli_ve_kapi():
    d = plan_sozlugu()
    d["odalar"]["A"]["kenarlar"][3]["parcalar"] = [(74, "duvar", "WC solu"), (Bilinmez("S1", 88), "kapi"),
                                                   (74, "duvar")]
    d["odalar"]["A"]["kenarlar"][3]["kaynak"] = "sol duvar"
    k = plandan(d).odalar["A"].kenarlar[3]
    assert [p.tur for p in k.parcalar] == ["duvar", "kapi", "duvar"]
    assert k.parcalar[0].kaynak == "WC solu" and k.boy == 236 and k.kaynak == "sol duvar"


def test_bilinmez_deger():
    assert deger(Bilinmez("S3", 25)) == (25.0, "S3")
    assert deger(10) == (10.0, None)
    assert deger(86.5) == (86.5, None)


def test_iliski_referansi_yoksa_hata():
    with pytest.raises(ValueError, match="C"):
        plandan(plan_sozlugu(iliskiler=[{"oda_a": "A", "kenar_a": "A.2", "oda_b": "C", "kenar_b": "C.1"}]))
    with pytest.raises(ValueError, match="A.9"):
        plandan(plan_sozlugu(iliskiler=[{"oda_a": "A", "kenar_a": "A.9", "oda_b": "B", "kenar_b": "B.4"}]))


@pytest.mark.parametrize("bozuk", ["tekrar", "az_kenar", "sifir_boy", "tur", "ayni_oda"])
def test_gecersiz_plan(bozuk):
    d = plan_sozlugu()
    a = d["odalar"]["A"]["kenarlar"]
    if bozuk == "tekrar":
        a[1]["id"] = "A.1"
    elif bozuk == "az_kenar":
        d["odalar"]["A"]["kenarlar"] = a[:2]
        d["iliskiler"] = []
    elif bozuk == "sifir_boy":
        a[0]["parcalar"] = [(0, "duvar")]
    elif bozuk == "tur":
        a[0]["parcalar"] = [(300, "pencere?")]
    else:
        d["iliskiler"] = [{"oda_a": "A", "kenar_a": "A.1", "oda_b": "A", "kenar_b": "A.3"}]
    with pytest.raises(ValueError, match="A"):
        plandan(d)


def test_yukle_dosyadan(tmp_path):
    yol = tmp_path / "plan_99.py"
    yol.write_text('from mimarlik.cok_oda.plan import Bilinmez\n\n'
                   'PLAN = {"kroki": "99", "odalar": {"Oda 2": {"kenarlar": [\n'
                   '    {"id": "O.1", "parcalar": [(425, "duvar")]},\n'
                   '    {"id": "O.2", "parcalar": [(Bilinmez("S2", 300), "duvar")], "kalinlik": 25},\n'
                   '    {"id": "O.3", "parcalar": [(425, "duvar")], "donus": Bilinmez("S5", 90)},\n'
                   '    {"id": "O.4", "parcalar": [(300, "duvar")]}]}},\n'
                   '    "notlar": {"yukseklik": ["K.H=243"]}}\n', encoding="utf-8")
    p = yukle(yol)
    k = p.odalar["Oda 2"].kenarlar
    assert k[1].boy == 300 and k[1].kalinlik == 25 and k[2].donus == Bilinmez("S5", 90)
    assert p.iliskiler == [] and p.notlar == {"yukseklik": ["K.H=243"]}
    assert isinstance(k[0], Kenar)
