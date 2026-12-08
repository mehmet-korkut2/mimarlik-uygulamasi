"""Fotoğraf sahnesi: kâğıdı zemine koy, telefon kamerası bozulmaları, çözünürlük.

Zemin: ahşap, dantel / örtü, renkli masa, kumaş, koyu, açık masa, defter cildi; yan sayfa, spiral delikleri, kadrajda
kalem / telefon; ekran görüntüsü siyah bantları. Kâğıt kadrajın %68–97'si (doğrusal); hafif perspektif ve döndürme; ışık eğimi,
gölge, kenar kararması, beyaz dengesi, gürültü, odak bulanıklığı, JPEG. Çözünürlük (kullanıcı, 2026-12-08): asıl girdi
telefon fotoğrafı → %80 uzun kenar 1500–4000 px; %20 düşük (350–1100 px, internetten indirilmiş gibi).

Sürüm 3 (2026-12-09, A3 geliştirme seti: i01 dokulu kumaşta yanlış leke, i02 / i09 kenarda yanlış şerit): dokulu
kabartmalı örtü ve desenli (çizgili / ekose / kıvrımlı) kumaş zeminler; sayfa kenarı çizgileri (alttaki sayfaların
kenarları, kenar gölgesi); kâğıdın bir kenarı kadrajın dışına taşar (kırpık).
"""

import math

import cv2
import numpy as np

ZEMIN = {"ahsap": 0.19, "ortu": 0.1, "renkli_masa": 0.08, "kumas": 0.1, "koyu": 0.07, "acik_masa": 0.1,
         "defter": 0.08, "dokulu": 0.14, "desenli": 0.14}
DOKULU_ZEMINLER = ("ortu", "kumas", "dokulu", "desenli")
SAYFA_KENARI = 0.3
KIRPIK = 0.15
IC_CERCEVE = 2400                                       # iç çerçeve uzun kenarı (px); daha büyük çıkış büyütülür


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x] for x in k], float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def zemin_uret(rng, W, H):
    tur = _sec(rng, ZEMIN)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if tur == "ahsap":
        taban = np.array([rng.uniform(40, 95), rng.uniform(75, 130), rng.uniform(115, 180)], np.float32)
        y = (yy if rng.random() < 0.5 else xx) + 20 * np.sin((xx if rng.random() < 0.5 else yy) / rng.uniform(80, 220))
        damar = np.sin(y / rng.uniform(3, 10)) * rng.uniform(8, 25)
        img = taban + damar[..., None]
    elif tur == "ortu":                                  # açık renk dantel / desenli örtü
        taban = np.array([rng.uniform(195, 235)] * 3, np.float32) + rng.normal(0, 6, 3)
        img = np.ones((H, W, 3), np.float32) * taban
        a = rng.uniform(25, 60)
        for cy in np.arange(0, H + a, a):
            for cx in np.arange((cy // a % 2) * a / 2, W + a, a):
                cv2.circle(img, (int(cx), int(cy)), int(a * 0.35), (taban * 0.82).tolist(), 2, cv2.LINE_AA)
    elif tur == "renkli_masa":
        renk = [(40, 40, 170), (60, 120, 60), (140, 100, 60), (90, 90, 90), (50, 140, 190)][int(rng.integers(5))]
        img = np.ones((H, W, 3), np.float32) * np.array(renk, np.float32)
    elif tur == "kumas":
        taban = rng.uniform(40, 200, 3).astype(np.float32)
        g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), rng.uniform(1, 3))
        f = rng.uniform(0.3, 1.2)
        img = taban + (14 * g + 9 * np.sin(xx * f) * np.sin(yy * f))[..., None]
    elif tur == "koyu":
        img = np.ones((H, W, 3), np.float32) * rng.uniform(12, 50)
    elif tur == "acik_masa":
        img = np.ones((H, W, 3), np.float32) * (rng.uniform(165, 215) + rng.uniform(-6, 6, 3)).astype(np.float32)
    elif tur == "dokulu":                                # kabartmalı / dokulu açık örtü (i01 gibi)
        taban = np.array([rng.uniform(175, 225)] * 3, np.float32) + np.array([-rng.uniform(5, 25), 0, 8], np.float32)
        aci = rng.uniform(0, np.pi)
        lam = rng.uniform(4, 12)
        faz = (xx * math.cos(aci) + yy * math.sin(aci)) / lam + rng.uniform(1, 4) * np.sin(
            yy / rng.uniform(30, 120) + xx / rng.uniform(40, 160))
        desen = np.sin(faz)
        kabarti = np.gradient(desen, axis=1) * rng.uniform(15, 40)
        ince = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), rng.uniform(0.7, 1.5))
        img = taban + (kabarti + 8 * ince + rng.uniform(4, 12) * desen)[..., None]
    elif tur == "desenli":                               # çizgili / ekose / kıvrımlı kumaş: çizgiye benzeyen desen
        taban = rng.uniform(90, 235, 3).astype(np.float32)
        cizgi_rengi = np.clip(taban * rng.uniform(0.2, 0.7) + rng.uniform(-30, 30, 3), 0, 255).astype(np.float32)
        img = np.ones((H, W, 3), np.float32) * taban
        a = np.zeros((H, W), np.float32)
        bicim = int(rng.integers(3))
        adim = rng.uniform(12, 70)
        kal = int(rng.integers(1, 5))
        if bicim in (0, 1):                              # çizgili (0) / ekose (1)
            aci = rng.choice([0.0, 90.0]) + rng.normal(0, 8)
            for yon in ([aci] if bicim == 0 else [aci, aci + 90]):
                c, s = math.cos(math.radians(yon)), math.sin(math.radians(yon))
                for d in np.arange(-max(W, H) * 1.5, max(W, H) * 1.5, adim):
                    p = (W / 2 + c * d - s * 3 * max(W, H), H / 2 + s * d + c * 3 * max(W, H))
                    q = (W / 2 + c * d + s * 3 * max(W, H), H / 2 + s * d - c * 3 * max(W, H))
                    cv2.line(a, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), 1.0, kal, cv2.LINE_AA)
        else:                                            # kıvrımlı / çiçekli: rastgele eğriler ve halkalar
            for _ in range(int(W * H / adim ** 2 / 3)):
                c0 = rng.uniform(0, [W, H])
                r = rng.uniform(0.3, 1.2) * adim
                if rng.random() < 0.5:
                    cv2.ellipse(a, (int(c0[0]), int(c0[1])), (int(r), int(r * rng.uniform(0.4, 1))),
                                rng.uniform(0, 180), 0, rng.uniform(120, 360), 1.0, kal, cv2.LINE_AA)
                else:
                    t_ = np.linspace(0, 1, 12)
                    pts = np.stack([c0[0] + t_ * r * 3, c0[1] + np.sin(t_ * rng.uniform(3, 9)) * r], 1)
                    cv2.polylines(a, [pts.astype(np.int32)], False, 1.0, kal, cv2.LINE_AA)
        a *= rng.uniform(0.5, 1.0)
        img = img * (1 - a[..., None]) + cizgi_rengi * a[..., None]
    else:                                                # defter cildi
        img = np.ones((H, W, 3), np.float32) * np.array([(30, 30, 30), (90, 40, 30), (40, 70, 120), (50, 50, 110)]
                                                         [int(rng.integers(4))], np.float32)
    img += rng.normal(0, 3, (H, W, 1)).astype(np.float32)
    return img, tur


def dolu_sec(rng):
    """Kâğıdın kadrajdaki doğrusal payı."""
    return float(rng.uniform(0.68, 0.97))


def sahne_kur(rng, kagit_bgr, kagit_rengi, dolu):
    """→ (foto float32, 3×3 matris kâğıt → foto, parametreler)."""
    Hp, Wp = kagit_bgr.shape[:2]
    FW, FH = int(Wp / dolu), int(Hp / dolu)
    foto, zemin = zemin_uret(rng, FW, FH)
    aci = float(np.clip(rng.normal(0, 4), -10, 10))
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    oyna = rng.uniform(0, 0.05)
    kose = np.array([[0, 0], [Wp, 0], [Wp, Hp], [0, Hp]], np.float32)
    mx, my = FW / 2 + rng.uniform(-0.05, 0.05) * FW, FH / 2 + rng.uniform(-0.05, 0.05) * FH
    kirpik = rng.random() < KIRPIK
    if kirpik:                                           # kâğıdın bir kenarı kadrajın dışına taşar
        if rng.random() < 0.5:
            mx = FW / 2 + rng.choice([-1, 1]) * ((FW - Wp) / 2 + rng.uniform(0.02, 0.08) * Wp)
        else:
            my = FH / 2 + rng.choice([-1, 1]) * ((FH - Hp) / 2 + rng.uniform(0.02, 0.08) * Hp)
    hedef = []
    for x, y in kose:
        dx, dy = x - Wp / 2, y - Hp / 2
        hedef.append([mx + c * dx - s * dy + rng.uniform(-1, 1) * oyna * Wp,
                      my + s * dx + c * dy + rng.uniform(-1, 1) * oyna * Hp])
    hedef = np.array(hedef, np.float32)
    M = cv2.getPerspectiveTransform(kose, hedef)
    yan = rng.random() < 0.25
    if yan:                                              # yan sayfa: kâğıdın sağa / sola kaymış kopyası
        kay = (hedef[1] - hedef[0]) * (1 if rng.random() < 0.5 else -1)
        cv2.fillPoly(foto, [np.round(hedef + kay).astype(np.int32)], (np.array(kagit_rengi, np.float32) * 0.97).tolist(),
                     cv2.LINE_AA)
    sayfa_kenari = rng.random() < SAYFA_KENARI
    if sayfa_kenari:                                     # alttaki sayfaların kenarları / kenar gölgesi
        merk = hedef.mean(0)
        for i in sorted(rng.choice(4, int(rng.integers(1, 3)), replace=False)):
            p, q = hedef[i], hedef[(i + 1) % 4]
            v = (p + q) / 2 - merk
            n_ = v / (np.linalg.norm(v) + 1e-9)
            ton = np.array(kagit_rengi, np.float32) * rng.uniform(0.35, 0.85)
            for j in range(int(rng.integers(1, 5))):
                o = (j + 1) * rng.uniform(1.5, 6.0)
                cv2.line(foto, tuple(np.round(p + n_ * o).astype(int)), tuple(np.round(q + n_ * o).astype(int)),
                         (ton * rng.uniform(0.8, 1.1)).tolist(), int(rng.integers(1, 4)), cv2.LINE_AA)
    k_foto = cv2.warpPerspective(kagit_bgr, M, (FW, FH), flags=cv2.INTER_LINEAR).astype(np.float32)
    k_alfa = cv2.warpPerspective(np.full((Hp, Wp), 255, np.uint8), M, (FW, FH)).astype(np.float32)[..., None] / 255
    foto = foto * (1 - k_alfa) + k_foto * k_alfa
    spiral = rng.random() < 0.1
    if spiral:                                           # spiral delikleri: kâğıdın bir kenarı boyunca
        a, b = (hedef[0], hedef[3]) if rng.random() < 0.5 else (hedef[0], hedef[1])
        for t in np.linspace(0.03, 0.97, 22):
            p = a + (b - a) * t
            cv2.circle(foto, (int(p[0]), int(p[1])), int(0.006 * max(FW, FH)) + 2, (25, 25, 25), -1, cv2.LINE_AA)
    nesne = rng.random() < 0.2
    if nesne:                                            # kalem / telefon: kadraj kenarında
        L = rng.uniform(0.15, 0.4) * max(FW, FH)
        g = rng.uniform(0.012, 0.06) * max(FW, FH)
        kenar = int(rng.integers(4))
        p = np.array([[rng.uniform(0, FW), 0], [FW, rng.uniform(0, FH)], [rng.uniform(0, FW), FH], [0, rng.uniform(0, FH)]]
                     [kenar], np.float32)
        yon = rng.uniform(0, 2 * np.pi)
        u = np.array([math.cos(yon), math.sin(yon)])
        n = np.array([-u[1], u[0]])
        poli = np.array([p - n * g / 2, p + u * L - n * g / 2, p + u * L + n * g / 2, p + n * g / 2], np.int32)
        cv2.fillPoly(foto, [poli], rng.uniform(10, 120, 3).tolist(), cv2.LINE_AA)
    # ışık: eğim, gölge, kenar kararması, beyaz dengesi
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    y_ = rng.uniform(0, 2 * np.pi)
    eg = np.cos(y_) * (xx / FW - 0.5) + np.sin(y_) * (yy / FH - 0.5)
    lo = rng.uniform(0.62, 1.0)
    foto *= (lo + (1 - lo) * (eg - eg.min()) / (np.ptp(eg) + 1e-9))[..., None]
    golge = rng.random() < 0.3
    if golge:                                            # yumuşak gölge (el / telefon): çok bulanık, hafif
        g = np.zeros((FH, FW), np.float32)
        p0 = rng.uniform(0, 1, 2) * [FW, FH]
        poli = np.array([p0 + rng.uniform(-0.6, 0.6, 2) * [FW, FH] for _ in range(4)], np.int32)
        cv2.fillPoly(g, [poli], 1.0)
        g = cv2.GaussianBlur(g, (0, 0), rng.uniform(0.04, 0.1) * max(FW, FH))
        foto *= (1 - rng.uniform(0.12, 0.3) * g)[..., None]
    if rng.random() < 0.3:
        r = np.sqrt(((xx - FW / 2) / FW) ** 2 + ((yy - FH / 2) / FH) ** 2)
        foto *= (1 - rng.uniform(0.1, 0.3) * r ** 2)[..., None]
    sicak = rng.uniform(-0.04, 0.04)                     # beyaz dengesi yalnız sıcak–soğuk ekseninde (gerçek dışı renk yok)
    foto *= np.array([1 - sicak, 1.0, 1 + sicak], np.float32) * rng.uniform(0.94, 1.04)
    return foto, M, {"zemin": zemin, "kagit_dolulugu": round(dolu, 2), "egim_derece": round(aci, 2),
                     "perspektif": round(oyna, 3), "yan_sayfa": bool(yan), "spiral": bool(spiral),
                     "nesne": bool(nesne), "golge": bool(golge), "sayfa_kenari": bool(sayfa_kenari),
                     "kirpik": bool(kirpik)}


def fotograf_bitir(rng, foto, M):
    """Çözünürlük, gürültü, bulanıklık, siyah bant, JPEG → (foto uint8, M son, parametreler)."""
    FH, FW = foto.shape[:2]
    dusuk = rng.random() < 0.2
    uzun = int(rng.uniform(350, 1100) if dusuk else rng.uniform(1500, 4000))
    olc = uzun / max(FW, FH)
    foto = cv2.resize(foto, (max(1, int(FW * olc)), max(1, int(FH * olc))),
                      interpolation=cv2.INTER_AREA if olc < 1 else cv2.INTER_CUBIC)
    foto += rng.normal(0, rng.uniform(1.5, 6.0), foto.shape).astype(np.float32)
    b = rng.uniform(0, 1.2) * (uzun / 1500 if not dusuk else 0.5)
    if b > 0.3:
        foto = cv2.GaussianBlur(foto, (0, 0), b)
    foto = foto.clip(0, 255).astype(np.uint8)
    T = np.diag([olc, olc, 1.0])
    bant = rng.random() < 0.08
    if bant:                                             # ekran görüntüsü: üst / alt siyah bantlar
        e = int(foto.shape[0] * rng.uniform(0.08, 0.2))
        foto = cv2.copyMakeBorder(foto, e, e, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0))
        T = np.array([[1, 0, 0], [0, 1, e], [0, 0, 1]], float) @ T
    q = int(rng.uniform(40, 80) if dusuk else rng.uniform(60, 95))
    foto = cv2.imdecode(cv2.imencode(".jpg", foto, [cv2.IMWRITE_JPEG_QUALITY, q])[1], cv2.IMREAD_COLOR)
    return foto, T @ M, {"cikis_uzun_kenar": uzun, "dusuk_cozunurluk": bool(dusuk), "bulaniklik": round(b, 2),
                         "siyah_bant": bool(bant), "jpeg": q}
