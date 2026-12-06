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
