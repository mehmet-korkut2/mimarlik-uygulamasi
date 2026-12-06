"""Okuma modelleri karşılaştırmasının puanı (model çağırmaz). Girdi: sonuclar/<model>_<düzen>.json ve Florence'ın
önceki karolu kayıtları (03–07: `konum_florence/sonuclar/karo_dondurme_03_07.json`, i01–i09:
`internet_krokileri/sonuclar/karo.json`).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/okuma_modelleri/puanla.py
Çıktı: tablo + sonuclar/puan.json

Bütün modellere AYNI ayrıştırıcı (internet_krokileri/puanla.ayristir: "0,xx" ve birim; önce "h2:", "H=" önekleri
silinir) ve AYNI puan:
- 03–07: yalnız emin 147 sayı puanlı; "?" sayıların adayları okunursa fazla sayılmaz (`puanla_03_07.eslestir` mantığı),
  değerler sayısal (94,5 = 94,50).
- i01–i09: doğru listesi olan 5 krokinin 121 sayısı (internet_krokileri/dogru_cevaplar.py).
Düzenler:
- tam: bütün görsel 0°, tek okuma, konumsuz.
- karo, konumsuz birleşim: her değer için tek bir (karo, açı) okumasında görülen en çok sayı (kutu gerekmez; üç modele
  eşit uygulanır).
- karo, kümeli: kutuyla kümeleme + yön ağırlıklı oylama + uydurma süzgeci (Florence'ın 03–07 / internet ayarı);
  yalnız kutu veren modeller (Florence, Paddle).
Hata türleri: virgül kaybı (virgüllü doğru değer okunmadı, virgülsüz hali fazla), eğik çizgi ("0/15": '/'→',' ile doğru
değer oluyor), uydurma (tek okumada aynı sayı ≥ 3 kez).
"""

import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))
sys.path.insert(0, str(REPO / "deneyler" / "internet_krokileri"))

from dogru_cevaplar_03_07 import GERCEK  # noqa: E402
from puanla import ayristir, kumele, sec  # noqa: E402  (internet_krokileri/puanla.py)
from puanla_03_07 import ONEK, sayilar as eski_sayilar  # noqa: E402

FLORENCE_KARO = [REPO / "deneyler" / "konum_florence" / "sonuclar" / "karo_dondurme_03_07.json",
                 REPO / "deneyler" / "internet_krokileri" / "sonuclar" / "karo.json"]
MODELLER = ("florence", "glm", "paddle")
EGIK = re.compile(r"(\d+)\s*/\s*(\d+)")


def _modul(yol, ad):
    spec = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


INTERNET = _modul(REPO / "deneyler" / "internet_krokileri" / "dogru_cevaplar.py", "dogru_internet").KROKILER


def d(s):
    try:
        return Decimal(str(s).replace(",", ".")).normalize()
    except InvalidOperation:
        return None


def degerler(metin) -> list[Decimal]:
    return [d(s) for s, _ in ayristir(ONEK.sub(" ", str(metin)))]


def dogru(kod):
    """→ (puanlı Counter, '?' öğelerin aday listeleri)."""
    if kod in INTERNET:
        return Counter(d(s[0]) for s in INTERNET[kod]["sayilar"]), []
    puanli, soru = Counter(), []
    for deger, _, _, emin, notu in GERCEK[kod]["sayilar"]:
        if emin:
            puanli[d(deger)] += 1
        else:
            soru.append([d(x) for x in [deger, *eski_sayilar(notu)] if x != "?" and d(x) is not None])
    return puanli, soru


def puan(kod, okunan: Counter) -> dict:
    puanli, soru = dogru(kod)
    eslesen = okunan & puanli
    kalan = okunan - eslesen
    for adaylar in soru:                     # "?" öğe adayı okunduysa fazla sayılmaz
        a = next((x for x in adaylar if kalan[x] > 0), None)
        if a is not None:
            kalan[a] -= 1
    kalan = +kalan
    eksik = puanli - eslesen
    virgul = sum(1 for x in eksik.elements() if x is not None and x != x.to_integral_value()
                 and kalan[d(format(x, "f").replace(".", ""))] > 0)
    return {"dogru": sum(eslesen.values()), "liste": sum(puanli.values()), "fazla": sum(kalan.values()),
            "virgul_kaybi": virgul}


def tam(kayit_kod) -> Counter:
    return Counter(x for t in kayit_kod["tespitler"] for x in degerler(t["metin"]) if x is not None)


def konumsuz(kayit_kod) -> Counter:
    okuma = defaultdict(Counter)
    for t in kayit_kod["tespitler"]:
        okuma[(t["karo"], t["aci"])].update(x for x in degerler(t["metin"]) if x is not None)
    out = Counter()
    for c in okuma.values():
        out |= c
    return out


def kumeli(kayit_kod) -> Counter:
    from puanla_karo import uydurma
    tes = []
    for t in kayit_kod["tespitler"]:
        if t.get("kutu") is None:
            continue
        p = ayristir(ONEK.sub(" ", t["metin"]))
        ss = tuple(s for s, _ in p)
        if ss and not uydurma(list(ss)):
            tes.append((ss, t["kutu"], t["aci"], tuple(b for _, b in p), t["metin"]))
    return Counter(d(s) for k in kumele(tes) for s in sec(k)[0])


def hatalar(kod, kayit_kod) -> dict:
    puanli, _ = dogru(kod)
    egik = kurtarilir = uydur = 0
    for t in kayit_kod["tespitler"]:
        for a, b in EGIK.findall(t["metin"]):
            egik += 1
            kurtarilir += puanli[d(f"{a},{b}")] > 0
        c = Counter(degerler(t["metin"]))
        uydur += bool(c) and c.most_common(1)[0][1] >= 3
    return {"egik_cizgi": egik, "egik_kurtarilir": kurtarilir, "uydurma_okuma": uydur}


def yukle():
    """{(model, düzen): {kod: kayit}}"""
    out = {}
    for m in MODELLER:
        for duz in ("tam", "karo"):
            yol = KLASOR / "sonuclar" / f"{m}_{duz}.json"
            if yol.exists():
                out[(m, duz)] = json.loads(yol.read_text(encoding="utf-8"))
    fk = {}
    for yol in FLORENCE_KARO:
        if yol.exists():
            fk.update(json.loads(yol.read_text(encoding="utf-8")))
    if fk:
        out[("florence", "karo")] = fk
    return out


def main():
    veri = yukle()
    kodlar = [*GERCEK, *INTERNET]
    rapor, satirlar = {}, []
    for (m, duz), kayit in sorted(veri.items()):
        yontemler = {"tam": tam} if duz == "tam" else {"karo konumsuz": konumsuz}
        if duz == "karo" and m in ("florence", "paddle"):
            yontemler["karo kümeli"] = kumeli
        for yad, f in yontemler.items():
            for grup, kk in (("03–07", list(GERCEK)), ("internet", list(INTERNET))):
                top, sure, eksik_kroki = Counter(), 0.0, []
                for kod in kk:
                    if kod not in kayit:
                        eksik_kroki.append(kod)
                        continue
                    p = puan(kod, f(kayit[kod]))
                    p.update(hatalar(kod, kayit[kod]))
                    rapor.setdefault(f"{m} / {yad}", {})[kod] = p
                    top.update(p)
                    sure += kayit[kod].get("sure_s", 0)
                if top["liste"]:
                    satirlar.append((m, yad, grup, top, sure, eksik_kroki))
    print(f"{'model':<9}{'düzen':<15}{'grup':<10}{'doğru':>12}{'fazla':>7}{'virgül':>8}{'eğik/kurt.':>12}"
          f"{'uydurma':>9}{'süre':>9}")
    for m, yad, grup, t, s, ek in satirlar:
        print(f"{m:<9}{yad:<15}{grup:<10}{t['dogru']:>5}/{t['liste']:<3} %{100 * t['dogru'] / t['liste']:>3.0f}"
              f"{t['fazla']:>7}{t['virgul_kaybi']:>8}{t['egik_cizgi']:>7}/{t['egik_kurtarilir']:<4}"
              f"{t['uydurma_okuma']:>9}{s / 60:>7.1f}dk" + (f"  (eksik: {','.join(ek)})" if ek else ""))
    (KLASOR / "sonuclar" / "puan.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
