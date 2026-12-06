"""Görev 4: Aşama 2 tam (okuma v3'ün gerçek okumaları + bağlama + arama + sorular), DOĞRU iskeletle; soruları kâhin
cevaplar. Hata Aşama 2'den (okuma / bağlama / arama) gelir; Aşama 1 yok.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_prototip.asama2_okuma [kod ...]
Çıktı: tablo + sonuclar/asama2_okuma.json
"""

import json
import sys
import time
from collections import Counter
from pathlib import Path

from deneyler.faz3_prototip.dogru_olcu import KROKILER, yukle_olcu
from deneyler.faz3_prototip.kahin import Kahin
from deneyler.faz3_prototip.olc import dogru_iskelet, geometri_olc, h_degeri
from mimarlik.faz3.asama2.akis import Aşama2, Yer
from mimarlik.faz3.asama2.kalinlik import kalinliklar

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]


def okuma_yerleri(kod: str) -> list[Yer]:
    d = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))
    return [Yer(y["id"], y["kutu"], y["yon"], y["deger"], y.get("adaylar", []), y["emin"], y.get("tur", "olcu"))
            for y in d["yerler"]]


def calistir(kod: str) -> dict:
    isk, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    h, _ = h_degeri(kod)
    t0 = time.perf_counter()
    a = Aşama2(isk, okuma_yerleri(kod), h, kalinliklar(isk))
    a.ara()
    c0 = a.coz(a.secim)
    once = geometri_olc(c0.ic_boy, olcu, belirsiz=c0.belirsiz)
    ilk_sorular = Counter(q.tur for q in a.sorular())
    k = Kahin(kod)
    c, kayit = a.akis(k.cevapla)
    sonra = geometri_olc(c.ic_boy, olcu, belirsiz=c.belirsiz)
    return {"yer": len(a.yerler), "birim": a.birim, "ilk_soru": dict(ilk_sorular),
            "soru": len(kayit), "soru_tur": dict(Counter(q.tur for q, _ in kayit)),
            "bilinmez_cevap": k.bilinmez_cevap, "once": {x: once[x] for x in ("ayni", "duvar", "mae_cm")},
            "sonra": {x: sonra[x] for x in ("ayni", "duvar", "eksik", "mae_cm", "en_buyuk_cm")},
            "hatalar": sonra["hatalar"], "belirsiz_kalan": c.belirsiz, "dogrulanamadi": c.dogrulanamadi, "sure_s": round(time.perf_counter() - t0, 1)}


def main(argv):
    kodlar = argv or KROKILER
    yol = KLASOR / "sonuclar" / "asama2_okuma.json"
    sonuc = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() and argv else {}
    print(f"{'kroki':<6}{'yer':>4}{'soru':>6}  {'türler':<38}{'önce ≤2cm':>10}{'sonra ≤2cm':>11}{'MAE':>7}{'süre':>7}")
    for kod in kodlar:
        r = calistir(kod)
        sonuc[kod] = r
        print(f"{kod:<6}{r['yer']:>4}{r['soru']:>6}  {str(r['soru_tur']):<38}{r['once']['ayni']:>5}/{r['once']['duvar']:<4}"
              f"{r['sonra']['ayni']:>6}/{r['sonra']['duvar']:<4}{r['sonra']['mae_cm'] or '-':>7}{r['sure_s']:>7}", flush=True)
    yol.parent.mkdir(exist_ok=True)
    yol.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
