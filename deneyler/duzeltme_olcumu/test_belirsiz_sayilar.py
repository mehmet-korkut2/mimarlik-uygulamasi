"""belirsiz_sayilar.py: ölçüm kayıtlarından, görüşme belgesinin B listesindeki şüpheli sayıların çözülüp çözülmediği.

    .venv/Scripts/python -m pytest deneyler/duzeltme_olcumu/test_belirsiz_sayilar.py -v
"""

import json

from belirsiz_sayilar import secenekler, sinifla


def _ozet(kok, kisi, kroki, sayilar, rol="olcum", bitti=True):
    d = kok / kisi
    d.mkdir(parents=True, exist_ok=True)
    o = {"kisi": kisi, "kroki": kroki, "kaynak": "A", "rol": rol,
         "son_sayilar": [{"yer": f"y{i}", "deger": s, "deger_hesaplanan": s} for i, s in enumerate(sayilar)]}
    if bitti:
        o["bitis"] = "2026-12-10T10:00:00+03:00"
    (d / f"{kroki}_ozet.json").write_text(json.dumps(o, ensure_ascii=False), encoding="utf-8")


def test_secenekler_nottan():
    assert secenekler("57", "7 kıvrık; 52 de olabilir") == ["57", "52"]
    assert secenekler("26,6", "virgüllü; 26,10 / 26,5 olabilir") == ["26,6", "26,10", "26,5"]
    assert secenekler("?", "WC sağ altında karalanmış sayı; 675 / 67,5 olabilir") == ["675", "67,5"]
    assert secenekler("269", "H=269; 279 de olabilir") == ["269", "279"]


def test_sinifla(tmp_path):
    _ozet(tmp_path, "mimar", "03", ["52", "17", "39", "180"])
    _ozet(tmp_path, "iç mimar", "03", ["52", "17", "98"])
    _ozet(tmp_path, "pilot", "03", ["57"], rol="pilot")                 # ölçüme girmez
    _ozet(tmp_path, "mimar", "05", ["95,5"], bitti=False)               # bitmemiş: sayılmaz
    sonuc = {(r["kroki"], r["deger"]): r for r in sinifla(tmp_path, kodlar=("03", "05"))}
    r57 = sonuc[("03", "57")]
    assert r57["durum"] == "çözüldü" and r57["cevap"] == "52"           # iki kişi de 52 yazdı
    r97 = sonuc[("03", "97")]
    assert r97["durum"] == "belirsiz" and r97["kisiler"] == {"iç mimar": ["98"]}   # yalnız biri
    assert sonuc[("03", "5")]["durum"] == "belirsiz"                     # kimse 5 ya da 55 yazmadı
    assert sonuc[("05", "94,5")]["durum"] == "belirsiz"                  # 05 bitmemiş
    assert all(r["kroki"] in ("03", "05") for r in sonuc.values())


def test_ayni_deger_baska_yerde_de_varsa_emin_degil(tmp_path):
    # 07'de "107" iki kez geçiyor (biri şüpheli, biri kesin): son sayılarda görünmesi çözüldüğünü göstermez
    _ozet(tmp_path, "mimar", "07", ["107", "27"])
    _ozet(tmp_path, "iç mimar", "07", ["107", "27"])
    r = {(x["kroki"], x["deger"]): x for x in sinifla(tmp_path, kodlar=("07",))}[("07", "107")]
    assert r["durum"] == "çözüldü?" and "başka yerde" in r["not"]
