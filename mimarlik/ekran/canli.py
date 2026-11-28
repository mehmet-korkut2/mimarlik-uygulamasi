"""01–02 canlı akış: ürünün `kroki.coz` çıktısı -> ekranın ortak biçimi; düzeltmelerle planı yeniden kurmak.

Ürünün okuma kodu değişmez. Isınma krokisi (02) sunucu açılırken `output/<ad>.json`'daki kayıtlı Qwen
cevaplarıyla hazırlanır (`hazirla`); Y2 parçaları değiştiyse coz Qwen'e yeniden sorar.
Kapı cevabı (`kapi_cevabi`) kaydedilir ama bu sürümde planı değiştirmez: ürünün kapı kuralı açıklığın boyunu
ipucunun değerinden alıyor, kanıtsız boşlukta bu değer yok.
"""

import json
from pathlib import Path

import cv2

from mimarlik.ekran.veri import KapiSorusu, KrokiVerisi, Yer, kaydet
from mimarlik.kroki import Duzeltme, coz

ISINMA = {"01": "01_kolay_tek_oda_180x140", "02": "02_kolay_tek_oda_300x240"}
CEVAPLAR = ("onay", "aday_secimi", "yazma", "sayi_yok", "emin_duzeltme")


def canli_verisi(rapor: dict, fotograf: str, kod: str) -> KrokiVerisi:
    px = rapor.get("parcalar_px", {})
    yerler = []
    for i, o in enumerate(rapor["olculer"]):
        if o["bolge"] is None:
            continue
        d = str(o["deger"])
        yerler.append(Yer(id=f"o{i}", kutu=[float(v) for v in o["bolge"]], yon=0, deger=d, adaylar=[d],
                          emin=bool(o["emin"]), duvar=px.get(o["parca_id"]), tur="olcu"))
    kapilar = [KapiSorusu(id=f"k{i}", nokta=[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2])
               for i, (a, b) in enumerate(rapor.get("bosluklar", []))]
    return KrokiVerisi(kroki=kod, kaynak="canli", fotograf=fotograf, plan_kurulabilir=bool(rapor["kenarlar"]),
                       yerler=yerler, kapi_sorulari=kapilar)


def _cm(yeni_deger) -> int | None:
    """Kayıttaki hesaplanmış değer -> cm (tam sayı). "1,5 20" gibi çok sayılıysa ilki; boşsa None."""
    if yeni_deger is None:
        return None
    ilk = str(yeni_deger).split(" ")[0]
    return int(round(float(ilk.replace(",", "."))))


def duzeltme_kur(veri: KrokiVerisi, olaylar: list[dict]) -> tuple[Duzeltme, dict[str, tuple]]:
    """Olaylardan (sırayla, son değer geçerli) Duzeltme. Döner: (Duzeltme, {ekleme id: (değer, kutu)})."""
    kutu = {y.id: tuple(y.kutu) for y in veri.yerler}
    degerler, eklenen = {}, {}
    for o in olaylar:
        yer, tur = o.get("yer"), o.get("tur")
        if tur == "ekleme":
            eklenen[yer] = (_cm(o.get("yeni_deger")), tuple(o["kutu"]))
        elif tur in CEVAPLAR and yer in eklenen:
            eklenen[yer] = (_cm(o.get("yeni_deger")), eklenen[yer][1])
        elif tur in CEVAPLAR and yer in kutu:
            degerler[kutu[yer]] = _cm(o.get("yeni_deger"))
    eklenen = {k: v for k, v in eklenen.items() if v[0] is not None}
    return Duzeltme(degerler, list(eklenen.values())), eklenen


def yeniden_coz(bgr, veri: KrokiVerisi, olaylar: list[dict], ham: dict | None, sor) -> tuple[dict, list[str]]:
    """Düzeltmelerle coz. Döner: (rapor, plana bağlanamayan ekleme id'leri).

    Ürünün değer atamasında uzaklık sınırı yok: tıklanan yerin yakınında ölçüye dönüşmeyen ekleme uzak bir
    bölgeye bağlanabilir. Böyle eklemeler "bağlanamadı" sayılır ve plan onlarsız yeniden kurulur.
    """
    duz, eklenen = duzeltme_kur(veri, olaylar)
    rapor = coz(bgr, sor, ham, duzeltme=duz)

    def bagli(deger, k):
        cx, cy = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
        pay = max(k[2] - k[0], k[3] - k[1])
        for o in rapor["olculer"]:
            b = o["bolge"]
            if o["deger"] == deger and b is not None and \
                    b[0] - pay <= cx <= b[2] + pay and b[1] - pay <= cy <= b[3] + pay:
                return True
        return False

    baglanamayan = [i for i, (d, k) in eklenen.items() if not bagli(d, k)]
    if baglanamayan:
        kalan = [v for i, v in eklenen.items() if i not in baglanamayan]
        rapor = coz(bgr, sor, ham, duzeltme=Duzeltme(duz.degerler, kalan))
    return rapor, baglanamayan


def hazirla(kod: str, foto_kok: Path, fotograf: str, okuma_json: Path | None, veri_kok: Path, sor) -> KrokiVerisi:
    """Isınma krokisini hazırlar: veri/ekran/<kod>_canli.json + <kod>_canli_ham.json (okuma cevapları)."""
    bgr = cv2.imread(str(foto_kok / fotograf))
    if bgr is None:
        raise FileNotFoundError(f"Fotoğraf okunamadı: {fotograf}")
    kayit = json.loads(okuma_json.read_text(encoding="utf-8"))["ham"] if okuma_json else None
    rapor = coz(bgr, sor, kayit)
    v = canli_verisi(rapor, fotograf, kod)
    kaydet(v, veri_kok / f"{kod}_canli.json")
    (veri_kok / f"{kod}_canli_ham.json").write_text(json.dumps(rapor["ham"], ensure_ascii=False), encoding="utf-8")
    return v


def kapanma_metni(kapanma: dict) -> list[str]:
    """Ekran için kısa kapanma notları: "kapanıyor" ya da "yatayda 48 cm fark"."""
    out = []
    bulunma = {"yatay": "yatayda", "dikey": "dikeyde"}
    for eksen in ("yatay", "dikey"):
        e = kapanma.get(eksen) or {}
        if e.get("tutuyor"):
            out.append(f"{eksen}: kapanıyor")
        elif e.get("fark_cm") is not None and e.get("durum") == "kapanmiyor":
            out.append(f"{bulunma[eksen]} {abs(e['fark_cm']):.0f} cm fark (kapanmıyor)")
        else:
            out.append(e.get("not") or f"{eksen}: doğrulanamadı")
    return out
