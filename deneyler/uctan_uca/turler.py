"""K0 işlem türleri ve karşı-olgusal kazanç (RAPOR 1.5 A–B; kurallar sonuçlardan önce yazıldı).

Sahte duvar nedeni (ilk tutan): gercek_parca, cizgisiz_sinir, olcu_cizgisi, kapi_sembolu, yazi, diger.
Eksik duvar nedeni: birlesik, bolunmus, kacan. Geometri 2048 çerçevesinde, h = A5'in sabit h'si.
"""

import math

import numpy as np

from mimarlik.faz3.iskelet import Duvar, Iskelet

NOKTA = 21
ACI = 10.0
ESIK = 0.5
KAPI_KAT = 1.5
YAZI_PAY = 0.5
SAHTE_NEDENLERI = ("gercek_parca", "cizgisiz_sinir", "olcu_cizgisi", "kapi_sembolu", "yazi", "diger")
EKSIK_NEDENLERI = ("birlesik", "bolunmus", "kacan")


def _uclar(f):
    return (f.a, f.b) if isinstance(f, Duvar) else f


def _noktalar(f) -> np.ndarray:
    a, b = map(np.asarray, _uclar(f))
    return a + np.linspace(0, 1, NOKTA)[:, None] * (b - a)


def _aci_farki(f, g) -> float:
    (a, b), (c, d) = _uclar(f), _uclar(g)
    t1 = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180
    t2 = math.degrees(math.atan2(d[1] - c[1], d[0] - c[0])) % 180
    x = abs(t1 - t2)
    return min(x, 180 - x)


def _uzaklik(p: np.ndarray, g) -> np.ndarray:
    a, b = map(np.asarray, _uclar(g))
    v = b - a
    t = np.clip(((p - a) @ v) / max(float(v @ v), 1e-9), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * v), axis=1)


def ortu(f, g, h: float, kat: float = 1.0, aci: bool = True) -> float:
    """f'nin boyunca NOKTA noktadan g parçasına ≤ kat·h olanların oranı (aci: açı farkı ≤ ACI şartı)."""
    if aci and _aci_farki(f, g) > ACI:
        return 0.0
    return float(np.mean(_uzaklik(_noktalar(f), g) <= kat * h))


def _kutuda(f, kutular, pay: float) -> float:
    p = _noktalar(f)
    ic = np.zeros(len(p), bool)
    for x0, y0, x1, y1 in kutular:
        ic |= (p[:, 0] >= x0 - pay) & (p[:, 0] <= x1 + pay) & (p[:, 1] >= y0 - pay) & (p[:, 1] <= y1 + pay)
    return float(np.mean(ic))


def sahte_nedeni(f: Duvar, dogru: Iskelet, olcu_cizgileri: list, kutular: list, h: float) -> str:
    cizgili = [w for w in dogru.duvarlar if w.cizgi != "yok"]
    if any(ortu(f, w, h) >= ESIK for w in cizgili):
        return "gercek_parca"
    if any(ortu(f, w, h) >= ESIK for w in dogru.duvarlar if w.cizgi == "yok"):
        return "cizgisiz_sinir"
    if any(ortu(f, g, h) >= ESIK for g in olcu_cizgileri):
        return "olcu_cizgisi"
    if any(ortu(f, (a.a, a.b), h, KAPI_KAT, aci=False) >= ESIK for a in dogru.acikliklar):
        return "kapi_sembolu"
    if _kutuda(f, kutular, YAZI_PAY * h) >= ESIK:
        return "yazi"
    return "diger"


def _ortulen(w: Duvar, f: Duvar, h: float) -> np.ndarray:
    """w'nin noktalarından f'ye ≤ h olanlar (açı şartıyla)."""
    if _aci_farki(w, f) > ACI:
        return np.zeros(NOKTA, bool)
    return _uzaklik(_noktalar(w), f) <= h


ORTEN = 0.2


def ortenler(w: Duvar, bulunan: Iskelet, h: float) -> dict[str, np.ndarray]:
    """w'yi tek başına ≥ ORTEN oranında örten bulunan çizgili duvarlar → örttükleri noktalar."""
    out = {}
    for f in bulunan.duvarlar:
        if f.cizgi != "yok":
            m = _ortulen(w, f, h)
            if m.mean() >= ORTEN:
                out[f.id] = m
    return out


def eksik_nedeni(w: Duvar, bulunan: Iskelet, es: dict, h: float) -> str:
    """es: {doğru id: bulunan id}. w eşleşmemiş doğru çizgili duvar."""
    eslesmis = {b: d for d, b in es.items()}
    o = ortenler(w, bulunan, h)
    if not o or np.logical_or.reduce(list(o.values())).mean() < ESIK:
        return "kacan"
    return "birlesik" if any(eslesmis.get(b, w.id) != w.id for b in o) else "bolunmus"


def dagilim(isk: Iskelet, dogru: Iskelet, es: dict, kayit: list, olcu_cizgileri: list, kutular: list,
            h: float) -> dict:
    """K0 işlemleri neden × (sil / ekle / soru). Toplam = sahte + eksik + Aşama 2 sorusu (K0 toplamı)."""
    eb = set(es.values())
    sahte = {w.id: sahte_nedeni(w, dogru, olcu_cizgileri, kutular, h)
             for w in isk.duvarlar if w.cizgi != "yok" and w.id not in eb}
    eksik = {w.id: eksik_nedeni(w, isk, es, h) for w in dogru.duvarlar if w.cizgi != "yok" and w.id not in es}
    tablo = {n: {"sil": 0, "ekle": 0, "soru": 0}
             for n in SAHTE_NEDENLERI + EKSIK_NEDENLERI + ("gercek_duvar", "sayi")}
    for n in sahte.values():
        tablo[n]["sil"] += 1
    for n in eksik.values():
        tablo[n]["ekle"] += 1
    for q, _ in kayit:
        n = (sahte.get(q.hedef, "gercek_duvar")) if q.tur in ("aci", "boy") else "sayi"
        tablo[n]["soru"] += 1
    return {"sahte": sahte, "eksik": eksik, "tablo": tablo,
            "toplam": sum(v for r in tablo.values() for v in r.values())}


def kf_iskeletleri(isk: Iskelet, dogru: Iskelet, es: dict, g: dict, h: float) -> dict[str, Iskelet]:
    """Karşı-olgusal K0 iskeletleri (odasız; çağıran odaları yeniden bulur). RAPOR 1.5 B."""
    def yap(sil: set, ekle: list) -> Iskelet:
        ws = [w for w in isk.duvarlar if w.id not in sil] + [Duvar(f"d_{w.id}", w.a, w.b, "tek") for w in ekle]
        return Iskelet(isk.kroki, ws, [a for a in isk.acikliklar if a.duvar not in sil], isk.kolonlar, [])
    out = {}
    for c in SAHTE_NEDENLERI:
        ids = {i for i, n in g["sahte"].items() if n == c}
        if ids:
            out[f"sil_{c}"] = yap(ids, [])
    S = [dogru.duvar(i) for i, n in g["eksik"].items() if n in ("bolunmus", "birlesik")]
    if S:
        orten = {b for w in S for b in ortenler(w, isk, h)}
        ters = {b: d for d, b in es.items()}
        s_ids = {w.id for w in S}
        ekle = S + [dogru.duvar(ters[b]) for b in sorted(orten) if b in ters and ters[b] not in s_ids]
        out["bol_birles"] = yap(orten, ekle)
    K = [dogru.duvar(i) for i, n in g["eksik"].items() if n == "kacan"]
    if K:
        out["kacan_ekle"] = yap(set(), K)
    return out
