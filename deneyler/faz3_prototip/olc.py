"""Faz 3 prototip ölçümü (tasarım 7; eşikler önceden yazıldı, sonuca göre değişmez).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_prototip.olc --kendisi

- asama1_olc: bulunan iskelet ↔ doğru iskelet. Çizgili duvarlar Macar eşlemesiyle (maliyet: iki uç ortalama uzaklığı,
  ters yön de denenir); eşleşme ≤ 3h ve açı farkı ≤ 10°. Açıklık: eşleşen duvarda, orta noktası ≤ 3h. Oda: çokgen
  IoU ≥ 0,5 (Macar). Ortak duvar: doğruda iki odalı duvarın eşi de iki odalı mı.
- geometri_olc: çözülmüş iç boylar ↔ doğru ölçü (yalnız yazılı ve türetilmiş (T) değerli duvarlar; B girmez);
  "aynı" ≤ 2 cm.
"""

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import linear_sum_assignment

from mimarlik.faz3.iskelet import Iskelet, iskelet_yukle, oda_cokgeni

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
ESIK_H = 3.0
ESIK_ACI = 10.0
ESIK_IOU = 0.5
ESIK_CM = 2.0
BASARI_KUMESI = ["01", "02", "03", "04", "05", "06", "i03", "i04", "i05"]
TUM = BASARI_KUMESI + ["07"]
FOTO = {"01": "ornekler/01_kolay_tek_oda_180x140.jpg", "02": "ornekler/02_kolay_tek_oda_300x240.jpg",
        "03": "ornekler/03_orta_egik_duvar.jpg", "04": "ornekler/04_orta_oda2_wc.jpg",
        "05": "ornekler/05_zor_oda3_balkon.jpg", "06": "ornekler/06_zor_salon_balkon.jpg",
        "07": "ornekler/07_zor_sauna_yan_cekilmis.jpg", "i03": "ornekler/internet/i03_duvar_kalinlikli_7x9.jpg",
        "i04": "ornekler/internet/i04_portekizce_yan_donmus.jpg",
        "i05": "ornekler/internet/i05_fransizca_1310_1300_hata.jpg"}


def dogru_iskelet(kod: str) -> Iskelet:
    return iskelet_yukle(KLASOR / "dogru_iskelet" / f"{kod}.json")


def _aci_farki(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


def _uc_uzakligi(w, v):
    return min((math.dist(w.a, v.a) + math.dist(w.b, v.b)) / 2, (math.dist(w.a, v.b) + math.dist(w.b, v.a)) / 2)


def _macar(maliyet: np.ndarray, gecerli: np.ndarray) -> list[tuple[int, int]]:
    if maliyet.size == 0:
        return []
    m = np.where(gecerli, maliyet, 1e9)
    r, c = linear_sum_assignment(m)
    return [(i, j) for i, j in zip(r, c) if gecerli[i, j]]


def _prf(eslesen, n_bulunan, n_dogru):
    p = eslesen / n_bulunan if n_bulunan else 0.0
    r = eslesen / n_dogru if n_dogru else 0.0
    return {"kesinlik": round(p, 3), "duyarlilik": round(r, 3), "f1": round(2 * p * r / (p + r), 3) if p + r else 0.0,
            "eslesen": eslesen, "bulunan": n_bulunan, "dogru": n_dogru}


def duvar_eslesmesi(bulunan: Iskelet, dogru: Iskelet, h: float) -> dict[str, str]:
    """{doğru duvar id: bulunan duvar id} (yalnız çizgili duvarlar)."""
    B = [w for w in bulunan.duvarlar if w.cizgi != "yok"]
    D = [w for w in dogru.duvarlar if w.cizgi != "yok"]
    mal = np.array([[_uc_uzakligi(d, b) for b in B] for d in D]).reshape(len(D), len(B))
    gec = np.array([[_uc_uzakligi(d, b) <= ESIK_H * h and _aci_farki(d.aci, b.aci) <= ESIK_ACI for b in B]
                    for d in D], dtype=bool).reshape(len(D), len(B))
    return {D[i].id: B[j].id for i, j in _macar(mal, gec)}


def _oda_maskesi(isk, oda, sekil):
    m = np.zeros(sekil, np.uint8)
    pts = np.array(oda_cokgeni(isk, oda), np.int32)
    if len(pts) >= 3:
        cv2.fillPoly(m, [pts], 1)
    return m.astype(bool)


def asama1_olc(bulunan: Iskelet, dogru: Iskelet, h: float, sekil: tuple[int, int]) -> dict:
    es = duvar_eslesmesi(bulunan, dogru, h)
    nB = sum(w.cizgi != "yok" for w in bulunan.duvarlar)
    nD = sum(w.cizgi != "yok" for w in dogru.duvarlar)
    out = {"duvar": _prf(len(es), nB, nD), "eslesme": es}
    # açıklıklar
    ok = 0
    kullanildi = set()
    for a in dogru.acikliklar:
        if a.duvar not in es:
            continue
        ma = ((a.a[0] + a.b[0]) / 2, (a.a[1] + a.b[1]) / 2)
        for i, b in enumerate(bulunan.acikliklar):
            mb = ((b.a[0] + b.b[0]) / 2, (b.a[1] + b.b[1]) / 2)
            if i not in kullanildi and b.duvar == es[a.duvar] and math.dist(ma, mb) <= ESIK_H * h:
                ok += 1
                kullanildi.add(i)
                break
    out["aciklik"] = _prf(ok, len(bulunan.acikliklar), len(dogru.acikliklar))
    # odalar
    MD = [_oda_maskesi(dogru, o, sekil) for o in dogru.odalar]
    MB = [_oda_maskesi(bulunan, o, sekil) for o in bulunan.odalar]
    iou = np.array([[(d & b).sum() / max(1, (d | b).sum()) for b in MB] for d in MD]).reshape(len(MD), len(MB))
    oe = _macar(1 - iou, iou >= ESIK_IOU)
    out["oda"] = _prf(len(oe), len(MB), len(MD))
    out["oda_eslesme"] = {dogru.odalar[i].ad: bulunan.odalar[j].ad for i, j in oe}
    # ortak duvar
    ortak = [w.id for w in dogru.duvarlar if w.cizgi != "yok" and len(dogru.odalari(w.id)) >= 2]
    dogru_ortak = sum(1 for w in ortak if w in es and len(bulunan.odalari(es[w])) >= 2)
    out["ortak_duvar"] = {"dogru": dogru_ortak, "toplam": len(ortak)}
    return out


def geometri_olc(boylar: dict[str, float], olcu: dict, eslesme: dict[str, str] | None = None,
                 belirsiz: list[str] = ()) -> dict:
    """boylar: {bulunan duvar id: iç boy cm}; eslesme: {doğru id: bulunan id} (None: aynı adlar)."""
    from deneyler.faz3_prototip.dogru_olcu import B, sayi
    hatalar = {}
    for d, ps in olcu["duvarlar"].items():
        if any(isinstance(p[0], B) for p in ps):
            continue
        bid = d if eslesme is None else eslesme.get(d)
        if bid is None or bid not in boylar or bid in belirsiz:
            hatalar[d] = None                    # eşi yok ya da boyu sayıyla belirlenmedi (piksel ipucu)
            continue
        hatalar[d] = round(abs(boylar[bid] - sum(sayi(p[0]) for p in ps)), 1)
    olculen = [v for v in hatalar.values() if v is not None]
    return {"duvar": len(hatalar), "eksik": sum(v is None for v in hatalar.values()),
            "mae_cm": round(float(np.mean(olculen)), 1) if olculen else None,
            "en_buyuk_cm": max(olculen) if olculen else None,
            "ayni": sum(v <= ESIK_CM for v in olculen), "hatalar": hatalar}


def h_degeri(kod: str) -> tuple[float, tuple[int, int]]:
    from mimarlik.faz3.iskelet import karakter_yuksekligi
    bgr = cv2.imread(str(REPO / FOTO[kod]))
    return karakter_yuksekligi(bgr), bgr.shape[:2]


def main(argv):
    if "--kendisi" in argv:
        print(f"{'kroki':<6}{'h':>6}{'duvar F1':>10}{'açıklık F1':>12}{'oda F1':>8}{'ortak':>8}")
        for kod in TUM:
            d = dogru_iskelet(kod)
            h, sekil = h_degeri(kod)
            r = asama1_olc(d, d, h, sekil)
            print(f"{kod:<6}{h:>6.1f}{r['duvar']['f1']:>10.2f}{r['aciklik']['f1']:>12.2f}{r['oda']['f1']:>8.2f}"
                  f"{r['ortak_duvar']['dogru']:>5}/{r['ortak_duvar']['toplam']}")


if __name__ == "__main__":
    main(sys.argv[1:])
