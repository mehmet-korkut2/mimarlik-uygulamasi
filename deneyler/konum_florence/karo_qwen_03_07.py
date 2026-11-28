"""Qwen3-VL ile örtüşen karolama + döndürme, 03–07 (`RAPOR_03_07.md` bölüm 12). Florence düzeninin aynısı
(`karo_dondurme_03_07.py`: 640 px, %30 örtüşme, 0/90/180/270°); puanlama aynı betiklerle.

Ürünün istemi ve modeli (`okuma.ISTEM_SAYILAR`, sıcaklık varsayılan 1); cevap sınırı QWEN_SINIR token (karoda
en çok ~10 sayı; tam görselde sınırsız çağrı 27–28 dk takılmıştı). Kutular 0–1000 oranlı → karo
pikseli → döndürme geri → özgün fotoğraf. Görseller yalnız bellekte. Süre nedeniyle 1 çalıştırma.
Kroki bittikçe kaydeder; yarıda kesilirse kaldığı krokiden devam eder.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -u deneyler/konum_florence/karo_qwen_03_07.py [kod ...]
Çıktı: sonuclar/karo_qwen_03_07.json (Florence dosyasıyla aynı biçim + "kesik": sınıra varan çağrı sayısı)
"""

import json
import sys
import time

import cv2

from karo_dondurme_03_07 import ACILAR, KARO, geri_cevir, konumlar
from okuma_03_07 import ADLAR, KLASOR, REPO, gorsel

sys.path.insert(0, str(REPO))
CIKTI = KLASOR / "sonuclar" / "karo_qwen_03_07.json"
QWEN_SINIR = 300   # 600 ile tekrara düşen çağrı ~110 s; karoda ~10 sayı ≈ 300 token


def oku(parca):
    import ollama
    from mimarlik import okuma
    h, w = parca.shape[:2]
    cevap = ollama.chat(model=okuma.MODEL,
                        messages=[{"role": "user", "content": okuma.ISTEM_SAYILAR, "images": [okuma.png(parca)]}],
                        options={"num_ctx": okuma.NUM_CTX, "num_predict": QWEN_SINIR}, keep_alive="10m")
    ham = cevap.message.content or ""
    out = []
    for o in okuma._json_nesneleri(ham):
        k, et = o.get("bbox_2d"), o.get("label")
        if et is None or not isinstance(k, list) or len(k) != 4:
            continue
        try:
            k = [float(v) for v in k]
        except (TypeError, ValueError):
            continue
        out.append({"metin": str(et), "kutu": [k[0] * w / okuma.KUTU_OLCEGI, k[1] * h / okuma.KUTU_OLCEGI,
                                              k[2] * w / okuma.KUTU_OLCEGI, k[3] * h / okuma.KUTU_OLCEGI]})
    return out, getattr(cevap, "done_reason", None) == "length"


def main():
    kodlar = sys.argv[1:] or list(ADLAR)
    sonuc = json.loads(CIKTI.read_text(encoding="utf-8")) if CIKTI.exists() else {}
    for kod in kodlar:
        if kod in sonuc:
            print(f"qwen {kod}: kayıtlı, atlandı", flush=True)
            continue
        bgr = gorsel(kod)
        yuk, gen = bgr.shape[:2]
        karolar = [[x, y, min(gen, x + KARO), min(yuk, y + KARO)] for y in konumlar(yuk) for x in konumlar(gen)]
        tespitler, kesik, t0 = [], 0, time.perf_counter()
        for i, (x0, y0, x1, y1) in enumerate(karolar):
            parca = bgr[y0:y1, x0:x1]
            for aci, kod_cv in ACILAR.items():
                g = parca if kod_cv is None else cv2.rotate(parca, kod_cv)
                okunan, k = oku(g)
                kesik += k
                for t in okunan:
                    kk = geri_cevir(t["kutu"], aci, x1 - x0, y1 - y0)
                    tespitler.append({"metin": t["metin"], "kutu": [kk[0] + x0, kk[1] + y0, kk[2] + x0, kk[3] + y0],
                                      "aci": aci, "karo": i, "cagri": f"{i}-{aci}"})
            print(f"  qwen {kod} karo {i + 1}/{len(karolar)}: {round(time.perf_counter() - t0)} s", flush=True)
        s = round(time.perf_counter() - t0, 1)
        sonuc[kod] = {"karolar": karolar, "tespitler": tespitler, "sure_s": s, "kesik": kesik}
        print(f"qwen {kod}: {len(karolar)} karo × 4 açı, {len(tespitler)} tespit, {s} s, kesik {kesik}", flush=True)
        CIKTI.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
