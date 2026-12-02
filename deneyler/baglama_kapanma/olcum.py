"""Kapanmayla bağlama: 01–02 tanısı, yapay kapatılmış kopyalar, sentetik kapalı odalar. Seçici ve eleyici yan yana.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/baglama_kapanma/olcum.py
Çıktı: sonuclar/olcum.json (yalnız sayılar). RAPOR.md bu çıktıdan yazıldı.

Sayı başına sonuç: "dogru" | "yanlis" | "belirsiz" (seçici seçmedi / eleyici sordu) | "yok" (bağlama yok).
Bugünkü bağlamaya göre: düzeltilen (bugünkü yanlış -> doğru), bozulan (bugünkü doğru -> yanlış),
soruya giden doğru (bugünkü doğru -> belirsiz/sor).

Yapay kapatılmış kopya: doğru atamanın artığı (çizim hatası) bir yatay ve bir dikey dış hat kenarına yüklenir (o
kenardaki en büyük sayının değeri değişir); her (yatay, dikey) kenar çifti bir kopya. Adaylar ve bugünkü bağlama
gerçek 01–02'ninki (yalnız değerler değişir).

Sentetik kapalı oda (kod içinde üretilir, görüntü yok): dikdörtgen + 0–2 köşe girintisi (4–8 kenar, 5 cm'lik
katlar), kenarların %25'i kapılı (parça, 90, parça). Her parçaya bir sayı (değer = boy), sayı parçanın ortasından
25 cm dışarıda. Bugünkü bağlama p olasılıkla yanlış (sayıya en yakın ikinci parça), yoksa doğru; tik %40 olasılıkla
var ve doğru parçayı gösterir; adaylar 01–02'deki gibi (bugünkü, tik, en yakın iki parça). p = 0,25 ve 0,40
(01–02'de bugünkü hata oranı ~%40). Bu gürültü modeli bir varsayımdır.
"""

import json
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR))

from kapanma import Kenar, Problem, Sayi, artik, eleyici, kombinasyonlar, secici, tani  # noqa: E402

TOHUM = 20261202
SENTETIK_N = 300


def degerlendir(p: Problem, atama: dict, sorulan: set) -> Counter:
    c = Counter()
    for s in p.sayilar:
        a = atama.get(s.ad)
        if s.ad in sorulan:
            durum = "belirsiz"
        elif a is None:
            durum = "yok"
        else:
            durum = "dogru" if a == s.dogru else "yanlis"
        c[durum] += 1
        b_dogru = s.bugunku == s.dogru
        if not b_dogru and durum == "dogru":
            c["duzeltilen"] += 1
        if b_dogru and durum == "yanlis":
            c["bozulan"] += 1
        if b_dogru and durum == "belirsiz":
            c["soruya_giden_dogru"] += 1
    c["sayi"] = len(p.sayilar)
    c["bugunku_dogru"] = sum(s.bugunku == s.dogru for s in p.sayilar)
    c["dogru_adaylarda"] = sum(s.dogru in s.adaylar for s in p.sayilar)
    return c


def calistir(p: Problem) -> dict:
    t0 = time.perf_counter()
    ks = kombinasyonlar(p)
    sec, ele = secici(p, ks), eleyici(p, ks)
    sure = time.perf_counter() - t0
    return {"tani": tani(p, ks),
            "secici": dict(degerlendir(p, sec.atama, sec.belirsiz)) | {"tam_kapanmadi": sec.tam_kapanmadi,
                                                                        "skor": sec.skor},
            "eleyici": dict(degerlendir(p, ele.atama, ele.sor)) | {"esik": ele.esik, "kalan": ele.kalan,
                                                                   "hicbiri_kalmadi": ele.hicbiri_kalmadi},
            "bugunku": dict(degerlendir(p, {s.ad: s.bugunku for s in p.sayilar}, set())),
            "sure_ms": round(sure * 1000, 2)}


# --- Yapay kapatılmış kopyalar ------------------------------------------------------------------------------

def kapatilmis_kopyalar(kod: str):
    from veri import problem
    p = problem(kod)
    dogru = {s.ad: s.dogru for s in p.sayilar}
    rx, ry = artik(p, dogru)
    sahibi = {}
    for s in p.sayilar:
        sahibi.setdefault(s.dogru, []).append(s)
    yatay = [k for k in p.kenarlar if k.yon[0]]
    dikey = [k for k in p.kenarlar if k.yon[1]]
    for kx in yatay:
        for ky in dikey:
            degerler = {s.ad: s.deger for s in p.sayilar}
            tamam = True
            for k, r, eksen in ((kx, rx, 0), (ky, ry, 1)):
                sayilar = [s for pid in k.parcalar for s in sahibi.get(pid, [])]
                if not sayilar:
                    tamam = False
                    break
                s = max(sayilar, key=lambda x: x.deger)
                degerler[s.ad] = degerler[s.ad] - k.yon[eksen] * r
                if degerler[s.ad] <= 0:
                    tamam = False
            if tamam:
                q = problem(kod, degerler)
                assert artik(q, dogru) == (0.0, 0.0), (kod, kx.id, ky.id, artik(q, dogru))
                yield f"{kx.id}+{ky.id}", q


# --- Sentetik kapalı odalar ---------------------------------------------------------------------------------

def _oda(rng):
    """Saat yönünde (görüntü koordinatı, y aşağı) dik açılı çokgen köşeleri."""
    W, H = rng.randrange(200, 601, 10), rng.randrange(200, 501, 10)
    koseler = {"sol_ust": [(0, 0)], "sag_ust": [(W, 0)], "sag_alt": [(W, H)], "sol_alt": [(0, H)]}
    for kose in rng.sample(list(koseler), rng.choice([0, 1, 2])):
        a, b = rng.randrange(40, W // 3 + 1, 5), rng.randrange(40, H // 3 + 1, 5)
        x, y = koseler[kose][0]
        sx, sy = (1 if x == 0 else -1), (1 if y == 0 else -1)
        # girinti: köşeyi kesen dikdörtgen; saat yönü sırasını koru
        if kose in ("sol_ust", "sag_alt"):
            koseler[kose] = [(x, y + sy * b), (x + sx * a, y + sy * b), (x + sx * a, y)]
        else:
            koseler[kose] = [(x + sx * a, y), (x + sx * a, y + sy * b), (x, y + sy * b)]
    return [v for k in ("sol_ust", "sag_ust", "sag_alt", "sol_alt") for v in koseler[k]]


def _mesafe(p, a, b):
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    t = max(0.0, min(1.0, ((p[0] - x1) * dx + (p[1] - y1) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (x1 + t * dx, y1 + t * dy))


def sentetik(rng, p_yanlis: float) -> Problem:
    v = _oda(rng)
    kenarlar, parcalar, sayilar = [], {}, []
    cx = sum(x for x, _ in v) / len(v)
    cy = sum(y for _, y in v) / len(v)
    for i, (a, b) in enumerate(zip(v, v[1:] + v[:1])):
        boy = round(math.dist(a, b))
        yon = (int(math.copysign(1, b[0] - a[0])) if b[0] != a[0] else 0,
               int(math.copysign(1, b[1] - a[1])) if b[1] != a[1] else 0)
        if boy >= 160 and rng.random() < 0.25:
            sol = rng.randrange(20, boy - 90 - 20 + 1, 5)
            boylar = [sol, 90, boy - 90 - sol]
        else:
            boylar = [boy]
        pids, bas = [], 0
        for j, bb in enumerate(boylar):
            pid = f"K{i}.{j}"
            p0 = (a[0] + yon[0] * bas, a[1] + yon[1] * bas)
            p1 = (a[0] + yon[0] * (bas + bb), a[1] + yon[1] * (bas + bb))
            parcalar[pid] = (p0, p1)
            orta = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            n = (yon[1], -yon[0])                      # bir normal; odanın dışına bakanı seç
            if (orta[0] + n[0] - cx) ** 2 + (orta[1] + n[1] - cy) ** 2 < (orta[0] - cx) ** 2 + (orta[1] - cy) ** 2:
                n = (-n[0], -n[1])
            sayilar.append((f"s{i}.{j}", bb, (orta[0] + 25 * n[0], orta[1] + 25 * n[1]), pid))
            pids.append(pid)
            bas += bb
        kenarlar.append(Kenar(f"K{i}", yon, pids))
    out = []
    for ad, deger, m, dogru in sayilar:
        yakin = sorted(parcalar, key=lambda q: _mesafe(m, *parcalar[q]))
        bugun = dogru if rng.random() >= p_yanlis else next(q for q in yakin if q != dogru)
        tik = dogru if rng.random() < 0.4 else None
        adaylar = [x for x in (bugun, tik, *yakin[:2]) if x]
        out.append(Sayi(ad, float(deger), list(dict.fromkeys(adaylar)), bugun, dogru))
    return Problem("sentetik", kenarlar, out)


def topla(sonuclar: list[dict], kip: str) -> dict:
    t = Counter()
    for r in sonuclar:
        for k, v in r[kip].items():
            if isinstance(v, (int, float)) and not isinstance(v, bool) and k not in ("skor", "esik", "kalan"):
                t[k] += v
        t["tam_kapanmadi"] += bool(r[kip].get("tam_kapanmadi"))
        t["hicbiri_kalmadi"] += bool(r[kip].get("hicbiri_kalmadi"))
    return dict(t)


def main():
    from veri import bugunku, problem
    rapor = {}
    print("== 01–02 (gerçek, çizim hatalı)")
    for kod in ("01", "02"):
        r = calistir(problem(kod))
        r["urun_sure_s"] = bugunku(kod)["sure_s"]
        rapor[kod] = r
        t = r["tani"]
        print(f"{kod}: {t['kombinasyon']} kombinasyon; doğru artık {t['dogru_artik']} (skor {t['dogru_skor']}), "
              f"doğru adaylarda {t['dogru_adaylarda']}, sıra {t['dogru_sira']}, daha iyi kapatan yanlış "
              f"{t['daha_iyi_yanlis']}, eşit {t['esit_yanlis']}; süre {r['sure_ms']} ms")
        for kip in ("bugunku", "secici", "eleyici"):
            print(f"   {kip:<8} {r[kip]}")

    print("\n== Yapay kapatılmış kopyalar")
    for kod in ("01", "02"):
        kopyalar = [(ad, calistir(q)) for ad, q in kapatilmis_kopyalar(kod)]
        rapor[f"{kod}_kapali"] = {"kopya": len(kopyalar), "secici": topla([r for _, r in kopyalar], "secici"),
                                  "eleyici": topla([r for _, r in kopyalar], "eleyici"),
                                  "bugunku": topla([r for _, r in kopyalar], "bugunku"),
                                  "dogru_sira": Counter(r["tani"]["dogru_sira"] for _, r in kopyalar),
                                  "sure_ms_ort": round(sum(r["sure_ms"] for _, r in kopyalar) / max(1, len(kopyalar)), 2)}
        print(f"{kod}: {len(kopyalar)} kopya; doğru sırası {dict(rapor[f'{kod}_kapali']['dogru_sira'])}")
        for kip in ("bugunku", "secici", "eleyici"):
            print(f"   {kip:<8} {rapor[f'{kod}_kapali'][kip]}")

    print("\n== Sentetik kapalı odalar")
    for p_yanlis in (0.25, 0.40):
        rng = random.Random(TOHUM)
        sonuc = [calistir(sentetik(rng, p_yanlis)) for _ in range(SENTETIK_N)]
        ad = f"sentetik_{p_yanlis}"
        rapor[ad] = {"oda": SENTETIK_N, "secici": topla(sonuc, "secici"), "eleyici": topla(sonuc, "eleyici"),
                     "bugunku": topla(sonuc, "bugunku"),
                     "dogru_sira_1": sum(r["tani"]["dogru_sira"] == 1 for r in sonuc),
                     "dogru_adaylarda_oda": sum(r["tani"]["dogru_adaylarda"] for r in sonuc),
                     "sure_ms_ort": round(sum(r["sure_ms"] for r in sonuc) / len(sonuc), 2),
                     "sure_ms_en_cok": max(r["sure_ms"] for r in sonuc)}
        print(f"p={p_yanlis}: {SENTETIK_N} oda; doğru 1. sırada {rapor[ad]['dogru_sira_1']} oda, doğru adaylarda "
              f"{rapor[ad]['dogru_adaylarda_oda']} oda; süre ort {rapor[ad]['sure_ms_ort']} ms")
        for kip in ("bugunku", "secici", "eleyici"):
            print(f"   {kip:<8} {rapor[ad][kip]}")
    (KLASOR / "sonuclar").mkdir(exist_ok=True)
    (KLASOR / "sonuclar" / "olcum.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1, default=str),
                                                     encoding="utf-8")


if __name__ == "__main__":
    main()
