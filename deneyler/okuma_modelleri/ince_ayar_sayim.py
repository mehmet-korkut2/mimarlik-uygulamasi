"""İnce ayar (fine-tuning) hazırlığı: kaç "kesit görsel + doğru sayı" örneği çıkarabiliriz? (görsel kesmez, yalnız sayar)

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/okuma_modelleri/ince_ayar_sayim.py
Çıktı: tablo + sonuclar/ince_ayar_sayim.json (yalnız sayılar).

Örnek = fotoğrafta bir kutu + o kutunun doğru değeri. Kaynaklar:
- Düzeltme ekranı kayıtları (`kayitlar/` altında bütün kişiler, arşivler dahil; yalnız bitmiş krokiler): "Bitti"deki son
  listede kutusu ve tek değeri olan yerler. Kişi o yeri cevapladıysa / onayladıysa / düzelttiyse / eklediyse "insan",
  dokunmadıysa programın "emin" okuması.
- Doğru cevap listeleri (02: `ocr_karsilastirma`, 03–07: `konum_florence/dogru_cevaplar_03_07.py`, "?" hariç): yalnız
  değer (konum yok); kutunun değeri bu listede var mı diye bakılır (konumsuz, çoklu küme).
Aynı yerin farklı kişilerdeki kutuları IoU ≥ 0,5 ile birleştirilir (bir fiziksel sayı = bir örnek).
Güven: güçlü (≥ 2 kişi aynı değer + listede), orta (1 kişi + listede), zayıf (yalnız emin okuma + listede),
çelişkili (kişiler ayrışıyor ya da değer listede yok). İnternet krokileri: model okumalarından ayrıca (bölüm sonu).
"""

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))
sys.path.insert(0, str(REPO / "deneyler" / "internet_krokileri"))

INSAN = ("onay", "aday_secimi", "yazma", "emin_duzeltme", "ekleme")


def d(s):
    try:
        return Decimal(str(s).replace(",", ".")).normalize()
    except InvalidOperation:
        return None


def modul(yol: Path, ad: str):
    """Aynı adlı iki dogru_cevaplar.py (01–02 ve internet) karışmasın: dosya yoluyla yükle."""
    spec = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dogru_listeleri() -> dict[str, Counter]:
    DOGRU = modul(REPO / "deneyler" / "ocr_karsilastirma" / "dogru_cevaplar.py", "dogru_01_02").DOGRU
    from dogru_cevaplar_03_07 import GERCEK
    out = {"02": Counter(d(v) for v in DOGRU["02"])}
    out.update({k: Counter(d(s[0]) for s in v["sayilar"] if "?" not in str(s[0])) for k, v in GERCEK.items()})
    return out


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    ic = max(0, x1 - x0) * max(0, y1 - y0)
    alan = lambda k: max(1e-9, (k[2] - k[0]) * (k[3] - k[1]))  # noqa: E731
    return ic / (alan(a) + alan(b) - ic)


def etiketler(kok: Path):
    """[(kroki, kutu, değer, insan mı, kişi)] bitmiş krokilerin son listelerinden."""
    out = []
    for oz_yol in sorted(kok.rglob("*_ozet.json")):
        oz = json.loads(oz_yol.read_text(encoding="utf-8"))
        if not oz.get("bitis"):
            continue
        olay_yol = oz_yol.with_name(oz_yol.name.replace("_ozet.json", ".jsonl"))
        olaylar = [json.loads(s) for s in olay_yol.read_text(encoding="utf-8").splitlines() if s.strip()] \
            if olay_yol.exists() else []
        dokunulan = {o["yer"] for o in olaylar if o.get("tur") in INSAN}
        kisi = f"{oz_yol.parent.parent.name}/{oz['kisi']}" if oz_yol.parent.parent != kok else oz["kisi"]
        for s in oz.get("son_sayilar", []):
            deger = s.get("deger_hesaplanan")
            if not deger or " " in deger or not s.get("kutu"):      # boş, iki sayı birleşik ya da kutusuz
                continue
            out.append((oz["kroki"], s["kutu"], d(deger), s["yer"] in dokunulan, kisi))
    return out


def kumele(ets):
    kumeler = []
    for e in ets:
        for k in kumeler:
            if k[0][0] == e[0] and iou(k[0][1], e[1]) >= 0.5:
                k.append(e)
                break
        else:
            kumeler.append([e])
    return kumeler


def sinifla(kumeler, dogru):
    """→ {kroki: Counter(güven)}, kutusu bulunamayan doğru değer sayısı, doğrulanmış yerler
    [{kroki, kutu, deger, guc}] (kutu: kümede önce insan etiketinin kutusu)."""
    kalan = {k: Counter(v) for k, v in dogru.items()}
    sonuc, yerler = defaultdict(Counter), []
    # önce güçlüler değer kotasını alsın
    def anahtar(k):
        insan = {e[4] for e in k if e[3]}
        return -len(insan)
    for k in sorted(kumeler, key=anahtar):
        kroki = k[0][0]
        insan_degerler = Counter(e[2] for e in k if e[3])
        insan_kisi = {e[4] for e in k if e[3]}
        degerler = insan_degerler or Counter(e[2] for e in k)
        deger, _ = degerler.most_common(1)[0]
        celiski = len(degerler) > 1
        listede = kroki in kalan and kalan[kroki][deger] > 0
        if celiski or not listede:
            sonuc[kroki]["çelişkili"] += 1
            continue
        kalan[kroki][deger] -= 1
        guc = "güçlü" if len({e[4] for e in k if e[3] and e[2] == deger}) >= 2 else "orta" if insan_kisi else "zayıf"
        sonuc[kroki][guc] += 1
        kutu = next((e[1] for e in k if e[3]), k[0][1])
        yerler.append({"kroki": kroki, "kutu": [float(v) for v in kutu], "deger": deger, "guc": guc})
    kutusuz = {k: sum(v.values()) for k, v in kalan.items()}
    return sonuc, kutusuz, yerler


def internet(dogru_int):
    """İnternet krokileri: Florence karolu okumada seçilen değeri doğru listede olan kümeler (zayıf; konumsuz)."""
    from puanla import kumele as fkumele, sec, sayi, tespitler
    kayit = json.loads((REPO / "deneyler" / "internet_krokileri" / "sonuclar" / "karo.json").read_text(encoding="utf-8"))
    out = {}
    for kod, liste in dogru_int.items():
        kalan, n = Counter(liste), 0
        for k in fkumele(tespitler(kayit[kod])):
            en = sec(k)[0]
            if len(en) == 1 and kalan[sayi(en[0])] > 0:
                kalan[sayi(en[0])] -= 1
                n += 1
        out[kod] = {"zayıf (Florence ∩ liste)": n, "kutusuz": sum(kalan.values()), "liste": sum(liste.values())}
    return out


def main():
    dogru = dogru_listeleri()
    ets = [e for e in etiketler(REPO / "kayitlar") if e[0] in dogru]
    kumeler = kumele(ets)
    sonuc, kutusuz, _ = sinifla(kumeler, dogru)
    print(f"Kayıtlardaki etiket: {len(ets)} (kişi × yer), fiziksel yer (IoU ≥ 0,5): {len(kumeler)}")
    print(f"{'kroki':<6}{'liste':>6}{'güçlü':>7}{'orta':>6}{'zayıf':>7}{'çelişki':>9}{'kutusuz':>9}")
    top = Counter()
    for kod in sorted(dogru):
        s = sonuc[kod]
        n = sum(dogru[kod].values())
        print(f"{kod:<6}{n:>6}{s['güçlü']:>7}{s['orta']:>6}{s['zayıf']:>7}{s['çelişkili']:>9}{kutusuz[kod]:>9}")
        top.update(s)
        top["liste"] += n
        top["kutusuz"] += kutusuz[kod]
    print(f"{'toplam':<6}{top['liste']:>6}{top['güçlü']:>7}{top['orta']:>6}{top['zayıf']:>7}{top['çelişkili']:>9}"
          f"{top['kutusuz']:>9}")
    INT = modul(REPO / "deneyler" / "internet_krokileri" / "dogru_cevaplar.py", "dogru_internet").KROKILER
    dogru_int = {k: Counter(d(s[0]) for s in v["sayilar"]) for k, v in INT.items()}
    it = internet(dogru_int)
    print("\nİnternet krokileri (Florence karolu okuma ∩ doğru liste, zayıf):")
    for k, v in it.items():
        print(f"  {k}: {v}")
    (KLASOR / "sonuclar").mkdir(exist_ok=True)
    (KLASOR / "sonuclar" / "ince_ayar_sayim.json").write_text(json.dumps(
        {"kayit_etiket": len(ets), "fiziksel_yer": len(kumeler), "kroki": {k: dict(v) for k, v in sonuc.items()},
         "kutusuz": kutusuz, "internet": it}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
