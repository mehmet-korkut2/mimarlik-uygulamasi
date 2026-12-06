"""Kullanıcının iki tıkladığı nokta → mürekkebe oturmuş duvar (yöntem v2, ekranda duvar çizme).

Doğru iskelet aracındaki yöntemin (doğru iskelet aracı, koyuluk haritası) vektörel hâli: iki
ucun dik kayması (±2R, R = 1,5 h) birlikte aranır, boyunca ortalama koyuluğu en büyük düz çizgi seçilir (iki uç
ayrı yüzlere kilitlenmez). Sonra bütün dik profilde ikinci bir yüz aranır:
- ikinci tepe (ana tepenin ≥ YUZ_ORANI'ı, aralık [ENAZ_K, ENCOK_K·h]) → çift çizgi, orta çizgi iki yüzün ortası;
- ya da geniş koyu bant (≥ BANT·h) içinde iki yüz arasında çukur (taralı duvar) ya da ≥ DOLU·h dolu bant → çift;
- yoksa tek çizgi.
Uçlar boyuna tıklanan yerde kalır (köşe, komşu duvarla kesişimden: `uclari_kesistir`). Mürekkep yoksa (en koyu
kesit < OTURMA_ESIGI) tıklama olduğu gibi korunur ve `oturdu=False`.
"""

from dataclasses import dataclass

import cv2
import numpy as np

from mimarlik.faz3.iskelet import Duvar

OTURMA_ESIGI = 25.0      # koyuluk (0–255); kâğıt ~0, kurşun kalem ~40+, mürekkep ~80+
YUZ_ORANI = 0.5
ENAZ_K = 5.0             # px; daha yakın iki tepe tek kalın çizgidir
ENCOK_K = 2.0            # × h
BANT = 0.45              # × h; bu genişlikteki koyu bant yalnız içinde çukur varsa çift (kalın tek çizgide yok)
CUKUR = 0.85             # iç en düşük / zayıf yüz
DOLU = 1.0               # × h; çukursuz bu genişlikte bant: dolu boyalı duvar


@dataclass
class Oturma:
    a: tuple[float, float]
    b: tuple[float, float]
    cizgi: str                      # "tek" | "cift"
    kalinlik_px: float | None
    puan: float                     # oturmuş çizginin (çiftte zayıf yüzün) koyuluğu
    oturdu: bool


def _profil(harita, a, b, ofsetler, t0, t1, n=40):
    u = b - a
    nrm = np.array([-u[1], u[0]]) / np.linalg.norm(u)
    t = np.linspace(t0, t1, n)
    taban = a[None, :] + t[:, None] * u[None, :]                      # n × 2
    pts = taban[None, :, :] + ofsetler[:, None, None] * nrm[None, None, :]
    v = cv2.remap(harita, pts[..., 0].astype(np.float32), pts[..., 1].astype(np.float32), cv2.INTER_LINEAR,
                  borderValue=0)
    return v.mean(axis=1), nrm


def _agirlik_merkezi(p, of, i, yari=4):
    s = slice(max(0, i - yari), i + yari + 1)
    w = np.clip(p[s] - 0.5 * p[i], 0, None)
    return float((w * of[s]).sum() / w.sum()) if w.sum() > 0 else float(of[i])


def _tepeler(p, esik):
    return [i for i in range(1, len(p) - 1) if p[i] >= esik and p[i] >= p[i - 1] and p[i] > p[i + 1]]


def oturt(harita: np.ndarray, a, b, h: float) -> Oturma:
    harita = harita.astype(np.float32)
    a0, b0 = np.array(a, float), np.array(b, float)
    if np.linalg.norm(b0 - a0) < 2:
        return Oturma(tuple(map(float, a)), tuple(map(float, b)), "tek", None, 0.0, False)
    R = max(6, int(round(1.5 * h)))
    # iki ucun kaymasını birlikte ara: şerit S[ofset, t]; (da, db) çizgisi boyunca ortalama koyuluk en büyük olan
    of = np.arange(-2 * R, 2 * R + 1, 1.0)
    n = 60
    u = b0 - a0
    nrm = np.array([-u[1], u[0]]) / np.linalg.norm(u)
    tt = np.linspace(0.05, 0.95, n)
    taban = a0[None, :] + tt[:, None] * u[None, :]
    pts = taban[None, :, :] + of[:, None, None] * nrm[None, None, :]
    S = cv2.remap(harita, pts[..., 0].astype(np.float32), pts[..., 1].astype(np.float32), cv2.INTER_LINEAR,
                  borderValue=0)                                   # len(of) × n
    da, db = np.meshgrid(of, of, indexing="ij")
    yol = da[..., None] * (1 - tt) + db[..., None] * tt          # her (da, db) için t boyunca ofset
    idx = np.clip(np.rint(yol + 2 * R).astype(int), 0, len(of) - 1)
    puanlar = S[idx, np.broadcast_to(np.arange(n), idx.shape)].mean(axis=-1)
    i, j = np.unravel_index(int(np.argmax(puanlar)), puanlar.shape)
    if puanlar[i, j] < OTURMA_ESIGI:
        return Oturma(tuple(map(float, a)), tuple(map(float, b)), "tek", None, float(puanlar[i, j]), False)
    A, B = a0 + of[i] * nrm, b0 + of[j] * nrm
    # eğim düzeltme: her yarıda çizgiyi içeren bitişik koyu bölgenin ağırlık merkezi (kalın çizginin ortası;
    # taralı bantta bandın ortası; boş içli çift çizgide aynı yüz)
    of2 = np.arange(-R, R + 1, 0.5)
    m = []
    for t0, t1 in ((0.05, 0.45), (0.55, 0.95)):
        p, nr = _profil(harita, A, B, of2, t0, t1)
        i0 = int(np.argmin(np.abs(of2)))
        s, e = i0, i0
        while s > 0 and p[s - 1] >= 0.5 * p[i0]:
            s -= 1
        while e < len(p) - 1 and p[e + 1] >= 0.5 * p[i0]:
            e += 1
        w = p[s:e + 1]
        m.append(A + (t0 + t1) / 2 * (B - A) + float((w * of2[s:e + 1]).sum() / max(w.sum(), 1e-9)) * nr)
    if np.linalg.norm(m[1] - m[0]) > 1:
        uu = (m[1] - m[0]) / np.linalg.norm(m[1] - m[0])
        A = m[0] + np.dot(a0 - m[0], uu) * uu
        B = m[0] + np.dot(b0 - m[0], uu) * uu
    # tek mi çift mi
    of = np.arange(-ENCOK_K * h - 2, ENCOK_K * h + 3, 0.5)
    p, nrm = _profil(harita, A, B, of, 0.1, 0.9, 60)
    i0 = int(np.argmin(np.abs(of)))
    i0 = max(0, i0 - 4) + int(np.argmax(p[max(0, i0 - 4):i0 + 5]))
    ana = p[i0]
    o1 = _agirlik_merkezi(p, of, i0)
    cizgi, k, kay, puan = "tek", None, 0.0, float(ana)
    # geniş koyu bant (taralı)
    yarim = p >= 0.5 * ana
    sol = i0
    while sol > 0 and yarim[sol - 1]:
        sol -= 1
    sag = i0
    while sag < len(p) - 1 and yarim[sag + 1]:
        sag += 1
    genislik = of[sag] - of[sol]
    ic = _tepeler(p[sol:sag + 1], 0.5 * ana)
    cukur = False
    if len(ic) >= 2:                       # bandın iki ucundaki yüz tepeleri arasında çukur (taralı / boş iç)
        j1, j2 = sol + ic[0], sol + ic[-1]
        cukur = (of[j2] - of[j1] >= ENAZ_K and p[j1 + 1:j2].min() <= CUKUR * min(p[j1], p[j2]))
    if genislik >= BANT * h and (cukur or genislik >= DOLU * h):
        if cukur:
            o1, o2 = _agirlik_merkezi(p, of, j1), _agirlik_merkezi(p, of, j2)
            k, kay, puan = float(o2 - o1), float((o1 + o2) / 2), float(min(p[j1], p[j2]))
        else:                              # dolu boyalı duvar
            k, kay, puan = float(genislik), float((of[sag] + of[sol]) / 2), float(min(p[sol], p[sag]))
        cizgi = "cift"
    else:
        aday = [(p[i], i) for i in _tepeler(p, YUZ_ORANI * ana)
                if ENAZ_K <= abs(of[i] - of[i0]) <= ENCOK_K * h and not sol <= i <= sag]
        if aday:
            v, i2 = max(aday)
            o2 = _agirlik_merkezi(p, of, i2)
            cizgi, k, kay, puan = "cift", float(abs(o2 - o1)), float((o1 + o2) / 2), float(min(v, ana))
        else:                              # tek: bitişik koyu bölgenin ağırlık merkezi (kalın çizginin ortası)
            w = p[sol:sag + 1]
            kay = float((w * of[sol:sag + 1]).sum() / w.sum())
    A, B = A + kay * nrm, B + kay * nrm
    return Oturma((float(A[0]), float(A[1])), (float(B[0]), float(B[1])), cizgi, k, puan, True)


def _kesisim(p, r, q, s):
    d = r[0] * s[1] - r[1] * s[0]
    if abs(d) < 1e-9:
        return None
    t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / d
    return p + t * r


def uclari_kesistir(a, b, duvarlar: list[Duvar], pay: float) -> tuple[tuple, tuple]:
    """Yeni duvarın her ucu, `pay` içinde bir duvar doğrusu (ya da uzantısı) geçiyorsa onunla kesişime taşınır
    (en yakın duvar). Kesişim uçtan 1,5·pay'dan uzaksa ya da duvarı yarıdan fazla kısaltıyorsa dokunulmaz."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    out = []
    for p, diger in ((a, b), (b, a)):
        en, yeni = pay, None
        for w in duvarlar:
            oa, ob = np.array(w.a, float), np.array(w.b, float)
            Lw = np.linalg.norm(ob - oa)
            if Lw < 1e-9:
                continue
            u = (ob - oa) / Lw
            t = np.dot(p - oa, u)
            dik = abs(u[0] * (p - oa)[1] - u[1] * (p - oa)[0])
            if -pay <= t <= Lw + pay and dik < en:
                q = _kesisim(a, b - a, oa, ob - oa)
                if q is not None and np.linalg.norm(q - p) < 1.5 * pay and np.linalg.norm(q - diger) > 0.5 * L:
                    en, yeni = dik, q
        out.append(tuple(map(float, yeni if yeni is not None else p)))
    return out[0], out[1]
