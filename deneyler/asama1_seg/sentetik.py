"""A2: sentetik el çizimi röleve krokisi üreticisi (domain randomization) + otomatik maske ve etiket.

Ayarlar gerçek krokilere bakılarak DEĞİL, kullanıcının zorluk listesine göre seçildi (2026-12-07): çift çizgili ve
taralı duvarlar, tek çizgili duvarlar, sayıların yanında ölçü çizgileri ve tikler, duvara değen / kesen sayılar,
defter / kareli / noktalı kâğıt, masa / kumaş arka plan, eğim, gölge, JPEG. Her olasılık ve aralık `AYAR`'da.

Sınıflar (`SINIFLAR`): 0 arka plan, 1 duvar, 2 kapı, 3 pencere, 4 kolon. İlk aşamada model yalnız duvar (1) öğrenir;
maske kapı ve pencere açıklıklarını da işaretler (genişletmeye hazır). Sayılar, ölçü çizgileri, tikler, yazılar,
eşyalar, kâğıt çizgileri ve arka plan 0'dır (modelin ayırması gereken karıştırıcılar).

Maske: duvar = duvarın kapladığı bölge (tek çizgide çizilen titrek çizginin kendisi; çift ve taralıda iki yüz arası,
yüzler dahil). Kapı / pencere: açıklığın duvar kalınlığındaki bölgesi. Açıklıkta duvar maskesi yoktur. Kopuk kalem
izinde duvar maskesi süreklidir (model boşluğu kapatmayı öğrensin).

Etiket (JSON): üretim ayarları, karakter yüksekliği h, duvarlar (orta çizgi a, b; kalınlık; stil; dış mı) ve
açıklıklar SON GÖRÜNTÜ koordinatlarında, sayılar (değer, kutu, hedef duvar) — A4'te geometri adımının üst sınırını
ölçmek ve okuma–bağlama denemeleri için.

    from deneyler.asama1_seg.sentetik import uret
    ornek = uret(tohum)   # → {"goruntu": BGR uint8, "maske": uint8 (sınıf), "etiket": dict}
"""

import math

import cv2
import numpy as np

SINIFLAR = {0: "arka", 1: "duvar", 2: "kapi", 3: "pencere", 4: "kolon"}

AYAR = {
    "kagit_boyu": (1100, 1600),            # kâğıt kısa kenarı (px, üretim çözünürlüğü); uzun kenar × 1,3–1,45
    "h": (14, 32),                         # karakter yüksekliği (px)
    "oda_sayisi": (1, 6),
    "l_bicimi": 0.3,                       # bir köşe odası silinir (L / girintili plan)
    "egik_duvar": 0.25,                    # dış köşelerden biri pahlanır (açılı duvar)
    "duvar_stili": {"tek": 0.4, "cift": 0.35, "tarali": 0.25},
    "tarali_dolu": 0.3,                    # taralı stilde tam dolu boyama olasılığı
    "dis_kalinlik_h": (0.5, 1.2), "ic_kalinlik_h": (0.3, 0.8),
    "kalem_px": (2, 5),
    "titreme_h": (0.0, 0.12),              # düşük frekanslı sapma genliği
    "kopukluk": 0.25,                      # bir duvar çizgisinde boşluk
    "tasma_h": (-0.2, 0.6),                # köşede uzama / kısa kalma
    "kapi_ic": 0.55, "kapi_dis": 0.35, "pencere_dis": 0.5,
    "kapi_h": (2.0, 3.5), "pencere_h": (2.0, 4.0),
    "kolon": 0.15,
    "sayi": 0.8,                           # duvara ölçü sayısı
    "olcu_cizgisi": 0.55, "tik_turu": ("egik", "dik", "nokta", "ok"),
    "uzatma_cizgisi": 0.3,
    "sayi_duvara_deger": 0.15,             # sayı duvar çizgisine değer / keser
    "ikinci_renk": 0.3,                    # ölçüler ikinci renkte
    "yazi": 0.6, "esya": 0.4, "x_isareti": 0.2, "yukseklik_notu": 0.3,
    "kagit_turu": {"duz": 0.2, "cizgili": 0.35, "kareli": 0.25, "noktali": 0.2},
    "kagit_aralik_h": (0.7, 1.6),
    "zemin": {"ahsap": 0.35, "kumas": 0.25, "koyu": 0.2, "acik_masa": 0.2},
    "ikinci_sayfa": 0.2,
    "egim_derece": (-12, 12), "perspektif": 0.06,   # köşe oynatma oranı
    "golge": 0.5, "isik_egimi": (0.55, 1.0), "gurultu": (2, 9), "bulaniklik": (0.0, 1.4),
    "jpeg": (35, 92), "cikis_uzun_kenar": (1200, 2048),
}

MUREKKEP = {"mavi": (150, 70, 25), "siyah": (35, 35, 35), "koyu_mavi": (110, 40, 20), "kursun": (95, 95, 95),
            "kirmizi": (40, 40, 170), "yesil": (60, 120, 40)}
ODA_ADLARI = ["Oda", "WC", "Mutfak", "Salon", "Banyo", "Balkon", "Hol", "Koridor", "Oda 2", "Yatak"]


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x] for x in k], float)
    return k[rng.choice(len(k), p=p / p.sum())]


def _u(rng, ab):
    return float(rng.uniform(*ab))


# ---------------------------------------------------------------- plan
def _bsp(rng, x0, y0, x1, y1, n, en_az):
    odalar = [(x0, y0, x1, y1)]
    while len(odalar) < n:
        aday = [o for o in odalar if max(o[2] - o[0], o[3] - o[1]) >= 2 * en_az]
        if not aday:
            break
        o = aday[rng.integers(len(aday))]
        odalar.remove(o)
        ax, ay = o[2] - o[0], o[3] - o[1]
        if ax >= ay:
            c = rng.uniform(o[0] + en_az, o[2] - en_az)
            odalar += [(o[0], o[1], c, o[3]), (c, o[1], o[2], o[3])]
        else:
            c = rng.uniform(o[1] + en_az, o[3] - en_az)
            odalar += [(o[0], o[1], o[2], c), (o[0], c, o[2], o[3])]
    return odalar


def _kenarlar(odalar):
    """Odaların kenarları → T birleşimlerinde bölünmüş duvar parçaları [(a, b, kaç oda)]."""
    ham = []
    for x0, y0, x1, y1 in odalar:
        ham += [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    noktalar = {p for e in ham for p in e}
    parcalar = {}
    for a, b in ham:
        yatay = abs(a[1] - b[1]) < 1e-6
        lo, hi = (min(a[0], b[0]), max(a[0], b[0])) if yatay else (min(a[1], b[1]), max(a[1], b[1]))
        sabit = a[1] if yatay else a[0]
        kes = sorted({lo, hi} | {(p[0] if yatay else p[1]) for p in noktalar
                                 if abs((p[1] if yatay else p[0]) - sabit) < 1e-6 and lo < (p[0] if yatay else p[1]) < hi})
        for s, e in zip(kes, kes[1:]):
            k = ((round(s, 3), round(sabit, 3)), (round(e, 3), round(sabit, 3))) if yatay else \
                ((round(sabit, 3), round(s, 3)), (round(sabit, 3), round(e, 3)))
            parcalar[k] = parcalar.get(k, 0) + 1
    return [(a, b, n) for (a, b), n in parcalar.items()]


def plan(rng, W, H, h):
    bw, bh = W * rng.uniform(0.45, 0.8), H * rng.uniform(0.4, 0.75)
    x0, y0 = rng.uniform(0.08 * W, W - bw - 0.08 * W), rng.uniform(0.08 * H, H - bh - 0.08 * H)
    odalar = _bsp(rng, x0, y0, x0 + bw, y0 + bh, int(rng.integers(AYAR["oda_sayisi"][0], AYAR["oda_sayisi"][1] + 1)),
                  4 * h)
    if len(odalar) >= 3 and rng.random() < AYAR["l_bicimi"]:
        kose = [o for o in odalar if (abs(o[0] - x0) < 1 or abs(o[2] - x0 - bw) < 1)
                and (abs(o[1] - y0) < 1 or abs(o[3] - y0 - bh) < 1)]
        if kose:
            odalar.remove(kose[rng.integers(len(kose))])
    duvarlar = [{"a": a, "b": b, "dis": n == 1} for a, b, n in _kenarlar(odalar)]
    # eğik duvar: dış hattın bir köşesini pahla (iki dış duvarın ortak ucu, iki duvar da yeterince uzunsa)
    if rng.random() < AYAR["egik_duvar"]:
        uclar = {}
        for i, w in enumerate(duvarlar):
            if w["dis"]:
                for u in ("a", "b"):
                    uclar.setdefault(w[u], []).append((i, u))
        koseler = [(p, v) for p, v in uclar.items() if len(v) == 2]
        rng.shuffle(koseler)
        for p, ((i, ui), (j, uj)) in koseler:
            wi, wj = duvarlar[i], duvarlar[j]
            if (abs(wi["a"][1] - wi["b"][1]) < 1e-6) == (abs(wj["a"][1] - wj["b"][1]) < 1e-6):
                continue                                  # aynı yönde iki duvar: köşe değil
            Li, Lj = math.dist(wi["a"], wi["b"]), math.dist(wj["a"], wj["b"])
            c = rng.uniform(1.5 * h, 0.45 * min(Li, Lj))
            if c < 1.5 * h:
                continue
            yeni = []
            for w, u in ((wi, ui), (wj, uj)):
                diger = w["b"] if u == "a" else w["a"]
                L = math.dist(p, diger)
                q = (p[0] + (diger[0] - p[0]) * c / L, p[1] + (diger[1] - p[1]) * c / L)
                w[u] = q
                yeni.append(q)
            duvarlar.append({"a": yeni[0], "b": yeni[1], "dis": True})
            break
    return odalar, duvarlar


# ---------------------------------------------------------------- çizim yardımcıları
def _titrek(rng, p, q, h, genlik, tasma=(0.0, 0.0)):
    L = math.dist(p, q)
    if L < 1:
        return np.array([p, q], np.float32)
    u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    n = (-u[1], u[0])
    t = np.linspace(-tasma[0], L + tasma[1], max(4, int(L / max(4, h / 2))))
    faz, frek = rng.uniform(0, 2 * np.pi, 2), rng.uniform(0.5, 2.5, 2)
    off = genlik * h * (0.7 * np.sin(frek[0] * np.pi * t / L + faz[0]) + 0.3 * np.sin(frek[1] * 3 * np.pi * t / L + faz[1]))
    off += rng.normal(0, 0.01 * h + 0.3, t.size)
    return np.stack([p[0] + u[0] * t + n[0] * off, p[1] + u[1] * t + n[1] * off], 1).astype(np.float32)


def _ciz(img, pts, renk, kalin):
    cv2.polylines(img, [np.round(pts).astype(np.int32)], False, renk, int(max(1, kalin)), cv2.LINE_AA)


def _el_cizgi(rng, img, p, q, renk, kalin, h, genlik, maske=None, sinif=1, maske_ek=2):
    tasma = (_u(rng, AYAR["tasma_h"]) * h, _u(rng, AYAR["tasma_h"]) * h)
    pts = _titrek(rng, p, q, h, genlik, tasma)
    if maske is not None:                                   # maske: kopukluktan önce, sürekli
        _ciz(maske, pts, sinif, kalin + maske_ek)
    if rng.random() < AYAR["kopukluk"] and len(pts) > 6:
        i = int(rng.integers(2, len(pts) - 3))
        bosluk = max(1, int(rng.uniform(0.2, 0.8) * h / max(4, h / 2)))
        _ciz(img, pts[:i], renk, kalin)
        _ciz(img, pts[i + bosluk:], renk, kalin)
    else:
        _ciz(img, pts, renk, kalin)
    return pts


def _yazi(rng, img, metin, merkez, h, renk, aci=0.0, kalin=None):
    """El yazısına benzer metin: Hershey yazı tipi + eğme / döndürme; merkez etrafına basılır. → kutu (x0, y0, x1, y1)."""
    font = [cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN,
            cv2.FONT_HERSHEY_COMPLEX_SMALL][rng.integers(4)]
    olcek = cv2.getFontScaleFromHeight(font, int(h), 1)
    kalin = kalin or int(rng.integers(1, 3))
    (tw, th), bl = cv2.getTextSize(metin, font, olcek, kalin)
    pad = int(h)
    t = np.zeros((th + bl + 2 * pad, tw + 2 * pad), np.uint8)
    cv2.putText(t, metin, (pad, pad + th), font, olcek, 255, kalin, cv2.LINE_AA)
    eg = rng.uniform(-0.3, 0.3)
    A = np.array([[1, eg, -eg * t.shape[0] / 2], [0, 1, 0]], np.float32)
    t = cv2.warpAffine(t, A, (t.shape[1], t.shape[0]))
    R = cv2.getRotationMatrix2D((t.shape[1] / 2, t.shape[0] / 2), aci + rng.uniform(-8, 8), 1.0)
    cs, sn = abs(R[0, 0]), abs(R[0, 1])
    nw, nh = int(t.shape[0] * sn + t.shape[1] * cs), int(t.shape[0] * cs + t.shape[1] * sn)
    R[0, 2] += nw / 2 - t.shape[1] / 2
    R[1, 2] += nh / 2 - t.shape[0] / 2
    t = cv2.warpAffine(t, R, (nw, nh))
    x0, y0 = int(merkez[0] - nw / 2), int(merkez[1] - nh / 2)
    H, W = img.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + nw), min(H, y0 + nh)
    if xb <= xa or yb <= ya:
        return None
    a = (t[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) / 255)[..., None]
    img[ya:yb, xa:xb] = (img[ya:yb, xa:xb] * (1 - a) + np.array(renk, np.float32) * a).astype(np.uint8)
    ys, xs = np.nonzero(t[ya - y0:yb - y0, xa - x0:xb - x0] > 60)
    return None if xs.size == 0 else [int(xa + xs.min()), int(ya + ys.min()), int(xa + xs.max()), int(ya + ys.max())]


def _tik(rng, img, p, u, n, h, renk, kalin, tur):
    s = 0.35 * h
    if tur == "egik":
        d = ((u[0] + n[0]) / math.sqrt(2), (u[1] + n[1]) / math.sqrt(2))
        _ciz(img, np.array([[p[0] - d[0] * s, p[1] - d[1] * s], [p[0] + d[0] * s, p[1] + d[1] * s]]), renk, kalin)
    elif tur == "dik":
        _ciz(img, np.array([[p[0] - n[0] * s, p[1] - n[1] * s], [p[0] + n[0] * s, p[1] + n[1] * s]]), renk, kalin)
    elif tur == "nokta":
        cv2.circle(img, (int(p[0]), int(p[1])), max(2, int(0.12 * h)), renk, -1, cv2.LINE_AA)
    else:                                                 # ok ucu (iki kısa çizgi)
        for sg in (1, -1):
            d = (u[0] + sg * n[0], u[1] + sg * n[1])
            _ciz(img, np.array([[p[0], p[1]], [p[0] + d[0] * s * 0.7, p[1] + d[1] * s * 0.7]]), renk, kalin)


# ---------------------------------------------------------------- kâğıt ve zemin
def kagit(rng, W, H, h):
    renk = np.array([rng.uniform(225, 252), rng.uniform(228, 252), rng.uniform(230, 255)])
    img = np.ones((H, W, 3), np.float32) * renk
    img += rng.normal(0, 2.5, (H, W, 1))
    img = img.clip(0, 255).astype(np.uint8)
    tur = _sec(rng, AYAR["kagit_turu"])
    s = _u(rng, AYAR["kagit_aralik_h"]) * h
    cizgi_renk = (int(rng.uniform(180, 225)), int(rng.uniform(170, 215)), int(rng.uniform(140, 200))) \
        if rng.random() < 0.6 else (int(rng.uniform(170, 210)),) * 3
    egrilik = rng.uniform(0, 0.004) * H
    if tur in ("cizgili", "kareli"):
        dikey_cizgili = rng.random() < 0.3
        for i in range(int(rng.uniform(0, s)), H if not dikey_cizgili else W, max(4, int(s))):
            xs = np.linspace(0, W if not dikey_cizgili else H, 40)
            ys = i + egrilik * np.sin(np.pi * xs / xs[-1])
            pts = np.stack([xs, ys] if not dikey_cizgili else [ys, xs], 1)
            _ciz(img, pts, cizgi_renk, 1 if rng.random() < 0.7 else 2)
        if tur == "kareli":
            for i in range(int(rng.uniform(0, s)), W if not dikey_cizgili else H, max(4, int(s))):
                ys = np.linspace(0, H if not dikey_cizgili else W, 40)
                xs = i + egrilik * np.sin(np.pi * ys / ys[-1])
                pts = np.stack([xs, ys] if not dikey_cizgili else [ys, xs], 1)
                _ciz(img, pts, cizgi_renk, 1)
        if tur == "cizgili" and rng.random() < 0.4:            # kenar boşluğu çizgisi (kırmızı)
            x = int(rng.uniform(0.05, 0.12) * W)
            cv2.line(img, (x, 0), (x, H), (120, 120, 215), 1, cv2.LINE_AA)
    elif tur == "noktali":
        r = 1 if rng.random() < 0.6 else 2
        for y in np.arange(rng.uniform(0, s), H, s):
            for x in np.arange(rng.uniform(0, s), W, s):
                cv2.circle(img, (int(x), int(y)), r, cizgi_renk, -1, cv2.LINE_AA)
    return img, tur


def zemin(rng, W, H):
    tur = _sec(rng, AYAR["zemin"])
    if tur == "ahsap":
        taban = np.array([rng.uniform(40, 90), rng.uniform(70, 120), rng.uniform(110, 170)])
        y = np.arange(H)[:, None] + 25 * np.sin(np.arange(W)[None, :] / rng.uniform(80, 200))
        damar = np.sin(y / rng.uniform(3, 9) + rng.normal(0, 0.4, (H, W))) * rng.uniform(10, 30)
        img = taban[None, None] + damar[..., None]
        if rng.random() < 0.5:
            img = np.ascontiguousarray(np.rot90(img))[:H, :W] if img.shape[0] >= W else img
            img = cv2.resize(img.astype(np.float32), (W, H))
    elif tur == "kumas":
        taban = rng.uniform(30, 200, 3)
        g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), rng.uniform(1, 4))
        dokuma = np.sin(np.arange(W)[None] * rng.uniform(0.3, 1.2)) * np.sin(np.arange(H)[:, None] * rng.uniform(0.3, 1.2))
        img = taban[None, None] + (12 * g + 10 * dokuma)[..., None]
    elif tur == "koyu":
        img = np.ones((H, W, 3)) * rng.uniform(10, 50) + rng.normal(0, 4, (H, W, 1))
    else:
        img = np.ones((H, W, 3)) * rng.uniform(170, 215, 3) + rng.normal(0, 3, (H, W, 1))
    return img.clip(0, 255).astype(np.uint8), tur


# ---------------------------------------------------------------- ana üretici
def uret(tohum: int) -> dict:
    rng = np.random.default_rng(tohum)
    kisa = int(rng.uniform(*AYAR["kagit_boyu"]))
    uzun = int(kisa * rng.uniform(1.3, 1.45))
    W, H = (kisa, uzun) if rng.random() < 0.7 else (uzun, kisa)
    h = _u(rng, AYAR["h"])
    img, kagit_turu = kagit(rng, W, H, h)
    maske = np.zeros((H, W), np.uint8)
    odalar, duvarlar = plan(rng, W, H, h)
    stil = _sec(rng, AYAR["duvar_stili"])
    renk_adi = list(MUREKKEP)[rng.integers(4)]
    renk = MUREKKEP[renk_adi]
    olcu_renk = MUREKKEP[["kirmizi", "yesil", "mavi"][rng.integers(3)]] if rng.random() < AYAR["ikinci_renk"] else renk
    kalem = int(rng.integers(AYAR["kalem_px"][0], AYAR["kalem_px"][1] + 1))
    genlik = _u(rng, AYAR["titreme_h"])
    etiket = {"tohum": tohum, "h": h, "kagit": kagit_turu, "duvar_stili": stil, "murekkep": renk_adi,
              "duvarlar": [], "acikliklar": [], "sayilar": [], "siniflar": SINIFLAR}
    # açıklıklar (duvar başına en çok bir)
    for i, w in enumerate(duvarlar):
        L = math.dist(w["a"], w["b"])
        w["id"] = f"w{i}"
        w["kalinlik"] = (_u(rng, AYAR["dis_kalinlik_h"]) if w["dis"] else _u(rng, AYAR["ic_kalinlik_h"])) * h \
            if stil != "tek" else float(kalem)
        tur = None
        if L >= 4.5 * h:
            if not w["dis"] and rng.random() < AYAR["kapi_ic"]:
                tur = "kapi"
            elif w["dis"] and rng.random() < AYAR["pencere_dis"]:
                tur = "pencere"
            elif w["dis"] and rng.random() < AYAR["kapi_dis"]:
                tur = "kapi"
        if tur:
            g = min(_u(rng, AYAR["kapi_h"] if tur == "kapi" else AYAR["pencere_h"]) * h, L - 2 * h)
            t0 = rng.uniform(h, max(h, L - h - g))           # g en büyükken üst sınır = h (kayan nokta)
            w["aciklik"] = (tur, t0, t0 + g)
    # duvarlar
    for w in duvarlar:
        a, b = w["a"], w["b"]
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-u[1], u[0])
        araliklar = [(0.0, L)]
        if "aciklik" in w:
            tur, t0, t1 = w["aciklik"]
            araliklar = [(0.0, t0), (t1, L)]
        P = lambda t, s=0.0: (a[0] + u[0] * t + n[0] * s, a[1] + u[1] * t + n[1] * s)  # noqa: E731
        k = w["kalinlik"]
        for s0, s1 in araliklar:
            uz0 = (k / 2 if s0 == 0 else 0)                 # köşede yüzler birleşsin
            uz1 = (k / 2 if s1 == L else 0)
            if stil == "tek":
                _el_cizgi(rng, img, P(s0), P(s1), renk, kalem, h, genlik, maske, 1)
            else:
                poli = np.array([P(s0 - uz0, k / 2), P(s1 + uz1, k / 2), P(s1 + uz1, -k / 2), P(s0 - uz0, -k / 2)],
                                np.float32)
                cv2.fillPoly(maske, [np.round(poli).astype(np.int32)], 1)
                for sg in (1, -1):
                    _el_cizgi(rng, img, P(s0 - uz0, sg * k / 2), P(s1 + uz1, sg * k / 2), renk, kalem, h,
                              genlik * 0.5, maske, 1)
                if s0 > 0 or ("aciklik" in w and s0 == 0 and s1 < L):   # açıklık kenarında kapak çizgisi
                    for tt in ((s0,) if s0 > 0 else ()) + ((s1,) if s1 < L else ()):
                        _el_cizgi(rng, img, P(tt, k / 2), P(tt, -k / 2), renk, kalem, h, 0)
                if stil == "tarali":
                    if rng.random() < AYAR["tarali_dolu"]:
                        cv2.fillPoly(img, [np.round(poli).astype(np.int32)], renk, cv2.LINE_AA)
                    else:
                        adim = rng.uniform(0.25, 0.5) * h
                        for tt in np.arange(s0 - uz0, s1 + uz1, adim):
                            q0, q1 = P(tt, -k / 2), P(tt + k, k / 2)
                            if tt + k <= s1 + uz1:
                                _ciz(img, np.array([q0, q1]), renk, max(1, kalem - 1))
        w_et = {"id": w["id"], "a": a, "b": b, "kalinlik_px": k, "stil": stil, "dis": w["dis"]}
        etiket["duvarlar"].append(w_et)
        if "aciklik" in w:
            tur, t0, t1 = w["aciklik"]
            poli = np.array([P(t0, k / 2 + 1), P(t1, k / 2 + 1), P(t1, -k / 2 - 1), P(t0, -k / 2 - 1)], np.float32)
            cv2.fillPoly(maske, [np.round(poli).astype(np.int32)], 2 if tur == "kapi" else 3)
            etiket["acikliklar"].append({"duvar": w["id"], "tur": tur, "a": P(t0), "b": P(t1)})
            if tur == "kapi":                             # kanat + yay (maskede arka plan)
                yon = 1 if rng.random() < 0.5 else -1
                r = t1 - t0
                kanat = P(t0, yon * r)
                _el_cizgi(rng, img, P(t0), kanat, renk, max(1, kalem - 1), h, 0)
                bas = math.degrees(math.atan2(u[1], u[0]))             # açıklık yönü (P(t1)'e doğru)
                son = math.degrees(math.atan2(yon * n[1], yon * n[0]))  # kanat yönü
                fark = ((son - bas + 180) % 360) - 180                 # ±90
                cv2.ellipse(img, (int(P(t0)[0]), int(P(t0)[1])), (int(r), int(r)), 0, bas, bas + fark, renk,
                            max(1, kalem - 2), cv2.LINE_AA)
            else:                                         # pencere: ince paralel çizgiler
                yuz = k / 2 if stil != "tek" else 0.3 * h
                for s in np.linspace(-yuz, yuz, 3):
                    _ciz(img, np.array([P(t0, s), P(t1, s)]), renk, 1)
                for tt in (t0, t1):                                    # pencere kenarları
                    _ciz(img, np.array([P(tt, -yuz), P(tt, yuz)]), renk, 1)
    # kolonlar (iç köşelerde dolu kare; sınıf 4)
    if rng.random() < AYAR["kolon"]:
        for (x0, y0, x1, y1) in odalar[:2]:
            s = rng.uniform(0.6, 1.2) * h
            c = (x0 + s / 2 + 1, y0 + s / 2 + 1)
            kare = np.array([[c[0] - s / 2, c[1] - s / 2], [c[0] + s / 2, c[1] - s / 2], [c[0] + s / 2, c[1] + s / 2],
                             [c[0] - s / 2, c[1] + s / 2]], np.int32)
            cv2.fillPoly(img, [kare], renk, cv2.LINE_AA)
            cv2.fillPoly(maske, [kare], 4)
    # ölçüler (maskede arka plan): sayı, ölçü çizgisi, tik, uzatma çizgisi
    merkez = (np.mean([o[0] + o[2] for o in odalar]) / 2, np.mean([o[1] + o[3] for o in odalar]) / 2)
    for w in duvarlar:
        if rng.random() > AYAR["sayi"]:
            continue
        a, b = w["a"], w["b"]
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-u[1], u[0])
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        dis_yon = 1 if (m[0] - merkez[0]) * n[0] + (m[1] - merkez[1]) * n[1] > 0 else -1
        if not w["dis"] and rng.random() < 0.5:
            dis_yon = -dis_yon
        k = w["kalinlik"]
        deger = int(rng.integers(15, 650))
        metin = str(deger) if rng.random() > 0.2 else f"{deger // 100},{deger % 100:02d}"
        degiyor = rng.random() < AYAR["sayi_duvara_deger"]
        ofset = k / 2 + (0.15 * h if degiyor else rng.uniform(0.5, 2.0) * h)
        P = lambda t, s: (a[0] + u[0] * t + n[0] * s * dis_yon, a[1] + u[1] * t + n[1] * s * dis_yon)  # noqa: E731
        if rng.random() < AYAR["olcu_cizgisi"] and not degiyor:
            oc = ofset
            tik = AYAR["tik_turu"][rng.integers(4)]
            _ciz(img, _titrek(rng, P(0, oc), P(L, oc), h, genlik * 0.5), olcu_renk, max(1, kalem - 2))
            for tt in (0, L):
                _tik(rng, img, P(tt, oc), u, (n[0] * dis_yon, n[1] * dis_yon), h, olcu_renk, max(1, kalem - 1), tik)
                if rng.random() < AYAR["uzatma_cizgisi"]:
                    _ciz(img, np.array([P(tt, k / 2 + 0.2 * h), P(tt, oc + 0.3 * h)]), olcu_renk, 1)
            ofset = oc + 0.6 * h
        aci = -math.degrees(math.atan2(u[1], u[0]))
        if aci > 90:
            aci -= 180
        if aci < -90:
            aci += 180
        kutu = _yazi(rng, img, metin, P(L * rng.uniform(0.35, 0.65), ofset), h, olcu_renk, aci)
        if kutu:
            etiket["sayilar"].append({"metin": metin, "deger": deger, "kutu": kutu, "hedef": w["id"]})
    # karıştırıcılar: oda adı, yükseklik notu, X, eşya
    for (x0, y0, x1, y1) in odalar:
        c = ((x0 + x1) / 2 + rng.uniform(-0.2, 0.2) * (x1 - x0), (y0 + y1) / 2 + rng.uniform(-0.2, 0.2) * (y1 - y0))
        if rng.random() < AYAR["yazi"]:
            _yazi(rng, img, ODA_ADLARI[rng.integers(len(ODA_ADLARI))], c, h * rng.uniform(0.8, 1.2), olcu_renk)
        if rng.random() < AYAR["yukseklik_notu"]:
            _yazi(rng, img, f"H={int(rng.integers(230, 300))}", (c[0], c[1] + 1.5 * h), h * 0.9, olcu_renk)
        if rng.random() < AYAR["x_isareti"]:
            s = 0.6 * h
            _ciz(img, np.array([[c[0] - s, c[1] - s], [c[0] + s, c[1] + s]]), renk, kalem)
            _ciz(img, np.array([[c[0] - s, c[1] + s], [c[0] + s, c[1] - s]]), renk, kalem)
        if rng.random() < AYAR["esya"]:
            ex, ey = x0 + rng.uniform(0.2, 0.6) * (x1 - x0), y0 + rng.uniform(0.2, 0.6) * (y1 - y0)
            if rng.random() < 0.5:
                cv2.ellipse(img, (int(ex), int(ey)), (int(0.8 * h), int(1.1 * h)), 0, 0, 360, renk, max(1, kalem - 2),
                            cv2.LINE_AA)
            else:
                cv2.rectangle(img, (int(ex), int(ey)), (int(ex + 2 * h), int(ey + 1.2 * h)), renk, max(1, kalem - 2),
                              cv2.LINE_AA)
    # fotoğraf: kâğıdı zemine eğik / perspektifli koy, ışık, gölge, gürültü, bulanıklık, JPEG
    oran = rng.uniform(1.1, 1.4)
    FW, FH = int(W * oran), int(H * oran)
    foto, zemin_turu = zemin(rng, FW, FH)
    ox, oy = (FW - W) / 2, (FH - H) / 2
    kose = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
    aci = _u(rng, AYAR["egim_derece"])
    c, s_ = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    hedef = []
    for x, y in kose:
        dx, dy = x - W / 2, y - H / 2
        hx, hy = FW / 2 + c * dx - s_ * dy, FH / 2 + s_ * dx + c * dy
        hedef.append([hx + rng.uniform(-1, 1) * AYAR["perspektif"] * W, hy + rng.uniform(-1, 1) * AYAR["perspektif"] * H])
    Hm = cv2.getPerspectiveTransform(kose, np.array(hedef, np.float32))
    kagit_foto = cv2.warpPerspective(img, Hm, (FW, FH), flags=cv2.INTER_LINEAR)
    kagit_maske = cv2.warpPerspective(np.full((H, W), 255, np.uint8), Hm, (FW, FH), flags=cv2.INTER_LINEAR)
    maske_foto = cv2.warpPerspective(maske, Hm, (FW, FH), flags=cv2.INTER_NEAREST)
    if rng.random() < AYAR["ikinci_sayfa"]:                     # yan sayfa: kâğıdın sağa / sola kaymış kopyası
        yan = np.array(hedef, np.float32)
        kayma = (yan[1] - yan[0]) * (1 if rng.random() < 0.5 else -1)
        cv2.fillPoly(foto, [np.round(yan + kayma).astype(np.int32)], tuple(int(x) for x in img[5, 5]), cv2.LINE_AA)
    a_ = (kagit_maske.astype(np.float32) / 255)[..., None]
    foto = (foto * (1 - a_) + kagit_foto * a_).astype(np.float32)
    # ışık eğimi ve gölge
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    yon = rng.uniform(0, 2 * np.pi)
    egim = (np.cos(yon) * (xx / FW - 0.5) + np.sin(yon) * (yy / FH - 0.5))
    lo = _u(rng, AYAR["isik_egimi"])
    foto *= (lo + (1 - lo) * (egim - egim.min()) / (np.ptp(egim) + 1e-9))[..., None]
    if rng.random() < AYAR["golge"]:
        g = np.zeros((FH, FW), np.float32)
        p0 = rng.uniform(0, 1, 2) * [FW, FH]
        poli = np.array([p0, p0 + rng.uniform(-0.6, 0.6, 2) * [FW, FH], p0 + rng.uniform(-0.6, 0.6, 2) * [FW, FH],
                         p0 + rng.uniform(-0.6, 0.6, 2) * [FW, FH]], np.int32)
        cv2.fillPoly(g, [poli], 1.0)
        g = cv2.GaussianBlur(g, (0, 0), rng.uniform(15, 60))
        foto *= (1 - rng.uniform(0.25, 0.55) * g)[..., None]
    foto *= rng.uniform(0.9, 1.1, 3)[None, None]                # renk sıcaklığı
    foto += rng.normal(0, _u(rng, AYAR["gurultu"]), foto.shape)
    foto = foto.clip(0, 255).astype(np.uint8)
    b = _u(rng, AYAR["bulaniklik"])
    if b > 0.3:
        foto = cv2.GaussianBlur(foto, (0, 0), b)
    uz = int(_u(rng, AYAR["cikis_uzun_kenar"]))
    olc = uz / max(FW, FH)
    foto = cv2.resize(foto, (int(FW * olc), int(FH * olc)), interpolation=cv2.INTER_AREA)
    maske_foto = cv2.resize(maske_foto, (foto.shape[1], foto.shape[0]), interpolation=cv2.INTER_NEAREST)
    q = int(_u(rng, AYAR["jpeg"]))
    foto = cv2.imdecode(cv2.imencode(".jpg", foto, [cv2.IMWRITE_JPEG_QUALITY, q])[1], cv2.IMREAD_COLOR)
    # etiketleri son koordinatlara taşı
    T = np.diag([olc, olc, 1.0]) @ Hm

    def tasi(p):
        v = T @ np.array([p[0], p[1], 1.0])
        return [float(v[0] / v[2]), float(v[1] / v[2])]

    lin = math.sqrt(abs(np.linalg.det(T[:2, :2])))
    for w in etiket["duvarlar"]:
        w["a"], w["b"], w["kalinlik_px"] = tasi(w["a"]), tasi(w["b"]), w["kalinlik_px"] * lin
    for o in etiket["acikliklar"]:
        o["a"], o["b"] = tasi(o["a"]), tasi(o["b"])
    for s in etiket["sayilar"]:
        x0, y0, x1, y1 = s["kutu"]
        ps = np.array([tasi(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        s["kutu"] = [float(ps[:, 0].min()), float(ps[:, 1].min()), float(ps[:, 0].max()), float(ps[:, 1].max())]
    etiket.update({"h": h * lin, "zemin": zemin_turu, "egim_derece": round(aci, 2), "jpeg": q,
                   "boyut": [foto.shape[1], foto.shape[0]]})
    return {"goruntu": foto, "maske": maske_foto, "etiket": etiket}
