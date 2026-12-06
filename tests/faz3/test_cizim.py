import ezdxf

from mimarlik.faz3.asama2.cozucu import Kisit, cozu
from mimarlik.faz3.cizim import ciz
from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet, Oda


def _iki_oda():
    p = [(0, 0), (200, 0), (400, 0), (400, 100), (200, 100), (0, 100)]
    ds = [Duvar("u1", p[0], p[1], "cift"), Duvar("u2", p[1], p[2], "cift"), Duvar("r", p[2], p[3], "cift"),
          Duvar("b2", p[3], p[4], "cift"), Duvar("b1", p[4], p[5], "cift"), Duvar("l", p[5], p[0], "cift"),
          Duvar("m", p[1], p[4], "cift")]
    isk = Iskelet("x", ds, [Aciklik("k", "m", (200, 30), (200, 70), "kapi")],
                  odalar=[Oda("A", ["u1", "m", "b1", "l"]), Oda("B", ["u2", "r", "b2", "m"])])
    return isk


def test_katmanlar_audit_ortak_duvar_kapi(tmp_path):
    isk = _iki_oda()
    t = {w.id: 10.0 for w in isk.duvarlar}
    c = cozu(isk, [Kisit([("u1", None)], 390), Kisit([("u2", None)], 390), Kisit([("l", None)], 190),
                   Kisit([("b1", None)], 400)], t)
    r = ciz(isk, c, t, tmp_path, "t", ["deneme notu"])
    doc = ezdxf.readfile(r["dxf"])
    assert len(doc.audit().errors) == 0
    katman = {e.dxf.layer for e in doc.modelspace()}
    assert {"DUVAR", "KAPI", "OLCU", "KONTROL"} <= katman
    m_duvar = [e for e in doc.modelspace().query("LINE[layer=='DUVAR']")
               if abs(e.dxf.start.x - e.dxf.end.x) < 0.05 and abs(e.dxf.start.x - 400) < 30]
    assert m_duvar and all(e.dxf.start.y != e.dxf.end.y for e in m_duvar)
    # ortak duvar (m) bir kez: iki yüz × (kapının iki yanı) = 4 çizgi
    orta = [e for e in doc.modelspace().query("LINE[layer=='DUVAR']")
            if abs(e.dxf.start.x - e.dxf.end.x) < 0.05 and 380 < e.dxf.start.x < 420]
    assert len(orta) == 4
    yazilar = " ".join(e.plain_text() if hasattr(e, "plain_text") else e.dxf.text
                       for e in doc.modelspace().query("TEXT MTEXT"))
    assert "kapanmıyor" in yazilar and "deneme notu" in yazilar


# --- Görev 1 (yöntem v2): kalın duvar köşeleri birleşir ---

def _duvar_cizgileri(tmp_path, isk, kisitlar, t=10.0):
    k = {w.id: t for w in isk.duvarlar}
    c = cozu(isk, kisitlar, k)
    r = ciz(isk, c, k, tmp_path, "k")
    doc = ezdxf.readfile(r["dxf"])
    return [((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y))
            for e in doc.modelspace().query("LINE[layer=='DUVAR']")]


def _acik_uclar(cs, tol=0.05):
    """Her çizgi ucu tam bir başka çizgi ucuyla birleşmeli (boşluk / taşma yok); birleşmeyen uçlar."""
    uclar = [p for a, b in cs for p in (a, b)]
    return [p for p in uclar if sum(abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol for q in uclar) != 2]


def test_kose_L_kapali_oda(tmp_path):
    p = [(0, 0), (200, 0), (200, 100), (0, 100)]
    isk = Iskelet("L", [Duvar(f"d{i}", p[i], p[(i + 1) % 4], "cift") for i in range(4)],
                  odalar=[Oda("A", [f"d{i}" for i in range(4)])])
    cs = _duvar_cizgileri(tmp_path, isk, [Kisit([("d0", None)], 190), Kisit([("d1", None)], 90)])
    assert len(cs) == 8 and _acik_uclar(cs) == []
    xs = [x for a, b in cs for x in (a[0], b[0])]
    ys = [y for a, b in cs for y in (a[1], b[1])]
    assert abs((max(xs) - min(xs)) - 210) < 0.1 and abs((max(ys) - min(ys)) - 110) < 0.1   # iç 190×90 + 2×10


def test_kose_T_ortak_duvar_kapili(tmp_path):
    cs = _duvar_cizgileri(tmp_path, _iki_oda(), [Kisit([("u1", None)], 190), Kisit([("u2", None)], 190),
                                                 Kisit([("l", None)], 90)])
    assert _acik_uclar(cs) == []          # kapı kenarlarında söve çizgisi var


def test_kose_X_ve_acik_uc(tmp_path):
    o = (100, 100)
    ds = [Duvar("a", o, (0, 100), "cift"), Duvar("b", o, (200, 100), "cift"), Duvar("c", o, (100, 0), "cift"),
          Duvar("d", o, (100, 200), "cift")]
    cs = _duvar_cizgileri(tmp_path, Iskelet("X", ds),
                          [Kisit([(w, None)], 100) for w in "abcd"])
    assert _acik_uclar(cs) == []          # dört açık uç kapaklı, ortada dört köşe
    assert len(cs) == 8 + 4
