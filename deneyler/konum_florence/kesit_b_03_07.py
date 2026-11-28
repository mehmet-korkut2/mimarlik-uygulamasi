"""Kesit B: Qwen'e karo yerine Florence'ın düşük destekli her yerinin çevresi (`RAPOR_03_07.md` bölüm 14).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -u deneyler/konum_florence/kesit_b_03_07.py [boyut ...]

Önceden konan kurallar (çalıştırmadan önce yazıldı, sonuca göre değiştirilmez):
- Yerler: bölüm 13'ün aynısı (Florence karo kaydı, destek < 2,5; 86 yer).
- Kesit: kutu merkezli, her kenar = KAT × kutu kenarı, en az EN_AZ px; fotoğraf sınırında kırpılır. Büyütme yok
  (bul–kes–okut'ta 224 px'e büyütme süreyi kısaltmadı). Boyutlar: "3x" (3 kat, en az 192 px; ana) ve "6x" (6 kat,
  en az 384 px; karşılaştırma).
- Yön: kesit, Florence'ın o yerdeki kazanan okumalarının en sık açısıyla döndürülür (eşitlikte 0°).
- Qwen: ürünün istemi, sınır 40 token, repeat_penalty 1,3; yer başına 1 çağrı.
- "Hedef okundu": Qwen okumasının fotoğrafa geri çevrilmiş kutusu hedef kutuyla örtüşür (IoU ≥ 0,3 ya da merkez
  içeride) ya da merkezi hedef kutunun iki katı alanın içindedir.
Uyku: çalışırken engellenir; 300 s'yi aşan çağrı "uzun" işaretlenir. Görseller yalnız bellekte.
Çıktı: sonuclar/kesit_b_qwen_<boyut>.json  {kod: {yerler: [{i, kutu, aci, kesit, okunan, cagri}], sure_s}}
"""

import json
import sys
from collections import Counter

import cv2

from hafif_b_03_07 import ESIK, f_yerler, oku, uyanik_tut, UZUN_S
from karo_dondurme_03_07 import ACILAR, geri_cevir
from okuma_03_07 import KLASOR, gorsel
from puanla_03_07 import GERCEK
from puanla_karo import KAYIT as F_KAYIT

BOYUTLAR = {"3x": (3, 192), "6x": (6, 384)}
SINIR = 40


def kesit(kutu, kat, en_az, gen, yuk):
    x0, y0, x1, y1 = kutu
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = max(kat * (x1 - x0), en_az), max(kat * (y1 - y0), en_az)
    return [max(0, int(cx - w / 2)), max(0, int(cy - h / 2)), min(gen, int(cx + w / 2)), min(yuk, int(cy + h / 2))]


def yon(yer):
    c = Counter(yer["kaz_aci"])
    en = max(c.values())
    return "0" if c["0"] == en else c.most_common(1)[0][0]


def main():
    boyutlar = sys.argv[1:] or list(BOYUTLAR)
    f_kayit = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    uyanik_tut(True)
    try:
        for ad in boyutlar:
            kat, en_az = BOYUTLAR[ad]
            cikti = KLASOR / "sonuclar" / f"kesit_b_qwen_{ad}.json"
            sonuc = json.loads(cikti.read_text(encoding="utf-8")) if cikti.exists() else {}
            for kod in GERCEK:
                if kod in sonuc:
                    print(f"{ad} {kod}: kayıtlı, atlandı", flush=True)
                    continue
                bgr = gorsel(kod)
                yuk, gen = bgr.shape[:2]
                kayit = []
                for i, y in enumerate(f_yerler(f_kayit[kod])):
                    if y["destek"] >= ESIK:
                        continue
                    x0, y0, x1, y1 = kesit(y["kutu"], kat, en_az, gen, yuk)
                    aci = yon(y)
                    parca = bgr[y0:y1, x0:x1]
                    g = parca if ACILAR[aci] is None else cv2.rotate(parca, ACILAR[aci])
                    okunan, bilgi = oku(g, SINIR)
                    bilgi["uzun"] = bilgi["duvar_s"] > UZUN_S
                    for t in okunan:
                        kk = geri_cevir(t["kutu"], aci, x1 - x0, y1 - y0)
                        t["kutu"] = [kk[0] + x0, kk[1] + y0, kk[2] + x0, kk[3] + y0]
                    kayit.append({"i": i, "kutu": y["kutu"], "aci": aci, "kesit": [x0, y0, x1, y1],
                                  "okunan": okunan, "cagri": bilgi})
                s = round(sum(k["cagri"]["duvar_s"] for k in kayit), 1)
                sonuc[kod] = {"yerler": kayit, "sure_s": s}
                print(f"{ad} {kod}: {len(kayit)} yer, {s} s, okunan {sum(len(k['okunan']) for k in kayit)}, "
                      f"uzun {sum(k['cagri']['uzun'] for k in kayit)}", flush=True)
                cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    finally:
        uyanik_tut(False)


if __name__ == "__main__":
    main()
