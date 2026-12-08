"""Plan geometrisi ve içeriği (plan tohumu): karakter yüksekliği birimiyle (h = 1); görünüm aşaması kâğıda ölçekler.

Aynı plan tohumu → aynı odalar, duvarlar, açıklıklar, ölçü sayıları ve yazılar; görünüm (kâğıt, kalem, duvar stili,
fotoğraf) ayrı tohumla değişir. Küme ayrımı (eğitim / doğrulama / test) plan tohumuyla yapılır.

Çeşitlilik: 1–8 oda (dikdörtgen bölme; %40 hizalı kesim → artı birleşim), L biçimi, köşe girintisi, cumba (eğik yanlı
çıkıntı), pah (eğik duvar), kapı ve pencere açıklıkları, kolon; ölçü yoğunluğu seyrek / orta / kalabalık; zincir ölçü
(duvar 2–4 parçaya bölünür), toplam ölçü (dışta ikinci sıra), oda içi ölçü; Türkçe etiketler ağırlıklı.
"""

import math

import numpy as np

AYAR = {
    "boyut_h": ((22, 60), (18, 48)),       # planın genişlik / yükseklik aralığı (h cinsinden)
    "oda": (1, 8), "en_az_oda_h": 5.0,
    "hizali_kesim": 0.4, "l_bicimi": 0.35, "girinti": 0.45, "ikinci_girinti": 0.35, "cumba": 0.15, "pah": 0.2,
    "koridor": 0.35, "koridor_h": (2.4, 4.0),      # geliştirme seti (i01, i02, i07): orta koridor, kademeli dış hat
    "kapi_ic": 0.6, "kapi_dis": 0.3, "pencere_dis": 0.55, "kapi_h": (2.2, 3.8), "pencere_h": (2.0, 4.5),
    "kolon": 0.12,
    "yogunluk": {"seyrek": 0.25, "orta": 0.45, "kalabalik": 0.30},
    "olcu_olasiligi": {"seyrek": 0.45, "orta": 0.8, "kalabalik": 0.95},
    "zincir": {"seyrek": 0.05, "orta": 0.25, "kalabalik": 0.5},
    "toplam_olcu": {"seyrek": 0.1, "orta": 0.4, "kalabalik": 0.8},
    "oda_ici_olcu": {"seyrek": 0.0, "orta": 0.3, "kalabalik": 0.7},
    "ondalik": 0.2, "metre": 0.15,
    "etiket": 0.75, "yukseklik_notu": 0.35, "kapi_kodu": 0.3, "pencere_kodu": 0.25, "kalinlik_notu": 0.15,
    "x_isareti": 0.15, "esya": 0.35, "yabanci": 0.1, "kesikli": 0.15,
}
ODA_TR = ["Salon", "Yatak", "Mutfak", "WC", "Banyo", "Balkon", "Hol", "Antre", "Koridor", "Çocuk", "Oturma",
          "Yatak A", "Yatak B", "Kiler", "Giriş", "Teras", "Çalışma", "Ebeveyn", "Depo", "Lavabo"]
ODA_YABANCI = ["Chambre", "Cuisine", "Séjour", "Bedroom", "Kitchen", "Bath", "Living", "Garage"]


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x] for x in k], float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def _bsp(rng, x0, y0, x1, y1, n, en_az, hizali):
    odalar, kesimler = [(x0, y0, x1, y1)], {"x": [], "y": []}
    deneme = 0
    while len(odalar) < n and deneme < 50:
        deneme += 1
        aday = [o for o in odalar if max(o[2] - o[0], o[3] - o[1]) >= 2 * en_az]
        if not aday:
            break
        o = aday[int(rng.integers(len(aday)))]
        eks = "x" if (o[2] - o[0]) >= (o[3] - o[1]) else "y"
        lo, hi = (o[0], o[2]) if eks == "x" else (o[1], o[3])
        uygun = [c for c in kesimler[eks] if lo + en_az <= c <= hi - en_az]
        c = float(uygun[int(rng.integers(len(uygun)))]) if uygun and rng.random() < hizali else \
            float(rng.uniform(lo + en_az, hi - en_az))
        kesimler[eks].append(c)
        odalar.remove(o)
        odalar += [(o[0], o[1], c, o[3]), (c, o[1], o[2], o[3])] if eks == "x" else \
                  [(o[0], o[1], o[2], c), (o[0], c, o[2], o[3])]
    return odalar


def _koridor_bsp(rng, W, H, n, en_az, hizali):
    """Planı uzun eksen boyunca dar bir koridor şeridiyle ikiye ayırır, iki yanı ayrı bölünür.
    Dönüş: (odalar, koridor odası)."""
    k = rng.uniform(*AYAR["koridor_h"])
    yatay = W >= H                                     # koridor uzun kenara paralel
    D = H if yatay else W
    c = rng.uniform(en_az, D - en_az - k)
    n1 = max(1, (n - 1) // 2)
    n2 = max(1, n - 1 - n1)
    if yatay:
        kor = (0.0, c, W, c + k)
        odalar = _bsp(rng, 0.0, 0.0, W, c, n1, en_az, hizali) + _bsp(rng, 0.0, c + k, W, H, n2, en_az, hizali)
    else:
        kor = (c, 0.0, c + k, H)
        odalar = _bsp(rng, 0.0, 0.0, c, H, n1, en_az, hizali) + _bsp(rng, c + k, 0.0, W, H, n2, en_az, hizali)
    return odalar + [kor], kor


def _kenarlar(odalar):
    """Oda kenarları → T / artı birleşimlerde bölünmüş duvar parçaları [(a, b, kaç oda)]."""
    ham = []
    for x0, y0, x1, y1 in odalar:
        ham += [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    noktalar = {p for e in ham for p in e}
    parcalar = {}
    for a, b in ham:
        yatay = abs(a[1] - b[1]) < 1e-9
        lo, hi = sorted((a[0], b[0]) if yatay else (a[1], b[1]))
        sabit = a[1] if yatay else a[0]
        kes = sorted({lo, hi} | {(p[0] if yatay else p[1]) for p in noktalar
                                 if abs((p[1] if yatay else p[0]) - sabit) < 1e-9 and lo < (p[0] if yatay else p[1]) < hi})
        for s, e in zip(kes, kes[1:]):
            k = ((round(s, 6), round(sabit, 6)), (round(e, 6), round(sabit, 6))) if yatay else \
                ((round(sabit, 6), round(s, 6)), (round(sabit, 6), round(e, 6)))
            parcalar[k] = parcalar.get(k, 0) + 1
    return [(a, b, n) for (a, b), n in parcalar.items()]


def _kose_odasi_sil(rng, odalar, x0, y0, x1, y1):
    """Bir köşe odasını siler (L biçimi)."""
    kose = [o for o in odalar if (abs(o[0] - x0) < 1e-9 or abs(o[2] - x1) < 1e-9)
            and (abs(o[1] - y0) < 1e-9 or abs(o[3] - y1) < 1e-9)]
    if not kose or len(odalar) < 3:
        return odalar
    o = kose[int(rng.integers(len(kose)))]
    return [r for r in odalar if r != o]


def _dis_koseler(duvarlar):
    """İki dış duvarın buluştuğu, biri yatay biri dikey olan köşeler → [(nokta, (i, uç), (j, uç))]."""
    uclar = {}
    for i, w in enumerate(duvarlar):
        if w["dis"]:
            for u in ("a", "b"):
                uclar.setdefault(w[u], []).append((i, u))
    out = []
    for p, v in uclar.items():
        if len(v) == 2:
            (i, ui), (j, uj) = v
            yi = abs(duvarlar[i]["a"][1] - duvarlar[i]["b"][1]) < 1e-9
            yj = abs(duvarlar[j]["a"][1] - duvarlar[j]["b"][1]) < 1e-9
            if yi != yj:
                out.append((p, (i, ui), (j, uj)))
    return out


def _girinti(rng, duvarlar):
    """Bir dış köşeyi içe doğru dikdörtgen çentikle değiştirir: iki duvar kısalır, iki yeni duvar eklenir."""
    koseler = _dis_koseler(duvarlar)
    rng.shuffle(koseler)
    for p, (i, ui), (j, uj) in koseler:
        wi, wj = duvarlar[i], duvarlar[j]
        Li, Lj = math.dist(wi["a"], wi["b"]), math.dist(wj["a"], wj["b"])
        if min(Li, Lj) < 6:
            continue
        di, dj = rng.uniform(0.2, 0.45) * Li, rng.uniform(0.2, 0.45) * Lj
        qs = []
        for w, u, d, L in ((wi, ui, di, Li), (wj, uj, dj, Lj)):
            diger = w["b"] if u == "a" else w["a"]
            q = (p[0] + (diger[0] - p[0]) * d / L, p[1] + (diger[1] - p[1]) * d / L)
            w[u] = q
            qs.append(q)
        r = (qs[0][0] + qs[1][0] - p[0], qs[0][1] + qs[1][1] - p[1])
        duvarlar += [{"a": qs[0], "b": r, "dis": True}, {"a": r, "b": qs[1], "dis": True}]
        return duvarlar, True
    return duvarlar, False


def _cumba(rng, duvarlar):
    """Uzun bir dış duvarın ortasına eğik yanlı çıkıntı (3 duvar) ekler; ana duvar ikiye bölünür."""
    aday = [i for i, w in enumerate(duvarlar) if w["dis"] and math.dist(w["a"], w["b"]) >= 9]
    if not aday:
        return duvarlar
    i = aday[int(rng.integers(len(aday)))]
    w = duvarlar[i]
    a, b = w["a"], w["b"]
    L = math.dist(a, b)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    n = (-u[1], u[0])
    merkez = w.get("merkez", (0, 0))
    dis = 1 if (a[0] - merkez[0]) * n[0] + (a[1] - merkez[1]) * n[1] > 0 else -1
    gen = rng.uniform(4, min(10, L - 3))
    t0 = rng.uniform(1.5, L - 1.5 - gen)
    d = rng.uniform(1.2, 2.8)
    P = lambda t, s=0.0: (a[0] + u[0] * t + n[0] * s * dis, a[1] + u[1] * t + n[1] * s * dis)  # noqa: E731
    yeni = [{"a": a, "b": P(t0), "dis": True}, {"a": P(t0), "b": P(t0 + d, d), "dis": True},
            {"a": P(t0 + d, d), "b": P(t0 + gen - d, d), "dis": True}, {"a": P(t0 + gen - d, d), "b": P(t0 + gen),
                                                                          "dis": True},
            {"a": P(t0 + gen), "b": b, "dis": True}]
    return duvarlar[:i] + yeni + duvarlar[i + 1:]


def _pah(rng, duvarlar):
    koseler = _dis_koseler(duvarlar)
    rng.shuffle(koseler)
    for p, (i, ui), (j, uj) in koseler:
        wi, wj = duvarlar[i], duvarlar[j]
        ust = 0.45 * min(math.dist(wi["a"], wi["b"]), math.dist(wj["a"], wj["b"]))
        if ust < 2.0:
            continue
        c = rng.uniform(2.0, ust)
        yeni = []
        for w, u in ((wi, ui), (wj, uj)):
            diger = w["b"] if u == "a" else w["a"]
            L = math.dist(p, diger)
            q = (p[0] + (diger[0] - p[0]) * c / L, p[1] + (diger[1] - p[1]) * c / L)
            w[u] = q
            yeni.append(q)
        duvarlar.append({"a": yeni[0], "b": yeni[1], "dis": True})
        return duvarlar
    return duvarlar


def _sayi(rng, cm):
    """Ölçü metni: cm tam sayı; bazen ondalık virgül, bazen metre."""
    if rng.random() < AYAR["metre"]:
        m = cm / 100
        return (f"{m:.2f}".rstrip("0").rstrip(".") if rng.random() < 0.5 else f"{m:.1f}").replace(".", ",") + \
            (" m" if rng.random() < 0.5 else "m" if rng.random() < 0.5 else "")
    if rng.random() < AYAR["ondalik"]:
        return f"{int(cm)},{int(rng.integers(1, 10))}"
    return str(int(cm))


def plan_uret(tohum: int) -> dict:
    rng = np.random.default_rng([tohum, 1])
    W = rng.uniform(*AYAR["boyut_h"][0])
    H = rng.uniform(*AYAR["boyut_h"][1])
    n = int(rng.integers(AYAR["oda"][0], AYAR["oda"][1] + 1))
    p = {"oda_hedef": n}
    kor = None
    if n >= 3 and min(W, H) >= 2 * AYAR["en_az_oda_h"] + AYAR["koridor_h"][1] and rng.random() < AYAR["koridor"]:
        odalar, kor = _koridor_bsp(rng, W, H, n, AYAR["en_az_oda_h"], AYAR["hizali_kesim"])
        p["koridor"] = True
    else:
        odalar = _bsp(rng, 0.0, 0.0, W, H, n, AYAR["en_az_oda_h"], AYAR["hizali_kesim"])
    if rng.random() < AYAR["l_bicimi"]:
        odalar, p["l_bicimi"] = _kose_odasi_sil(rng, odalar, 0, 0, W, H), True
    merkez = (W / 2, H / 2)
    duvarlar = [{"a": a, "b": b, "dis": k == 1, "merkez": merkez} for a, b, k in _kenarlar(odalar)]
    if rng.random() < AYAR["girinti"]:
        duvarlar, p["girinti"] = _girinti(rng, duvarlar)
        if p["girinti"] and rng.random() < AYAR["ikinci_girinti"]:
            duvarlar, p["ikinci_girinti"] = _girinti(rng, duvarlar)
    if rng.random() < AYAR["cumba"]:
        duvarlar, p["cumba"] = _cumba(rng, duvarlar), True
    if rng.random() < AYAR["pah"]:
        duvarlar, p["pah"] = _pah(rng, duvarlar), True
    for i, w in enumerate(duvarlar):
        w.pop("merkez", None)
        w["id"] = f"w{i}"
    # açıklıklar (duvar başına en çok bir)
    acikliklar = []
    for w in duvarlar:
        L = math.dist(w["a"], w["b"])
        tur = None
        if L >= 5.0:
            if not w["dis"] and rng.random() < AYAR["kapi_ic"]:
                tur = "kapi"
            elif w["dis"] and rng.random() < AYAR["pencere_dis"]:
                tur = "pencere"
            elif w["dis"] and rng.random() < AYAR["kapi_dis"]:
                tur = "kapi"
        if tur:
            g = min(rng.uniform(*(AYAR["kapi_h"] if tur == "kapi" else AYAR["pencere_h"])), L - 2.0)
            t0 = rng.uniform(1.0, max(1.0, L - 1.0 - g))
            acikliklar.append({"duvar": w["id"], "tur": tur, "t0": t0, "t1": t0 + g,
                               "kanat": 1 if rng.random() < 0.5 else -1, "kod": rng.random() < (
                                   AYAR["kapi_kodu"] if tur == "kapi" else AYAR["pencere_kodu"]),
                               "genislik_cm": int(rng.choice([70, 80, 90, 100, 120, 150]))})
    kolonlar = []
    if rng.random() < AYAR["kolon"]:
        for x0, y0, x1, y1 in odalar[:int(rng.integers(1, 3))]:
            s = rng.uniform(0.7, 1.3)
            kolonlar.append({"merkez": (x0 + s / 2, y0 + s / 2), "boy": s})
    # ölçü içeriği
    yog = _sec(rng, AYAR["yogunluk"])
    olculer = []
    for w in duvarlar:
        if rng.random() > AYAR["olcu_olasiligi"][yog]:
            continue
        L = math.dist(w["a"], w["b"])
        cm = L * rng.uniform(15, 30)
        if rng.random() < AYAR["zincir"][yog] and L >= 8:
            k = int(rng.integers(2, 5))
            kes = np.sort(rng.uniform(0.15, 0.85, k - 1))
            tl = [0.0, *kes.tolist(), 1.0]
            olculer.append({"duvar": w["id"], "tur": "zincir", "kesim": tl,
                            "metinler": [_sayi(rng, cm * (e - s)) for s, e in zip(tl, tl[1:])],
                            "sira": 1, "deger_cm": cm})
        else:
            olculer.append({"duvar": w["id"], "tur": "tek", "metinler": [_sayi(rng, cm)], "sira": 1, "deger_cm": cm})
        if w["dis"] and rng.random() < AYAR["toplam_olcu"][yog]:
            olculer.append({"duvar": w["id"], "tur": "tek", "metinler": [_sayi(rng, cm)], "sira": 2, "deger_cm": cm})
    etiketler = []
    for x0, y0, x1, y1 in odalar:
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        if kor is not None and (x0, y0, x1, y1) == kor:
            if rng.random() < AYAR["etiket"]:
                etiketler.append({"metin": "Koridor" if rng.random() < 0.6 else "Hol", "yer": c,
                                  "boy": rng.uniform(0.9, 1.3), "tur": "oda"})
            continue
        if rng.random() < AYAR["etiket"]:
            liste = ODA_YABANCI if rng.random() < AYAR["yabanci"] else ODA_TR
            etiketler.append({"metin": liste[int(rng.integers(len(liste)))], "yer": c, "boy": rng.uniform(1.0, 1.8),
                              "tur": "oda"})
        if rng.random() < AYAR["yukseklik_notu"]:
            etiketler.append({"metin": f"H={int(rng.integers(230, 300))}", "yer": (c[0], c[1] + 1.8), "boy": 0.9,
                              "tur": "not"})
        if rng.random() < AYAR["kalinlik_notu"]:
            etiketler.append({"metin": f"d={int(rng.choice([10, 13, 15, 20, 25]))}", "yer": (c[0] + 2, c[1] - 1.8),
                              "boy": 0.8, "tur": "not"})
        if rng.random() < AYAR["oda_ici_olcu"][yog]:
            etiketler.append({"metin": _sayi(rng, (x1 - x0) * rng.uniform(15, 30)), "yer": (c[0], c[1] - 1.6),
                              "boy": 0.9, "tur": "oda_olcu", "ok": (x1 - x0)})
        if rng.random() < AYAR["x_isareti"]:
            etiketler.append({"metin": "X", "yer": (x0 + rng.uniform(0.25, 0.75) * (x1 - x0),
                                                    y0 + rng.uniform(0.25, 0.75) * (y1 - y0)), "boy": 1.2, "tur": "x"})
        if rng.random() < AYAR["esya"]:
            etiketler.append({"tur": "esya", "yer": (x0 + rng.uniform(0.2, 0.6) * (x1 - x0),
                                                     y0 + rng.uniform(0.2, 0.6) * (y1 - y0)),
                              "bicim": "elips" if rng.random() < 0.5 else "dikdortgen", "boy": rng.uniform(1.2, 2.5)})
    kesikli = []
    if rng.random() < AYAR["kesikli"]:                 # teras / saçak sınırı: dış duvara paralel kesikli çizgi
        dis = [w for w in duvarlar if w["dis"]]
        w = dis[int(rng.integers(len(dis)))]
        kesikli.append({"duvar": w["id"], "ofset": rng.uniform(2.5, 5.0)})
    p.update({"oda": len(odalar), "yogunluk": yog, "boyut_h": [W, H]})
    return {"tohum": tohum, "odalar": odalar, "duvarlar": duvarlar, "acikliklar": acikliklar, "kolonlar": kolonlar,
            "olculer": olculer, "etiketler": etiketler, "kesikli": kesikli, "parametreler": p,
            "kutu": [min(min(w["a"][0], w["b"][0]) for w in duvarlar), min(min(w["a"][1], w["b"][1]) for w in duvarlar),
                     max(max(w["a"][0], w["b"][0]) for w in duvarlar), max(max(w["a"][1], w["b"][1]) for w in duvarlar)]}
