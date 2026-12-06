"""Görev 7 düzeltmesi, ölçü: Aşama 1 öneri duvarları doğru duvarların ne kadarını kapsıyor?

Her çizgili doğru duvar için: ona paralel (≤ 10°) ve 1 h içinde duran öneri duvarlarının doğru duvar üstündeki
izdüşümleri birleştirilir; kapsama = birleşik uzunluk / doğru boy. "tam" ≥ %90, "yarım" %30–90, "yok" < %30.
Ayrıca: bir doğru duvarı tek başına ≥ %90 kapsayan tek öneri var mı ("tek tıkla tam"). Önce (ham), birleşik
(`oneri_duvarlari`: aynı doğrudaki parçalar birleşir) ve "alınınca": bütün birleşik öneriler ekranda tek tek
tıklanmış gibi (`Oturum.duvar_ekle(uzat=True)`, uzunluk sırasıyla) — uzatma ve yapışmadan sonra çizilen duvarların
kapsaması; "fazla": hiçbir doğru duvara oturmayan alınmış duvar (defter / ölçü çizgisi önerisi; kullanıcı onlara
tıklamaz, ama yanlış öneri sayısını gösterir).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_v2.oneri_duvar_olc
"""

import json
import math
import sys
from pathlib import Path

import cv2

from deneyler.faz3_prototip.olc import FOTO, REPO, TUM, dogru_iskelet, h_degeri
from mimarlik.faz3.asama1.iskelet_bul import iskelet_bul

KLASOR = Path(__file__).resolve().parent


def _izd(p, a, b):
    L = math.dist(a, b) or 1e-9
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return (p[0] - a[0]) * ux + (p[1] - a[1]) * uy, abs(-(p[0] - a[0]) * uy + (p[1] - a[1]) * ux), L


def _aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def kapsama(w, oneriler, h):
    L = math.dist(w.a, w.b)
    araliklar, tek = [], 0.0
    for a, b in oneriler:
        d = abs(_aci(a, b) - _aci(w.a, w.b))
        if min(d, 180 - d) > 10:
            continue
        ta, da, _ = _izd(a, w.a, w.b)
        tb, db, _ = _izd(b, w.a, w.b)
        if max(da, db) > h:
            continue
        s, e = max(0.0, min(ta, tb)), min(L, max(ta, tb))
        if e > s:
            araliklar.append((s, e))
            tek = max(tek, (e - s) / L)
    araliklar.sort()
    top, cur = 0.0, None
    for s, e in araliklar:
        if cur and s <= cur[1]:
            cur[1] = max(cur[1], e)
        else:
            if cur:
                top += cur[1] - cur[0]
            cur = [s, e]
    if cur:
        top += cur[1] - cur[0]
    return top / L, tek


def olc(kod, birlestir=None):
    bgr = cv2.imread(str(REPO / FOTO[kod]))
    h, _ = h_degeri(kod)
    okuma = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))
    on = [(w.a, w.b) for w in iskelet_bul(bgr, [y["kutu"] for y in okuma["yerler"]], h, kod).duvarlar
          if w.cizgi != "yok"]
    if birlestir:
        on = birlestir(on, h)
    say = {"tam": 0, "yarim": 0, "yok": 0, "tek_tikla_tam": 0, "oneri": len(on)}
    for w in dogru_iskelet(kod).duvarlar:
        if w.cizgi == "yok":
            continue
        k, tek = kapsama(w, on, h)
        say["tam" if k >= 0.9 else "yarim" if k >= 0.3 else "yok"] += 1
        say["tek_tikla_tam"] += tek >= 0.9
    return say


def alininca(kod):
    import numpy as np  # noqa: F401
    from mimarlik.faz3.asama2.akis import Yer  # noqa: F401
    from mimarlik.faz3.iskelet import koyuluk
    from mimarlik.faz3.oneri import oneri_duvarlari
    from mimarlik.faz3.oturum import Oturum
    bgr = cv2.imread(str(REPO / FOTO[kod]))
    h, _ = h_degeri(kod)
    okuma = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))
    ham = [(w.a, w.b) for w in iskelet_bul(bgr, [y["kutu"] for y in okuma["yerler"]], h, kod).duvarlar
           if w.cizgi != "yok"]
    ot = Oturum(koyuluk(bgr), h, [], kroki=kod)
    for a, b in sorted(oneri_duvarlari(ham, h), key=lambda s: -math.dist(*s)):
        try:
            ot.duvar_ekle(a, b, uzat=True)
        except ValueError:
            pass
    cizilen = [(w.a, w.b) for w in ot.isk.duvarlar]
    say = {"tam": 0, "yarim": 0, "yok": 0, "alinan": len(cizilen)}
    dogru = [w for w in dogru_iskelet(kod).duvarlar if w.cizgi != "yok"]
    for w in dogru:
        k, _ = kapsama(w, cizilen, h)
        say["tam" if k >= 0.9 else "yarim" if k >= 0.3 else "yok"] += 1
    say["fazla"] = sum(1 for s in cizilen if not any(kapsama(type("W", (), {"a": s[0], "b": s[1]})(), [(w.a, w.b)], h)[0] >= 0.5
                                                     for w in dogru))
    return say


def main(argv):
    try:
        from mimarlik.faz3.oneri import oneri_duvarlari
    except ImportError:
        oneri_duvarlari = None
    sonuc = {}
    print(f"{'kroki':<6}{'öneri':>6}{'tam':>5}{'yarım':>6}{'yok':>5}{'tek tıkla tam':>14}   (birleşik)"
          "                   (alınınca, uzatmalı: tam yarım yok fazla)")
    for kod in argv or TUM:
        r = {"once": olc(kod)}
        if oneri_duvarlari:
            r["sonra"] = olc(kod, oneri_duvarlari)
            r["alininca"] = alininca(kod)
        sonuc[kod] = r
        a = r["once"]
        s = r.get("sonra")
        print(f"{kod:<6}{a['oneri']:>6}{a['tam']:>5}{a['yarim']:>6}{a['yok']:>5}{a['tek_tikla_tam']:>14}"
              + (f"   {s['oneri']:>4}{s['tam']:>5}{s['yarim']:>6}{s['yok']:>5}{s['tek_tikla_tam']:>8}" if s else "")
              + (f"        {r['alininca']['tam']:>4}{r['alininca']['yarim']:>6}{r['alininca']['yok']:>5}"
                 f"{r['alininca']['fazla']:>6}" if "alininca" in r else ""))
    (KLASOR / "sonuclar" / "oneri_duvar.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
