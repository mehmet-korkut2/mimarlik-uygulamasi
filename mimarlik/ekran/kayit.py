"""Düzeltme olaylarının kaydı: `<kok>/<kisi>/<kroki>.jsonl`, her olay bir satır, anında diske.

Kayıtlar `.gitignore`'da ve gizlilik hook'unda (`kayitlar/`).
"""

import json
import re
from datetime import datetime
from pathlib import Path

TURLER = ("onay", "aday_secimi", "yazma", "sayi_yok", "emin_duzeltme", "ekleme", "kapi_cevabi", "baglama_yanlis")
ROLLER = ("olcum", "isinma", "pilot")
ALANLAR = ("kisi", "kroki", "kaynak", "rol", "yer", "tur", "sure_ms", "eski", "yeni")
_AD = re.compile(r"^[\w ]+$")   # harf (Türkçe dahil), rakam, _ ve boşluk: yol kaçışı yok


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
    yol.parent.mkdir(parents=True, exist_ok=True)
    satir = {"zaman": datetime.now().astimezone().isoformat(timespec="milliseconds"), **olay}
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(satir, ensure_ascii=False) + "\n")
        f.flush()
    return yol
