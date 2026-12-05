"""Son inceleme bulguları (faz3-geometri): ortak köşe miteri, kapanmayan odanın kapatma kenarı, üst üste binen
KONTROL daireleri, neredeyse düz köşede miter sivrisi, yazılmamış kayma."""

import math
from pathlib import Path

from mimarlik.cok_oda.cizim import ciz
from mimarlik.cok_oda.geometri import dis_yuz, kur, uc_kalinliklari
from mimarlik.cok_oda.plan import plandan, yukle
from mimarlik.standartlar import KATMAN_DUVAR, KATMAN_KONTROL, KATMAN_OLCU

PLAN_04 = Path(__file__).resolve().parents[1] / "deneyler" / "faz3_geometri" / "dogru_planlar" / "plan_04.py"


def oda(ad, boylar, parcalar=None, donusler=None):
    k = [{"id": f"{ad}.{i + 1}", "parcalar": [(b, "duvar")]} for i, b in enumerate(boylar)]
    for i, p in (parcalar or {}).items():
        k[i]["parcalar"] = p
    for i, d in enumerate(donusler or []):
        k[i]["donus"] = d
    return {"kenarlar": k}


def taramalar(doc):
    return [e for e in doc.modelspace() if e.dxftype() == "HATCH" and e.dxf.layer == KATMAN_DUVAR]


def tarama_noktalari(doc):
    return [(v[0], v[1]) for h in taramalar(doc) for yol in h.paths for v in yol.vertices]


def test_kismen_ortak_kenarin_kosesi_ortak_kalinlikta():
    # B (100 boy) A'nın sağ kenarının üst 100'üne bitişik: A'nın sağ üst dış köşesi 10 cm'lik ortak duvara göre
    p = plandan({"kroki": "99", "odalar": {"A": oda("A", [300, 200, 300, 200]), "B": oda("B", [200, 100, 200, 100])},
                 "iliskiler": [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": 10,
                                "kayma": 0}]})
    s = kur(p)
    bas, son = uc_kalinliklari(s.odalar["A"], s.haric.get("A", {}))
    assert bas[1] == 10 and son[1] == 25                 # A.2 başı ortak, sonu dış duvar
    dis = dis_yuz(s.odalar["A"].koseler[:-1], s.odalar["A"].kalinliklar, bas, son)
    assert dis[1][0] == 310                               # sağ üst dış köşe x = 300 + 10


def test_04_tarama_koridora_tasmiyor():
    s = kur(yukle(PLAN_04))
    doc, _ = ciz(s)
    k = s.odalar["Koridor"].koseler[:-1]
    x0, x1 = min(x for x, _ in k) + 1, max(x for x, _ in k) - 1
    y0, y1 = min(y for _, y in k) + 1, max(y for _, y in k) - 1
    icerde = [(x, y) for x, y in tarama_noktalari(doc) if x0 < x < x1 and y0 < y < y1]
    assert icerde == []


def test_kapatma_kenari_tam_cizilir_ve_yazili_olcu():
    # 300/300/200/300: kapatma kenarı çizimde 316,2 cm, yazılı 300. Duvar sonuna kadar çizilir, ölçüde 300 yazar
    s = kur(plandan({"kroki": "99", "odalar": {"A": oda("A", [300, 300, 200, 300])}}))
    doc, notlar = ciz(s)
    k = s.odalar["A"].koseler[:-1]
    son_kenar = math.dist(k[3], k[0])
    kapsanan = 0.0
    for h in taramalar(doc):
        v = [(p[0], p[1]) for yol in h.paths for p in yol.vertices]
        if all(abs((y - k[3][1]) * (k[0][0] - k[3][0]) - (x - k[3][0]) * (k[0][1] - k[3][1])) / son_kenar < 0.5
               for x, y in v[:2]):
            kapsanan += math.dist(v[0], v[1])
    assert kapsanan >= son_kenar - 0.5
    olculer = [e for e in doc.modelspace() if e.dxftype() == "DIMENSION" and e.dxf.layer == KATMAN_OLCU]
    assert "300" in [e.dxf.text for e in olculer[3:4]]
    assert any("kapanmıyor" in n for n in notlar)


def test_kontrol_daireleri_ust_uste_binmiyor():
    doc, _ = ciz(kur(yukle(PLAN_04)))
    merkezler = [(round(e.dxf.center.x, 1), round(e.dxf.center.y, 1)) for e in doc.modelspace()
                 if e.dxftype() == "CIRCLE" and e.dxf.layer == KATMAN_KONTROL]
    assert len(merkezler) == len(set(merkezler))


def test_neredeyse_duz_koside_miter_sivrisi_yok():
    d = dis_yuz([(0, 0), (300, 0), (600, -math.tan(math.radians(2)) * 300), (600, -400), (0, -400)],
                [10, 25, 25, 25, 25])
    assert all(math.dist(a, b) <= 3 * 25 for a, b in zip(d, [(0, 0), (300, 0), (600, -10.5), (600, -400),
                                                             (0, -400)]))


def test_yazilmamis_kayma_varsayim():
    p = plandan({"kroki": "99", "odalar": {"A": oda("A", [300, 200, 300, 200]), "B": oda("B", [200, 200, 200, 200])},
                 "iliskiler": [{"oda_a": "A", "kenar_a": "A.2", "oda_b": "B", "kenar_b": "B.4", "kalinlik": 10}]})
    assert p.iliskiler[0].kayma is None
    s = kur(p)
    assert [(v.ne, v.deger, v.soru) for v in s.varsayimlar if v.yer == "A–B"] == [("kayma", 0, None)]
