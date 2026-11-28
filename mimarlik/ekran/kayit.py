"""Düzeltme olaylarının kaydı: `<kok>/<kisi>/<kroki>.jsonl`, her olay bir satır, anında diske.

Kayıtlar `.gitignore`'da ve gizlilik hook'unda (`kayitlar/`).
"""

import json
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path

TURLER = ("onay", "aday_secimi", "yazma", "sayi_yok", "emin_duzeltme", "ekleme", "kapi_cevabi", "baglama_yanlis")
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
    olay = {a: olay[a] for a in (*ALANLAR, "kutu") if a in olay}
    if type(olay["sure_ms"]) is not int or olay["sure_ms"] < 0:
        raise ValueError(f"sure_ms negatif olmayan tamsayı olmalı: {olay['sure_ms']!r}")
    tur, yeni = olay["tur"], olay["yeni"]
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
    yol.parent.mkdir(parents=True, exist_ok=True)
    satir = {"zaman": datetime.now().astimezone().isoformat(timespec="milliseconds"), **olay}
    if "kutu" in satir and tur != "ekleme":
        del satir["kutu"]
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(satir, ensure_ascii=False) + "\n")
        f.flush()
    return yol
