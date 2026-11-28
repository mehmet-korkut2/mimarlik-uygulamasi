"""Hafif B: Qwen'i yalnız Florence'ın oy desteği düşük yerlerinin karolarında çalıştırmak (`RAPOR_03_07.md` bölüm 13).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -u deneyler/konum_florence/hafif_b_03_07.py [sınır ...]

1. Florence karolaması: bölüm 8'in kaydı (`karo_dondurme_03_07.json`; deterministik, süresi o çalıştırmada ölçüldü).
   Birleştirme bölüm 10–12 ile aynı (`puanla_karo_qwen.yerler`).
2. Düşük destek: kazanan değerin yön ağırlıklı oy toplamı < ESIK (2,5: Florence'ın 73 yanlış yerinin 60'ı, %82).
   Her düşük yer için kutusunun en ortada kaldığı tek karo; karolar tekilleştirilir.
3. Açılar: 0° + karo başına tek ek açı. Ek açı = o karodaki düşük yerlerde Florence'ın kazanan okumalarının 0° dışı en
   sık açısı; yoksa kümenin bütün okumalarından; o da yoksa kutu dikse 90°, yataysa 180°.
4. Qwen: ürünün istemi ve modeli, cevap sınırı SINIR token (varsayılan 40 ve 110; 30 bir nesneyi bile bitirmiyor:
   kutulu tek sayı ~35 token, ayrıştırıcı yalnız tamamlanmış nesneyi alır), döngü cezası repeat_penalty 1,3.
Uyku: çalışırken Windows `SetThreadExecutionState` ile uyku engellenir; çağrı başına süre kaydedilir, 300 s'yi aşan
çağrı "uzun" diye işaretlenir (06'daki geçersiz süre tekrar etmesin). Görseller yalnız bellekte.
Çıktı: sonuclar/hafif_b_qwen_<sınır>.json
"""

import ctypes
import json
import sys
import time
from collections import Counter

import cv2

from karo_dondurme_03_07 import ACILAR, geri_cevir
from okuma_03_07 import KLASOR, REPO, gorsel
from puanla_03_07 import GERCEK
from puanla_karo import KAYIT as F_KAYIT, kumele
from puanla_karo_qwen import DIK, SIFIR, tespitler
from puanla_karo_son import sirali
import puanla_karo_yon as yon

sys.path.insert(0, str(REPO))
ESIK = 2.5
CEZA = 1.3
UZUN_S = 300


def uyanik_tut(acik):
    """Windows: ES_CONTINUOUS | ES_SYSTEM_REQUIRED (uyku yok, ekran kapanabilir); kapatınca eski hal."""
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if acik else 0))


def f_yerler(kayit_kod):
    """Florence yerleri + kazanan okumaların açıları (bölüm 12'nin `yerler`'i ile aynı aday ve destek)."""
    import numpy as np
    eski = yon.DIK_AGIRLIK, yon.SIFIR_ONCELIK
    yon.DIK_AGIRLIK, yon.SIFIR_ONCELIK = DIK, SIFIR
    out = []
    for k in kumele(tespitler(kayit_kod, False)):
        aday = sirali(k, DIK, SIFIR)
        kaz = [t for t in k if t[0] == aday[0]]
        out.append({"aday": aday[:3], "destek": sum(yon.agirlik(*t, True) for t in kaz),
                    "kutu": np.median(np.array([t[1] for t in kaz], float), axis=0).tolist(),
                    "kaz_aci": [t[2] for t in kaz], "tum_aci": [t[2] for t in k]})
    yon.DIK_AGIRLIK, yon.SIFIR_ONCELIK = eski
    return out


def en_ortadaki_karo(kutu, karolar):
    def pay(r):
        x0, y0, x1, y1 = r
        return min(kutu[0] - x0, kutu[1] - y0, x1 - kutu[2], y1 - kutu[3])
    return max(range(len(karolar)), key=lambda i: pay(karolar[i]))


def ek_aci(yer):
    for kaynak in (yer["kaz_aci"], yer["tum_aci"]):
        c = Counter(a for a in kaynak if a != "0")
        if c:
            return c.most_common(1)[0][0]
    x0, y0, x1, y1 = yer["kutu"]
    return "90" if (y1 - y0) > (x1 - x0) else "180"


def plan(kayit_kod):
    """{karo: ek açı} ve düşük yer sayısı."""
    karolar = kayit_kod["karolar"]
    oy = {}
    dusuk = [y for y in f_yerler(kayit_kod) if y["destek"] < ESIK]
    for y in dusuk:
        oy.setdefault(en_ortadaki_karo(y["kutu"], karolar), Counter())[ek_aci(y)] += 1
    return {i: c.most_common(1)[0][0] for i, c in sorted(oy.items())}, len(dusuk)


def oku(parca, sinir):
    import ollama
    from mimarlik import okuma
    h, w = parca.shape[:2]
    t0 = time.perf_counter()
    c = ollama.chat(model=okuma.MODEL,
                    messages=[{"role": "user", "content": okuma.ISTEM_SAYILAR, "images": [okuma.png(parca)]}],
                    options={"num_ctx": okuma.NUM_CTX, "num_predict": sinir, "repeat_penalty": CEZA},
                    keep_alive="10m")
    ham = c.message.content or ""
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
    bilgi = {"duvar_s": round(time.perf_counter() - t0, 1), "cikti_token": c.eval_count,
             "kesik": c.done_reason == "length", "ham": ham}
    return out, bilgi


def main():
    sinirlar = [int(a) for a in sys.argv[1:]] or [40, 110]
    f_kayit = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    uyanik_tut(True)
    try:
        for sinir in sinirlar:
            cikti = KLASOR / "sonuclar" / f"hafif_b_qwen_{sinir}.json"
            sonuc = json.loads(cikti.read_text(encoding="utf-8")) if cikti.exists() else {}
            for kod in GERCEK:
                if kod in sonuc:
                    print(f"{sinir} {kod}: kayıtlı, atlandı", flush=True)
                    continue
                karo_aci, n_dusuk = plan(f_kayit[kod])
                bgr = gorsel(kod)
                karolar = f_kayit[kod]["karolar"]
                tes, cagrilar = [], []
                for i, ek in karo_aci.items():
                    x0, y0, x1, y1 = karolar[i]
                    parca = bgr[y0:y1, x0:x1]
                    for aci in ("0", ek):
                        g = parca if ACILAR[aci] is None else cv2.rotate(parca, ACILAR[aci])
                        okunan, bilgi = oku(g, sinir)
                        bilgi.update({"karo": i, "aci": aci, "okunan": len(okunan),
                                      "uzun": bilgi["duvar_s"] > UZUN_S})
                        cagrilar.append(bilgi)
                        for t in okunan:
                            kk = geri_cevir(t["kutu"], aci, x1 - x0, y1 - y0)
                            tes.append({"metin": t["metin"], "kutu": [kk[0] + x0, kk[1] + y0, kk[2] + x0, kk[3] + y0],
                                        "aci": aci, "karo": i, "cagri": f"{i}-{aci}"})
                s = round(sum(c["duvar_s"] for c in cagrilar), 1)
                sonuc[kod] = {"karo_aci": {str(k): v for k, v in karo_aci.items()}, "dusuk_yer": n_dusuk,
                              "tespitler": tes, "cagrilar": cagrilar, "sure_s": s}
                print(f"{sinir} {kod}: {n_dusuk} düşük yer, {len(karo_aci)} karo, {len(cagrilar)} çağrı, "
                      f"{len(tes)} tespit, {s} s, kesik {sum(c['kesik'] for c in cagrilar)}, "
                      f"uzun {sum(c['uzun'] for c in cagrilar)}", flush=True)
                cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    finally:
        uyanik_tut(False)


if __name__ == "__main__":
    main()
