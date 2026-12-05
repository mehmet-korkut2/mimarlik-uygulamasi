"""Düzeltme olaylarının kaydı: `<kok>/<kisi>/<kroki>.jsonl`, her olay bir satır, anında diske.

Kayıtlar `.gitignore`'da ve gizlilik hook'unda (`kayitlar/`).
"""

import json
import shutil
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path

TURLER = ("onay", "aday_secimi", "yazma", "sayi_yok", "emin_duzeltme", "ekleme", "kapi_cevabi", "baglama_yanlis",
          "asama")
# Ölçüm v2: iş üç aşama (1 programın soruları, 2 eksik sayılar, 3 son kontrol). Her olay o anki aşamayı taşır
# (`asama`, isteğe bağlı: v1 kayıtlarında yok); aşama geçişi ayrı bir olay (tur "asama", eski → yeni). Geçiş olayı
# düzeltme değildir, ama süresi (bırakılan aşamada geçen) olaylara dağıtılır: süre toplamı korunur.
ASAMALAR = (1, 2, 3)
ROLLER = ("olcum", "isinma", "pilot")
ALANLAR = ("kisi", "kroki", "kaynak", "rol", "yer", "tur", "sure_ms", "eski", "yeni")
_AD = re.compile(r"^[\w ]+$")   # harf (Türkçe dahil), rakam, _ ve boşluk: yol kaçışı yok
# Yazılan değer: sayı = rakamlar + isteğe bağlı virgüllü kesir; terim = sayılar "+" ile ("45+2");
# metin = terimler tek boşlukla ("1,5 20"). Krokilerde "45+2" gibi yazımlar var (kullanıcı, 2026-11-29).
_SAYI = r"\d+(?:,\d+)?"
_TERIM = rf"{_SAYI}(?:\s*\+\s*{_SAYI})*"
DEGER = re.compile(rf"^{_TERIM}(?: {_TERIM})*$")
SAYI_TURLERI = ("yazma", "emin_duzeltme", "ekleme")     # yeni değer kullanıcının yazdığı metin
CEVAP_TURLERI = ("onay", "aday_secimi", "yazma", "sayi_yok")   # bir soruya tek cevap
_EKLEME_ID = re.compile(r"^e\d+$")


class Cakisma(ValueError):
    """Aynı yere ikinci cevap (sunucu 409 döner)."""


def deger_hesapla(metin: str) -> str:
    """'45+2' -> '47', '1,5+0,5 20' -> '2 20'. Biçim yanlışsa ValueError."""
    if not isinstance(metin, str) or not DEGER.match(metin):
        raise ValueError(f"sayı biçiminde değil: {metin!r} (ör. 120, 1,5, 45+2)")
    out = []
    for terim in re.sub(r"\s*\+\s*", "+", metin).split(" "):
        toplam = sum(Decimal(x.strip().replace(",", ".")) for x in terim.split("+"))
        metin_t = format(toplam.normalize(), "f")
        out.append(metin_t.replace(".", ","))
    return " ".join(out)


def _onceki(yol: Path) -> list[dict]:
    """Önceki olaylar. Yarım kalmış (bozuk) satır atlanır: elektrik kesintisinden sonra yazma durmasın."""
    if not yol.exists():
        return []
    out = []
    for s in yol.read_text(encoding="utf-8").splitlines():
        if s.strip():
            try:
                out.append(json.loads(s))
            except json.JSONDecodeError:
                continue
    return out


def _asama_mi(v) -> bool:
    return type(v) is int and v in ASAMALAR


def guvenli_ad(ad: str, ne: str) -> str:
    if not isinstance(ad, str) or not _AD.match(ad) or ad.strip() != ad:
        raise ValueError(f"geçersiz {ne}: {ad!r}")
    return ad


def olay_yaz(kok: Path, olay: dict) -> Path:
    eksik = [a for a in ALANLAR if a not in olay]
    if eksik:
        raise ValueError(f"eksik alan: {', '.join(eksik)}")
    if olay["tur"] not in TURLER:
        raise ValueError(f"bilinmeyen tür: {olay['tur']}")
    if olay["rol"] not in ROLLER:
        raise ValueError(f"bilinmeyen rol: {olay['rol']}")
    yol = kok / guvenli_ad(olay["kisi"], "kişi") / f"{guvenli_ad(olay['kroki'], 'kroki')}.jsonl"
    # Yalnız bilinen alanlar; zaman her zaman sunucunun (istemcinin gönderdiği yok sayılır)
    olay = {a: olay[a] for a in (*ALANLAR, "kutu", "asama") if a in olay}
    if "asama" in olay and not _asama_mi(olay["asama"]):
        raise ValueError(f"aşama 1, 2 ya da 3 olmalı: {olay['asama']!r}")
    if type(olay["sure_ms"]) is not int or olay["sure_ms"] < 0:
        raise ValueError(f"sure_ms negatif olmayan tamsayı olmalı: {olay['sure_ms']!r}")
    tur, yeni = olay["tur"], olay["yeni"]
    if tur == "asama" and not (_asama_mi(olay["eski"]) and _asama_mi(yeni) and olay["eski"] != yeni):
        raise ValueError(f"geçersiz aşama geçişi: {olay['eski']!r} → {yeni!r}")
    if tur == "emin_duzeltme" and yeni == olay["eski"]:
        raise ValueError("değişiklik yok: eski ve yeni değer aynı")
    if tur in SAYI_TURLERI and not (tur == "emin_duzeltme" and yeni is None):
        olay["yeni_deger"] = deger_hesapla(yeni)
    else:
        olay["yeni_deger"] = yeni
    if tur == "ekleme":
        kutu = olay.get("kutu")
        if not _EKLEME_ID.match(str(olay["yer"])):
            raise ValueError(f"ekleme yeri e<n> olmalı: {olay['yer']!r}")
        if not (isinstance(kutu, list) and len(kutu) == 4 and all(isinstance(v, (int, float)) for v in kutu)):
            raise ValueError("ekleme için kutu [x0, y0, x1, y1] gerekli")
    onceki = _onceki(yol)
    if tur in CEVAP_TURLERI and any(o["yer"] == olay["yer"] and o["tur"] in CEVAP_TURLERI for o in onceki):
        raise Cakisma(f"bu soru zaten cevaplandı: {olay['yer']}")
    if tur == "ekleme" and any(o["yer"] == olay["yer"] for o in onceki):
        raise Cakisma(f"bu ekleme zaten kayıtlı: {olay['yer']}")
    if tur == "baglama_yanlis" and any(o["yer"] == olay["yer"] and o["tur"] == tur for o in onceki):
        raise Cakisma(f"bu yerin duvarı zaten 'yanlış' işaretlendi: {olay['yer']}")
    yol.parent.mkdir(parents=True, exist_ok=True)
    satir = {"zaman": datetime.now().astimezone().isoformat(timespec="milliseconds"), **olay}
    if "kutu" in satir and tur != "ekleme":
        del satir["kutu"]
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(satir, ensure_ascii=False) + "\n")
        f.flush()
    return yol


# --- Kroki özeti: ilk açılış, aralar, bitiş, boşta aralıklar, son sayılar (Görev 5) -------------------------
#
# `<kok>/<kisi>/<kroki>_ozet.json`. toplam_ms = bitis − ilk_acilis − ara_ms (tarayıcı kapalı kalan süre de
# içindedir; o süre `bosta`'da görünür). etkin_ms = olayların sure_ms toplamı (ekranın saati; aralar düşülmüş).

BOSTA_MS = 2 * 60 * 1000


def _simdi(simdi: datetime | None) -> datetime:
    return (simdi or datetime.now()).astimezone()


def _iso(t: datetime) -> str:
    return t.isoformat(timespec="milliseconds")


def ozet_yolu(kok: Path, kisi: str, kroki: str) -> Path:
    return kok / guvenli_ad(kisi, "kişi") / f"{guvenli_ad(kroki, 'kroki')}_ozet.json"


def _ozet_oku(kok: Path, kisi: str, kroki: str) -> dict | None:
    yol = ozet_yolu(kok, kisi, kroki)
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else None


def _ozet_yaz(kok: Path, kisi: str, kroki: str, ozet: dict) -> None:
    yol = ozet_yolu(kok, kisi, kroki)
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(".json.tmp")
    gecici.write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    gecici.replace(yol)


def bitti_mi(kok: Path, kisi: str, kroki: str) -> bool:
    ozet = _ozet_oku(kok, kisi, kroki)
    return bool(ozet and ozet.get("bitis"))


def acilis(kok: Path, kisi: str, kroki: str, kaynak: str, rol: str, simdi: datetime | None = None) -> dict:
    """Krokinin özeti; yoksa oluşturur. İlk açılış zamanı korunur, açılış sayısı artar."""
    ozet = _ozet_oku(kok, kisi, kroki) or {"kisi": kisi, "kroki": kroki, "kaynak": kaynak, "rol": rol,
                                            "ilk_acilis": _iso(_simdi(simdi)), "acilislar": 0, "ara_ms": 0,
                                            "aralar": []}
    ozet["acilislar"] += 1
    _ozet_yaz(kok, kisi, kroki, ozet)
    return ozet


def ara(kok: Path, kisi: str, kroki: str, ms: int, simdi: datetime | None = None) -> dict:
    if type(ms) is not int or ms < 0:
        raise ValueError(f"ara süresi negatif olmayan tamsayı olmalı: {ms!r}")
    ozet = _ozet_oku(kok, kisi, kroki)
    if ozet is None:
        raise ValueError("kroki açılmamış")
    ozet["ara_ms"] += ms
    ozet["aralar"].append({"bitis": _iso(_simdi(simdi)), "ms": ms})
    _ozet_yaz(kok, kisi, kroki, ozet)
    return ozet


def _bosta(ozet: dict, olaylar: list[dict], bitis: datetime) -> list[dict]:
    """2 dakikayı aşan sessizlikler (açılış → olaylar → bitiş), içindeki aralar düşülerek."""
    anlar = [datetime.fromisoformat(ozet["ilk_acilis"])]
    anlar += sorted(datetime.fromisoformat(o["zaman"]) for o in olaylar if "zaman" in o)
    anlar.append(bitis)
    aralar = [(datetime.fromisoformat(a["bitis"]), a["ms"]) for a in ozet["aralar"]]
    out = []
    for t0, t1 in zip(anlar, anlar[1:]):
        ms = (t1 - t0).total_seconds() * 1000 - sum(m for b, m in aralar if t0 < b <= t1)
        if ms > BOSTA_MS:
            out.append({"bas": _iso(t0), "bit": _iso(t1), "ms": round(ms)})
    return out


def bitir(kok: Path, kisi: str, kroki: str, son_sayilar: list[dict], yedek: Path,
          simdi: datetime | None = None, kalan_ms: int = 0, hazir_onayi: bool = False) -> dict:
    """Krokiyi bitirir: özeti tamamlar, kişi/kroki dosyalarını yedek klasörüne kopyalar.

    kalan_ms: son olaydan "Bitti"ye kadar geçen etkin süre (son kontrol); etkin_ms'e eklenir (`son_ms`).
    hazir_onayi: ölçüm v2'de kullanıcı "bu liste AutoCAD'e aktarılmaya hazır" onayını verdi mi (şartı sunucu
    uygular; burada yalnız özete yazılır).
    Yedek yazılamazsa (sürücü yok vb.) bitiş yine kaydedilir, hata `yedek_hatasi`'nda.
    """
    if not isinstance(son_sayilar, list) or not all(isinstance(s, dict) for s in son_sayilar):
        raise ValueError("son_sayilar bir liste olmalı")
    if type(kalan_ms) is not int or kalan_ms < 0:
        raise ValueError(f"kalan_ms negatif olmayan tamsayı olmalı: {kalan_ms!r}")
    ozet = _ozet_oku(kok, kisi, kroki)
    if ozet is None:
        raise ValueError("kroki açılmamış")
    bitis = _simdi(simdi)
    olaylar = _onceki(kok / kisi / f"{kroki}.jsonl")
    sayilar = []
    for s in son_sayilar:
        s = {k: s.get(k) for k in ("yer", "kutu", "deger", "tur")}
        try:
            s["deger_hesaplanan"] = deger_hesapla(s["deger"])
        except ValueError:
            s["deger_hesaplanan"] = None
        sayilar.append(s)
    ozet.update({
        "bitis": _iso(bitis),
        "toplam_ms": round((bitis - datetime.fromisoformat(ozet["ilk_acilis"])).total_seconds() * 1000)
                     - ozet["ara_ms"],
        "son_ms": kalan_ms,
        "etkin_ms": sum(o.get("sure_ms", 0) for o in olaylar if type(o.get("sure_ms")) is int) + kalan_ms,
        "olay_sayisi": len(olaylar),
        "bosta": _bosta(ozet, olaylar, bitis),
        "son_sayilar": sayilar,
        "hazir_onayi": hazir_onayi is True,
    })
    _ozet_yaz(kok, kisi, kroki, ozet)
    try:
        hedef = yedek / kisi
        hedef.mkdir(parents=True, exist_ok=True)
        for dosya in (kok / kisi).glob(f"{kroki}*"):
            if dosya.suffix in (".jsonl", ".json") and dosya.stem in (kroki, f"{kroki}_ozet"):
                shutil.copy2(dosya, hedef / dosya.name)
    except OSError as e:
        ozet["yedek_hatasi"] = f"{type(e).__name__}: {e}"
        _ozet_yaz(kok, kisi, kroki, ozet)
    return ozet
