"""RAPOR_A4 §8 Deney 1: yazı kutusuyla bastırma (eğitim yok) ve sahte duvar alt türleri.

Yazı kutuları mevcut okuma hattının Florence-2 karolu okumasından (`deneyler/internet_krokileri/sonuclar/karo.json`,
yerelde üretildi). Yalnız geliştirme krokileri (i01, i02, i06–i09) okunur. Kural ve eşikler sonuçlardan önce §8'de.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.yazi_bastir
"""

import json
import math
import re
from pathlib import Path

import cv2
import numpy as np

from mimarlik.faz3.iskelet import Iskelet

KOK = Path(__file__).resolve().parents[1]
REPO = KOK.parents[1]
KARO = REPO / "deneyler" / "internet_krokileri" / "sonuclar" / "karo.json"
SONUC = KOK / "sonuclar" / "a4_yazi_bastir.json"
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")
KISA_EN_COK = 120.0
UZUN_EN_COK = 600.0
ESIK_ANA = 0.7
ESIK_IKINCIL = 0.5
ADIM = 2.0
# alt türler (§8, önceden)
ARTIK_ACI, ARTIK_H, ARTIK_PAY = 10.0, 1.5, 0.5
YAZI_PAY = 0.5
EGIK = 15.0
TARAMA_BOY_H, TARAMA_KOMSU_H, TARAMA_ACI, TARAMA_EN_AZ = 6.0, 4.0, 10.0, 2
KAPI_BOY_H, KAPI_UC_H = 5.0, 1.5
IZGARA_ACI, IZGARA_BOY_H, IZGARA_ORAN = 5.0, 3.0, 0.5
ALT_TURLER = ("duvar_artigi", "yazi", "tarama", "kapi_yayi", "izgara_soluk", "diger")


def _noktalar(w, adim=ADIM):
    n = max(2, int(math.dist(w.a, w.b) / adim) + 1)
    t = np.linspace(0.0, 1.0, n)
    return np.stack([w.a[0] + (w.b[0] - w.a[0]) * t, w.a[1] + (w.b[1] - w.a[1]) * t], 1)


def kutulari_suz(tespitler: list, olcek: float) -> list:
    out = []
    for t in tespitler:
        if not re.search(r"[0-9A-Za-zÀ-ɏЀ-ӿ]", t["metin"]):
            continue
        x0, y0, x1, y1 = (float(v) * olcek for v in t["kutu"])
        w, h = x1 - x0, y1 - y0
        if min(w, h) > KISA_EN_COK or max(w, h) > UZUN_EN_COK:
            continue
        out.append([x0, y0, x1, y1])
    return out


def yazi_kutulari(k: str, uzun: int = 2048) -> list:
    assert k in GELISTIRME, k                                    # test krokileri (i03–i05) okunmaz
    d = json.loads(KARO.read_text(encoding="utf-8"))[k]
    return kutulari_suz(d["tespitler"], uzun / max(d["boyut"]))


def kutu_payi(w, kutular: list) -> float:
    if not kutular:
        return 0.0
    p = _noktalar(w)
    K = np.asarray(kutular, float)
    ic = ((p[:, None, 0] >= K[None, :, 0]) & (p[:, None, 0] <= K[None, :, 2]) &
          (p[:, None, 1] >= K[None, :, 1]) & (p[:, None, 1] <= K[None, :, 3])).any(1)
    return float(ic.mean())


def yazi_bastir(isk: Iskelet, kutular: list, esik: float) -> tuple[Iskelet, list]:
    kalan, sil = [], []
    for w in isk.duvarlar:
        (sil.append(w.id) if kutu_payi(w, kutular) > esik else kalan.append(w))
    return Iskelet(isk.kroki, kalan, isk.acikliklar, isk.kolonlar), sil


def _aci(w):
    return math.degrees(math.atan2(w.b[1] - w.a[1], w.b[0] - w.a[0])) % 180


def _af(x, y):
    d = abs(x - y) % 180
    return min(d, 180 - d)


def _eksenden(w):
    a = _aci(w)
    return min(_af(a, 0.0), _af(a, 90.0))


def _uzaklik(p, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L2 = float(d @ d)
    t = np.zeros(len(p)) if L2 == 0 else np.clip(((p - a) @ d) / L2, 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * d), axis=1)


def cizgi_koyulugu(koy: np.ndarray, w, h: float) -> float:
    """Parça boyunca ortalama; her noktada ±0,25 h dik bantta en koyu değer."""
    p = _noktalar(w)
    L = math.dist(w.a, w.b)
    if L < 1:
        return 0.0
    n = np.array([-(w.b[1] - w.a[1]) / L, (w.b[0] - w.a[0]) / L])
    r = math.ceil(0.25 * h)
    ss = np.arange(-r, r + 1, dtype=float)
    px = (p[:, 0:1] + n[0] * ss[None, :]).astype(np.float32)
    py = (p[:, 1:2] + n[1] * ss[None, :]).astype(np.float32)
    v = cv2.remap(koy.astype(np.float32), px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return float(v.max(1).mean())


def artik_duvari(w, dogru: Iskelet, h: float):
    """Parçanın üstünde durduğu doğru duvarın kimliği ("duvar artığı" kuralı), yoksa None."""
    p = _noktalar(w)
    for d in dogru.duvarlar:
        if _af(_aci(w), _aci(d)) <= ARTIK_ACI and (_uzaklik(p, d.a, d.b) <= ARTIK_H * h).mean() > ARTIK_PAY:
            return d.id
    return None


def alt_tur(w, dogru: Iskelet, bulunan: list, kutular: list, koy: np.ndarray, ref_koy: float, h: float) -> str:
    """Etikette nedeni olmayan ("diğer") sahte duvarın alt türü; §8'deki sırayla ilk uyan."""
    if artik_duvari(w, dogru, h) is not None:
        return "duvar_artigi"
    if kutu_payi(w, kutular) > YAZI_PAY:
        return "yazi"
    boy = math.dist(w.a, w.b)
    egik = _eksenden(w) > EGIK
    if egik and boy <= TARAMA_BOY_H * h:
        m = np.mean([w.a, w.b], 0)
        komsu = sum(1 for v in bulunan if v.id != w.id and _af(_aci(v), _aci(w)) <= TARAMA_ACI and
                    math.dist(m, np.mean([v.a, v.b], 0)) <= TARAMA_KOMSU_H * h)
        if komsu >= TARAMA_EN_AZ:
            return "tarama"
    if egik and boy <= KAPI_BOY_H * h:
        uclar = [q for d in dogru.duvarlar for q in (d.a, d.b)]
        if any(math.dist(r, q) <= KAPI_UC_H * h for r in (w.a, w.b) for q in uclar):
            return "kapi_yayi"
    if _eksenden(w) <= IZGARA_ACI and boy >= IZGARA_BOY_H * h and ref_koy > 0 and \
            cizgi_koyulugu(koy, w, h) < IZGARA_ORAN * ref_koy:
        return "izgara_soluk"
    return "diger"


# ---------------------------------------------------------------- ölçüm

SURUMLER = ("v4", "v4_yazi70", "v4_yazi50")
ESIKLER = {"v4": None, "v4_yazi70": ESIK_ANA, "v4_yazi50": ESIK_IKINCIL}


def olc_kroki(k: str, h: float, ayar0: dict) -> dict:
    from deneyler.asama1_seg.a4.gelistirme_etiket import _dosyalar, _goruntu, olasilik
    from deneyler.asama1_seg.a4.gelistirme_olc import _etiket, _neden_grubu, bulunan_iskelet, dogru_kur, yoksay_suz
    from deneyler.asama1_seg.a4.kroki_h import koyuluk
    from deneyler.asama1_seg.a4.olc import duvar_olc, yp_nedeni
    e = _etiket(k)
    dogru, yoksay, et = dogru_kur(e, h, False)
    kutular = yazi_kutulari(k, max(e["boyut"]))
    koy = koyuluk(_goruntu(_dosyalar()[k]))
    isk0 = bulunan_iskelet(olasilik(k, "unet24_v4")["p_d"], h, ayar0)
    out = {}
    for s in SURUMLER:
        isk, sil = (isk0, []) if ESIKLER[s] is None else yazi_bastir(isk0, kutular, ESIKLER[s])
        isk, _ = yoksay_suz(isk, yoksay, h)
        r = duvar_olc(isk, dogru, h, (e["boyut"][1], e["boyut"][0]), et)
        eslesen_b = set(r["eslesme"].values())
        tur = {}
        if s == "v4":
            ref = [cizgi_koyulugu(koy, w, h) for w in isk.duvarlar if w.id in eslesen_b]
            ref_koy = float(np.median(ref)) if ref else 0.0
            for w in isk.duvarlar:
                if w.id in eslesen_b:
                    continue
                n = _neden_grubu(yp_nedeni(w, et, h))
                tur[w.id] = alt_tur(w, dogru, isk.duvarlar, kutular, koy, ref_koy, h) if n in ("diger", "yazi") else n
        out[s] = {"duvar": r["duvar"], "eslesen_dogru": sorted(r["eslesme"]), "eslesen_bulunan": sorted(eslesen_b),
                  "silinen_parca": sil, "yp_tur": tur, "kutu": len(kutular)}
    v4 = out["v4"]
    for s in SURUMLER[1:]:
        o = out[s]
        sahte = {}
        for i in o["silinen_parca"]:
            t = v4["yp_tur"].get(i, "yok_sayilan" if i not in v4["eslesen_bulunan"] else None)
            if t is not None:
                sahte[t] = sahte.get(t, 0) + 1
        o["silinen_sahte_tur"] = sahte
        o["silinen_gercek"] = len(set(v4["eslesen_dogru"]) - set(o["eslesen_dogru"]))
        o["silinen_eslesen_parca"] = sum(i in v4["eslesen_bulunan"] for i in o["silinen_parca"])
    # duvar artığı: "kopya" (o doğru duvar başka parçayla eşleşmiş) / "yarim" (o doğru duvar hiç eşleşmemiş)
    isk_v4 = {w.id: w for w in isk0.duvarlar}
    ka = {"kopya": 0, "yarim": 0}
    for i, t in v4["yp_tur"].items():
        if t == "duvar_artigi":
            ka["kopya" if artik_duvari(isk_v4[i], dogru, h) in set(v4["eslesen_dogru"]) else "yarim"] += 1
    v4["artik_ayrim"] = ka
    v4["yp_alt_tur_sayim"] = {t: sum(1 for x in v4["yp_tur"].values() if x == t)
                              for t in sorted(set(v4["yp_tur"].values()))}
    return out


def calistir() -> dict:
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.gelistirme_etiket import H_ORAN, UZUN
    from deneyler.asama1_seg.a4.gelistirme_olc import birini_disarida_birak
    ayar0 = ayar_oku()
    kh = json.loads((KOK / "sonuclar" / "a4_kroki_h.json").read_text(encoding="utf-8"))["krokiler"]
    hs = {"kroki_h": {k: kh[k]["h"] for k in GELISTIRME}, "sabit_h": {k: H_ORAN * UZUN for k in GELISTIRME}}
    out = {"esikler": {"ana": ESIK_ANA, "ikincil": ESIK_IKINCIL}, "sonuc": {}, "ozet": {}}
    for hm, H in hs.items():
        S = {k: olc_kroki(k, H[k], ayar0) for k in GELISTIRME}
        out["sonuc"][hm] = S
        oz = {}
        for s in SURUMLER:
            R = [S[k][s] for k in GELISTIRME]
            E, B, D = (sum(x["duvar"][a] for x in R) for a in ("eslesen", "bulunan", "dogru"))
            P, Rr = E / B, E / D
            fark = [S[k][s]["duvar"]["f1"] - S[k]["v4"]["duvar"]["f1"] for k in GELISTIRME]
            o = {"f1_ort": round(float(np.mean([x["duvar"]["f1"] for x in R])), 3),
                 "f1_toplam": round(2 * P * Rr / (P + Rr), 3), "kesinlik": round(P, 3), "duyarlilik": round(Rr, 3)}
            if s != "v4":
                st = {}
                for x in R:
                    for t, c in x["silinen_sahte_tur"].items():
                        st[t] = st.get(t, 0) + c
                o.update({"silinen_sahte_tur": st, "silinen_gercek": sum(x["silinen_gercek"] for x in R),
                          "iyilesen": sum(f > 0.0005 for f in fark), "kotulesen": sum(f < -0.0005 for f in fark),
                          "bdb": {kk: round(v, 3) if isinstance(v, float) else v
                                  for kk, v in birini_disarida_birak(fark).items()}})
            else:
                tt = {}
                for x in R:
                    for t, c in x["yp_alt_tur_sayim"].items():
                        tt[t] = tt.get(t, 0) + c
                o["yp_alt_tur"] = tt
                o["artik_ayrim"] = {t: sum(x["artik_ayrim"][t] for x in R) for t in ("kopya", "yarim")}
            oz[s] = o
        out["ozet"][hm] = oz
        print(hm, json.dumps(oz, ensure_ascii=False), flush=True)
    SONUC.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    calistir()
