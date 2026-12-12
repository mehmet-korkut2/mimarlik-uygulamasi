"""Düzeltme (a), RAPOR 5.1: Aşama 1 son işlemi — paralel ve çakışan parçalar → tek duvar + kalınlık.

1. `paralel_birlestir`: ham parçalarda (A5 birleştirmesinden ÖNCE) iki yüzü orta çizgide tek parçaya indirir.
2. `kalinlik_etiketle`: maske genişliği ≥ W·h ya da bir orta çizginin üstünde → "cift" (kalınlık_px), değilse "tek".

Ayar YALNIZ sentetik doğrulamada seçilir (seviye_gercekci + seviye_el, dogrulama); geliştirme krokilerinde arama yok.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.uctan_uca.paralel ara
"""

import itertools
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from mimarlik.faz3.iskelet import Duvar, Iskelet

AYAR = Path(__file__).resolve().parent / "paralel.json"
SONUC = Path(__file__).resolve().parent / "sonuclar" / "paralel_arama.json"
EN_KISA_H, EN_AZ_DIK_H, ORTU = 1.0, 0.2, 0.5
ORTA_KAT, ORTA_PAY, ACI_ETIKET = 0.3, 0.5, 10.0
IZGARA_P = [{"aci": a, "dik_h": d} for a, d in itertools.product((6, 10), (0.75, 1.0, 1.5, 2.0, 3.0))]
IZGARA_W = (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5)
KABUL, ESITLIK, W_ESITLIK, W_EN_AZ = 0.005, 0.001, 0.005, 0.75
SEVIYELER = ("gercekci", "el")


def _aci(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180


def _af(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


def _cift_mi(p, q, h, aci, dik_h):
    """p uzun, q kısa: iki yüz mü? → (orta çizgi parçası, kalınlık_px) ya da None."""
    if _af(_aci(*p), _aci(*q)) > aci:
        return None
    p0, p1 = p
    L = math.dist(p0, p1)
    u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    n = (-u[1], u[0])
    t = [(r[0] - p0[0]) * u[0] + (r[1] - p0[1]) * u[1] for r in q]
    s = [(r[0] - p0[0]) * n[0] + (r[1] - p0[1]) * n[1] for r in q]
    if s[0] * s[1] < 0 or min(abs(x) for x in s) < EN_AZ_DIK_H * h or max(abs(x) for x in s) > dik_h * h:
        return None
    tq = sorted(t)
    cak = min(L, tq[1]) - max(0.0, tq[0])
    if cak < ORTU * min(L, tq[1] - tq[0]):
        return None
    off = (s[0] + s[1]) / 2
    t0, t1 = min(0.0, tq[0]), max(L, tq[1])
    m = off / 2
    a = (p0[0] + u[0] * t0 + n[0] * m, p0[1] + u[1] * t0 + n[1] * m)
    b = (p0[0] + u[0] * t1 + n[0] * m, p0[1] + u[1] * t1 + n[1] * m)
    return (a, b), abs(off)


def paralel_birlestir(ps: list, h: float, aci: float, dik_h: float) -> tuple[list, list]:
    """→ (parçalar, orta çizgiler [((a, b), kalınlık_px)]). Yalnız boyu ≥ 1 h parçalar eşleşir; en yakın çift önce,
    tekrarlı (birleşik parça yeniden eşleşebilir, kalınlık en büyüğü)."""
    ps = [tuple(map(tuple, p)) for p in ps]
    kal = {}                                                     # parça → kalınlık_px (birleşikler)
    while True:
        en = None
        for i, j in itertools.combinations(range(len(ps)), 2):
            p, q = ps[i], ps[j]
            if min(math.dist(*p), math.dist(*q)) < EN_KISA_H * h:
                continue
            uz, ki = (p, q) if math.dist(*p) >= math.dist(*q) else (q, p)
            r = _cift_mi(uz, ki, h, aci, dik_h)
            if r is not None and (en is None or r[1] < en[0]):
                en = (r[1], i, j, r[0])
        if en is None:
            break
        k, i, j, yeni = en
        k = max(k, kal.pop(ps[i], 0.0), kal.pop(ps[j], 0.0))
        ps = [p for x, p in enumerate(ps) if x not in (i, j)] + [yeni]
        kal[yeni] = k
    return ps, [(p, k) for p, k in kal.items()]


def _ornek(w: Duvar, n: int = 15):
    a, b = np.asarray(w.a, float), np.asarray(w.b, float)
    return a + np.linspace(0.2, 0.8, n)[:, None] * (b - a)


def genislik_px(w: Duvar, dt: np.ndarray) -> float:
    P = np.round(_ornek(w)).astype(int)
    P[:, 0] = P[:, 0].clip(0, dt.shape[1] - 1)
    P[:, 1] = P[:, 1].clip(0, dt.shape[0] - 1)
    return float(2 * np.median(dt[P[:, 1], P[:, 0]]))


def ortada_mi(w: Duvar, orta: list, h: float) -> float | None:
    """w bir orta çizginin üstündeyse (≥ %50'si ≤ 0,3 h, açı ≤ 10°) o çiftin kalınlığı."""
    from deneyler.uctan_uca.turler import ortu
    for (a, b), k in orta:
        if _af(w.aci, _aci(a, b)) <= ACI_ETIKET and ortu(w, (a, b), h, ORTA_KAT, aci=False) >= ORTA_PAY:
            return k
    return None


def kalinlik_etiketle(isk: Iskelet, m: np.ndarray, h: float, W: float | None, orta: list) -> Iskelet:
    """W None → kalınlık etiketi yok (her duvar "tek")."""
    dt = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 3)
    out = []
    for w in isk.duvarlar:
        if W is None or w.cizgi == "yok":
            out.append(Duvar(w.id, w.a, w.b, w.cizgi if w.cizgi == "yok" else "tek", None, w.emin, w.not_))
            continue
        k = ortada_mi(w, orta, h)
        g = genislik_px(w, dt)
        if k is not None:
            out.append(Duvar(w.id, w.a, w.b, "cift", k, w.emin, w.not_))
        elif g >= W * h:
            out.append(Duvar(w.id, w.a, w.b, "cift", g, w.emin, w.not_))
        else:
            out.append(Duvar(w.id, w.a, w.b, "tek", None, w.emin, w.not_))
    return Iskelet(isk.kroki, out, isk.acikliklar, isk.kolonlar, isk.odalar)


def ayar_oku() -> dict:
    """{"P": {"aci", "dik_h"} | None, "W": float | None}"""
    return json.loads(AYAR.read_text(encoding="utf-8"))["secilen"]


def ham_ve_son_islem(ps0: list, h: float, boyut, ayar: dict, b: dict, P: dict | None) -> tuple[Iskelet, list]:
    """Ham parçalar → (paralel birleştirme) → A5 birleştirmesi + iskelet. → (iskelet, orta çizgiler)"""
    from deneyler.asama1_seg.a4.birlestirme import _ham_iskelet
    orta = []
    if P is not None:
        ps0, orta = paralel_birlestir(ps0, h, P["aci"], P["dik_h"])
    return _ham_iskelet(ps0, h, boyut, ayar, b), orta


# ---------------------------------------------------------------- sentetik doğrulama (ayar araması)

def _anahtar(P):
    return "yok" if P is None else f"a{P['aci']}_d{P['dik_h']}"


def _sentetik_bir(arg):
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b
    from deneyler.asama1_seg.a4.calistir import ayar_oku as ayar_a
    from deneyler.asama1_seg.a4.cizgi import parcalar
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    from deneyler.asama1_seg.a4.dogru import dogru_iskelet
    from deneyler.asama1_seg.a4.morfoloji import iskelet as iskelet_cikar, maske_temizle
    from deneyler.asama1_seg.a4.olc import _cizgili, _f1
    s, kid = arg
    ayar, b = ayar_a(), ayar_oku_b()
    d = veri_seti.KOK / f"seviye_{s}"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    h = e["h"]
    m = maske_temizle(onbellek_oku("unet24_v4", s, ayar["on_isleme"], kid, ayar["uzunlar"], ayar["birlestir"]), h, ayar)
    D = dogru_iskelet(e)
    Dc = _cizgili(D)
    kalin = {w["id"]: w["cizgi"] in ("cift", "tarali") for w in e["duvarlar"]}
    ps0 = parcalar(iskelet_cikar(m, ayar.get("iskelet", "zhang")), h, {**ayar, "en_kisa_h": 0.0}, m)
    dt = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 3)
    out = {}
    for P in [None] + IZGARA_P:
        B, orta = ham_ve_son_islem(ps0, h, (m.shape[1], m.shape[0]), ayar, b, P)
        Bc = _cizgili(B)
        r, es = _f1(Bc, Dc, h)
        etiket = []
        for di, bi in es.items():
            w = Bc.duvar(bi)
            k = kalin.get(di.rsplit("_", 1)[0], kalin.get(di))
            if k is None:
                continue
            etiket.append((bool(k), genislik_px(w, dt) / h, ortada_mi(w, orta, h) is not None))
        out[_anahtar(P)] = {"f1": (r["eslesen"], r["bulunan"], r["dogru"], r["f1"]), "etiket": etiket}
    return out


def _dengeli(etiket, W):
    tp = sum(k and (o or g >= W) for k, g, o in etiket)
    tn = sum((not k) and not (o or g >= W) for k, g, o in etiket)
    p = sum(k for k, _, _ in etiket)
    n = len(etiket) - p
    return 0.5 * ((tp / p if p else 1.0) + (tn / n if n else 1.0))


def sec(R: dict) -> dict:
    """RAPOR 5.1 seçim kuralı."""
    def f1(a):
        return float(np.mean([np.mean([r[a]["f1"][3] for r in R[s]]) for s in R]))
    adlar = ["yok"] + [_anahtar(P) for P in IZGARA_P]
    en = max(f1(a) for a in adlar)
    secP = None
    if en >= f1("yok") + KABUL:
        esit = [P for P in IZGARA_P if f1(_anahtar(P)) >= en - ESITLIK]
        secP = min(esit, key=lambda P: (P["dik_h"], P["aci"]))
    a = _anahtar(secP)
    et = [x for s in R for r in R[s] for x in r[a]["etiket"]]
    dw = {W: _dengeli(et, W) for W in IZGARA_W}
    enW = max(dw.values())
    secW = max(W for W in IZGARA_W if dw[W] >= enW - W_ESITLIK) if enW >= W_EN_AZ else None
    return {"secilen": {"P": secP, "W": secW},
            "f1": {x: round(f1(x), 4) for x in adlar}, "dengeli_dogruluk": {str(W): round(v, 4) for W, v in dw.items()},
            "etiket_sayisi": len(et), "kalinlikli": sum(k for k, _, _ in et)}


def ara(surec: int = 4, n: int | None = None) -> dict:
    from deneyler.asama1_seg import veri_seti
    R = {}
    with ProcessPoolExecutor(surec) as ex:
        for s in SEVIYELER:
            t0 = time.time()
            ids = veri_seti.kimlikler(veri_seti.KOK / f"seviye_{s}", "dogrulama")[:n]
            R[s] = list(ex.map(_sentetik_bir, [(s, k) for k in ids], chunksize=2))
            print(s, len(ids), f"{time.time() - t0:.0f} s", flush=True)
    S = sec(R)
    print(json.dumps(S, ensure_ascii=False), flush=True)
    if n is None:
        SONUC.parent.mkdir(exist_ok=True)
        SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
        AYAR.write_text(json.dumps({"aciklama": "RAPOR 5.1: sentetik doğrulamada (gercekci + el, 300 + 300) seçilen "
                                    "ayar; geliştirme ölçümünden ÖNCE commit.", **S}, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    return S


if __name__ == "__main__":
    if sys.argv[1] == "ara":
        ara(n=int(sys.argv[2]) if len(sys.argv) > 2 else None)
