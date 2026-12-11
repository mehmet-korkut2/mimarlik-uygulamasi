"""Kroki başına h: duvar kalınlığından (kullanıcı kararı 2026-12-11).

Üreticide h duvar kalınlığı değil, yazı (karakter) yüksekliğidir; duvar kalınlığı onun bir oranıdır (tek çizgi:
kalem 0,08–0,22 h, kalın kalemde ×1,4–2,4; çift / taralı: çizgiler arası 0,3–1,1 h). Bu yüzden:
1. Duvar kalınlığı T, etiketteki duvar orta çizgisine dik koyuluk profilinden ölçülür (`duvar_kalinligi`): duvarın
   orta %60'ında her 3 px'te bir kesit, kesitlerin ORTANCASI (yazı, tik gibi yerel şeyleri bastırır), yarı
   yükseklikte genişlik. Tek çizgide merkeze en yakın tepe; çift çizgide iki yandaki tepelerin dış kenarları
   (merkez dolu ise merkezi içeren bölge).
2. Kroki kalınlığı = duvarların T ortancası.
3. Oran r = T / h, AYNI yöntemle sentetik `gercekci` DOĞRULAMA görüntülerinde (uzun kenar 2048) ölçülür, üslup
   başına (tek / çift+taralı) ortanca. h_kroki = T_kroki / r. Yöntemin hatası sentetik TEST görüntülerinde ölçülür.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.kroki_h
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np

ZEMIN = 51            # px: zemin kestirimi (gri kapama; bundan ince koyu yapılar silinir)
PENCERE = 40          # px (uzun kenar 2048): kesit yarı genişliği
ADIM = 3.0
EN_KISA = 40.0
ORTA = (0.2, 0.8)
KOK = Path(__file__).resolve().parents[1]
REPO = KOK.parents[1]
SONUC = KOK / "sonuclar" / "a4_kroki_h.json"
UZUN = 2048


def koyuluk(g: np.ndarray) -> np.ndarray:
    gri = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY) if g.ndim == 3 else g
    zemin = cv2.morphologyEx(gri, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (ZEMIN, ZEMIN)))
    return np.clip(zemin.astype(np.float32) - gri.astype(np.float32), 0, 255)


def _profil(d, a, b, W=PENCERE):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    if L < EN_KISA:
        return None
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    ts = np.arange(ORTA[0] * L, ORTA[1] * L, ADIM)
    ss = np.arange(-W, W + 1, dtype=float)
    px = a[0] + u[0] * ts[:, None] + n[0] * ss[None, :]
    py = a[1] + u[1] * ts[:, None] + n[1] * ss[None, :]
    k = cv2.remap(d, px.astype(np.float32), py.astype(np.float32), cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return np.median(k, axis=0)


def _bolgeler(ust):
    out, s = [], None
    for i, v in enumerate(ust):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i - 1))
            s = None
    if s is not None:
        out.append((s, len(ust) - 1))
    return out


def _sol(p, s, yari):
    if s == 0:
        return 0.0
    return s - 1 + (yari - p[s - 1]) / max(p[s] - p[s - 1], 1e-6)


def _sag(p, e, yari):
    if e == len(p) - 1:
        return float(e)
    return e + (p[e] - yari) / max(p[e] - p[e + 1], 1e-6)


def duvar_kalinligi(d: np.ndarray, a, b, cift: bool, W: int = PENCERE) -> float | None:
    p = _profil(d, a, b, W)
    if p is None or p.max() < 10:
        return None
    yari = 0.5 * float(p.max())
    bol = _bolgeler(p >= yari)
    m = W
    icinde = [r for r in bol if r[0] <= m <= r[1]]
    if not cift:
        r = icinde[0] if icinde else min(bol, key=lambda r: min(abs(r[0] - m), abs(r[1] - m)))
        return _sag(p, r[1], yari) - _sol(p, r[0], yari)
    if icinde:
        r = icinde[0]
        return _sag(p, r[1], yari) - _sol(p, r[0], yari)
    sol = [r for r in bol if r[1] < m]
    sag = [r for r in bol if r[0] > m]
    if not sol or not sag:
        return None
    return _sag(p, sag[0][1], yari) - _sol(p, sol[-1][0], yari)


def kroki_kalinligi(g: np.ndarray, duvarlar: list, cift: bool) -> tuple[float | None, int]:
    d = koyuluk(g)
    ts = [t for w in duvarlar if (t := duvar_kalinligi(d, w["a"], w["b"], cift)) is not None]
    return (float(np.median(ts)) if ts else None), len(ts)


def duvar_kalinliklari(g: np.ndarray, duvarlar: list, cift: bool) -> list[float | None]:
    """Duvar başına kalınlık (px); ölçülemeyen duvar None."""
    d = koyuluk(g)
    return [duvar_kalinligi(d, w["a"], w["b"], cift) for w in duvarlar]


def etikete_kalinlik_ekle(e: dict, g: np.ndarray, cift: bool) -> dict:
    """Etiketin kopyası: her duvara `kalinlik_px` (2 basamak, ölçülemezse None) ve `kalinlik_uslup`."""
    y = json.loads(json.dumps(e))
    for w, t in zip(y["duvarlar"], duvar_kalinliklari(g, y["duvarlar"], cift)):
        w["kalinlik_px"] = None if t is None else round(float(t), 2)
    y["kalinlik_uslup"] = "cift" if cift else "tek"
    return y


def gelistirme_etiketlerine_ekle() -> dict:
    """Altı geliştirme etiketine duvar başına kalınlık (RAPOR_A4 §19). İnce ayar yeniden yapılmaz."""
    from deneyler.asama1_seg.a4 import gelistirme_etiket as ge
    oz = {}
    for k, f in ge._dosyalar().items():
        yol = KOK / "gelistirme_etiket_v1" / f"{k}.json"
        e = etikete_kalinlik_ekle(json.loads(yol.read_text(encoding="utf-8")), ge._goruntu(f), CIFT_KROKI[k])
        yol.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")
        ts = [w["kalinlik_px"] for w in e["duvarlar"] if w["kalinlik_px"] is not None]
        oz[k] = {"duvar": len(e["duvarlar"]), "olculen": len(ts),
                 "p10_ortanca_p90": [round(float(x), 1) for x in np.percentile(ts, [10, 50, 90])] if ts else None}
    print(json.dumps(oz, ensure_ascii=False))
    return oz


# ---------------------------------------------------------------- sentetik kalibrasyon ve gerçek krokiler

CIFT_KROKI = {"i01": False, "i02": False, "i06": True, "i07": True, "i08": True, "i09": False}


def _sentetik(kume: str, n: int):
    import csv
    d = REPO / "dataset" / "seviye_gercekci"
    ids = [r["id"] for r in csv.DictReader(open(d / "bolunme.csv", encoding="utf-8")) if r["kume"] == kume][:n]
    for i in ids:
        e = json.loads((d / "annotations" / f"{i}.json").read_text(encoding="utf-8"))
        g = cv2.imdecode(np.fromfile(str(next((d / "images").glob(f"{i}.*"))), np.uint8), cv2.IMREAD_COLOR)
        k = UZUN / max(g.shape[:2])
        g = cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
        ws = [{"a": (w["a"][0] * k, w["a"][1] * k), "b": (w["b"][0] * k, w["b"][1] * k)}
              for w in e["duvarlar"] if w.get("cizgi", "tek") != "yok"]
        stil = e["duvarlar"][0].get("cizgi", "tek") if e["duvarlar"] else "tek"
        yield i, g, ws, stil != "tek", float(e["h"]) * k


def kalibre(n_dog: int = 150, n_test: int = 150) -> dict:
    oran = {False: [], True: []}
    for _, g, ws, cift, h in _sentetik("dogrulama", n_dog):
        t, _ = kroki_kalinligi(g, ws, cift)
        if t:
            oran[cift].append(t / h)
    r = {c: float(np.median(v)) for c, v in oran.items()}
    hata = {False: [], True: []}
    for _, g, ws, cift, h in _sentetik("test", n_test):
        t, _ = kroki_kalinligi(g, ws, cift)
        if t:
            hata[cift].append((t / r[cift]) / h)
    ozet = {}
    for c, ad in ((False, "tek"), (True, "cift")):
        v = np.array(hata[c])
        ozet[ad] = {"oran_T_h": round(r[c], 4), "oran_iqr": [round(float(x), 4) for x in
                                                           np.percentile(oran[c], [25, 75])],
                    "n_dogrulama": len(oran[c]), "n_test": len(v),
                    "test_tahmin_gercek_ortanca": round(float(np.median(v)), 3),
                    "test_tahmin_gercek_p10_p90": [round(float(x), 3) for x in np.percentile(v, [10, 90])],
                    "test_2kat_icinde": round(float(np.mean((v >= 0.5) & (v <= 2.0))), 3),
                    "test_1_5kat_icinde": round(float(np.mean((v >= 1 / 1.5) & (v <= 1.5))), 3)}
    return ozet


def kroki_h_hesapla() -> dict:
    from deneyler.asama1_seg.a4 import gelistirme_etiket as ge
    kal = kalibre()
    out = {"kalibrasyon": kal, "sabit_h": round(ge.H_ORAN * UZUN, 2), "krokiler": {}}
    for k, f in ge._dosyalar().items():
        e = json.loads((KOK / "gelistirme_etiket_v1" / f"{k}.json").read_text(encoding="utf-8"))
        cift = CIFT_KROKI[k]
        t, n = kroki_kalinligi(ge._goruntu(f), e["duvarlar"], cift)
        r = kal["cift" if cift else "tek"]["oran_T_h"]
        out["krokiler"][k] = {"uslup": "cift" if cift else "tek", "T_px": round(t, 2), "olculen_duvar": n,
                              "h": round(t / r, 2)}
    SONUC.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(kroki_h_hesapla(), ensure_ascii=False, indent=1))
