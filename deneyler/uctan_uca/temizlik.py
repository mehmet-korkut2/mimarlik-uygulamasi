"""Kural tabanlı temizlik (kullanıcı kararı 5, RAPOR 6): Aşama 1 son işlemi, veri gerekmez.

5a `olcu_cizgileri`: ölçü çizgisi = yanında sayı VE bir duvara paralel, ondan belli uzaklıkta VE (ucunda tik/ok YA DA
   hiçbir uzun duvara bağlanmıyor). Yalnız "sayı var" diye silinmez (mimar: sayılar duvarın üstüne de yazılıyor).
5b `zarf`: maskenin en büyük kapalı dış zarfı; zarfın dışında kalan ve zarfa paralel çizgi ölçü (silinir); dışarıda
   kapalı şekil oluşturan çizgiler (cumba, balkon, bahçe duvarı) sorulur.
5c `kesikli`: kesikli çizgi otomatik karar verilmez, "duvar mı?" diye sorulur.
5d `kapi_pencere`: boşlukta yay → kapı (yakındaki sayı 80–120 değilse soru; mimar B-3); ince paralel çizgiler →
   pencere; değilse soru. `x_isaretli`: X ile çizilmiş çizgi duvar değil (mimar A-5); emin değilse soru.

Mürekkep: gri görüntüde uyarlamalı eşik. Eşikler YALNIZ sentetik doğrulamada seçilir (`temizlik.json`).
"""

import math

import cv2
import numpy as np

from mimarlik.faz3.iskelet import Iskelet

ACI = 10.0
EN_KISA_H = 1.0
PARALEL_EN_AZ_H = 0.5
ORTU = 0.5
BAG_H = 0.8                      # uç birleşme payı (A5 DUGUM_PAYI)
TIK_YARI_H, TIK_KAPSAMA = 0.4, 0.7
DIS_ORAN = 0.9                   # 5b: noktaların ≥ %90'ı zarfın dışında
KAPALI_ALAN_H2 = 4.0
KESIK_EN_KISA_H = 3.0
KAPI_GENISLIK = (80, 120)        # mimar B-3
SAYI_YAKIN_H = 2.0
PENCERE_KAPSAMA, PENCERE_CIZGI = 0.7, 2
X_ADIM_H, X_KOL_H, X_EMIN, X_SOR = 0.5, 0.9, 0.8, 0.6


# ---------------------------------------------------------------- yardımcılar

def murekkep(gri: np.ndarray, h: float) -> np.ndarray:
    blok = int(2 * h) | 1
    return (cv2.adaptiveThreshold(gri, 1, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, blok, 15)).astype(np.uint8)


def _deger(ink, x, y) -> bool:
    xi, yi = int(round(x)), int(round(y))
    return 0 <= yi < ink.shape[0] and 0 <= xi < ink.shape[1] and bool(ink[yi, xi])


def _kapsama(ink, p, q, yari: float = 0.0) -> np.ndarray:
    """p→q boyunca her piksel adımında mürekkep var mı (dik ± yari içinde)."""
    L = max(1.0, math.dist(p, q))
    n = int(L) + 1
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    v = (-u[1], u[0])
    offs = [0.0] if yari <= 0 else list(np.arange(-yari, yari + 1e-9, 1.0))
    out = np.zeros(n, bool)
    for i in range(n):
        x, y = p[0] + u[0] * i, p[1] + u[1] * i
        out[i] = any(_deger(ink, x + v[0] * o, y + v[1] * o) for o in offs)
    return out


def _aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def _af(x, y):
    d = abs(x - y) % 180
    return min(d, 180 - d)


def _dik(p, a, b):
    L = math.dist(a, b)
    return abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L


def _t(p, a, b):
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    return ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2


def _govdeye(p, w, tol) -> bool:
    t = _t(p, w.a, w.b)
    return -0.02 <= t <= 1.02 and _dik(p, w.a, w.b) <= tol


def _rot(u, derece):
    c, s = math.cos(math.radians(derece)), math.sin(math.radians(derece))
    return (u[0] * c - u[1] * s, u[0] * s + u[1] * c)


# ---------------------------------------------------------------- 5a ölçü çizgisi

def _tik_ya_da_ok(ink, uc, u, h) -> bool:
    """Uçta 45° tik (uç ortalı çapraz) ya da ok (uçtan geriye ±30° iki kol)."""
    for d in (45, -45):
        r = _rot(u, d)
        a = (uc[0] - r[0] * TIK_YARI_H * h, uc[1] - r[1] * TIK_YARI_H * h)
        b = (uc[0] + r[0] * TIK_YARI_H * h, uc[1] + r[1] * TIK_YARI_H * h)
        k = _kapsama(ink, a, b)
        orta = len(k) // 2
        dis = np.concatenate([k[:max(1, orta - int(0.12 * h))], k[orta + int(0.12 * h):]])
        if dis.size and dis.mean() >= TIK_KAPSAMA:
            return True
    kollar = []
    for d in (150, -150):
        r = _rot(u, d)
        a = (uc[0] + r[0] * 0.15 * h, uc[1] + r[1] * 0.15 * h)
        b = (uc[0] + r[0] * 0.6 * h, uc[1] + r[1] * 0.6 * h)
        kollar.append(_kapsama(ink, a, b).mean() >= TIK_KAPSAMA)
    return all(kollar)


def olcu_cizgileri(isk: Iskelet, kutular: list, ink: np.ndarray, h: float, P: dict) -> list[str]:
    ws = [w for w in isk.duvarlar if w.cizgi != "yok" and w.boy_px >= EN_KISA_H * h]
    out = []
    for w in ws:
        sayi = any(_dik(((k[0] + k[2]) / 2, (k[1] + k[3]) / 2), w.a, w.b) <= P["S"] * h and
                   -0.1 <= _t(((k[0] + k[2]) / 2, (k[1] + k[3]) / 2), w.a, w.b) <= 1.1 for k in kutular)
        if not sayi:
            continue
        paralel = False
        for v in ws:
            if v.id == w.id or v.boy_px < 2 * h or _af(v.aci, w.aci) > ACI:
                continue
            m = ((v.a[0] + v.b[0]) / 2, (v.a[1] + v.b[1]) / 2)
            if not PARALEL_EN_AZ_H * h <= _dik(m, w.a, w.b) <= P["D"] * h:
                continue
            ts = sorted((_t(v.a, w.a, w.b), _t(v.b, w.a, w.b)))
            if min(1.0, ts[1]) - max(0.0, ts[0]) >= ORTU:
                paralel = True
                break
        if not paralel:
            continue
        L = w.boy_px
        u = ((w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L)
        tik = _tik_ya_da_ok(ink, w.a, u, h) or _tik_ya_da_ok(ink, w.b, (-u[0], -u[1]), h)
        bagli = any(v.id != w.id and v.boy_px >= P["K"] * h and
                    any(min(math.dist(p, v.a), math.dist(p, v.b)) <= BAG_H * h or _govdeye(p, v, BAG_H * h)
                        for p in (w.a, w.b)) for v in ws)
        if tik or not bagli:
            out.append(w.id)
    return out


# ---------------------------------------------------------------- 5b dış zarf

def _ornekler(w, n=21):
    a, b = np.asarray(w.a, float), np.asarray(w.b, float)
    return a + np.linspace(0, 1, n)[:, None] * (b - a)


def zarf(isk: Iskelet, m: np.ndarray, h: float, P: dict) -> tuple[list[str], list[str]]:
    """→ (silinecek ölçü çizgileri, sorulacak dış kapalı şekil duvarları). v2 (RAPOR 6.1): maskeye açıklık adaylarının
    dolguları (aynı hatta karşılıklı serbest uçlar arası 1–15 h; `asama1.aciklik_adaylari`) eklenir, yoksa dış duvardaki
    kapı / pencere boşlukları zarfı açık bırakır."""
    from deneyler.uctan_uca.asama1 import aciklik_adaylari
    k = max(3, int(round(h)) | 1)
    taban = (m > 0).astype(np.uint8)
    A = aciklik_adaylari(Iskelet(isk.kroki, list(isk.duvarlar)), h)
    dolgu = {a.duvar for a in A.acikliklar}
    for w in A.duvarlar:
        if w.id in dolgu:
            cv2.line(taban, tuple(map(int, w.a)), tuple(map(int, w.b)), 1, max(2, int(0.3 * h)))
    kap = cv2.morphologyEx(taban, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    cs, hi = cv2.findContours(kap, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return [], []
    dis = [i for i in range(len(cs)) if hi[0][i][3] < 0]
    en = max(dis, key=lambda i: cv2.contourArea(cs[i]))
    env = np.zeros(m.shape, np.uint8)
    cv2.drawContours(env, cs, en, 1, -1)
    d = int(round(P["M"] * h))
    env_g = cv2.dilate(env, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1))) if d > 0 else env
    kenar = cv2.approxPolyDP(cs[en], 0.5 * h, True)[:, 0, :].astype(float)
    kenarlar = [(tuple(kenar[i]), tuple(kenar[(i + 1) % len(kenar)])) for i in range(len(kenar))]
    kapali = np.zeros(m.shape, np.uint8)                            # zarf dışında delikli (kapalı) şekillerin sınırı
    for i in dis:
        if i == en or cv2.contourArea(cs[i]) < KAPALI_ALAN_H2 * h * h:
            continue
        if hi[0][i][2] >= 0:                                        # iç deliği var
            cv2.drawContours(kapali, cs, i, 1, max(1, int(h)))
    sil, sor = [], []
    for w in isk.duvarlar:
        if w.cizgi == "yok":
            continue
        P_ = np.round(_ornekler(w)).astype(int)
        P_[:, 0] = P_[:, 0].clip(0, m.shape[1] - 1)
        P_[:, 1] = P_[:, 1].clip(0, m.shape[0] - 1)
        if np.mean(env_g[P_[:, 1], P_[:, 0]] == 0) < DIS_ORAN:
            continue
        if np.mean(kapali[P_[:, 1], P_[:, 0]] > 0) >= 0.5:
            sor.append(w.id)
            continue
        mid = ((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)
        e = min(kenarlar, key=lambda ab: _parca_uzakligi(mid, *ab))
        if math.dist(*e) > 0 and _af(_aci(*e), w.aci) <= ACI:
            sil.append(w.id)
    return sil, sor


def _parca_uzakligi(p, a, b):
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    if L2 == 0:
        return math.dist(p, a)
    t = max(0.0, min(1.0, _t(p, a, b)))
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))


# ---------------------------------------------------------------- 5c kesikli

def kesikli(isk: Iskelet, ink: np.ndarray, h: float, P: dict) -> list[str]:
    out = []
    for w in isk.duvarlar:
        if w.cizgi == "yok" or w.boy_px < KESIK_EN_KISA_H * h:
            continue
        k = _kapsama(ink, w.a, w.b, yari=0.25 * h)
        kes = int(0.5 * h)
        k = k[kes:len(k) - kes]
        bosluk, n = 0, 0
        for x in list(k) + [True]:
            if not x:
                n += 1
            else:
                if n >= P["G"] * h:
                    bosluk += 1
                n = 0
        if bosluk >= P["N"]:
            out.append(w.id)
    return out


# ---------------------------------------------------------------- 5d kapı / pencere / X

def _yay(ink, mentese, uc, h) -> float:
    """Menteşeden yarıçap = boşluk boyu, boşluk yönünden ±90° süpürülen yaylarda en iyi mürekkep kapsaması."""
    r = math.dist(mentese, uc)
    a0 = math.atan2(uc[1] - mentese[1], uc[0] - mentese[0])
    en = 0.0
    for isaret in (1, -1):
        aa = a0 + isaret * np.linspace(math.radians(10), math.radians(80), 15)
        tol = max(1, int(0.15 * h))
        k = [any(_deger(ink, mentese[0] + (r + o) * math.cos(t), mentese[1] + (r + o) * math.sin(t))
                 for o in range(-tol, tol + 1)) for t in aa]
        en = max(en, float(np.mean(k)))
    return en


def _pencere(ink, a, b, h) -> bool:
    L = math.dist(a, b)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    v = (-u[1], u[0])
    p = (a[0] + u[0] * 0.15 * L, a[1] + u[1] * 0.15 * L)
    q = (a[0] + u[0] * 0.85 * L, a[1] + u[1] * 0.85 * L)
    dolu = []
    for o in range(-int(0.6 * h), int(0.6 * h) + 1):
        k = _kapsama(ink, (p[0] + v[0] * o, p[1] + v[1] * o), (q[0] + v[0] * o, q[1] + v[1] * o))
        dolu.append(k.mean() >= PENCERE_KAPSAMA)
    kume, onceki = 0, False
    for x in dolu:
        kume += x and not onceki
        onceki = x
    return kume >= PENCERE_CIZGI


def _sayi_cm(metin: str) -> float | None:
    from mimarlik.faz3.asama2.sayilar import ayristir
    s = ayristir(metin)
    if len(s) != 1:
        return None
    v, b = s[0]
    return v * 100 if b == "m" or (b is None and v < 5) else v


def kapi_pencere(a, b, ink: np.ndarray, h: float, P: dict, sayilar: list) -> str | None:
    """Boşluk (a, b) → "kapi" / "pencere" / None (sor). sayilar: [(metin, kutu)]."""
    if max(_yay(ink, a, b, h), _yay(ink, b, a, h)) >= P["C"]:
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        yakin = [(math.dist(m, ((k[0] + k[2]) / 2, (k[1] + k[3]) / 2)), t) for t, k in sayilar]
        yakin = [x for x in yakin if x[0] <= SAYI_YAKIN_H * h]
        if yakin:
            v = _sayi_cm(min(yakin)[1])
            if v is None or not KAPI_GENISLIK[0] <= v <= KAPI_GENISLIK[1]:
                return None
        return "kapi"
    if _pencere(ink, a, b, h):
        return "pencere"
    return None


def x_isaretli(isk: Iskelet, ink: np.ndarray, h: float) -> tuple[list[str], list[str]]:
    """Duvar gövdesinin ortasında (uçlardan ≥ 1 h) iki çapraz kol (±45°) → X. İki kol ≥ 0,8 → sil; ≥ 0,6 → sor."""
    sil, sor = [], []
    for w in isk.duvarlar:
        if w.cizgi == "yok" or w.boy_px < 3 * h:
            continue
        L = w.boy_px
        u = ((w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L)
        en = 0.0
        for s in np.arange(h, L - h + 1e-9, X_ADIM_H * h):
            c = (w.a[0] + u[0] * s, w.a[1] + u[1] * s)
            kol = []
            for d in (45, -45):
                r = _rot(u, d)
                k1 = _kapsama(ink, (c[0] + r[0] * 0.15 * h, c[1] + r[1] * 0.15 * h),
                              (c[0] + r[0] * X_KOL_H * h, c[1] + r[1] * X_KOL_H * h))
                k2 = _kapsama(ink, (c[0] - r[0] * 0.15 * h, c[1] - r[1] * 0.15 * h),
                              (c[0] - r[0] * X_KOL_H * h, c[1] - r[1] * X_KOL_H * h))
                kol.append(min(k1.mean(), k2.mean()))
            en = max(en, min(kol))
        if en >= X_EMIN:
            sil.append(w.id)
        elif en >= X_SOR:
            sor.append(w.id)
    return sil, sor
