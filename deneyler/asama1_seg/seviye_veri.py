"""A4 eşli zorluk seviyesi veri setleri: `dataset/seviye_<seviye>/` (veri seti yapısı `veri_seti.py`).

Her seviyede AYNI plan tohumları (plan 0'dan başlayarak ilk N `dogrulama` ve ilk N `test` kümesi planı; eğitim kümesi
planları yok) ve aynı görünüm tohumu (0): bir planın 6 seviyesi aynı doğru cevabı paylaşır (`sentetik/seviye.py`).
Kayıt uzun kenar 2048 (çok ölçekli tahmin gerçek ayrıntıyı görsün).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.seviye_veri --hepsi
    ... -m deneyler.asama1_seg.seviye_veri temiz --plan 300
    ... -m deneyler.asama1_seg.seviye_veri --karisik 600      # unet24_v5 eğitim verisi (sentetik_v5_karisik)

`--karisik N`: `sentetik_v4_10k`'nin bütün dosyaları (sabit bağlantı, kopya değil) + yalnız EĞİTİM kümesi
planlarından yalin / temiz / el / kagit seviyelerinde seviye başına N örnek (uzun kenar 1024, kimlik
`p<plan>_g0_<seviye>`). Doğrulama kümesi v4'ünkiyle aynı kalır (en iyi checkpoint seçimi değişmez).
"""

import argparse
import csv
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from deneyler.asama1_seg.sentetik.seviye import SEVIYELER
from deneyler.asama1_seg.veri_seti import KOK, _bir, istatistik, kimlik, klasor_hazirla, kume, olcekle, yaz

KARISIK_SEVIYELER = ("yalin", "temiz", "el", "kagit")


def planlar(plan_sayisi_kume: int) -> list[int]:
    """İlk N dogrulama + ilk N test planı (plan tohumu sırasıyla)."""
    out, say, p = [], {"dogrulama": 0, "test": 0}, 0
    while min(say.values()) < plan_sayisi_kume:
        k = kume(p)
        if k in say and say[k] < plan_sayisi_kume:
            out.append(p)
            say[k] += 1
        p += 1
    return out


def seviye_veri_uret(seviye: str, plan_sayisi_kume: int = 300, uzun_kenar: int = 2048, surec: int = 10,
                     kok: Path = KOK) -> Path:
    if seviye not in SEVIYELER:
        raise ValueError(f"bilinmeyen seviye: {seviye}")
    d = klasor_hazirla(f"seviye_{seviye}", kok)
    isler = [(p, 0, str(d), uzun_kenar, seviye) for p in planlar(plan_sayisi_kume)]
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
    ist = {"seviye": seviye, **SEVIYELER[seviye], **istatistik(satirlar, time.time() - t0)}
    (d / "istatistik.json").write_text(json.dumps(ist, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def _olcu_maske_bir(arg):
    import cv2
    from deneyler.asama1_seg.sentetik import uret
    plan, seviye, d, uzun = arg
    from deneyler.asama1_seg.veri_seti import kimlik as _k
    kid = _k(plan, 0)
    o = olcekle(uret(plan, 0, seviye=seviye), uzun)
    d = Path(d)
    ok, buf = cv2.imencode(".jpg", o["goruntu"], [cv2.IMWRITE_JPEG_QUALITY, 95])
    ayni = bool((cv2.imdecode(buf, cv2.IMREAD_COLOR) == cv2.imread(str(d / "images" / f"{kid}.jpg"))).all())
    cv2.imwrite(str(d / "masks_olcu" / f"{kid}.png"), o["maske"])
    return ayni


def olcu_maskeleri(seviye: str, kume_adi: str = "test", plan_sayisi_kume: int = 300, uzun_kenar: int = 2048,
                   surec: int = 10, kok: Path = KOK) -> dict:
    """Var olan seviye veri setine ölçü sınıflı maske (`masks_olcu/`, sınıf 5 dahil) ekler; görüntüler ve eski
    maskeler değişmez. Yeniden üretilen görüntünün eskisiyle aynı olduğu her örnekte denetlenir."""
    d = Path(kok) / f"seviye_{seviye}"
    (d / "masks_olcu").mkdir(exist_ok=True)
    isler = [(p, seviye, str(d), uzun_kenar) for p in planlar(plan_sayisi_kume) if kume(p) == kume_adi]
    with ProcessPoolExecutor(surec) as ex:
        ayni = list(ex.map(_olcu_maske_bir, isler, chunksize=4))
    return {"seviye": seviye, "ornek": len(ayni), "goruntu_ayni": sum(ayni)}


def karisik_planlar(seviye_basi: int, seviyeler=KARISIK_SEVIYELER) -> list[tuple[int, str]]:
    """Plan 0'dan başlayarak ilk seviye_basi·len(seviyeler) eğitim kümesi planı; seviye sırayla dönüşümlü."""
    out, p = [], 0
    while len(out) < seviye_basi * len(seviyeler):
        if kume(p) == "egitim":
            out.append((p, seviyeler[len(out) % len(seviyeler)]))
        p += 1
    return out


def karisik_kimlik(plan: int, seviye: str) -> str:
    return f"{kimlik(plan, 0)}_{seviye}"


def _karisik_bir(arg):
    from deneyler.asama1_seg.sentetik import uret
    plan, seviye, d, uzun = arg
    o = olcekle(uret(plan, 0, seviye=seviye), uzun)
    kid = karisik_kimlik(plan, seviye)
    yaz(Path(d), kid, o["goruntu"], o["maske"], o["etiket"])
    return {"id": kid, "plan_tohumu": plan, "kume": kume(plan)}


def karisik_veri_uret(seviye_basi: int = 600, kaynak: str = "sentetik_v4_10k", ad: str = "sentetik_v5_karisik",
                      uzun_kenar: int = 1024, surec: int = 10, kok: Path = KOK) -> Path:
    import os
    src, d = Path(kok) / kaynak, klasor_hazirla(ad, kok)
    for alt in ("images", "masks", "annotations"):
        for f in (src / alt).iterdir():
            hedef = d / alt / f.name
            if not hedef.exists():
                os.link(f, hedef)
    isler = [(p, sv, str(d), uzun_kenar) for p, sv in karisik_planlar(seviye_basi)]
    with ProcessPoolExecutor(surec) as ex:
        yeni = list(ex.map(_karisik_bir, isler, chunksize=4))
    with (src / "bolunme.csv").open(encoding="utf-8") as fh:
        eski = list(csv.DictReader(fh))
    with (d / "bolunme.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["id", "plan_tohumu", "kume"])
        w.writeheader()
        for r in eski + yeni:
            w.writerow({k: r[k] for k in ("id", "plan_tohumu", "kume")})
    (d / "istatistik.json").write_text(json.dumps(
        {"kaynak": kaynak, "kaynak_ornek": len(eski), "ek": len(yeni), "ek_seviye_basi": seviye_basi,
         "ek_seviyeler": list(KARISIK_SEVIYELER), "ek_kume": "egitim", "uzun_kenar": uzun_kenar}, indent=1),
        encoding="utf-8")
    return d


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("seviye", nargs="?")
    a.add_argument("--hepsi", action="store_true")
    a.add_argument("--plan", type=int, default=300, help="küme başına plan (dogrulama ve test)")
    a.add_argument("--uzun-kenar", type=int, default=2048)
    a.add_argument("--surec", type=int, default=10)
    a.add_argument("--karisik", type=int, help="v5 eğitim verisi: seviye başına ek örnek")
    a.add_argument("--olcu-maske", action="store_true", help="test planlarına masks_olcu (sınıf 5)")
    g = a.parse_args()
    if g.olcu_maske:
        for s in (SEVIYELER if g.hepsi else [g.seviye]):
            print(olcu_maskeleri(s, surec=g.surec), flush=True)
        raise SystemExit
    if g.karisik:
        t = time.time()
        print(karisik_veri_uret(g.karisik, surec=g.surec), f"{time.time() - t:.0f} s", flush=True)
        raise SystemExit
    for s in (SEVIYELER if g.hepsi else [g.seviye]):
        t = time.time()
        print(s, seviye_veri_uret(s, g.plan, g.uzun_kenar, g.surec), f"{time.time() - t:.0f} s", flush=True)
