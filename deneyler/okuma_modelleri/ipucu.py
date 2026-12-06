"""Deney: "program şu sayıları da gördü, yerini bulamadı" ipucu listesi (2. aşama). Model çağırmaz; ekrana eklenmez.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/okuma_modelleri/ipucu.py

Önceden konan tanımlar:
- Ekranın gösterdiği yerler: 03–07 okuma v3 (`veri/okuma_v3/<kod>_v3_ekran.json`; karşılaştırma için ekran A), 02 canlı
  akış (`veri/ekran/02_canli.json`). Gösterilen değerler = yerlerin `deger`'lerindeki sayılar (çoklu küme).
- Eksik sayılar = doğru listesi − gösterilen değerler (çoklu küme). 03–07'de yalnız emin 147 sayı; 02'de 14 sayı.
  Bunlar kullanıcının 2. aşamada eklemesi gereken sayılar (değeri ekranda hiç görünmeyen).
- İpucu = GLM-OCR'ın okuduğu değerler − gösterilen değerler (çoklu küme). Çeşitler: GLM tam görsel; GLM karo
  (konumsuz birleşim: değer başına tek okumadaki en çok sayı); GLM karo destek ≥ 2 (değer en az 2 ayrı karo × açı
  okumasında); tam ∪ karo ≥ 2.
- Süzgeç (gürültü görüldükten SONRA eklendi; Florence'taki uydurma ve tek hane süzmenin benzeri): bir okumada bir
  değer ≥ 3 kez geçiyorsa (tekrar döngüsü) o okumada her değer en çok 1 sayılır; 10'dan küçük tam sayılar atılır
  (02–07 doğru listelerinde yok). Süzgeçsiz sonuç da yazılır.
- Kapsam = eksik ∩ ipucu; gürültü = ipucu − kapsam (listede olmayan ya da zaten gösterilen fazlası).
"""

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO))


def _modul(yol, ad):
    spec = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P = _modul(KLASOR / "puanla.py", "okuma_ortak_puan")


def d(s):
    try:
        return Decimal(str(s).replace(",", ".")).normalize()
    except InvalidOperation:
        return None


def dogru(kod) -> Counter:
    if kod == "02":
        D = _modul(REPO / "deneyler" / "ocr_karsilastirma" / "dogru_cevaplar.py", "dogru_01_02").DOGRU
        return Counter(d(v) for v in D["02"])
    return P.dogru(kod)[0]


def gosterilen(yol: Path) -> Counter:
    from mimarlik.ekran.veri import yukle
    return Counter(x for y in yukle(yol).yerler for x in P.degerler(y.deger or "") if x is not None)


def suz(c: Counter) -> Counter:
    """Bir okumanın değerleri: döngüdeyse her değer 1; tek haneli tam sayılar atılır."""
    if c and max(c.values()) >= 3:
        c = Counter(set(c))
    return Counter({x: n for x, n in c.items() if not (x == x.to_integral_value() and x < 10)})


SUZGEC = True


def _okumalar(kayit) -> dict:
    okuma = defaultdict(Counter)
    for t in kayit["tespitler"]:
        okuma[(t.get("karo", 0), t.get("aci", "0"))].update(x for x in P.degerler(t["metin"]) if x is not None)
    return {k: suz(c) if SUZGEC else c for k, c in okuma.items()}


def glm_tam(kayit) -> Counter:
    out = Counter()
    for c in _okumalar(kayit).values():
        out += c
    return out


def glm_karo(kayit, destek=1) -> Counter:
    okuma = _okumalar(kayit)
    out = Counter()
    for c in okuma.values():
        out |= c
    gor = Counter(x for c in okuma.values() for x in c)
    return Counter({x: n for x, n in out.items() if gor[x] >= destek})


def olc(dogru_c: Counter, goster: Counter, glm: Counter) -> dict:
    eksik = dogru_c - goster
    ipucu = glm - goster
    kapsam = eksik & ipucu
    return {"eksik": sum(eksik.values()), "ipucu": sum(ipucu.values()), "kapsam": sum(kapsam.values()),
            "gurultu": sum(ipucu.values()) - sum(kapsam.values())}


def main():
    global SUZGEC
    for SUZGEC in (False, True):
        print(f"\n===== süzgeç {'VAR' if SUZGEC else 'YOK'} =====")
        tablo()


def tablo():
    tam = json.loads((KLASOR / "sonuclar" / "glm_tam.json").read_text(encoding="utf-8"))
    karo = json.loads((KLASOR / "sonuclar" / "glm_karo.json").read_text(encoding="utf-8"))
    kaynaklar = {"v3": lambda k: REPO / "veri" / "okuma_v3" / f"{k}_v3_ekran.json",
                 "A": lambda k: REPO / "veri" / "ekran" / f"{k}_A.json"}
    cesitler = {"tam": lambda k: glm_tam(tam[k]), "karo": lambda k: glm_karo(karo[k]),
                "karo≥2": lambda k: glm_karo(karo[k], 2), "tam∪karo≥2": lambda k: glm_tam(tam[k]) | glm_karo(karo[k], 2)}
    rapor = {}
    for kay, yolf in kaynaklar.items():
        print(f"\nEkranın yerleri: {kay} (02: canlı)")
        print(f"{'çeşit':<12}" + "".join(f"{k:>16}" for k in ["02", "03", "04", "05", "06", "07"]) + f"{'toplam':>18}")
        for ad, f in cesitler.items():
            top, hucre = Counter(), []
            for k in ["02", "03", "04", "05", "06", "07"]:
                yol = REPO / "veri" / "ekran" / "02_canli.json" if k == "02" else yolf(k)
                r = olc(dogru(k), gosterilen(yol), f(k))
                rapor.setdefault(kay, {}).setdefault(ad, {})[k] = r
                top.update(r)
                hucre.append(f"{r['kapsam']}/{r['eksik']} (+{r['gurultu']})")
            print(f"{ad:<12}" + "".join(f"{h:>16}" for h in hucre) +
                  f"{top['kapsam']:>7}/{top['eksik']} (+{top['gurultu']})")
    print("\nhücre: eksiklerden ipucunda olan / eksik (ipucundaki gürültü)")
    (KLASOR / "sonuclar" / f"ipucu{'_suzgecli' if SUZGEC else ''}.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
