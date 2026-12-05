"""İnternet krokileri: Florence karolu okumanın puanı (model çağırmaz; girdi sonuclar/karo.json).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/internet_krokileri/puanla.py
Çıktı: tablo + sonuclar/puan.json

- Ayrıştırıcı: 03–07'dekinden (`konum_florence/puanla_03_07.sayilar`) farkı: tam kısmı 0 olan değerleri ("0,15")
  atmaz ve sayının hemen arkasındaki birimi alır ("3M", "8,75m", "350cm"). Karşılaştırma için eski ayrıştırıcının
  sonucu da verilir.
- Kümeleme ve yön ağırlıklı oylama 03–07'nin aynısı (`puanla_karo.kumele`, `puanla_karo_yon.agirlik`; katsayılar
  değiştirilmedi). Uydurma dizi süzgeci (>4 sayı ya da aynı sayı ≥3 kez) aynı.
- Puan: kroki başına seçilen değerler ↔ doğru cevap listesi, sayısal değerle (7,00 = 7), konumsuz, çoklu küme.
  "Aday": doğru değer kümedeki herhangi bir okumada var mı (üst sınır).
"""

import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))
sys.path.insert(0, str(KLASOR))

from dogru_cevaplar import KROKILER  # noqa: E402
from puanla_03_07 import sayilar as eski_sayilar  # noqa: E402
from puanla_karo import kumele, uydurma  # noqa: E402
from puanla_karo_yon import agirlik  # noqa: E402

KAYIT = KLASOR / "sonuclar" / "karo.json"
# sayı + isteğe bağlı birim (birimden sonra harf gelmemeli: "3M TOTAL" olur, "3Mo" olmaz)
SAYI_BIRIM = re.compile(r"(\d+(?:[.,]\d+)?)\s*(cm|CM|m²|m2|M|m)?(?![A-Za-z])")


def ayristir(metin: str) -> list[tuple[str, str | None]]:
    """'3M' → [('3', 'm')], '8,75m' → [('8,75', 'm')], '0,15' → [('0,15', None)], 'h2:212' → [('2',None),('212',None)]."""
    out = []
    for s, b in SAYI_BIRIM.findall(str(metin)):
        s = s.replace(".", ",")
        if not s.isascii() or int(s.split(",")[0]) > 9999:
            continue
        b = {"cm": "cm", "CM": "cm", "M": "m", "m": "m", "m²": "m2", "m2": "m2"}.get(b) if b else None
        out.append((s, b))
    return out


def sayi(s: str) -> Decimal | None:
    try:
        return Decimal(s.replace(",", ".")).normalize()
    except InvalidOperation:
        return None


def yaz(x: Decimal) -> str:
    """Raporda okunur biçim: 3,5E+2 değil 350; ondalık virgüllü."""
    return format(x, "f").replace(".", ",")


def tespitler(kayit_kod):
    """[(değerler tuple, kutu, açı, birimler tuple, ham metin)] — uydurma diziler süzülmüş."""
    out = []
    for t in kayit_kod["tespitler"]:
        p = ayristir(t["metin"])
        ss = tuple(s for s, _ in p)
        if ss and not uydurma(list(ss)):
            out.append((ss, t["kutu"], t["aci"], tuple(b for _, b in p), t["metin"]))
    return out


def sec(kume):
    """Yön ağırlıklı oylama (0° önceliği açık, 03–07 bölüm 9 ayarı). → (seçilen değerler, birimler, puan sırası)"""
    puan, birim = defaultdict(float), {}
    for ss, kutu, aci, bb, _ in kume:
        puan[ss] += agirlik(ss, kutu, aci, True)
        if any(bb):
            birim[ss] = bb
    sirali = sorted(puan.items(), key=lambda kv: (-kv[1], -len(kv[0])))
    en = sirali[0][0]
    return en, birim.get(en, (None,) * len(en)), [k for k, _ in sirali]


def puanla(kod, kayit_kod):
    kumeler = kumele([(t[0], t[1], t[2], t[3], t[4]) for t in tespitler(kayit_kod)])
    secilen, birimli, adaylar, kazanan_aci = [], [], Counter(), Counter()
    for k in kumeler:
        en, bb, sira = sec(k)
        kazanan_aci.update(t[2] for t in k if t[0] == en)
        secilen += [sayi(s) for s in en]
        birimli += [(s, b) for s, b in zip(en, bb)]
        for x in {sayi(s) for t in k for s in t[0]}:
            adaylar[x] += 1
    sonuc = {"kume": len(kumeler), "secilen": len(secilen), "birimli_okuma": sum(1 for _, b in birimli if b),
             "birimli_ornek": [f"{s}{b}" for s, b in birimli if b][:12],
             "aci_tespit": dict(Counter(t["aci"] for t in kayit_kod["tespitler"])),
             "kazanan_aci": dict(sorted(kazanan_aci.items())), "sure_s": kayit_kod["sure_s"]}
    if kod not in KROKILER:
        sonuc["secilen_ornek"] = [yaz(x) for x in secilen][:40]
        return sonuc
    dogru = Counter(sayi(s[0]) for s in KROKILER[kod]["sayilar"])
    sec_c = Counter(secilen)
    eslesen = sec_c & dogru
    aday = Counter({x: min(c, adaylar[x]) for x, c in dogru.items()})
    # yön ve tür kırılımı: hangi doğru sayılar okundu (değer kotası sırayla dağıtılır)
    kalan, kirilim = Counter(eslesen), defaultdict(lambda: [0, 0])
    for s in KROKILER[kod]["sayilar"]:
        x = sayi(s[0])
        ok = kalan[x] > 0
        kalan[x] -= ok
        for anahtar in (f"yon:{s[3]}", f"tur:{s[2]}"):
            kirilim[anahtar][0] += ok
            kirilim[anahtar][1] += 1
    # eski ayrıştırıcı (03–07): aynı seçilmiş metinlerden kaç değer kaybolur
    eski = Counter(sayi(s) for t in tespitler(kayit_kod) for s in eski_sayilar(" ".join(t[0])))
    sonuc.update({
        "dogru_listede": sum(dogru.values()), "dogru": sum(eslesen.values()), "aday": sum(aday.values()),
        "fazla": sum((sec_c - dogru).values()), "eksik": sorted(yaz(x) for x in (dogru - sec_c).elements()),
        "fazla_ornek": sorted(yaz(x) for x in (sec_c - dogru).elements())[:25],
        "kirilim": {k: f"{a}/{b}" for k, (a, b) in sorted(kirilim.items())},
        "eski_ayristirici_hic_gormedigi": sorted(yaz(x) for x in dogru if x not in eski and x in adaylar),
    })
    return sonuc


def main():
    kayit = json.loads(KAYIT.read_text(encoding="utf-8"))
    rapor = {kod: puanla(kod, k) for kod, k in kayit.items()}
    top = Counter()
    for kod, r in rapor.items():
        if "dogru" in r:
            print(f"{kod}: doğru {r['dogru']}/{r['dogru_listede']} (aday {r['aday']}), fazla {r['fazla']}, "
                  f"küme {r['kume']}, {r['sure_s']} s")
            print(f"     kırılım {r['kirilim']}")
            print(f"     eksik {r['eksik']}")
            print(f"     fazla {r['fazla_ornek']}")
            print(f"     birimli okuma {r['birimli_okuma']}: {r['birimli_ornek']}")
            print(f"     kazanan okumanın açısı {r['kazanan_aci']}")
            if r["eski_ayristirici_hic_gormedigi"]:
                print(f"     eski ayrıştırıcının atacağı: {r['eski_ayristirici_hic_gormedigi']}")
            for a in ("dogru", "dogru_listede", "aday", "fazla"):
                top[a] += r[a]
        else:
            print(f"{kod}: (doğru listesi yok) küme {r['kume']}, seçilen {r['secilen']}, birimli {r['birimli_okuma']}"
                  f" {r['birimli_ornek']}, {r['sure_s']} s\n     seçilen {r['secilen_ornek']}")
    n = top["dogru_listede"]
    print(f"\nToplam (i03, i04, i05, i06, i09): doğru {top['dogru']}/{n} ({top['dogru'] / n:.0%}), aday {top['aday']}, "
          f"fazla {top['fazla']}")
    (KLASOR / "sonuclar" / "puan.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1, default=str),
                                                   encoding="utf-8")


if __name__ == "__main__":
    main()
