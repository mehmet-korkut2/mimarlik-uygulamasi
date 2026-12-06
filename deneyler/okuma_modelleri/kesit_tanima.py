"""Kesit tanıma testi: yeri bilinen sayının kesitini model okuyabiliyor mu? (yalnız yerel; ürün koduna dokunmaz)

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -u deneyler/okuma_modelleri/kesit_tanima.py <florence|glm|paddle>
    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/okuma_modelleri/kesit_tanima.py puan

Önceden konan kurallar (çalıştırmadan önce yazıldı, sonuca göre değiştirilmez):
- Yerler: 02–07'de yeri ve değeri doğrulanmış 120 sayı (`ince_ayar_sayim.sinifla`: güçlü + orta + zayıf). Kutusu olmayan
  69 sayı girmez (sonuç iyimser).
- Kesit: kutu merkezli, her kenar 3 × kutu kenarı, en az 192 px; fotoğraf sınırında kırpılır (kesit B ayarı).
- Yön (tek açı): ekran verisindeki (`veri/ekran/<kroki>_A|B.json`, 02_canli) örtüşen yerin `yon`u (IoU ≥ 0,5); yoksa
  Florence karo kaydında kutuyla örtüşen okumaların en sık açısı; o da yoksa dik kutu (yük > 1,5 × gen) 90°, değilse 0°.
- Okuma: yer başına 1 çağrı. GLM "Text Recognition:", Paddle "OCR:" (tanıma), sınır 40 belirteç, tekrar cezası 1,3.
  Florence ürünün ayarıyla (<OCR_WITH_REGION>, ışın 3).
- Paddle kuralı: ilk 5 kesitin ortalaması > 15 s/çağrı ise durur, "elendi" yazılır.
- Puan: "doğru" = kesitte okunan sayılardan biri doğru değer; "tek doğru" = okunan tek sayı ve doğru; "boş" = sayı yok.
  Virgül kaybı ve eğik çizgi ("0/15") ayrıca sayılır.
- Florence tek başına (ürün bugün): ekrandaki A okuması (`veri/ekran/<kroki>_A.json`, 02: canlı) o yerde doğru değeri mi
  gösteriyor; örtüşen yer yoksa "okumadı".
Çıktı: sonuclar/kesit_<model>.json  {"yerler": [{kroki, kutu, deger, guc, aci, aci_kaynak, kesit, metin, sure_s}],
"elendi"}; kaldığı yerden devam eder.
"""

import ctypes
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

import cv2

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))
sys.path.insert(0, str(KLASOR))

from ince_ayar_sayim import d, dogru_listeleri, etiketler, iou, kumele, sinifla  # noqa: E402

KAT, EN_AZ, SINIR, CEZA = 3, 192, 40, 1.3
PADDLE_DENEME, PADDLE_ESIK = 5, 15.0
ACILAR = {"0": None, "90": cv2.ROTATE_90_CLOCKWISE, "180": cv2.ROTATE_180, "270": cv2.ROTATE_90_COUNTERCLOCKWISE}
FOTO = {"02": "02_kolay_tek_oda_300x240", "03": "03_orta_egik_duvar", "04": "04_orta_oda2_wc",
        "05": "05_zor_oda3_balkon", "06": "06_zor_salon_balkon", "07": "07_zor_sauna_yan_cekilmis"}
EKRAN = REPO / "veri" / "ekran"
F_KARO = REPO / "deneyler" / "konum_florence" / "sonuclar" / "karo_dondurme_03_07.json"
EGIK = re.compile(r"(\d+)\s*/\s*(\d+)")


def kesit(kutu, gen, yuk, kat=KAT, en_az=EN_AZ):
    x0, y0, x1, y1 = kutu
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = max(kat * (x1 - x0), en_az), max(kat * (y1 - y0), en_az)
    return [max(0, int(cx - w / 2)), max(0, int(cy - h / 2)), min(gen, int(cx + w / 2)), min(yuk, int(cy + h / 2))]


def ekran_yerleri(kroki, yalniz_a=False) -> list[dict]:
    adlar = ["02_canli.json"] if kroki == "02" else [f"{kroki}_A.json"] + ([] if yalniz_a else [f"{kroki}_B.json"])
    out = []
    for a in adlar:
        p = EKRAN / a
        if p.exists():
            out += json.loads(p.read_text(encoding="utf-8"))["yerler"]
    return out


def yon(kutu, ekran: list[dict], florence: list[dict]) -> tuple[str, str]:
    """→ (açı, kaynak). Sıra: ekran yeri (IoU ≥ 0,5) → Florence karo okumalarının en sık açısı → kutu biçimi."""
    for y in ekran:
        if iou(y["kutu"], kutu) >= 0.5:
            return str(int(y["yon"])), "ekran"
    c = Counter(t["aci"] for t in florence if t.get("kutu") and iou(t["kutu"], kutu) >= 0.3)
    if c:
        return sorted(c.items(), key=lambda kv: (-kv[1], int(kv[0])))[0][0], "florence"
    w, h = kutu[2] - kutu[0], kutu[3] - kutu[1]
    return ("90" if h > 1.5 * w else "0"), "biçim"


_ORTAK = None


def degerler(metin) -> list:
    """okuma_modelleri/puanla.py'nin ortak ayrıştırıcısı (dosya yoluyla: aynı adlı internet puanla.py ile karışmasın)."""
    global _ORTAK
    if _ORTAK is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("okuma_ortak_puan", KLASOR / "puanla.py")
        _ORTAK = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_ORTAK)
    return [x for x in _ORTAK.degerler(metin) if x is not None]


def degerlendir(metin, deger) -> dict:
    """deger: Decimal. → {dogru, tek_dogru, bos, virgul_kaybi, egik}"""
    v = degerler(metin)
    virgul = deger != deger.to_integral_value() and d(format(deger, "f").replace(".", "")) in v
    egik = any(d(f"{a},{b}") == deger for a, b in EGIK.findall(metin))
    return {"dogru": deger in v, "tek_dogru": v == [deger], "bos": not v, "virgul_kaybi": bool(virgul) and deger not in v,
            "egik": egik and deger not in v}


def yerler() -> list[dict]:
    dogru = dogru_listeleri()
    ets = [e for e in etiketler(REPO / "kayitlar") if e[0] in dogru]
    _, _, ys = sinifla(kumele(ets), dogru)
    return sorted(ys, key=lambda y: (y["kroki"], y["kutu"][1], y["kutu"][0]))


def florence_tek(y) -> bool:
    """Ürünün bugünkü (A, Florence) okuması bu yerde doğru değeri mi gösteriyor?"""
    for e in ekran_yerleri(y["kroki"], yalniz_a=True):
        if iou(e["kutu"], y["kutu"]) >= 0.5:
            return d(e.get("deger") or "") == d(y["deger"]) if e.get("deger") else False
    return False


def uyuma():
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except (AttributeError, OSError):
        pass


class Okuyucu:
    def __init__(self, ad):
        self.ad = ad
        if ad == "glm":
            from modeller import Glm
            self.m = Glm(sinir=SINIR, ceza=CEZA)
        elif ad == "paddle":
            from modeller import Paddle
            self.m = Paddle(sinir=SINIR, ceza=CEZA)
        else:
            from calistir import Florence
            self.m = Florence()

    def oku(self, bgr) -> str:
        t = self.m.oku(bgr) if self.ad != "paddle" else self.m.oku(bgr, "OCR:")
        return " ".join(x["metin"] for x in t)


def calistir(model):
    cikti = KLASOR / "sonuclar" / f"kesit_{model}.json"
    kayit = json.loads(cikti.read_text(encoding="utf-8")) if cikti.exists() else {"yerler": [], "elendi": False}
    if kayit["elendi"]:
        print(f"{model}: daha önce elendi")
        return
    biten = {(y["kroki"], tuple(y["kutu"])) for y in kayit["yerler"]}
    fk = json.loads(F_KARO.read_text(encoding="utf-8")) if F_KARO.exists() else {}
    uyuma()
    ok, resim = Okuyucu(model), {}
    t_bas = time.perf_counter()
    for y in yerler():
        if (y["kroki"], tuple(y["kutu"])) in biten:
            continue
        kr = y["kroki"]
        if kr not in resim:
            resim[kr] = cv2.imread(str(REPO / "ornekler" / f"{FOTO[kr]}.jpg"))
        bgr = resim[kr]
        yuk, gen = bgr.shape[:2]
        aci, kaynak = yon(y["kutu"], ekran_yerleri(kr), fk.get(kr, {}).get("tespitler", []))
        x0, y0, x1, y1 = kesit(y["kutu"], gen, yuk)
        parca = bgr[y0:y1, x0:x1]
        g = parca if ACILAR[aci] is None else cv2.rotate(parca, ACILAR[aci])
        t0 = time.perf_counter()
        metin = ok.oku(g)
        s = round(time.perf_counter() - t0, 2)
        kayit["yerler"].append({**y, "deger": format(y["deger"], "f"), "aci": aci, "aci_kaynak": kaynak,
                                "kesit": [x0, y0, x1, y1], "metin": metin, "sure_s": s})
        n = len(kayit["yerler"])
        print(f"{model} {n}: {kr} {format(y['deger'], 'f')} ({aci}°) → {metin!r} {s} s", flush=True)
        if model == "paddle" and n == PADDLE_DENEME:
            ort = sum(x["sure_s"] for x in kayit["yerler"]) / n
            if ort > PADDLE_ESIK:
                kayit["elendi"] = True
                print(f"paddle elendi: ilk {n} kesit ort. {ort:.1f} s > {PADDLE_ESIK} s", flush=True)
        cikti.write_text(json.dumps(kayit, ensure_ascii=False, indent=1), encoding="utf-8")
        if kayit["elendi"]:
            break
    print(f"{model}: bitti, {round(time.perf_counter() - t_bas)} s", flush=True)


def puan():
    ys = yerler()
    satir, rapor = [], {}
    # Florence tek başına (ürün bugün) — model çağırmaz
    ft = [florence_tek(y) for y in ys]
    for m in ("florence", "glm", "paddle"):
        p = KLASOR / "sonuclar" / f"kesit_{m}.json"
        if not p.exists():
            continue
        k = json.loads(p.read_text(encoding="utf-8"))
        idx = {(y["kroki"], tuple(y["kutu"])): y for y in k["yerler"]}
        sonuc = []
        for y, f in zip(ys, ft):
            r = idx.get((y["kroki"], tuple(y["kutu"])))
            if r is None:
                continue
            sonuc.append({**degerlendir(r["metin"], y["deger"]), "guc": y["guc"], "kroki": y["kroki"],
                          "florence_tek": f, "sure_s": r["sure_s"], "aci_kaynak": r["aci_kaynak"]})
        rapor[m] = {"elendi": k["elendi"], "yerler": sonuc}
        satir.append((m, k["elendi"], sonuc))
    print(f"Yer: {len(ys)}  (güç: {dict(Counter(y['guc'] for y in ys))}); Florence tek başına (ürün, A okuması): "
          f"{sum(ft)}/{len(ys)}")
    for grup, kosul in (("hepsi", lambda r: True), ("insan (güçlü+orta)", lambda r: r["guc"] != "zayıf"),
                        ("zayıf", lambda r: r["guc"] == "zayıf")):
        print(f"\n[{grup}]")
        print(f"{'model':<10}{'yer':>5}{'doğru':>8}{'tek':>6}{'boş':>6}{'virgül':>8}{'eğik':>6}"
              f"{'F tek':>7}{'F✗→M✓':>8}{'F✓→M✗':>8}{'s/kesit':>9}")
        for m, el, sonuc in satir:
            r = [x for x in sonuc if kosul(x)]
            if not r:
                continue
            c = Counter()
            for x in r:
                c.update({a: int(b) for a, b in x.items() if isinstance(b, bool)})
            kaz = sum(1 for x in r if x["dogru"] and not x["florence_tek"])
            kay = sum(1 for x in r if not x["dogru"] and x["florence_tek"])
            sure = sum(x["sure_s"] for x in r) / len(r)
            print(f"{m + (' (elendi)' if el else ''):<10}{len(r):>5}{c['dogru']:>8}{c['tek_dogru']:>6}{c['bos']:>6}"
                  f"{c['virgul_kaybi']:>8}{c['egik']:>6}{c['florence_tek']:>7}{kaz:>8}{kay:>8}{sure:>9.2f}")
    (KLASOR / "sonuclar" / "kesit_puan.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1),
                                                          encoding="utf-8")


if __name__ == "__main__":
    puan() if sys.argv[1] == "puan" else calistir(sys.argv[1])
