"""Hafif B puanı (`RAPOR_03_07.md` bölüm 13). Model çağırmaz.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/puanla_hafif_b.py

Florence yerleri ve etiketleri bölüm 12 ile aynı. Florence'ın düşük destekli (< ESIK) her yeri için Qwen yerleri
(aynı birleştirme) kutusuyla örtüşüyorsa (IoU ≥ 0,3 ya da merkez içeride) bakılır:
- Qwen'in 1. adayı Florence'ınkiyle aynı → "uyuşan" → emin.
- Değilse: "emin değil". Adaylar: örtüşen Qwen yerlerinin 1. adayları + Florence'ın 3 adayı.
Florence'ın destek ≥ ESIK yerleri emin.

Gösterim çeşitleri (düzeltme benzetimi, kaba, konumsuz, bölüm 10–12 ile aynı sayım):
- "gizle": yalnız emin yerler gösterilir (emin değil = gizli; gerçek sayıysa yazılır).
- "sor": emin değil yerler adaylı soru olur; her soru 1 düzeltme (onay, seçim ya da silme), adaylardan biri listede
  kalan bir sayıysa o sayı kazanılır.
"Emin yanlış" = emin gösterilen yerlerden etiketi "yanlış" olan (kullanıcı fark etmezse plana yanlış girer).
"""

import json
from collections import Counter

from hafif_b_03_07 import ESIK, f_yerler
from puanla_03_07 import GERCEK, KLASOR, ogeler
from puanla_karo_cizgi import etiketle
from puanla_karo_qwen import F_KAYIT, ortusur, yerler

SINIRLAR = (40, 110)


def uyar(kalan, deger):
    return all(kalan[d] >= c for d, c in Counter(deger).items())


def duzeltme(F, sor):
    """F[kod] yerleri: y["emin"] (bool), y["sorular"] (aday listesi). Sayım bölüm 11'in `duzeltme`'si + sorular."""
    t = Counter()
    for kod, yl in F.items():
        kalan = Counter(o["deger"] for o in ogeler(kod) if o["emin"])
        emin = [y for y in yl if y["emin"]]
        yanlis = []
        for y in emin:
            if y["etiket"] == "doğru" and uyar(kalan, y["aday"][0]):
                kalan -= Counter(y["aday"][0])
                t["dogru"] += len(y["aday"][0])
            elif y["etiket"] == "yanlış":
                yanlis.append(y)
        for y in yanlis:
            sec = next((x for x in y["aday"][1:3] if uyar(kalan, x)), None)
            if sec:
                kalan -= Counter(sec)
                t["secim"] += 1
            else:
                t["sil"] += 1
        if sor:
            for y in yl:
                if not y["emin"]:
                    t["soru"] += 1
                    sec = next((x for x in y["sorular"] if uyar(kalan, x)), None)
                    if sec:
                        kalan -= Counter(sec)
                        t["soru_isabet"] += 1
        t["yaz"] += sum(kalan.values())
        t["emin_yanlis"] += sum(1 for y in emin if y["etiket"] == "yanlış")
        t["emin_gosterilen"] += len(emin)
    t["duzeltme"] = t["secim"] + t["sil"] + t["soru"] + t["yaz"]
    return t


def isaretle(F, Q):
    """Q None ise Qwen yok (yalnız Florence)."""
    uy = Counter()
    for kod, yl in F.items():
        for y in yl:
            y["uyusan"] = False
            qd = [q["aday"][0] for q in (Q[kod] if Q else []) if ortusur(y["kutu"], q["kutu"])]
            if y["destek"] < ESIK and y["aday"][0] in qd:
                y["uyusan"] = True
                uy[y["etiket"]] += 1
            y["emin"] = y["destek"] >= ESIK or y["uyusan"]
            sorular = []
            for x in qd + y["aday"]:
                if x not in sorular:
                    sorular.append(x)
            y["sorular"] = sorular
            y["qwen_var"] = bool(qd)
    return uy


def main():
    f_kayit = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    kodlar = list(GERCEK)
    F = {k: f_yerler(f_kayit[k]) for k in kodlar}
    for k in kodlar:
        etiketle(k, F[k])
    hep = [y for yl in F.values() for y in yl]
    dusuk = [y for y in hep if y["destek"] < ESIK]
    print(f"Florence yeri {len(hep)} {dict(Counter(y['etiket'] for y in hep))}; düşük (< {ESIK}) {len(dusuk)} "
          f"{dict(Counter(y['etiket'] for y in dusuk))}")
    f_sure = {k: f_kayit[k]["sure_s"] for k in kodlar}
    rapor = {"esik": ESIK, "florence_sure_s": f_sure, "satirlar": {}}

    def satir(ad, cagri, sure, d, ek=""):
        print(f"{ad:<34} {cagri:>5} {sure:>9} {d['duzeltme']:>8} {d['emin_yanlis']:>4}/{d['emin_gosterilen']:<4} "
              f"{d['soru']:>5} {d['yaz']:>4} {ek}")
        rapor["satirlar"][ad] = {"qwen_cagri": cagri, "sure_dk_kroki": sure, **dict(d)}

    print(f"\n{'düzen':<34} {'çağrı':>5} {'dk/kroki':>9} {'düzeltme':>8} {'emin yanlış':>9} {'soru':>5} {'yaz':>4}")
    f_dk = round(sum(f_sure.values()) / len(kodlar) / 60, 1)
    # Karşılaştırma: Florence tek başına (bölüm 11) ve Qwen'siz aynı eşik
    for y in hep:
        y["emin"], y["sorular"] = y["destek"] >= 2, y["aday"]
    satir("Florence, destek ≥ 2 (§11)", 0, f_dk, duzeltme(F, False))
    isaretle(F, None)
    satir(f"Florence, destek ≥ {ESIK}, gizle", 0, f_dk, duzeltme(F, False))
    satir(f"Florence, destek ≥ {ESIK}, sor", 0, f_dk, duzeltme(F, True))

    for sinir in SINIRLAR:
        yol = KLASOR / "sonuclar" / f"hafif_b_qwen_{sinir}.json"
        if not yol.exists():
            print(f"(sınır {sinir}: kayıt yok)")
            continue
        q_kayit = json.loads(yol.read_text(encoding="utf-8"))
        if any(k not in q_kayit for k in kodlar):
            print(f"(sınır {sinir}: eksik kroki, atlandı)")
            continue
        Q = {k: yerler(q_kayit[k], True) for k in kodlar}
        uy = isaretle(F, Q)
        cagri = [c for k in kodlar for c in q_kayit[k]["cagrilar"]]
        dk = round(sum(f_sure[k] + q_kayit[k]["sure_s"] for k in kodlar) / len(kodlar) / 60, 1)
        tekrar = sum(1 for c in cagri if c["okunan"] and max(Counter(
            x for x in __import__("re").findall(r'"label":\s*"([^"]*)"', c["ham"])).values(), default=0) >= 3)
        bilgi = (f"| uyuşan {dict(uy)}, Qwen'li düşük yer {sum(y['qwen_var'] for y in dusuk)}/{len(dusuk)}, "
                 f"kesik {sum(c['kesik'] for c in cagri)}/{len(cagri)}, okunan/çağrı "
                 f"{sum(c['okunan'] for c in cagri) / len(cagri):.1f}, tekrar ≥3 {tekrar}, "
                 f"uzun {sum(c['uzun'] for c in cagri)}, Qwen s/çağrı {sum(c['duvar_s'] for c in cagri) / len(cagri):.1f}")
        for sor in (False, True):
            satir(f"Hafif B, sınır {sinir}, {'sor' if sor else 'gizle'}", len(cagri), dk, duzeltme(F, sor),
                  bilgi if sor else "")
        rapor["satirlar"][f"Hafif B, sınır {sinir}, sor"]["kroki"] = {
            k: {"qwen_cagri": len(q_kayit[k]["cagrilar"]),
                "sure_dk": round((f_sure[k] + q_kayit[k]["sure_s"]) / 60, 1)} for k in kodlar}
        rapor["satirlar"][f"Hafif B, sınır {sinir}, sor"]["uyusan"] = dict(uy)
    print("Tam B (§12): 240 çağrı, ~33 dk/kroki (+ Florence), düzeltme 118, emin yanlış 5/42")
    (KLASOR / "sonuclar" / "puan_hafif_b.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1),
                                                           encoding="utf-8")


if __name__ == "__main__":
    main()
