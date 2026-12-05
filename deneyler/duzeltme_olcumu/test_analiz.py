"""analiz.py: düzeltme ekranı kayıtlarından A/B ve sor/gizle karşılaştırması (sentetik kayıtlarla).

    .venv/Scripts/python -m pytest deneyler/duzeltme_olcumu/test_analiz.py -v
"""

import json

import pytest

from collections import Counter

from analiz import analiz, asama_sureleri, dogruluk


def _yaz(kok, kisi, kroki, kaynak, rol, olaylar, toplam_ms, etkin_ms, bosta=()):
    d = kok / kisi
    d.mkdir(parents=True, exist_ok=True)
    with (d / f"{kroki}.jsonl").open("w", encoding="utf-8") as f:
        for yer, tur, ms, *yeni in olaylar:
            f.write(json.dumps({"zaman": "2026-12-01T10:00:00.000+03:00", "kisi": kisi, "kroki": kroki,
                                "kaynak": kaynak, "rol": rol, "yer": yer, "tur": tur, "sure_ms": ms, "eski": "1",
                                "yeni": yeni[0] if yeni else "2", "yeni_deger": yeni[0] if yeni else "2"},
                               ensure_ascii=False) + "\n")
    (d / f"{kroki}_ozet.json").write_text(json.dumps({
        "kisi": kisi, "kroki": kroki, "kaynak": kaynak, "rol": rol, "bitis": "x", "toplam_ms": toplam_ms,
        "etkin_ms": etkin_ms, "bosta": [{"ms": b} for b in bosta]}), encoding="utf-8")


@pytest.fixture
def kayitlar(tmp_path):
    # mimar: 03 = A, 04 = B ; iç mimar: 03 = B, 04 = A ; ısınma ve pilot ölçüme girmez
    _yaz(tmp_path, "mimar", "03", "A", "olcum",
         [("y1", "onay", 2000), ("y2", "sayi_yok", 1000, None), ("y3", "yazma", 4000), ("e1", "ekleme", 6000),
          ("y0", "emin_duzeltme", 3000)], 30000, 16000, bosta=[150000])
    _yaz(tmp_path, "mimar", "04", "B", "olcum", [("y1", "aday_secimi", 3000), ("y5", "baglama_yanlis", 500)],
         10000, 3500)
    _yaz(tmp_path, "iç mimar", "03", "B", "olcum", [("y1", "onay", 1000), ("e1", "ekleme", 8000),
                                                   ("e2", "ekleme", 10000)], 25000, 19000)
    _yaz(tmp_path, "iç mimar", "04", "A", "olcum", [("y1", "yazma", 5000)], 9000, 5000)
    _yaz(tmp_path, "mimar", "02", "canli", "isinma", [("o1", "onay", 99999)], 99999, 99999)
    _yaz(tmp_path, "pilot", "04", "A", "pilot", [("y1", "onay", 77777)], 77777, 77777)
    return tmp_path


def test_analiz_sentetik(kayitlar):
    a = analiz(kayitlar, dogru={})
    kk = a["kroki_kaynak"]
    assert set(kk) == {"03", "04"}                                   # ısınma (02) ve pilot sayılmaz
    alt = lambda d, *k: {x: d[x] for x in k}                        # noqa: E731
    assert alt(kk["03"]["A"]["mimar"], "duzeltme", "toplam_ms", "etkin_ms", "bosta_ms") == {
        "duzeltme": 5, "toplam_ms": 30000, "etkin_ms": 16000, "bosta_ms": 150000}
    assert kk["03"]["B"]["iç mimar"]["duzeltme"] == 3
    assert alt(a["kaynak_toplam"]["A"], "duzeltme", "toplam_ms", "etkin_ms", "kroki") == {
        "duzeltme": 6, "toplam_ms": 39000, "etkin_ms": 21000, "kroki": 2}
    assert alt(a["kaynak_toplam"]["B"], "duzeltme", "toplam_ms", "etkin_ms", "kroki") == {
        "duzeltme": 5, "toplam_ms": 35000, "etkin_ms": 22500, "kroki": 2}
    assert a["tur_ortalama_ms"]["ekleme"] == pytest.approx(8000)
    assert a["tur_ortalama_ms"]["onay"] == pytest.approx(1500)
    assert a["emin_yanlis"] == {"A": 1, "B": 0}
    assert a["baglama_yanlis"] == {"A": 0, "B": 1}


def test_gizle_tahmini(kayitlar):
    g = analiz(kayitlar)["gizle_tahmini"]
    assert g["tahmin"] is True
    assert g["kisi_ekleme_ort_ms"] == {"mimar": 6000, "iç mimar": 9000}
    # mimar 03 (A): sorular onay 2000, sayi_yok 1000, yazma 4000 -> sor 7000 ms, 3 düzeltme;
    # gizle: onay ve yazma birer ekleme (6000) = 12000 ms, sayı yok gizlenir (0) -> 2 düzeltme
    m03 = g["kroki"]["03"]["A"]["mimar"]
    assert m03 == {"sor_ms": 7000, "sor_duzeltme": 3, "gizle_ms": 12000, "gizle_duzeltme": 2}
    # mimar 04 (B): aday_secimi 3000 -> gizle 1 ekleme 6000 (baglama_yanlis soru değil)
    assert g["kroki"]["04"]["B"]["mimar"] == {"sor_ms": 3000, "sor_duzeltme": 1, "gizle_ms": 6000,
                                              "gizle_duzeltme": 1}


def test_pilot_yalniz_pilot(kayitlar):
    a = analiz(kayitlar, pilot=True)
    assert set(a["kroki_kaynak"]) == {"04"} and set(a["kroki_kaynak"]["04"]["A"]) == {"pilot"}


def test_ekleme_yoksa_genel_ortalama(tmp_path):
    _yaz(tmp_path, "mimar", "03", "A", "olcum", [("y1", "onay", 2000)], 5000, 2000)
    _yaz(tmp_path, "iç mimar", "03", "B", "olcum", [("e1", "ekleme", 4000)], 5000, 4000)
    g = analiz(tmp_path)["gizle_tahmini"]
    assert g["kisi_ekleme_ort_ms"]["mimar"] == 4000 and g["kisi_ekleme_kaynagi"]["mimar"] == "genel ortalama"


def test_emin_yanlis_yalniz_programin_emin_yerleri(tmp_path):
    _yaz(tmp_path, "mimar", "03", "A", "olcum",
         [("y1", "onay", 1000), ("y1", "emin_duzeltme", 1000),      # kendi cevabını düzeltti: sayılmaz
          ("e1", "ekleme", 1000), ("e1", "emin_duzeltme", 1000),    # kendi eklemesini düzeltti: sayılmaz
          ("y7", "emin_duzeltme", 1000), ("y7", "emin_duzeltme", 1000)], 9000, 6000)   # programın emin yeri: 1
    assert analiz(tmp_path)["emin_yanlis"]["A"] == 1


def test_bitmemis_kroki_toplamlara_girmez(tmp_path):
    _yaz(tmp_path, "mimar", "03", "A", "olcum", [("y1", "onay", 1000)], 5000, 1000)
    _yaz(tmp_path, "mimar", "05", "A", "olcum", [("y1", "onay", 1000)], 0, 1000)
    ozet = tmp_path / "mimar" / "05_ozet.json"
    d = json.loads(ozet.read_text(encoding="utf-8"))
    del d["bitis"]
    ozet.write_text(json.dumps(d), encoding="utf-8")
    a = analiz(tmp_path)
    assert a["kaynak_toplam"]["A"]["kroki"] == 1 and set(a["kroki_kaynak"]) == {"03"}
    assert a["bitmemis"] == [{"kisi": "mimar", "kroki": "05", "kaynak": "A", "olay": 1}]


# --- Ölçüm v2: doğruluk (son liste ↔ doğru cevap), aşama başına süre, aşama olayı düzeltme değil, ısınma analizi --

def test_dogruluk_degere_gore():
    son = [{"deger": "45 300", "deger_hesaplanan": "45 300"}, {"deger": "12,5", "deger_hesaplanan": "12,5"},
           {"deger": "x", "deger_hesaplanan": None}, {"deger": "99", "deger_hesaplanan": "99"}]
    d = dogruluk(son, Counter({"45": 1, "300": 2, "12,5": 1, "7": 1}))
    assert d == {"dogru_listede": 5, "son_listede": 4, "dogru": 3, "eksik": 2, "fazla": 1}
    assert dogruluk([{"deger": "45+2", "deger_hesaplanan": "47"}], Counter({"47": 1}))["dogru"] == 1


def _olay(tur, ms, asama=None, **ek):
    o = {"tur": tur, "sure_ms": ms, **ek}
    if asama is not None:
        o["asama"] = asama
    return o


def test_asama_sureleri():
    ol = [_olay("onay", 1000, 1), _olay("asama", 500, 1, eski=1, yeni=2), _olay("ekleme", 3000, 2),
          _olay("asama", 200, 2, eski=2, yeni=3), _olay("emin_duzeltme", 700, 3)]
    assert asama_sureleri(ol, son_ms=400) == {"1": 1500, "2": 3200, "3": 1100}
    # v1 kaydı: aşama yok, hepsi 1. aşama (son kontrol süresi dahil)
    assert asama_sureleri([_olay("onay", 1000), _olay("ekleme", 2000)], son_ms=300) == {"1": 3300, "2": 0, "3": 0}


def _yaz_v2(kok, kisi, kroki, kaynak, rol, olaylar, son_sayilar, son_ms=0):
    d = kok / kisi
    d.mkdir(parents=True, exist_ok=True)
    with (d / f"{kroki}.jsonl").open("w", encoding="utf-8") as f:
        for o in olaylar:
            f.write(json.dumps({"kisi": kisi, "kroki": kroki, "kaynak": kaynak, "rol": rol, "yer": "y1",
                                "eski": None, "yeni": None, **o}, ensure_ascii=False) + "\n")
    (d / f"{kroki}_ozet.json").write_text(json.dumps({
        "kisi": kisi, "kroki": kroki, "kaynak": kaynak, "rol": rol, "bitis": "x", "toplam_ms": 9000,
        "etkin_ms": sum(o["sure_ms"] for o in olaylar) + son_ms, "son_ms": son_ms, "bosta": [],
        "son_sayilar": son_sayilar, "hazir_onayi": True}, ensure_ascii=False), encoding="utf-8")


def test_analiz_v2_dogruluk_ve_asamalar(tmp_path):
    ol = [_olay("onay", 1000, 1), _olay("asama", 500, 1, eski=1, yeni=2), _olay("ekleme", 3000, 2),
          _olay("asama", 200, 2, eski=2, yeni=3)]
    son = [{"deger": "300", "deger_hesaplanan": "300"}, {"deger": "45", "deger_hesaplanan": "45"}]
    _yaz_v2(tmp_path, "mimar", "03", "A", "olcum", ol, son, son_ms=400)
    _yaz_v2(tmp_path, "mimar", "08", "A", "olcum", ol, son)                  # doğru cevabı olmayan kroki
    a = analiz(tmp_path, dogru={"03": Counter({"300": 1, "45": 1, "7": 1})})
    v = a["kroki_kaynak"]["03"]["A"]["mimar"]
    assert v["duzeltme"] == 2                                                 # aşama geçişleri düzeltme değil
    assert v["dogruluk"] == {"dogru_listede": 3, "son_listede": 2, "dogru": 2, "eksik": 1, "fazla": 0}
    assert v["asama_ms"] == {"1": 1500, "2": 3200, "3": 400}
    assert v["hazir_onayi"] is True
    assert a["kroki_kaynak"]["08"]["A"]["mimar"]["dogruluk"] is None
    t = a["kaynak_toplam"]["A"]
    assert (t["duzeltme"], t["dogru"], t["eksik"], t["fazla"], t["dogruluk_kroki"]) == (4, 2, 1, 0, 1)
    assert "asama" not in a["tur_ortalama_ms"]


def test_isinma_analizi(tmp_path):
    _yaz_v2(tmp_path, "pilot2", "02", "canli", "isinma", [_olay("onay", 1000, 1)],
            [{"deger": "15", "deger_hesaplanan": "15"}])
    a = analiz(tmp_path, rol="isinma", dogru={"02": Counter({"15": 1, "300": 1})})
    assert a["rol"] == "isinma"
    assert a["kroki_kaynak"]["02"]["canli"]["pilot2"]["dogruluk"]["eksik"] == 1
    assert a["kaynak_toplam"]["canli"]["kroki"] == 1


def test_gercek_dogru_listeleri_yuklenir():
    from analiz import dogru_listeleri
    d = dogru_listeleri()
    assert sum(d["02"].values()) == 14 and "?" not in "".join(d["03"])
    assert set(d) >= {"02", "03", "04", "05", "06", "07"}
