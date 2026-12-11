"""RAPOR_A4 §18: h'yi modelin KENDİ bulduğu duvarların kalınlığından tahmin et (ürünün yapabileceği yöntem).
Kural sonuçlardan önce §18'de; ayar araması yok.

1. Sabit h (0,0138 × uzun kenar) ile A5 adayı (v4 + birleştirme) iskeleti.
2. "Emin" duvarlar: boy ≥ 3 h, parça boyunca ortalama olasılık ≥ 0,8.
3. Üslup (duvar başına oy, çoğunluk; eşitlikte tek):
   - profilin ortası koyu bölgede değil ve iki yanda koyu bölge var → çift (iki yüz);
   - ortası koyu ve koyu bölge krokinin kalem genişliğinin ≥ 3 katı → çift (dolu / taralı); değilse tek.
4. T = duvar kalınlıklarının ortancası (`kroki_h.duvar_kalinligi`, üslupla); h = T / oran(üslup)
   (`a4_kroki_h.json` kalibrasyonu: tek 0,240, çift 0,958).
5. 3'ten az ölçülebilen duvar → sabit h (yedek).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.model_h sentetik|gelistirme|tablo
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np

from deneyler.asama1_seg.a4.kroki_h import PENCERE, _bolgeler, _profil, duvar_kalinligi, koyuluk

KOK = Path(__file__).resolve().parents[1]
SONUC = KOK / "sonuclar" / "a4_model_h.json"
ORAN = {"tek": 0.2402, "cift": 0.9583}          # a4_kroki_h.json kalibrasyonu (sentetik gerçekçi doğrulama)
EMIN_BOY_H = 3.0
EMIN_P = 0.8
KALEM_KAT = 3.0
EN_AZ = 3
MUREKKEP = 40.0                                   # koyuluk eşiği (kalem genişliği için)
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")


def kalem_genisligi(koy: np.ndarray, duvarlar: list = ()) -> float:
    """Mürekkebin tipik çizgi genişliği: mürekkep maskesinin iskeletindeki uzaklık dönüşümünün ortancası × 2.
    Verilen duvarların koridoru (±PENCERE) dışarıda bırakılır: duvar kendi kalınlığıyla kıyaslanmasın."""
    m = (koy > MUREKKEP).astype(np.uint8)
    for a, b in duvarlar:
        cv2.line(m, tuple(int(round(v)) for v in a), tuple(int(round(v)) for v in b), 0, 2 * PENCERE + 1)
    if m.sum() < 10:
        return 0.0
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    try:
        isk = cv2.ximgproc.thinning(m * 255) > 0
    except AttributeError:
        from skimage.morphology import skeletonize
        isk = skeletonize(m > 0)
    v = dt[isk]
    return float(2 * np.median(v)) if v.size else 0.0


def _oy(d, a, b, kalem) -> str | None:
    p = _profil(d, a, b)
    if p is None or p.max() < 10:
        return None
    bol = _bolgeler(p >= 0.5 * float(p.max()))
    m = PENCERE
    icinde = [r for r in bol if r[0] <= m <= r[1]]
    if not icinde:
        return "cift" if any(r[1] < m for r in bol) and any(r[0] > m for r in bol) else None
    w = icinde[0][1] - icinde[0][0] + 1
    return "cift" if kalem > 0 and w >= KALEM_KAT * kalem else "tek"


def model_h(g: np.ndarray, duvarlar: list, h0: float) -> dict:
    """g: görüntü (uzun kenar 2048), duvarlar: emin duvarlar [(a, b)], h0: sabit h."""
    d = koyuluk(g)
    kalem = kalem_genisligi(d, duvarlar)
    oylar = [o for a, b in duvarlar if (o := _oy(d, a, b, kalem)) is not None]
    uslup = "cift" if oylar and sum(o == "cift" for o in oylar) > len(oylar) / 2 else "tek"
    ts = [t for a, b in duvarlar if (t := duvar_kalinligi(d, a, b, uslup == "cift")) is not None]
    if len(ts) < EN_AZ:
        return {"h": h0, "uslup": uslup, "T_px": None, "n": len(ts), "yedek": True, "kalem_px": kalem,
                "oy_cift": sum(o == "cift" for o in oylar), "oy": len(oylar)}
    T = float(np.median(ts))
    return {"h": T / ORAN[uslup], "uslup": uslup, "T_px": T, "n": len(ts), "yedek": False, "kalem_px": kalem,
            "oy_cift": sum(o == "cift" for o in oylar), "oy": len(oylar)}


def emin_duvarlar(p: np.ndarray, h0: float) -> list:
    """Sabit h ile A5 adayı iskeleti; boy ≥ 3 h ve ortalama olasılık ≥ 0,8 olan duvarlar."""
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, birlesik_iskelet
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    a = ayar_oku()
    out = []
    for w in birlesik_iskelet(maske_temizle(p, h0, a), h0, a, ayar_oku_b()).duvarlar:
        if math.dist(w.a, w.b) < EMIN_BOY_H * h0:
            continue
        P = np.linspace(w.a, w.b, max(2, int(math.dist(w.a, w.b) / 3) + 1))
        x = np.clip(P[:, 0].round().astype(int), 0, p.shape[1] - 1)
        y = np.clip(P[:, 1].round().astype(int), 0, p.shape[0] - 1)
        if float(p[y, x].mean()) >= EMIN_P:
            out.append((tuple(w.a), tuple(w.b)))
    return out


# ---------------------------------------------------------------- ölçüm (bir kez)

def _sentetik_bir(arg):
    import csv
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    kid = arg
    d = veri_seti.KOK / "seviye_gercekci"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    g0 = cv2.imdecode(np.fromfile(str(next((d / "images").glob(f"{kid}.*"))), np.uint8), cv2.IMREAD_COLOR)
    a = ayar_oku()
    p = onbellek_oku("unet24_v4", "gercekci", a["on_isleme"], kid, a["uzunlar"], a["birlestir"])
    k = 2048 / max(g0.shape[:2])
    g = cv2.resize(g0, (round(g0.shape[1] * k), round(g0.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
    pk = cv2.resize(p, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR)
    h0 = 0.0138 * 2048
    r = model_h(g, emin_duvarlar(pk, h0), h0)
    stil = e["duvarlar"][0].get("cizgi", "tek") if e["duvarlar"] else "tek"
    return {"id": kid, "h_gercek": float(e["h"]) * k, "uslup_gercek": "tek" if stil == "tek" else "cift", **r}


def sentetik(n: int = 150, surec: int = 4) -> dict:
    """Sentetik gerçekçi TEST (kroki_h kalibrasyonunun test yarısıyla aynı ilk n plan): h hatası ve üslup doğruluğu."""
    import csv
    from concurrent.futures import ProcessPoolExecutor
    from deneyler.asama1_seg import veri_seti
    d = veri_seti.KOK / "seviye_gercekci"
    ids = [r["id"] for r in csv.DictReader(open(d / "bolunme.csv", encoding="utf-8")) if r["kume"] == "test"][:n]
    with ProcessPoolExecutor(surec) as ex:
        R = list(ex.map(_sentetik_bir, ids, chunksize=2))
    oz = {}
    for us in ("tek", "cift", "hepsi"):
        X = [r for r in R if us == "hepsi" or r["uslup_gercek"] == us]
        v = np.array([r["h"] / r["h_gercek"] for r in X])
        oz[us] = {"n": len(X), "uslup_dogru": round(float(np.mean([r["uslup"] == r["uslup_gercek"] for r in X])), 3),
                  "yedek": int(sum(r["yedek"] for r in X)), "oran_ortanca": round(float(np.median(v)), 3),
                  "oran_p10_p90": [round(float(x), 3) for x in np.percentile(v, [10, 90])],
                  "1_5kat_icinde": round(float(np.mean((v >= 1 / 1.5) & (v <= 1.5))), 3),
                  "2kat_icinde": round(float(np.mean((v >= 0.5) & (v <= 2))), 3)}
    S = json.loads(SONUC.read_text(encoding="utf-8")) if SONUC.exists() else {}
    S["sentetik_test"] = oz
    SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(oz, ensure_ascii=False))
    return oz


def gelistirme() -> dict:
    """Geliştirme krokileri: h_model; A5 adayı F1'i çıkarım h ∈ {sabit, model, kroki} ile, ölçüm birimi iki h'de
    (kroki başına doğru h ve sabit h)."""
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, gelistirme_olc_p
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.gelistirme_etiket import H_ORAN, UZUN, _dosyalar, _goruntu, olasilik
    kh = json.loads((KOK / "sonuclar" / "a4_kroki_h.json").read_text(encoding="utf-8"))["krokiler"]
    a0, b = ayar_oku(), ayar_oku_b()
    h0 = H_ORAN * UZUN
    out = {}
    for k in GELISTIRME:
        g = _goruntu(_dosyalar()[k])
        p = olasilik(k, "unet24_v4")["p_d"]
        r = model_h(g, emin_duvarlar(p, h0), h0)
        hs = {"sabit": h0, "model": r["h"], "kroki": kh[k]["h"]}
        f1 = {}
        for birim in ("kroki", "sabit"):
            for cik, hc in hs.items():
                x = gelistirme_olc_p(k, p, hc, a0, b, olcum_h=hs[birim])
                f1[f"{birim}:{cik}"] = x["duvar"]
        out[k] = {"model_h": r, "h": hs, "uslup_dogru": kh[k]["uslup"], "f1": f1}
        print(k, {kk: round(v, 1) for kk, v in hs.items()}, r["uslup"], kh[k]["uslup"],
              {kk: v["f1"] for kk, v in f1.items()}, flush=True)
    S = json.loads(SONUC.read_text(encoding="utf-8")) if SONUC.exists() else {}
    S["gelistirme"] = out
    SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    import sys
    {"sentetik": sentetik, "gelistirme": gelistirme}[sys.argv[1]]()
