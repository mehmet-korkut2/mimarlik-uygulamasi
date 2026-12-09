"""Sürüm 3 negatifleri (A3 geliştirme seti bulguları, 2026-12-09): duvara benzeyen ama duvar OLMAYAN çizgiler.

Geliştirme setinde (i06, i09) duvarla aynı kalemle çizilmiş, duvara paralel, cephe boyu uzun ölçü çizgileri ve duvara
değen uzatma çizgileri duvar sanıldı; i08'de kâğıt / arsa çerçevesinin çift çizgisi duvar sanıldı. Bunlar:

- cephe ölçüleri: planın bir kenarı boyunca 1–3 sıra (1. sıra zincir, dış sıralar toplam), cephe boyu; çoğu duvarla
  AYNI kalem ve kalınlıkta; bir kısmı duvara çok yakın; uzatma çizgileri duvardan ölçü sıralarına (köşede duvarın
  doğrusal devamı, i09 gibi);
- kâğıt çerçevesi (tek / çift) ve arsa sınırı (planın çevresinde, tek / çift / kesikli).

Hepsi maskede arka plan (maske yalnız duvar / açıklık / kolon geometrisinden çizilir). Çizgiler etikette
`olcu_cizgileri` / `cerceve_cizgileri` olarak saklanır (ölçü çizgisini ayrı sınıf yapma seçeneği için; maskeye girmez).
"""

import math

import numpy as np

from deneyler.asama1_seg.sentetik import kalem as kl

AYAR = {
    "cephe": 0.55,                  # en az bir kenarda cephe ölçüsü
    "cephe_kenar_sayisi": {1: 0.3, 2: 0.4, 3: 0.15, 4: 0.15},
    "ayni_kalem": 0.65,             # cephe ölçüsü duvar kalemiyle, aynı kalınlıkta
    "yakin": 0.3,                   # ilk ölçü sırası duvara çok yakın (≤ 0,6 h)
    "sira": {1: 0.3, 2: 0.45, 3: 0.25},
    "uzatma": 0.65,
    "tek_olcu_ayni_kalinlik": 0.5,  # duvar başına ölçü çizgisi ("ayni" kalemde) duvarla aynı kalınlıkta
    "kagit_cercevesi": 0.25, "cift_cerceve": 0.5,          # yer yoksa çizilmez
    "arsa": 0.3, "arsa_cift": 0.35, "arsa_kesikli": 0.3,   # yer yoksa çizilmez; gerçekleşen pay ~%10–15
}
KENARLAR = ("ust", "alt", "sol", "sag")


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x] for x in k], float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def secim(rng) -> dict:
    """Görünüm başına negatif seçimleri (ucuz; dağılım testi bunu ölçer)."""
    cephe = rng.random() < AYAR["cephe"]
    kenarlar = []
    if cephe:
        n = _sec(rng, AYAR["cephe_kenar_sayisi"])
        kenarlar = [KENARLAR[i] for i in sorted(rng.choice(4, n, replace=False))]
    return {"cephe_kenarlari": kenarlar,
            "ayni_kalem": bool(cephe and rng.random() < AYAR["ayni_kalem"]),
            "yakin": bool(rng.random() < AYAR["yakin"]),
            "sira": int(_sec(rng, AYAR["sira"])) if cephe else 0,
            "uzatma": bool(cephe and rng.random() < AYAR["uzatma"]),
            "tek_olcu_ayni_kalinlik": bool(rng.random() < AYAR["tek_olcu_ayni_kalinlik"]),
            "kagit_cercevesi": bool(rng.random() < AYAR["kagit_cercevesi"]),
            "cift_cerceve": bool(rng.random() < AYAR["cift_cerceve"]),
            "arsa": bool(rng.random() < AYAR["arsa"]),
            "arsa_cift": bool(rng.random() < AYAR["arsa_cift"]),
            "arsa_kesikli": bool(rng.random() < AYAR["arsa_kesikli"])}


def kenar_duvari_mi(a, b, kutu, kenar, h) -> bool:
    """Duvar planın o kenarında, kenara paralel bir dış duvar mı (cephe ölçüsü varsa duvar başına ölçüsü çizilmez)."""
    x0, y0, x1, y1 = kutu
    e = 0.3 * h
    if kenar in ("ust", "alt"):
        y = y0 if kenar == "ust" else y1
        return abs(a[1] - y) < e and abs(b[1] - y) < e
    x = x0 if kenar == "sol" else x1
    return abs(a[0] - x) < e and abs(b[0] - x) < e


def _cerceve_ciz(rng, mur, kalem, koseler, h, kesik=False, rg=None):
    """Kapalı dörtgen; cetvelle çizilmiş gibi az titrek. → çizgi listesi [(a, b)]."""
    rg = rng if rg is None else rg                         # görünüm akışı (çizim); seçimler rng
    out = []
    for i in range(4):
        p, q = koseler[i], koseler[(i + 1) % 4]
        if kesik:
            kl.kesikli(rg, mur, kalem, p, q, h, 0.02)
        else:
            kl.cizgi(rg, mur, kalem, kl.el_cizgisi(rg, p, q, h, rng.uniform(0, 0.04), rng.normal(0, 0.05),
                                                    (rng.uniform(-0.2, 0.8) * h, rng.uniform(-0.2, 0.8) * h)), h)
        out.append((tuple(p), tuple(q)))
    return out


def cerceveler(rng, mur, kd, ko, sec, kagit_wh, plan_kutu, h, rg=None) -> list:
    """Kâğıt çerçevesi ve arsa sınırı (kâğıt koordinatları). → [(a, b, tur)]."""
    rg = rng if rg is None else rg                         # görünüm akışı (çizim); seçimler rng
    Wp, Hp = kagit_wh
    bx0, by0, bx1, by1 = plan_kutu
    cizgiler = []
    pay = min(bx0, by0, Wp - bx1, Hp - by1) - (2.0 if sec["cift_cerceve"] else 1.0) * h
    if sec["kagit_cercevesi"] and pay < 0.006 * min(Wp, Hp):
        sec["kagit_cercevesi"] = False                     # plan kâğıt kenarına çok yakın: çerçeve duvarı keserdi
    if sec["kagit_cercevesi"]:
        e = min(rng.uniform(0.012, 0.05) * min(Wp, Hp), pay)
        kalem = kd if rng.random() < 0.6 else ko
        for j in range(2 if sec["cift_cerceve"] else 1):
            ee = e + j * rng.uniform(0.25, 0.9) * h
            k = [(ee, ee), (Wp - ee, ee), (Wp - ee, Hp - ee), (ee, Hp - ee)]
            cizgiler += [(a, b, "kagit_cercevesi") for a, b in _cerceve_ciz(rng, mur, kalem, k, h, rg=rg)]
    e = 0.012 * min(Wp, Hp) + 0.8 * h                      # arsa kâğıdın içinde kalsın (çift çizgi payıyla)
    bos = np.array([bx0 - e, by0 - e, Wp - e - bx1, Hp - e - by1])   # sol, üst, sağ, alt boşluk
    if sec["arsa"] and bos.min() < 1.2 * h:
        sec["arsa"] = False                                # yer yok: arsa duvarı keserdi
    if sec["arsa"]:
        m = np.minimum(rng.uniform(1.5, 5.0, 4) * h, bos - 0.2 * h)      # duvar ekseninden ≥ 1 h
        oy = lambda: rng.uniform(-0.2, 0.2) * h  # noqa: E731
        k = [(bx0 - m[0] + oy(), by0 - m[1] + oy()), (bx1 + m[2] + oy(), by0 - m[1] + oy()),
             (bx1 + m[2] + oy(), by1 + m[3] + oy()), (bx0 - m[0] + oy(), by1 + m[3] + oy())]

        kalem = kd if rng.random() < 0.6 else ko
        cizgiler += [(a, b, "arsa") for a, b in _cerceve_ciz(rng, mur, kalem, k, h, sec["arsa_kesikli"], rg=rg)]
        if sec["arsa_cift"]:
            g = rng.uniform(0.25, 0.8) * h
            k2 = [(k[0][0] - g, k[0][1] - g), (k[1][0] + g, k[1][1] - g), (k[2][0] + g, k[2][1] + g),
                  (k[3][0] - g, k[3][1] + g)]
            cizgiler += [(a, b, "arsa") for a, b in _cerceve_ciz(rng, mur, kalem, k2, h, sec["arsa_kesikli"], rg=rg)]
    return cizgiler


def _noktalar(duvarlar, kenar, h, rng, en_cok=7):
    """Kenar boyunca zincir kesim noktaları: duvar uçlarının kenar eksenine izdüşümü (yakın olanlar birleşir)."""
    eks = 0 if kenar in ("ust", "alt") else 1
    v = sorted({round(p[eks], 1) for a, b in duvarlar for p in (a, b)})
    out = []
    for x in v:
        if not out or x - out[-1] > 0.8 * h:
            out.append(x)
    if len(out) > en_cok:                                  # uçlar kalır, aradakilerden rastgele
        ic = sorted(rng.choice(out[1:-1], en_cok - 2, replace=False).tolist())
        out = [out[0], *ic, out[-1]]
    return out


def cephe_olculeri(rng, mur, kd, ko, sec, duvarlar, plan_kutu, k_dis, h, tik_fn, tik, yaz_fn, sayi_fn, rg=None) -> tuple:
    """Seçilen kenarlarda cephe boyu ölçü sıraları. duvarlar: [(a, b)] kâğıt px. → (çizgiler, sayılar)."""
    rg = rng if rg is None else rg                         # görünüm akışı (çizim); seçimler rng
    bx0, by0, bx1, by1 = plan_kutu
    kalem = kd if sec["ayni_kalem"] else kl.Kalem(ko.renk_adi, ko.renk, max(1.0, ko.kalinlik * rng.uniform(0.7, 1.0)),
                                                    ko.yogunluk, ko.kursun)
    cm_h = rng.uniform(15, 30)                             # sayı değeri (cm / h)
    cizgiler, sayilar = [], []
    for kenar in sec["cephe_kenarlari"]:
        yatay = kenar in ("ust", "alt")
        isaret = -1 if kenar in ("ust", "sol") else 1
        taban = (by0 if kenar == "ust" else by1) if yatay else (bx0 if kenar == "sol" else bx1)

        def P(t, d):
            return (t, taban + isaret * d) if yatay else (taban + isaret * d, t)
        u = (1.0, 0.0) if yatay else (0.0, 1.0)
        n = (0.0, float(isaret)) if yatay else (float(isaret), 0.0)
        pts = _noktalar(duvarlar, kenar, h, rng)
        if len(pts) < 2:
            continue
        d = k_dis / 2 + (rng.uniform(0.35, 0.6) if sec["yakin"] else rng.uniform(0.8, 2.5)) * h
        aralik = rng.uniform(1.2, 2.4) * h
        sira_noktalari = [pts]
        if sec["sira"] >= 2:
            sira_noktalari.append([pts[0], pts[-1]] if sec["sira"] == 2 or len(pts) < 4 else
                                  [pts[0], *sorted(rng.choice(pts[1:-1], 1).tolist()), pts[-1]])
        if sec["sira"] >= 3:
            sira_noktalari.append([pts[0], pts[-1]])
        aci = 0.0 if yatay else (90.0 if rng.random() < 0.7 else -90.0)
        for j, sp in enumerate(sira_noktalari):
            dj = d + j * aralik
            tas = rng.uniform(0.0, 0.8, 2) * h
            p, q = P(sp[0] - tas[0], dj), P(sp[-1] + tas[1], dj)
            kl.cizgi(rg, mur, kalem, kl.el_cizgisi(rg, p, q, h, rng.uniform(0, 0.06), rng.normal(0, 0.05)), h)
            cizgiler.append((p, q, "cephe_olcu"))
            for t in sp:
                tik_fn(rg, mur, kalem, P(t, dj), u, n, h, tik)
            for t0, t1 in zip(sp, sp[1:]):
                if t1 - t0 < 1.2 * h:
                    continue
                boy = h * rng.uniform(0.8, 1.2)
                metin = sayi_fn(rng, (t1 - t0) / h * cm_h)
                kutu = yaz_fn(kalem if rng.random() < 0.8 else ko, metin, P((t0 + t1) / 2, dj + 0.6 * boy), boy, aci)
                if kutu:
                    sayilar.append({"metin": metin, "kutu": kutu, "hedef": None})
        if sec["uzatma"]:
            son = d + (len(sira_noktalari) - 1) * aralik + rng.uniform(0.2, 0.6) * h
            bas = rng.choice([0.0, k_dis / 2, k_dis / 2 + 0.3 * h])
            for t in pts:
                if rng.random() < 0.85:
                    p, q = P(t, bas), P(t, son)
                    kl.cizgi(rg, mur, kalem, kl.el_cizgisi(rg, p, q, h, 0.02), h)
                    cizgiler.append((p, q, "uzatma"))
    return cizgiler, sayilar


def uzaklik_noktalari(cizgiler, adim=6):
    """Test / denetim: çizgiler boyunca örnek noktalar (uçlardan %10 içeride)."""
    out = []
    for a, b, _ in cizgiler:
        L = math.dist(a, b)
        for t in np.linspace(0.1, 0.9, max(3, int(L / adim))):
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out
