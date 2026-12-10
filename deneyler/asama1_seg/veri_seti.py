"""Veri seti yapısı (sentetik ve ileride gerçek): `dataset/<ad>/{images,masks,annotations,cad}/<id>.*`.

- images/<id>.jpg   fotoğraf
- masks/<id>.png    sınıf maskesi, uint8 (`sentetik.SINIFLAR`: 0 arka, 1 duvar, 2 kapı, 3 pencere, 4 kolon)
- annotations/<id>.json  etiket: bütün üretim parametreleri ve tohumlar, duvar orta çizgileri, açıklıklar, sayılar
- cad/<id>.dxf      (ileride gerçek veri: mimarın AutoCAD çizimi)
- bolunme.csv       id, plan_tohumu, küme (egitim / dogrulama / test); istatistik.json

Küme ayrımı PLAN düzeyinde: küme yalnız plan tohumundan (`kume`) belirlenir; aynı planın bütün görünümleri aynı kümede
(sızıntı yok). Görüntü kayıtta eğitim çözünürlüğüne (`--uzun-kenar`, varsayılan 1024) küçültülür; maske o
çözünürlükte ortak tanımla (`sentetik.maske.maske_ciz`) YENİDEN çizilir (küçültülmez: G = max(3 px, 0,3 h) kaydedilen
görüntünün pikselinde geçerli olsun). Asıl çıkış boyutu etikette (`boyut_asil`).

`dataset/` git dışı ve gizlilik kancasında. Açıklama: `VERI_SETI.md`.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.veri_seti sentetik_v2 <plan sayısı> \
        --gorunum 2 --surec 10
"""

import argparse
import csv
import hashlib
import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
KOK = REPO / "dataset"
ALT = ("images", "masks", "annotations", "cad")
ORAN = (0.8, 0.1, 0.1)


def kume(plan_tohumu: int) -> str:
    """Plan tohumu → küme (sabit, sıradan bağımsız)."""
    v = int(hashlib.sha256(f"plan-{plan_tohumu}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "egitim" if v < ORAN[0] else "dogrulama" if v < ORAN[0] + ORAN[1] else "test"


def kimlik(plan_tohumu: int, gorunum: int) -> str:
    return f"p{plan_tohumu:06d}_g{gorunum}"


def klasor_hazirla(ad: str, kok: Path = KOK) -> Path:
    d = Path(kok) / ad
    for a in ALT:
        (d / a).mkdir(parents=True, exist_ok=True)
    return d


def olcekle(ornek: dict, uzun_kenar: int | None) -> dict:
    """Görüntüyü küçült / büyüt, etiketi ölçekle, maskeyi o çözünürlükte yeniden çiz."""
    from deneyler.asama1_seg.sentetik.maske import maske_ciz
    g, e = ornek["goruntu"], json.loads(json.dumps(ornek["etiket"]))
    if not uzun_kenar:
        return ornek
    f = uzun_kenar / max(g.shape[:2])
    g2 = cv2.resize(g, (round(g.shape[1] * f), round(g.shape[0] * f)),
                    interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
    S = lambda p: [p[0] * f, p[1] * f]  # noqa: E731
    for w in e["duvarlar"]:
        w["a"], w["b"], w["kalinlik_px"] = S(w["a"]), S(w["b"]), w["kalinlik_px"] * f
        if "kalem_px" in w:                               # sürüm 4
            w["kalem_px"] *= f
    for o in e["acikliklar"]:
        o["a"], o["b"] = S(o["a"]), S(o["b"])
    for k in e["kolonlar"]:
        k["kose"] = [S(q) for q in k["kose"]]
    for y in e["sayilar"] + e["yazilar"]:
        y["kutu"] = [v * f for v in y["kutu"]]
    for c in e.get("olcu_cizgileri", []) + e.get("cerceve_cizgileri", []) + e.get("olcu_ogeleri", []):
        c["a"], c["b"] = S(c["a"]), S(c["b"])
    if "kagit_koseleri" in e:                             # sürüm 4 (duvarlar_kagit kâğıt px'te kalır)
        e["kagit_koseleri"] = [S(q) for q in e["kagit_koseleri"]]
    e["cizgiler_olcekli"] = True                          # sentetik_v4_10k bundan önce üretildi: çizgiler asıl boyutta
    e["boyut_asil"], e["boyut"], e["h"] = e["boyut"], [g2.shape[1], g2.shape[0]], e["h"] * f
    m = maske_ciz(g2.shape[:2], e["duvarlar"], e["h"], e["acikliklar"], e["kolonlar"], olcu=e.get("olcu_ogeleri", ()))
    return {"goruntu": g2, "maske": m, "etiket": e}


def yaz(d: Path, kid: str, goruntu, maske, etiket: dict) -> None:
    if goruntu.shape[:2] != maske.shape:
        raise ValueError(f"{kid}: görüntü {goruntu.shape[:2]} ≠ maske {maske.shape}")
    cv2.imwrite(str(d / "images" / f"{kid}.jpg"), goruntu, [cv2.IMWRITE_JPEG_QUALITY, 95])
    cv2.imwrite(str(d / "masks" / f"{kid}.png"), maske)
    (d / "annotations" / f"{kid}.json").write_text(json.dumps(etiket, ensure_ascii=False), encoding="utf-8")


def oku(d: Path, kid: str) -> dict:
    g = cv2.imread(str(Path(d) / "images" / f"{kid}.jpg"), cv2.IMREAD_COLOR)
    m = cv2.imread(str(Path(d) / "masks" / f"{kid}.png"), cv2.IMREAD_UNCHANGED)
    if g is None or m is None:
        raise FileNotFoundError(f"{d}: {kid} eksik")
    e = Path(d) / "annotations" / f"{kid}.json"
    return {"goruntu": g, "maske": m, "etiket": json.loads(e.read_text(encoding="utf-8")) if e.exists() else {}}


def kimlikler(d: Path, kume_adi: str | None = None) -> list[str]:
    """Görüntüsü ve maskesi olan örnekler (sıralı); kume_adi verilirse yalnız o küme (bolunme.csv)."""
    d = Path(d)
    ids = sorted(p.stem for p in (d / "images").glob("*.jpg") if (d / "masks" / f"{p.stem}.png").exists())
    if kume_adi is None:
        return ids
    b = bolunme(d)
    return [i for i in ids if b.get(i) == kume_adi]


def bolunme(d: Path) -> dict[str, str]:
    f = Path(d) / "bolunme.csv"
    if not f.exists():
        return {}
    with f.open(encoding="utf-8") as fh:
        return {r["id"]: r["kume"] for r in csv.DictReader(fh)}


def _bir(arg):
    plan, gorunum, d, uzun, *sv = arg                    # sv: [seviye] (A4 seviye veri setleri)
    from deneyler.asama1_seg.sentetik import uret
    kid = kimlik(plan, gorunum)
    o = olcekle(uret(plan, gorunum, seviye=sv[0]) if sv else uret(plan, gorunum), uzun)
    yaz(Path(d), kid, o["goruntu"], o["maske"], o["etiket"])
    e, m = o["etiket"], o["maske"]
    p = e["parametreler"]
    return {"id": kid, "plan_tohumu": plan, "kume": kume(plan), "stil": p["cizim"]["duvar_stili"],
            "kagit": p["kagit"]["tur"], "kagit_rengi": p["kagit"]["renk"], "desen_belirgin": p["kagit"]["desen_belirgin"],
            "murekkep": p["cizim"]["duvar_kalemi"]["renk"], "olcu_kalemi": p["cizim"]["olcu_kalemi"],
            "zemin": p["sahne"]["zemin"], "asil_uzun_kenar": p["fotograf"]["cikis_uzun_kenar"],
            "dusuk_cozunurluk": p["fotograf"]["dusuk_cozunurluk"], "yogunluk": p["plan"]["yogunluk"],
            "oda": p["plan"]["oda"], "sayi": len(e["sayilar"]), "yazi": len(e["yazilar"]),
            "plan_kaplama": p["cizim"]["plan_kaplama"], "negatif": _negatif_ozet(p),
            "sinif_payi": (np.bincount(m.ravel(), minlength=6) / m.size).round(5).tolist()}


def _negatif_ozet(p: dict) -> dict:
    """Sürüm 3 negatifleri (sürüm 2 örneklerinde hepsi yok)."""
    from deneyler.asama1_seg.sentetik.sahne import DOKULU_ZEMINLER
    n = p["cizim"].get("negatif", p.get("negatif", {}))
    cephe = bool(n.get("cephe_kenarlari"))
    return {"cephe_olcu": cephe, "cephe_ayni_kalem": cephe and bool(n.get("ayni_kalem")),
            "cephe_zincir_toplam": cephe and n.get("sira", 0) >= 2,
            "olcu_yakin": bool(n.get("yakin")), "uzatma": bool(n.get("uzatma")),
            "duvar_olcu_ayni_kalinlik": bool(n.get("tek_olcu_ayni_kalinlik")),
            "kagit_cercevesi": bool(n.get("kagit_cercevesi")),
            "cift_cerceve": bool(n.get("kagit_cercevesi")) and bool(n.get("cift_cerceve")),
            "arsa": bool(n.get("arsa")), "sayfa_kenari": bool(p["sahne"].get("sayfa_kenari")),
            "kirpik": bool(p["sahne"].get("kirpik")), "dokulu_zemin": p["sahne"]["zemin"] in DOKULU_ZEMINLER,
            "herhangi": cephe or bool(n.get("kagit_cercevesi")) or bool(n.get("arsa"))}


def sentetik_uret(ad: str, plan_sayisi: int, gorunum: int = 1, tohum: int = 0, kok: Path = KOK,
                  uzun_kenar: int | None = 1024, surec: int = 1) -> Path:
    d = klasor_hazirla(ad, kok)
    isler = [(tohum + i, g, str(d), uzun_kenar) for i in range(plan_sayisi) for g in range(gorunum)]
    t0 = time.time()
    if surec > 1:
        with ProcessPoolExecutor(surec) as ex:
            satirlar = list(ex.map(_bir, isler, chunksize=4))
    else:
        satirlar = [_bir(a) for a in isler]
    with (d / "bolunme.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["id", "plan_tohumu", "kume"])
        w.writeheader()
        for s in satirlar:
            w.writerow({k: s[k] for k in ("id", "plan_tohumu", "kume")})
    (d / "istatistik.json").write_text(json.dumps(istatistik(satirlar, time.time() - t0), ensure_ascii=False,
                                                  indent=1), encoding="utf-8")
    return d


def istatistik(satirlar: list[dict], sure_s: float) -> dict:
    n = len(satirlar)
    say = lambda k: dict(Counter(s[k] for s in satirlar).most_common())  # noqa: E731
    pay = np.array([s["sinif_payi"] for s in satirlar])
    uz = np.array([s["asil_uzun_kenar"] for s in satirlar])
    return {"ornek": n, "plan": len({s["plan_tohumu"] for s in satirlar}), "sure_s": round(sure_s, 1),
            "kume": say("kume"), "duvar_stili": say("stil"), "kagit": say("kagit"), "kagit_rengi": say("kagit_rengi"),
            "desen_belirgin": say("desen_belirgin"), "murekkep": say("murekkep"), "olcu_kalemi": say("olcu_kalemi"),
            "zemin": say("zemin"), "yogunluk": say("yogunluk"),
            "asil_cozunurluk": {"<1100": int((uz < 1100).sum()), "1500-4000": int(((uz >= 1500) & (uz <= 4000)).sum())},
            "oda_ort": round(float(np.mean([s["oda"] for s in satirlar])), 2),
            "sayi_ort": round(float(np.mean([s["sayi"] for s in satirlar])), 1),
            "sayi_aralik": [int(min(s["sayi"] for s in satirlar)), int(max(s["sayi"] for s in satirlar))],
            "plan_kaplama_ort": round(float(np.mean([s["plan_kaplama"] for s in satirlar])), 2),
            "negatif": {k: round(float(np.mean([s["negatif"][k] for s in satirlar])), 3)
                        for k in satirlar[0]["negatif"]},
            "sinif_payi_ort": dict(zip(["arka", "duvar", "kapi", "pencere", "kolon"], pay.mean(0).round(4).tolist()))}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ad")
    p.add_argument("plan_sayisi", type=int)
    p.add_argument("--gorunum", type=int, default=1)
    p.add_argument("--tohum", type=int, default=0)
    p.add_argument("--uzun-kenar", type=int, default=1024)
    p.add_argument("--surec", type=int, default=1)
    a = p.parse_args()
    d = sentetik_uret(a.ad, a.plan_sayisi, a.gorunum, a.tohum, uzun_kenar=a.uzun_kenar, surec=a.surec)
    print(d, len(kimlikler(d)), "örnek")
    print(json.dumps(json.loads((d / "istatistik.json").read_text(encoding="utf-8")), ensure_ascii=False, indent=1))
