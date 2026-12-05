"""Düzeltme ekranı kayıtlarından ölçüm: A/B ve sor/gizle (tasarım 4.5; ana başarı ölçütü "kaç düzeltmede doğru plan").

    PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/duzeltme_olcumu/analiz.py [kayıt klasörü] [--pilot | --isinma]
Varsayılan klasör `kayitlar/` (ya da yedek: ~/MimarlikYedek). Çıktı: tablo + sonuclar/analiz.json (yalnız sayılar).

- Yalnız `rol="olcum"` ve bitmiş krokiler sayılır (ısınma, pilot ve yarım kalanlar hariç; yarım kalanlar ayrıca
  listelenir); `--pilot` yalnız pilotu, `--isinma` yalnız ısınmaları (ör. pilot2'nin 02 denemesi) gösterir.
- **Ölçüm v2:** aşama geçişi olayları (`tur="asama"`) düzeltme sayılmaz. Aşama başına süre: her olay kendi aşamasına,
  geçiş olayı bıraktığı aşamaya, son kontrol süresi (`son_ms`) son aşamaya; v1 kayıtlarında hepsi 1. aşama.
- **Doğruluk** (ölçüm v1 raporu bölüm 3): "Bitti"deki son liste ile doğru cevap listesi değer bazında, konumsuz:
  doğru (ikisinde de), eksik (doğru listede var, son listede yok), fazla (son listede var, doğruda yok = fazla ya da
  yanlış okunuş). Doğru listesi olmayan krokide "—". Listeler: 01–02 `ocr_karsilastirma/dogru_cevaplar.py`, 03–07
  `konum_florence/dogru_cevaplar_03_07.py` ("?" içerenler hariç; mimar onaylı değil), v2'nin yeni krokileri
  `dogru_cevaplar_v2.py` (`DOGRU = {kod: [değerler]}`; mimarın listesi gelince eklenir).
- Emin yanlış = programın emin gösterdiği ve kullanıcının düzelttiği yer sayısı (kullanıcının kendi cevabını ya da
  eklemesini düzeltmesi sayılmaz).
- Düzeltme sayısı = olay sayısı (CLAUDE.md bölüm 4: bir soruyu cevaplamak, bir sayıyı değiştirmek, eklemek, duvarı
  "yanlış" işaretlemek hepsi düzeltmedir). Süre: özetteki toplam_ms (aralar düşülmüş; tarayıcı kapalı süre dahil,
  `bosta_ms` ayrıca) ve etkin_ms (olay süreleri toplamı; süre kuralı: her olay önceki olaydan bu yana etkin süre).
- **Gizle tahmini (TAHMİN):** sorulan her yer gizlenseydi: cevabı sayıysa kişi onu "ekleme" ile yazacaktı (o kişinin
  ölçülen ortalama ekleme süresi; kişinin eklemesi yoksa herkesin ortalaması), cevabı "sayı yok" ise 0.
"""

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

SORU_CEVAPLARI = ("onay", "aday_secimi", "yazma", "sayi_yok")
KAYNAKLAR = ("A", "B")
ROL_KAYNAKLARI = {"olcum": KAYNAKLAR, "pilot": ("A",), "isinma": ("canli",)}
DENEYLER = Path(__file__).resolve().parents[1]


def _deger(v) -> str:
    return str(v).strip().replace(".", ",")


def _modul(yol: Path):
    if not yol.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"_dogru_{yol.parent.name}_{yol.stem}", yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def dogru_listeleri() -> dict[str, Counter]:
    """Kroki kodu → doğru değerlerin çoklu kümesi ("?" içerenler hariç)."""
    out = {}
    m = _modul(DENEYLER / "ocr_karsilastirma" / "dogru_cevaplar.py")
    if m:
        out.update({k: Counter(_deger(v) for v in vs) for k, vs in m.DOGRU.items()})
    m = _modul(DENEYLER / "konum_florence" / "dogru_cevaplar_03_07.py")
    if m:
        out.update({k: Counter(_deger(s[0]) for s in v["sayilar"] if "?" not in str(s[0]))
                    for k, v in m.GERCEK.items()})
    m = _modul(Path(__file__).resolve().parent / "dogru_cevaplar_v2.py")
    if m:
        out.update({k: Counter(_deger(v) for v in vs) for k, vs in m.DOGRU.items()})
    return out


def dogruluk(son_sayilar: list[dict], dogru: Counter) -> dict:
    """Son liste ↔ doğru liste, değer bazında (konumsuz). Bir yerdeki "39 56" iki sayı sayılır."""
    son = Counter()
    for y in son_sayilar or []:
        # "Bitti"de hesaplanamayan (biçimi bozuk) değer sayı değildir: listeye girmez
        metin = y["deger_hesaplanan"] if "deger_hesaplanan" in y else y.get("deger")
        for parca in str(metin or "").split():
            son[_deger(parca)] += 1
    eslesen = sum((son & dogru).values())
    return {"dogru_listede": sum(dogru.values()), "son_listede": sum(son.values()), "dogru": eslesen,
            "eksik": sum(dogru.values()) - eslesen, "fazla": sum(son.values()) - eslesen}


def asama_sureleri(olaylar: list[dict], son_ms: int = 0) -> dict[str, int]:
    """Aşama başına etkin süre: olay → kendi aşaması (geçiş olayı → bıraktığı aşama); son_ms → son aşama."""
    out = {"1": 0, "2": 0, "3": 0}
    son = 1
    for o in olaylar:
        if o.get("tur") == "asama":
            a, son = o.get("eski", 1), o.get("yeni", son)
        else:
            a = o.get("asama", 1)
        out[str(a)] = out.get(str(a), 0) + (o.get("sure_ms") or 0)
    out[str(son)] += son_ms or 0
    return out


def _oku(kok: Path):
    """[(özet, olaylar)] her kişi/kroki için."""
    out = []
    for ozet_yolu in sorted(kok.glob("*/*_ozet.json")):
        ozet = json.loads(ozet_yolu.read_text(encoding="utf-8"))
        olay_yolu = ozet_yolu.with_name(ozet_yolu.name.replace("_ozet.json", ".jsonl"))
        olaylar = []
        if olay_yolu.exists():
            for s in olay_yolu.read_text(encoding="utf-8").splitlines():
                try:
                    olaylar.append(json.loads(s))
                except json.JSONDecodeError:
                    continue
        out.append((ozet, olaylar))
    return out


def analiz(kok: Path, pilot: bool = False, rol: str | None = None, dogru: dict | None = None) -> dict:
    rol = rol or ("pilot" if pilot else "olcum")
    dogru = dogru_listeleri() if dogru is None else dogru
    hepsi = [(oz, ol) for oz, ol in _oku(kok) if oz.get("rol") == rol]
    kayitlar = [(oz, ol) for oz, ol in hepsi if oz.get("bitis")]          # yarım kalan kroki toplamlara girmez
    bitmemis = [{"kisi": oz["kisi"], "kroki": oz["kroki"], "kaynak": oz["kaynak"], "olay": len(ol)}
                for oz, ol in hepsi if not oz.get("bitis")]
    kaynaklar = ROL_KAYNAKLARI[rol]

    kroki_kaynak = defaultdict(lambda: defaultdict(dict))
    toplam = {k: {"duzeltme": 0, "toplam_ms": 0, "etkin_ms": 0, "kroki": 0, "dogru": 0, "eksik": 0, "fazla": 0,
                  "dogruluk_kroki": 0} for k in kaynaklar}
    tur_sure = defaultdict(list)
    emin_yanlis = {k: 0 for k in kaynaklar}
    baglama = {k: 0 for k in kaynaklar}
    ekleme = defaultdict(list)
    for oz, tum in kayitlar:
        kay, kisi, kroki = oz["kaynak"], oz["kisi"], oz["kroki"]
        ol = [o for o in tum if o.get("tur") != "asama"]          # aşama geçişi düzeltme değil
        d = dogruluk(oz.get("son_sayilar"), dogru[kroki]) if kroki in dogru else None
        kroki_kaynak[kroki][kay][kisi] = {"duzeltme": len(ol), "toplam_ms": oz.get("toplam_ms"),
                                          "etkin_ms": oz.get("etkin_ms"),
                                          "bosta_ms": sum(b["ms"] for b in oz.get("bosta", [])),
                                          "dogruluk": d, "asama_ms": asama_sureleri(tum, oz.get("son_ms", 0)),
                                          "hazir_onayi": oz.get("hazir_onayi")}
        if kay in toplam:
            t = toplam[kay]
            t["duzeltme"] += len(ol)
            t["toplam_ms"] += oz.get("toplam_ms") or 0
            t["etkin_ms"] += oz.get("etkin_ms") or 0
            t["kroki"] += 1
            if d:
                for a in ("dogru", "eksik", "fazla"):
                    t[a] += d[a]
                t["dogruluk_kroki"] += 1
        for o in ol:
            tur_sure[o["tur"]].append(o["sure_ms"])
            if o["tur"] == "ekleme":
                ekleme[kisi].append(o["sure_ms"])
        if kay in emin_yanlis:
            # Programın "emin" gösterdiği yer düzeltildi: kullanıcının kendi cevabını ya da eklemesini
            # düzeltmesi sayılmaz (e… = ekleme; daha önce soru olarak cevaplanmış yer).
            cevapli = {o["yer"] for o in ol if o["tur"] in SORU_CEVAPLARI}
            emin_yanlis[kay] += len({o["yer"] for o in ol if o["tur"] == "emin_duzeltme"
                                     and not str(o["yer"]).startswith("e") and o["yer"] not in cevapli})
            baglama[kay] += sum(o["tur"] == "baglama_yanlis" for o in ol)

    # Gizle tahmini
    genel = mean([m for v in ekleme.values() for m in v]) if ekleme else None
    kisiler = sorted({oz["kisi"] for oz, _ in kayitlar}, key=lambda k: [oz["kisi"] for oz, _ in kayitlar].index(k))
    ek_ort = {k: (mean(ekleme[k]) if ekleme.get(k) else genel) for k in kisiler}
    ek_kaynak = {k: ("kendi eklemeleri" if ekleme.get(k) else "genel ortalama") for k in kisiler}
    gizle = defaultdict(lambda: defaultdict(dict))
    for oz, ol in kayitlar:
        sorular = [o for o in ol if o["tur"] in SORU_CEVAPLARI]     # aşama olayları burada zaten yok
        sayili = [o for o in sorular if o["tur"] != "sayi_yok"]
        ort = ek_ort.get(oz["kisi"])
        gizle[oz["kroki"]][oz["kaynak"]][oz["kisi"]] = {
            "sor_ms": sum(o["sure_ms"] for o in sorular), "sor_duzeltme": len(sorular),
            "gizle_ms": round(len(sayili) * ort) if ort is not None else None, "gizle_duzeltme": len(sayili)}

    def sozluk(d):
        return {k: sozluk(v) if isinstance(v, defaultdict) else v for k, v in d.items()}

    return {"rol": rol, "kroki_kaynak": sozluk(kroki_kaynak), "kaynak_toplam": toplam, "bitmemis": bitmemis,
            "tur_ortalama_ms": {t: mean(v) for t, v in sorted(tur_sure.items())},
            "emin_yanlis": emin_yanlis, "baglama_yanlis": baglama,
            "gizle_tahmini": {"tahmin": True, "kisi_ekleme_ort_ms": ek_ort, "kisi_ekleme_kaynagi": ek_kaynak,
                              "kroki": sozluk(gizle)}}


def _dk(ms):
    return "—" if ms is None else f"{ms / 60000:.1f} dk"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    rol = "pilot" if "--pilot" in argv else "isinma" if "--isinma" in argv else "olcum"
    yollar = [a for a in argv if not a.startswith("--")]
    kok = Path(yollar[0]) if yollar else Path(__file__).resolve().parents[2] / "kayitlar"
    a = analiz(kok, rol=rol)
    print(f"Kayıtlar: {kok}  (rol: {a['rol']})\n")
    print(f"{'kroki':<6} {'kaynak':<6} {'kişi':<10} {'düzeltme':>8} {'toplam':>9} {'etkin':>9} {'boşta':>8}"
          f"   {'doğru/liste':>11} {'eksik':>5} {'fazla':>5}   {'①':>7} {'②':>7} {'③':>7}  onay")
    for kroki in sorted(a["kroki_kaynak"]):
        for kay, kisiler in sorted(a["kroki_kaynak"][kroki].items()):
            for kisi, v in kisiler.items():
                d, s = v["dogruluk"], v["asama_ms"]
                dg = (f"{d['dogru']:>5}/{d['dogru_listede']:<5} {d['eksik']:>5} {d['fazla']:>5}" if d
                      else f"{'—':>11} {'—':>5} {'—':>5}")
                print(f"{kroki:<6} {kay:<6} {kisi:<10} {v['duzeltme']:>8} {_dk(v['toplam_ms']):>9} "
                      f"{_dk(v['etkin_ms']):>9} {_dk(v['bosta_ms']):>8}   {dg}   "
                      f"{_dk(s['1']):>7} {_dk(s['2']):>7} {_dk(s['3']):>7}  {'✓' if v['hazir_onayi'] else '—'}")
    if not a["kroki_kaynak"]:
        print("(kayıt yok)")
    print("\nKaynak toplamı:")
    for kay, t in a["kaynak_toplam"].items():
        print(f"  {kay}: {t['kroki']} kroki, {t['duzeltme']} düzeltme, toplam {_dk(t['toplam_ms'])}, "
              f"etkin {_dk(t['etkin_ms'])}, emin yer düzeltmesi {a['emin_yanlis'][kay]}, "
              f"yanlış duvar {a['baglama_yanlis'][kay]}")
        if t["dogruluk_kroki"]:
            n = t["dogru"] + t["eksik"]
            print(f"     doğruluk ({t['dogruluk_kroki']} kroki): doğru {t['dogru']}/{n} ({t['dogru'] / n:.0%}), "
                  f"eksik {t['eksik']}, fazla/yanlış {t['fazla']}")
    if a["bitmemis"]:
        print("  Bitmemiş (toplamlara girmedi):", a["bitmemis"])
    print("\nTür başına ortalama süre:", {t: f"{v / 1000:.1f} s" for t, v in a["tur_ortalama_ms"].items()})
    print("\nSor / gizle (gizle = TAHMİN; ekleme ortalaması:",
          {k: _dk(v) for k, v in a["gizle_tahmini"]["kisi_ekleme_ort_ms"].items()}, ")")
    for kroki in sorted(a["gizle_tahmini"]["kroki"]):
        for kay, kisiler in sorted(a["gizle_tahmini"]["kroki"][kroki].items()):
            for kisi, v in kisiler.items():
                print(f"  {kroki} {kay} {kisi}: sor {v['sor_duzeltme']} düzeltme / {_dk(v['sor_ms'])}; "
                      f"gizle (tahmin) {v['gizle_duzeltme']} / {_dk(v['gizle_ms'])}")
    cikti = Path(__file__).resolve().parent / "sonuclar" / {"olcum": "analiz.json", "pilot": "analiz_pilot.json",
                                                             "isinma": "analiz_isinma.json"}[rol]
    cikti.parent.mkdir(exist_ok=True)
    cikti.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nYazıldı: {cikti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
