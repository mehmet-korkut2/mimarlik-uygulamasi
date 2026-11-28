"""Qwen'i hızlandırmak: daha az çağrı (`RAPOR_03_07.md` bölüm 13). Model çağırmaz.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/puanla_karo_qwen_hiz.py

Bir çağrıyı (karo × açı) atlamak, onun okumalarını kayıttan çıkarmakla aynıdır (çağrılar birbirinden bağımsız). Bu
yüzden bölüm 12'nin kaydından alt kümeler puanlanır:
- açı alt kümeleri (0/90/180/270'in boş olmayan 15 alt kümesi),
- Florence'a göre seçim (B düzeninde Florence zaten çalışıyor): yalnız Florence'ın süzmeden sonra sayı okuduğu karolar
  ("F karo") ya da yalnız Florence'ın sayı okuduğu karo × açı çiftleri ("F çift").
Süre tahmini = çağrı sayısı × çağrı başına ortalama (06 hariç: kaydı uykudan geçersiz). Tek çalıştırmanın alt kümesi:
rastgelelik (sıcaklık 1) aynı kalır, ayrı bir çalıştırma yapılmadı.
Ölçütler: doğru, fazla, düzeltme (eleme yok / destek ≥ 2 / en iyi destek eşiği) ve yalnız Florence ∩ Qwen uyuşan yerler.
"""

import json
from itertools import combinations

from puanla_03_07 import GERCEK, KLASOR
from puanla_karo_cizgi import duzeltme, etiketle
from puanla_karo_qwen import F_KAYIT, Q_KAYIT, kategori, ortusur, tespitler, yerler

ACILAR = ("0", "90", "180", "270")


def uyusan(F, Q):
    """Florence yerlerine `uyusan` işaretler (puanla_karo_qwen.main ile aynı kural)."""
    for k in F:
        kullanildi = set()
        for fy in F[k]:
            fy["uyusan"] = False
            j = next((j for j, qy in enumerate(Q[k]) if j not in kullanildi and ortusur(fy["kutu"], qy["kutu"])), None)
            if j is not None:
                kullanildi.add(j)
                fy["uyusan"] = fy["aday"][0] == Q[k][j]["aday"][0]


def main():
    f_kayit = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    q_kayit = json.loads(Q_KAYIT.read_text(encoding="utf-8"))
    kodlar = list(GERCEK)
    F = {k: yerler(f_kayit[k], False) for k in kodlar}
    for k in kodlar:
        etiketle(k, F[k])

    cagri_top = {k: len(q_kayit[k]["karolar"]) * 4 for k in kodlar}
    gecerli = [k for k in kodlar if k != "06"]
    s_cagri = sum(q_kayit[k]["sure_s"] for k in gecerli) / sum(cagri_top[k] for k in gecerli)
    print(f"Çağrı başına ortalama (06 hariç): {s_cagri:.1f} s; tam düzen {sum(cagri_top.values())} çağrı")

    # Florence'ın sayı okuduğu karo / karo × açı (aynı süzmeden sonra)
    f_cift = {k: set() for k in kodlar}
    for k in kodlar:
        for t in f_kayit[k]["tespitler"]:
            if tespitler({"tespitler": [t]}, False):
                f_cift[k].add((t["karo"], t["aci"]))
    f_karo = {k: {i for i, _ in f_cift[k]} for k in kodlar}

    duzenler = []
    for n in range(1, 5):
        for alt in combinations(ACILAR, n):
            duzenler.append(("+".join(alt) + "°", lambda k, t, alt=alt: t["aci"] in alt))
    duzenler.append(("F karo, 4 açı", lambda k, t: t["karo"] in f_karo[k]))
    duzenler.append(("F karo, 0+90°", lambda k, t: t["karo"] in f_karo[k] and t["aci"] in ("0", "90")))
    duzenler.append(("F karo, 0+270°", lambda k, t: t["karo"] in f_karo[k] and t["aci"] in ("0", "270")))
    duzenler.append(("F çift", lambda k, t: (t["karo"], t["aci"]) in f_cift[k]))

    def cagri_sayisi(ad, sec):
        if ad.startswith("F çift"):
            return sum(len(f_cift[k]) for k in kodlar)
        if ad.startswith("F karo"):
            n = 4 if "4 açı" in ad else 2
            return sum(len(f_karo[k]) * n for k in kodlar)
        n = len(ad.rstrip("°").split("+"))
        return sum(cagri_top[k] // 4 * n for k in kodlar)

    print(f"\n{'düzen':<18} {'çağrı':>5} {'dk/kroki':>8} {'doğru':>5} {'fazla':>5} {'elemesiz':>8} "
          f"{'destek≥2':>8} {'en iyi destek':>14} {'uyuşan':>13}")
    rapor = {"s_cagri": s_cagri, "duzenler": {}}
    for ad, sec in duzenler:
        Q = {k: yerler({"tespitler": [t for t in q_kayit[k]["tespitler"] if sec(k, t)]}, True) for k in kodlar}
        for k in kodlar:
            etiketle(k, Q[k])
        say, fazla = kategori(Q)
        d0 = duzeltme(Q, lambda y: True)["duzeltme"]
        d2 = duzeltme(Q, lambda y: y["destek"] >= 2)["duzeltme"]
        en = min(((duzeltme(Q, lambda y, e=e: y["destek"] >= e)["duzeltme"], e) for e in (1, 1.2, 1.5, 2, 2.5, 3)))
        uyusan(F, Q)
        uy_d = duzeltme(F, lambda y: y["uyusan"])
        uy_n = sum(1 for k in kodlar for y in F[k] if y["uyusan"])
        uy_y = sum(1 for k in kodlar for y in F[k] if y["uyusan"] and y["etiket"] == "yanlış")
        n = cagri_sayisi(ad, sec)
        dk = n * s_cagri / 60 / len(kodlar)
        print(f"{ad:<18} {n:>5} {dk:>8.1f} {say[('hepsi', 'dogru')]:>5} {fazla:>5} {d0:>8} {d2:>8} "
              f"{f'{en[0]} (≥{en[1]})':>14} {f'{uy_d['duzeltme']} ({uy_n}/{uy_y}y)':>13}")
        rapor["duzenler"][ad] = {"cagri": n, "dk_kroki": dk, "dogru": say[("hepsi", "dogru")], "fazla": fazla,
                                 "duzeltme_elemesiz": d0, "duzeltme_destek2": d2, "en_iyi_destek": list(en),
                                 "duzeltme_uyusan": uy_d["duzeltme"], "uyusan_yer": uy_n, "uyusan_yanlis": uy_y}
    print("(uyuşan: yalnız Florence ∩ Qwen uyuşan yerleri göstermek → düzeltme (uyuşan yer / bunların yanlışı))")
    (KLASOR / "sonuclar" / "puan_karo_qwen_hiz.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1),
                                                                 encoding="utf-8")


if __name__ == "__main__":
    main()
