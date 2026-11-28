"""Kesit B puanı ve önceden konan A/B karar kuralı (`RAPOR_03_07.md` bölüm 14). Model çağırmaz.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/puanla_kesit_b.py

Önceden konan kurallar (çalıştırmadan önce yazıldı):
- Hedef okundu: `kesit_b_03_07.py` docstring'i.
- Emin: Florence destek ≥ 2,5 ya da (düşük destekli ve Qwen'in hedefteki okuması Florence'ın 1. adayıyla aynı).
  Gösterim "gizle" (emin olmayan gösterilmez; gerçek sayıysa yazılır), sayım bölüm 11–13 ile aynı.
- Karar: ana boyut (3x) ile. 03–07 ortalaması kroki başı (Florence + Qwen) ≤ 15 dk VE düzeltme ≤ 116 → B; değilse A.
"""

import json
from collections import Counter

from hafif_b_03_07 import ESIK, f_yerler
from kesit_b_03_07 import BOYUTLAR
from puanla_03_07 import GERCEK, KLASOR, ogeler
from puanla_hafif_b import duzeltme
from puanla_karo_cizgi import etiketle
from puanla_karo_qwen import F_KAYIT, ortusur, tespitler

ANA = "3x"
SURE_DK, DUZELTME = 15, 116


def hedefte(q, hedef):
    if ortusur(q, hedef):
        return True
    cx, cy = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2
    w, h = hedef[2] - hedef[0], hedef[3] - hedef[1]
    return hedef[0] - w / 2 <= cx <= hedef[2] + w / 2 and hedef[1] - h / 2 <= cy <= hedef[3] + h / 2


def main():
    f_kayit = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    kodlar = list(GERCEK)
    F = {k: f_yerler(f_kayit[k]) for k in kodlar}
    for k in kodlar:
        etiketle(k, F[k])
    f_sure = {k: f_kayit[k]["sure_s"] for k in kodlar}
    rapor = {"kural": f"{ANA}: ort. ≤ {SURE_DK} dk ve düzeltme ≤ {DUZELTME} → B", "boyutlar": {}}

    for ad in BOYUTLAR:
        yol = KLASOR / "sonuclar" / f"kesit_b_qwen_{ad}.json"
        if not yol.exists():
            print(f"({ad}: kayıt yok)")
            continue
        q = json.loads(yol.read_text(encoding="utf-8"))
        if any(k not in q for k in kodlar):
            print(f"({ad}: eksik kroki)")
            continue
        say = Counter()
        for k in kodlar:
            liste = Counter(o["deger"] for o in ogeler(k) if o["emin"])
            for y in F[k]:
                y["emin"], y["sorular"] = y["destek"] >= ESIK, list(y["aday"])
            for r in q[k]["yerler"]:
                y = F[k][r["i"]]
                isabet = [dict(t, aci=r["aci"], cagri="0") for t in r["okunan"] if hedefte(t["kutu"], y["kutu"])]
                degerler = [d[0] for d in tespitler({"tespitler": isabet}, True)]
                say["yer"] += 1
                say["okuma_var"] += bool(r["okunan"])
                say["hedef"] += bool(isabet)
                say["hedef_deger"] += bool(degerler)
                say["hedef_listede"] += any(all(liste[s] >= c for s, c in Counter(d).items()) for d in degerler)
                if y["aday"][0] in degerler:
                    y["emin"] = True
                    say[f"uyusan_{y['etiket']}"] += 1
                y["sorular"] = list(dict.fromkeys(degerler + list(y["aday"])))
                say["kesik"] += r["cagri"]["kesik"]
                say["uzun"] += r["cagri"]["uzun"]
        d = duzeltme(F, False)
        ds = duzeltme(F, True)
        kroki_dk = {k: round((f_sure[k] + q[k]["sure_s"]) / 60, 1) for k in kodlar}
        ort = round(sum(kroki_dk.values()) / len(kodlar), 1)
        q_s = sum(r["cagri"]["duvar_s"] for k in kodlar for r in q[k]["yerler"]) / say["yer"]
        print(f"\n{ad}: {say['yer']} yer / çağrı; okuma var {say['okuma_var']}, hedef okundu {say['hedef']} "
              f"(süzmeden sonra değer {say['hedef_deger']}, değer listede {say['hedef_listede']}); uyuşan doğru "
              f"{say['uyusan_doğru']}, yanlış {say['uyusan_yanlış']}, \"?\" {say['uyusan_soru']}; kesik {say['kesik']}, "
              f"uzun {say['uzun']}, Qwen {q_s:.1f} s/çağrı")
        print(f"  süre dk/kroki {kroki_dk}, ort. {ort}, en uzun {max(kroki_dk.values())}")
        print(f"  gizle: düzeltme {d['duzeltme']} (seçim {d['secim']} sil {d['sil']} yaz {d['yaz']}), "
              f"emin yanlış {d['emin_yanlis']}/{d['emin_gosterilen']}")
        print(f"  sor:   düzeltme {ds['duzeltme']} (soru {ds['soru']}, isabetli soru {ds['soru_isabet']}, yaz {ds['yaz']})")
        karar = "B" if ort <= SURE_DK and d["duzeltme"] <= DUZELTME else "A"
        print(f"  kural: ort. {ort} ≤ {SURE_DK} ({ort <= SURE_DK}) ve {d['duzeltme']} ≤ {DUZELTME} "
              f"({d['duzeltme'] <= DUZELTME}) → {karar}{'  (KARAR)' if ad == ANA else '  (bilgi)'}")
        rapor["boyutlar"][ad] = {"sayim": dict(say), "kroki_dk": kroki_dk, "ort_dk": ort, "qwen_s_cagri": q_s,
                                 "gizle": dict(d), "sor": dict(ds), "kural_sonucu": karar}
    (KLASOR / "sonuclar" / "puan_kesit_b.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1),
                                                           encoding="utf-8")


if __name__ == "__main__":
    main()
