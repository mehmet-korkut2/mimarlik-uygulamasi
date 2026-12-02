"""Ölçümden sonra: görüşme belgesinin B listesindeki şüpheli sayılardan (03–07) hangileri ölçümde çözüldü?

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/duzeltme_olcumu/belirsiz_sayilar.py [kayıt klasörü]
Varsayılan klasör `kayitlar/`. Çıktı: tablo + sonuclar/belirsiz_sayilar.json. **Ölçüm bitmeden çalıştırılmaz.**

Şüpheli sayılar: `deneyler/konum_florence/dogru_cevaplar_03_07.py`'de emin=False olanlar. Seçenekler = değer + notun
"olabilir" geçen bölümündeki sayılar ("7 kıvrık; 52 de olabilir" → 57, 52).
Kayıtlar: rol="olcum" ve bitmiş kroki özetlerinin `son_sayilar`'ı (her kişinin düzeltilmiş son listesi).

Sınıflar:
- "çözüldü": ölçüme giren herkes o krokinin son listesinde aynı seçeneği yazmış.
- "çözüldü?": aynı, ama o değer krokinin kesin (şüphesiz) sayılarında da geçiyor; o yerdeki sayı da olabilir.
- "belirsiz": kimse ya da yalnız bir kişi bir seçenek yazmış, ya da farklı seçenekler yazılmış.

SINIR: Eşleme değer üzerinden, konumsuz (şüpheli sayıların konumu listede yok). "çözüldü" bir öneridir; B listesinden
çıkarmadan önce gözle kontrol edin.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))

from dogru_cevaplar_03_07 import GERCEK  # noqa: E402

SAYI = re.compile(r"\d+(?:,\d+)?")


def secenekler(deger: str, notu: str) -> list[str]:
    """Değer + notun "olabilir" geçen bölümlerindeki sayılar ("7 kıvrık; 52 de olabilir" → 52; 7 rakam tarifi)."""
    out = [] if deger == "?" else [deger]
    for bolum in notu.split(";"):
        if "olabilir" not in bolum:
            continue
        for s in SAYI.findall(bolum):
            if s not in out:
                out.append(s)
    return out


def _son_sayilar(kok: Path, kod: str) -> dict[str, list[str]]:
    """{kişi: [son sayı değerleri]}: ölçüm rolündeki ve bitmiş özetler."""
    out = {}
    for yol in sorted(kok.glob(f"*/{kod}_ozet.json")):
        o = json.loads(yol.read_text(encoding="utf-8"))
        if o.get("rol") != "olcum" or not o.get("bitis"):
            continue
        out[o["kisi"]] = [str(s.get("deger_hesaplanan") or s.get("deger")) for s in o.get("son_sayilar", [])]
    return out


def sinifla(kok: Path, kodlar=("03", "04", "05", "06", "07")) -> list[dict]:
    sonuc = []
    for kod in kodlar:
        kayitlar = _son_sayilar(kok, kod)
        kesin = Counter(d for d, _, _, emin, _ in GERCEK[kod]["sayilar"] if emin)
        for deger, _, _, emin, notu in GERCEK[kod]["sayilar"]:
            if emin:
                continue
            sec = secenekler(deger, notu)
            kisiler = {k: [s for s in sec if s in v] for k, v in kayitlar.items()}
            kisiler = {k: v for k, v in kisiler.items() if v}
            ortak = set.intersection(*(set(v) for v in kisiler.values())) if kisiler else set()
            r = {"kroki": kod, "deger": deger, "secenekler": sec, "kisiler": kisiler, "olcum_kisi": len(kayitlar),
                 "cevap": None, "durum": "belirsiz", "not": notu}
            if kayitlar and len(kisiler) == len(kayitlar) and len(ortak) == 1:
                r["cevap"] = ortak.pop()
                if kesin[r["cevap"]]:
                    r["durum"] = "çözüldü?"
                    r["not"] = f"{r['cevap']} krokinin kesin sayılarında başka yerde de geçiyor; gözle kontrol edin"
                else:
                    r["durum"] = "çözüldü"
            sonuc.append(r)
    return sonuc


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    kok = Path(argv[0]) if argv else REPO / "kayitlar"
    sonuc = sinifla(kok)
    print(f"Kayıtlar: {kok}\n{'kroki':<6} {'değer':<7} {'durum':<10} {'cevap':<7} kişiler")
    for r in sonuc:
        print(f"{r['kroki']:<6} {r['deger']:<7} {r['durum']:<10} {str(r['cevap'] or '—'):<7} {r['kisiler']}")
    cikar = [r for r in sonuc if r["durum"] == "çözüldü"]
    print(f"\nB listesinden çıkarılabilir (gözle kontrol ederek): {len(cikar)} / {len(sonuc)}")
    (KLASOR / "sonuclar").mkdir(exist_ok=True)
    (KLASOR / "sonuclar" / "belirsiz_sayilar.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1),
                                                               encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
