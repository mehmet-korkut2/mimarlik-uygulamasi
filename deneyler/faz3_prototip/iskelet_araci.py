"""Doğru iskelet aracı: elle konmuş taslağı fotoğraftaki mürekkebe oturtur ve kontrol görseli üretir.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/faz3_prototip/iskelet_araci.py izgara <kod> [x0 y0 x1 y1]
    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/faz3_prototip/iskelet_araci.py oturt <kod>

Taslak `dogru_iskelet/<kod>_taslak.json` (elle, Claude) → oturtulmuş `dogru_iskelet/<kod>.json` + kontrol görseli
(`gorseller/`, .gitignore'da; görsel depoya girmez). Bu araç doğru cevabı hazırlar; Aşama 1 yöntemi DEĞİLDİR
ve Aşama 1 bunu kullanmaz.

Taslak biçimi (piksel, özgün fotoğraf):
  duvarlar: [{id, a: [x, y], b: [x, y], cizgi: "tek" | "cift" | "yok", kalinlik_px (cift için yaklaşık), emin, not}]
     "yok": çizgisi olmayan oda sınırı (açık uç); oturtulmaz, başka duvarın ucunu da çekmez.
     Duvar köşeden köşeye bir kenar; kapı/pencere boşluğu duvarın içinde aralıktır. Çift çizgili duvar = TEK duvar,
     a–b orta çizgisi.
  acikliklar: [{id, duvar, a, b, tur: "kapi" | "pencere" | "bosluk", emin, not}]  a, b duvar üstünde (izdüşürülür)
  odalar: [{ad, duvarlar: [id, ...] (çevre sırasıyla), emin, not}]
  varsayim: true → krokide belirsiz, konan yer varsayım (kullanıcı/mimar kararı bekler); görselde turuncu.
  ortak duvar: iki odanın listesinde de geçen duvar.
  kolonlar: [{id, a, b (karşı köşeler), emin, not}] taralı dolu blok; oturtulmaz.
Oturtma: her duvar çizgisi (çiftte iki çizgi birlikte) uçları ayrı ayrı ±R px kaydırılarak koyuluğu en yüksek konuma
alınır (uç sınıra dayanırsa ±2R ile yeniden); çiftte iki dış kenar (çizgi koyuluğu − 4 px dışının koyuluğu) ve kalınlık ±%35 aranır. Sonra uçlar: başka bir duvarın oturtulmuş doğrusuna R'den yakın uç, iki doğrunun
kesişimine taşınır (köşe ve T birleşimi). Açıklık uçları duvar doğrusuna izdüşürülür.
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
ISKELET = KLASOR / "dogru_iskelet"
GORSEL = KLASOR / "gorseller"     # .gitignore'da; görsel depoya girmez
FOTO = {"01": "ornekler/01_kolay_tek_oda_180x140.jpg", "02": "ornekler/02_kolay_tek_oda_300x240.jpg",
        "03": "ornekler/03_orta_egik_duvar.jpg", "04": "ornekler/04_orta_oda2_wc.jpg",
        "05": "ornekler/05_zor_oda3_balkon.jpg", "06": "ornekler/06_zor_salon_balkon.jpg",
        "07": "ornekler/07_zor_sauna_yan_cekilmis.jpg", "i03": "ornekler/internet/i03_duvar_kalinlikli_7x9.jpg",
        "i04": "ornekler/internet/i04_portekizce_yan_donmus.jpg",
        "i05": "ornekler/internet/i05_fransizca_1310_1300_hata.jpg"}
# Renk körü dostu (Okabe–Ito): emin duvar koyu mavi, emin değil turuncu, açıklık pembe/mor, oda yazısı yeşil
OTURMA_ESIGI = 40.0   # oturtulmuş tek çizginin ortalama koyuluğu bundan azsa "oturmadı" (elle bakılmalı)
EMIN, EMIN_DEGIL, ACIKLIK, ODA = (178, 114, 0), (0, 159, 230), (167, 121, 204), (115, 158, 0)


def koyuluk(bgr) -> np.ndarray:
    """Renkten bağımsız mürekkep koyuluğu (0–255): kâğıt arka planı (kapanış) − gri."""
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    k = max(15, int(0.015 * max(gri.shape))) | 1
    zemin = cv2.morphologyEx(gri, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return cv2.GaussianBlur(cv2.subtract(zemin, gri), (3, 3), 0).astype(np.float32)


def _ornek(harita, a, b, n=80):
    t = np.linspace(0.1, 0.9, n)
    x = a[0] + (b[0] - a[0]) * t
    y = a[1] + (b[1] - a[1]) * t
    return cv2.remap(harita, x.astype(np.float32)[None], y.astype(np.float32)[None], cv2.INTER_LINEAR,
                     borderValue=0)[0]


def _birim_normal(a, b):
    u = np.subtract(b, a, dtype=float)
    u /= np.linalg.norm(u)
    return u, np.array([-u[1], u[0]])


def cizgi_oturt(harita, a, b, R, cift_kalinlik=None):
    """→ (a', b', kalınlık') orta çizgi. Uçlar normal boyunca ayrı ayrı kaydırılır."""
    a, b = np.array(a, float), np.array(b, float)
    _, n = _birim_normal(a, b)
    kalinliklar = [None] if not cift_kalinlik else \
        np.arange(max(2, 0.65 * cift_kalinlik), 1.35 * cift_kalinlik + 1, 1.0)
    en, sec = -1.0, (a, b, cift_kalinlik)
    for da in range(-R, R + 1):
        for db in range(-R, R + 1):
            a2, b2 = a + da * n, b + db * n
            for k in kalinliklar:
                if k is None:
                    s = _ornek(harita, a2, b2).mean()
                else:
                    # dış kenar: çizgi koyu, hemen dışı açık (taralı iç her kalınlıkta koyu olduğu için fark)
                    s = min(_ornek(harita, a2 + sg * k / 2 * n, b2 + sg * k / 2 * n).mean()
                            - _ornek(harita, a2 + sg * (k / 2 + 4) * n, b2 + sg * (k / 2 + 4) * n).mean()
                            for sg in (1, -1))
                if s > en:
                    en, sec = s, (a2, b2, k)
    return sec


def _kesisim(p, r, q, s):
    d = r[0] * s[1] - r[1] * s[0]
    if abs(d) < 1e-9:
        return None
    t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / d
    return p + t * r


def oturt(kod):
    taslak = json.loads((ISKELET / f"{kod}_taslak.json").read_text(encoding="utf-8"))
    bgr = cv2.imread(str(REPO / FOTO[kod]))
    harita = koyuluk(bgr)
    R = max(8, int(round(0.007 * max(bgr.shape[:2]))))
    duv = {}
    for w in taslak["duvarlar"]:
        if w.get("cizgi") == "yok":
            duv[w["id"]] = dict(w, a=np.array(w["a"], float), b=np.array(w["b"], float), kalinlik_px=None,
                                kayma_px=0.0)
            continue
        k0 = w.get("kalinlik_px") if w.get("cizgi") == "cift" else None
        a, b, k = cizgi_oturt(harita, w["a"], w["b"], R, k0)
        _, n0 = _birim_normal(w["a"], w["b"])
        if max(abs(np.dot(a - w["a"], n0)), abs(np.dot(b - w["b"], n0))) >= R - 0.5:   # sınıra dayandı
            a, b, k = cizgi_oturt(harita, w["a"], w["b"], 2 * R, k0)
        if k is None:
            puan = float(_ornek(harita, a, b).mean())
        else:                                   # çift: iki kenar çizgisinin zayıfı
            _, n1 = _birim_normal(a, b)
            puan = float(min(_ornek(harita, a + sg * k / 2 * n1, b + sg * k / 2 * n1).mean() for sg in (1, -1)))
        duv[w["id"]] = dict(w, a=a, b=b, kalinlik_px=None if k is None else float(k),
                            kayma_px=float(max(np.linalg.norm(a - w["a"]), np.linalg.norm(b - w["b"]))),
                            koyuluk=round(puan, 1), oturmadi=puan < OTURMA_ESIGI)
    # uçları komşu doğrularla kesiştir
    # (çizgiler sabit: hesap oturtulmuş doğrularla; yeni uçlar en sonda yazılır, böylece sıra etkisi yok)
    sabit = {i: (w["a"].copy(), w["b"].copy()) for i, w in duv.items()}
    yeni_uclar = {}
    for i, w in duv.items():
        wa, wb = sabit[i]
        for uc, p in (("a", wa), ("b", wb)):
            en, yeni = 2.5 * R, None
            for j, o in duv.items():
                if j == i or o.get("cizgi") == "yok":
                    continue
                oa, ob = sabit[j]
                u, n = _birim_normal(oa, ob)
                L = np.linalg.norm(ob - oa)
                t = np.dot(p - oa, u)
                dik = abs(np.dot(p - oa, n))
                if -2.5 * R <= t <= L + 2.5 * R and dik < en:
                    q = _kesisim(wa, wb - wa, oa, ob - oa)
                    diger = wb if uc == "a" else wa
                    if q is not None and np.linalg.norm(q - p) < 3 * R and \
                            np.linalg.norm(q - diger) > 0.5 * np.linalg.norm(wb - wa):
                        en, yeni = dik, q
            if yeni is not None:
                yeni_uclar[(i, uc)] = yeni
    for (i, uc), q in yeni_uclar.items():
        duv[i][uc] = q
    ack = []
    for o in taslak.get("acikliklar", []):
        w = duv[o["duvar"]]
        u, _ = _birim_normal(w["a"], w["b"])
        pr = [w["a"] + np.dot(np.subtract(o[x], w["a"]), u) * u for x in ("a", "b")]
        ack.append(dict(o, a=pr[0], b=pr[1]))
    sonuc = {k: v for k, v in taslak.items() if k not in ("duvarlar", "acikliklar")}
    yuv = lambda p: [round(float(p[0]), 1), round(float(p[1]), 1)]  # noqa: E731
    sonuc["oturtma"] = {"R_px": R, "yontem": "iskelet_araci.oturt (koyuluk, uçlar ayrı ±R, çift: iki dış kenar, çizgi − 4 px dışı, kalınlık ±%35)"}
    sonuc["duvarlar"] = [dict(w, a=yuv(w["a"]), b=yuv(w["b"]), kayma_px=round(w["kayma_px"], 1),
                              kalinlik_px=None if w["kalinlik_px"] is None else round(w["kalinlik_px"], 1))
                         for w in duv.values()]
    sonuc["acikliklar"] = [dict(o, a=yuv(o["a"]), b=yuv(o["b"])) for o in ack]
    (ISKELET / f"{kod}.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    kontrol(kod, sonuc, bgr)
    for w in sonuc["duvarlar"]:
        if w.get("cizgi") != "yok":
            print(f"{w['id']}: kayma {w['kayma_px']} px, koyuluk {w['koyuluk']}" + (" OTURMADI" if w["oturmadi"] else "")
                  + (f", kalınlık {w['kalinlik_px']} px" if w["kalinlik_px"] else ""))


def kontrol(kod, sk, bgr):
    """Fotoğrafın soluklaştırılmış hali üstünde oturtulmuş iskelet → scratchpad/kontrol_<kod>.png."""
    img = cv2.addWeighted(bgr, 0.55, np.full_like(bgr, 255), 0.45, 0)
    olc = max(bgr.shape[:2]) / 1600
    kal = max(2, int(3 * olc))
    duv = {w["id"]: w for w in sk["duvarlar"]}
    for w in sk["duvarlar"]:
        renk = EMIN if w.get("emin", True) and not w.get("varsayim") else EMIN_DEGIL
        a, b = np.array(w["a"]), np.array(w["b"])
        if w.get("cizgi") == "yok":
            for t in np.linspace(0, 1, 16)[::2]:
                p, q = a + t * (b - a), a + min(1, t + 1 / 30) * (b - a)
                cv2.line(img, tuple(map(int, p)), tuple(map(int, q)), renk, kal, cv2.LINE_AA)
        elif w.get("kalinlik_px"):
            _, n = _birim_normal(a, b)
            for s in (1, -1):
                o = s * w["kalinlik_px"] / 2 * n
                cv2.line(img, tuple(map(int, a + o)), tuple(map(int, b + o)), renk, max(1, kal - 1), cv2.LINE_AA)
        else:
            cv2.line(img, tuple(map(int, a)), tuple(map(int, b)), renk, kal, cv2.LINE_AA)
        m = (a + b) / 2
        cv2.putText(img, w["id"], tuple(map(int, m + 6 * olc)), cv2.FONT_HERSHEY_SIMPLEX, 0.6 * olc, renk,
                    max(1, int(1.5 * olc)), cv2.LINE_AA)
    for o in sk.get("acikliklar", []):
        renk = ACIKLIK if o.get("emin", True) else EMIN_DEGIL
        a, b = tuple(map(int, o["a"])), tuple(map(int, o["b"]))
        cv2.line(img, a, b, (255, 255, 255), kal + 4, cv2.LINE_AA)
        cv2.line(img, a, b, renk, kal, cv2.LINE_AA)
        for p in (a, b):
            cv2.circle(img, p, kal + 3, renk, -1, cv2.LINE_AA)
        cv2.putText(img, f"{o['id']} {o['tur']}", (a[0] + 8, a[1] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55 * olc,
                    renk, max(1, int(1.5 * olc)), cv2.LINE_AA)
    for k in sk.get("kolonlar", []):
        renk = EMIN if k.get("emin", True) else EMIN_DEGIL
        cv2.rectangle(img, tuple(map(int, k["a"])), tuple(map(int, k["b"])), renk, kal, cv2.LINE_AA)
        cv2.line(img, tuple(map(int, k["a"])), tuple(map(int, k["b"])), renk, max(1, kal - 1), cv2.LINE_AA)
        cv2.putText(img, k["id"], (int(k["b"][0]) + 4, int(k["a"][1]) + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.55 * olc,
                    renk, max(1, int(1.5 * olc)), cv2.LINE_AA)
    for r in sk.get("odalar", []):
        pts = np.array([duv[i]["a"] for i in r["duvarlar"]] + [duv[i]["b"] for i in r["duvarlar"]])
        c = pts.mean(axis=0)
        renk = ODA if r.get("emin", True) else EMIN_DEGIL
        cv2.putText(img, r["ad"], tuple(map(int, c)), cv2.FONT_HERSHEY_SIMPLEX, 0.9 * olc, renk,
                    max(2, int(2 * olc)), cv2.LINE_AA)
    GORSEL.mkdir(exist_ok=True)
    cv2.imwrite(str(GORSEL / f"kontrol_{kod}_tam.png"), img)
    pts = np.array([p for w in sk["duvarlar"] for p in (w["a"], w["b"])])
    pay = int(0.06 * max(bgr.shape[:2]))
    x0, y0 = np.maximum(pts.min(axis=0).astype(int) - pay, 0)
    x1, y1 = pts.max(axis=0).astype(int) + pay
    cv2.imwrite(str(GORSEL / f"kontrol_{kod}.png"), img[y0:y1, x0:x1])


def izgara(kod, kutu=None):
    """Koordinat okumak için ızgaralı görsel (scratchpad). kutu verilirse o kesit, tam çözünürlükte 50 px ızgara."""
    bgr = cv2.imread(str(REPO / FOTO[kod]))
    yuk, gen = bgr.shape[:2]
    x0, y0, x1, y1 = kutu or (0, 0, gen, yuk)
    img = bgr[y0:y1, x0:x1].copy()
    adim = 50 if kutu else 100
    olc = 1.0 if kutu else max(gen, yuk) / 1400
    for x in range((x0 // adim + 1) * adim, x1, adim):
        cv2.line(img, (x - x0, 0), (x - x0, y1 - y0), (0, 0, 255) if x % 500 == 0 else (60, 200, 60), 1)
        cv2.putText(img, str(x), (x - x0 + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45 * olc, (0, 0, 200), 1)
    for y in range((y0 // adim + 1) * adim, y1, adim):
        cv2.line(img, (0, y - y0), (x1 - x0, y - y0), (0, 0, 255) if y % 500 == 0 else (60, 200, 60), 1)
        cv2.putText(img, str(y), (2, y - y0 - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45 * olc, (0, 0, 200), 1)
    ad = f"izgara_{kod}" + (f"_{x0}_{y0}" if kutu else "") + ".png"
    GORSEL.mkdir(exist_ok=True)
    cv2.imwrite(str(GORSEL / ad), img)
    print(GORSEL / ad)


if __name__ == "__main__":
    if sys.argv[1] == "izgara":
        izgara(sys.argv[2], tuple(map(int, sys.argv[3:7])) if len(sys.argv) > 3 else None)
    else:
        oturt(sys.argv[2])
