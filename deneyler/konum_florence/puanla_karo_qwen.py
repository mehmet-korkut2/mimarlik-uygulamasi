"""Karolu Qwen3-VL puanı ve Florence-2 ile yer bazında uyuşma (`RAPOR_03_07.md` bölüm 12). Model çağırmaz.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/puanla_karo_qwen.py

Aynı birleştirme (bölüm 8–11): uydurma dizi süzme, tek hane + ASCII dışı süzme, kümeleme, yön ağırlıklı oylama
(dik 0,2, 0° × 1,5). Qwen'e ek süzme: bir çağrıda aynı değer 3+ kez yazıldıysa (tekrar döngüsü, ör. "88" × 19)
o değerin o çağrıdaki bütün okumaları atılır (yalnız Qwen; Florence tekrarı tek metinde yazar, zaten süzülüyor).

Uyuşma (yer bazında): Florence'in bir yeri ile Qwen'in bir yeri örtüşüyor (IoU ≥ 0,3 ya da merkez içeride) ve
1. adayları aynıysa "uyuşan yer". Uyuşan yerlerin kaba etiketi (doğru / yanlış / "?" adayı): 01–02'de uyuşmada
yanlış 0/72 idi; burada tekrar ediyor mu?
"""

import json
from collections import Counter

import numpy as np

from puanla_03_07 import GERCEK, KLASOR, eslestir, ogeler, sayilar
from puanla_karo import KAYIT as F_KAYIT, _icinde, _iou, kumele, uydurma
from puanla_karo_cizgi import duzeltme, etiketle
from puanla_karo_son import sirali
import puanla_karo_yon as yon

Q_KAYIT = KLASOR / "sonuclar" / "karo_qwen_03_07.json"
DIK, SIFIR = 0.2, 1.5


def tespitler(kayit_kod, qwen):
    tekrar = set()
    if qwen:
        say = Counter((t.get("cagri"), s) for t in kayit_kod["tespitler"] for s in sayilar(t["metin"]))
        tekrar = {k for k, c in say.items() if c >= 3}
    tes = []
    for t in kayit_kod["tespitler"]:
        ss = [s for s in sayilar(t["metin"]) if s.isascii() and len(s.split(",")[0]) > 1
              and (t.get("cagri"), s) not in tekrar]
        if ss and not uydurma(ss):
            tes.append((tuple(ss), t["kutu"], t["aci"]))
    return tes


def yerler(kayit_kod, qwen):
    eski = yon.DIK_AGIRLIK, yon.SIFIR_ONCELIK
    yon.DIK_AGIRLIK, yon.SIFIR_ONCELIK = DIK, SIFIR
    out = []
    for k in kumele(tespitler(kayit_kod, qwen)):
        aday = sirali(k, DIK, SIFIR)
        kaz = [t for t in k if t[0] == aday[0]]
        out.append({"aday": aday[:3], "destek": sum(yon.agirlik(*t, True) for t in kaz),
                    "kutu": np.median(np.array([t[1] for t in kaz], float), axis=0).tolist()})
    yon.DIK_AGIRLIK, yon.SIFIR_ONCELIK = eski
    return out


def kategori(yer_kod):
    say, fazla = Counter(), 0
    for kod, yl in yer_kod.items():
        okundu, _, art = eslestir(kod, [s for y in yl for s in y["aday"][0]])
        fazla += sum(art.values())
        for o in ogeler(kod):
            if o["emin"]:
                for e in ["hepsi", *o["etiketler"]]:
                    say[(e, "top")] += 1
                    say[(e, "dogru")] += okundu[o["i"]]
    return say, fazla


def ortusur(a, b):
    return _iou(a, b) >= 0.3 or _icinde(a, b) or _icinde(b, a)


def main():
    f_kayit = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    q_kayit = json.loads(Q_KAYIT.read_text(encoding="utf-8"))
    kodlar = [k for k in GERCEK if k in q_kayit]
    if len(kodlar) < len(GERCEK):
        print(f"UYARI: Qwen yalnız {kodlar} için var; karşılaştırma bu krokilerle.")
    F = {k: yerler(f_kayit[k], False) for k in kodlar}
    Q = {k: yerler(q_kayit[k], True) for k in kodlar}
    for k in kodlar:
        etiketle(k, F[k])
        etiketle(k, Q[k])
    rapor = {"kodlar": kodlar}

    fs, ff = kategori(F)
    qs, qf = kategori(Q)
    kategoriler = ["hepsi"] + sorted({e for k in kodlar for o in ogeler(k) if o["emin"] for e in o["etiketler"]})
    print(f"{'kategori':<26} {'n':>4} {'Florence karo':>14} {'Qwen karo':>10}")
    rapor["kategori"] = {}
    for e in kategoriler:
        n = fs[(e, "top")]
        print(f"{e:<26} {n:>4} {fs[(e, 'dogru')]:>14} {qs[(e, 'dogru')]:>10}")
        rapor["kategori"][e] = {"n": n, "florence": fs[(e, "dogru")], "qwen": qs[(e, "dogru")]}
    print(f"{'fazla':<26} {'':>4} {ff:>14} {qf:>10}")
    rapor["fazla"] = {"florence": ff, "qwen": qf}
    q_kesik = {k: q_kayit[k].get("kesik") for k in kodlar}
    print("Qwen sınıra varan çağrı (kroki başına /karo×4):", q_kesik, " süre (s):",
          {k: q_kayit[k]["sure_s"] for k in kodlar})
    rapor["qwen_kesik"], rapor["qwen_sure_s"] = q_kesik, {k: q_kayit[k]["sure_s"] for k in kodlar}

    print("\nDüzeltme benzetimi (kaba, konumsuz; taban = puanlı sayı adedi):")
    taban = sum(1 for k in kodlar for o in ogeler(k) if o["emin"])
    rapor["duzeltme"] = {}
    for ad, yk in (("Florence", F), ("Qwen", Q)):
        for kural, tut in (("eleme yok", lambda y: True), ("destek ≥ 2", lambda y: y["destek"] >= 2)):
            d = duzeltme(yk, tut)
            print(f"  {ad:<9} {kural:<11} seçim {d['secim']:>3} sil {d['sil']:>3} yaz {d['yaz']:>3} "
                  f"→ {d['duzeltme']:>3} (taban {taban})")
            rapor["duzeltme"][f"{ad} {kural}"] = dict(d)

    # Yer bazında uyuşma
    print("\nFlorence ∩ Qwen, aynı yerde aynı 1. aday:")
    uy, ayr = Counter(), Counter()
    for k in kodlar:
        kullanildi = set()
        for fy in F[k]:
            fy["uyusan"] = False
            j = next((j for j, qy in enumerate(Q[k]) if j not in kullanildi and ortusur(fy["kutu"], qy["kutu"])), None)
            if j is None:
                uy["karşılıksız"] += 1
                continue
            kullanildi.add(j)
            if fy["aday"][0] == Q[k][j]["aday"][0]:
                uy[fy["etiket"]] += 1
                fy["uyusan"] = True
            else:
                ayr[fy["etiket"]] += 1
    print(f"  uyuşan yer: doğru {uy['doğru']}, yanlış {uy['yanlış']}, \"?\" adayı {uy['soru']}")
    print(f"  ayrışan yer (Florence'in etiketiyle): doğru {ayr['doğru']}, yanlış {ayr['yanlış']}, \"?\" {ayr['soru']}")
    print(f"  Qwen'de karşılığı olmayan Florence yeri: {uy['karşılıksız']}")
    rapor["uyusma"] = {"uyusan": dict(uy), "ayrisan": dict(ayr)}
    d = duzeltme(F, lambda y: y["uyusan"])
    print(f"  yalnız uyuşan yerleri göstermek: seçim {d['secim']} sil {d['sil']} yaz {d['yaz']} → {d['duzeltme']}")
    rapor["duzeltme"]["yalnız uyuşan"] = dict(d)
    (KLASOR / "sonuclar" / "puan_karo_qwen.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1),
                                                             encoding="utf-8")


if __name__ == "__main__":
    main()
