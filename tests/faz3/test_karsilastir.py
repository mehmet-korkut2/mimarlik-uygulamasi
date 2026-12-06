import math

import ezdxf

from deneyler.faz3_v2.karsilastir import karsilastir


def _dxf(yol, cizgiler, birim=5, katman="DUVAR", kapilar=(), donus=0.0, kayma=(0.0, 0.0), olcek=1.0,
         polyline=False):
    doc = ezdxf.new()
    doc.header["$INSUNITS"] = birim
    ms = doc.modelspace()
    c, s = math.cos(math.radians(donus)), math.sin(math.radians(donus))
    T = lambda p: ((p[0] * c - p[1] * s) * olcek + kayma[0], (p[0] * s + p[1] * c) * olcek + kayma[1])  # noqa
    if polyline:
        ms.add_lwpolyline([T(a) for a, _ in cizgiler] + [T(cizgiler[-1][1])], dxfattribs={"layer": katman})
    else:
        for a, b in cizgiler:
            ms.add_line(T(a), T(b), dxfattribs={"layer": katman})
    for a, b in kapilar:
        ms.add_line(T(a), T(b), dxfattribs={"layer": "KAPI"})
    doc.saveas(yol)
    return yol


KARE = [((0, 0), (400, 0)), ((400, 0), (400, 300)), ((400, 300), (0, 300)), ((0, 300), (0, 0))]


def test_ayni_cizim_tam(tmp_path):
    a = _dxf(tmp_path / "a.dxf", KARE)
    r = karsilastir(a, a)
    assert r["duvar"]["eslesen"] == 4 and r["duvar"]["eksik"] == 0 and r["duvar"]["fazla"] == 0
    assert r["boy"]["le_2cm"] == 4 and r["boy"]["mae_cm"] == 0


def test_donmus_kaymis_mm_ve_bir_hata(tmp_path):
    d = _dxf(tmp_path / "d.dxf", KARE, birim=6, olcek=0.01)                      # doğru: metre
    hatali = [((0, 0), (403, 0)), ((403, 0), (403, 300)), ((403, 300), (0, 300)), ((0, 300), (0, 0))]
    p = _dxf(tmp_path / "p.dxf", hatali, birim=4, olcek=10, donus=90, kayma=(5000, -700))   # program: mm, dönük
    r = karsilastir(p, d)
    assert r["duvar"]["eksik"] == 0 and r["duvar"]["fazla"] == 0
    assert r["boy"]["le_2cm"] == 2 and r["boy"]["en_buyuk_cm"] == 3.0


def test_eksik_duvar_ve_parcali_cizgi_birlesir(tmp_path):
    d = _dxf(tmp_path / "d.dxf", KARE, polyline=True, kapilar=[((150, 0), (230, 0))])
    p_cizgi = [((0, 0), (200, 0)), ((200, 0), (400, 0)), ((400, 0), (400, 300)), ((400, 300), (0, 300))]
    p = _dxf(tmp_path / "p.dxf", p_cizgi, kapilar=[((152, 0), (231, 0))])
    r = karsilastir(p, d)
    assert r["duvar"]["eslesen"] == 3 and r["duvar"]["eksik"] == 1 and r["duvar"]["fazla"] == 0
    assert r["aciklik"]["eslesen"] == 1 and r["aciklik"]["eksik"] == 0


def test_yayilmis_kucuk_hatalarda_donmeden_hizalar(tmp_path):
    """Boylar 3–5 cm farklı (çözümde yayılmış kapanma farkı; duvarlar eksene paralel kalır): 0° ve hepsi eşleşir."""
    L = [(0, 0), (400, 0), (400, 150), (200, 150), (200, 300), (0, 300)]
    d = _dxf(tmp_path / "d.dxf", list(zip(L, L[1:] + L[:1])))
    K = [(0, 0), (404, 0), (404, 147), (205, 147), (205, 303), (0, 303)]
    r = karsilastir(_dxf(tmp_path / "p.dxf", list(zip(K, K[1:] + K[:1]))), d)
    a = r["hizalama"]["aci"] % 360
    assert min(a, 360 - a) <= 2 and r["duvar"]["eslesen"] == 6
