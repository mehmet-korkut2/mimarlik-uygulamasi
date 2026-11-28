"""Ölçüm ayarı (`ayarlar/olcum.json`): kişi başına ısınma, kroki sırası ve okuma kaynağı (A/B).

Çapraz düzen: ölçüme giren kişilerin (`olcume_girmez` değil) her birinde aynı ölçüm krokileri var ve her krokide
A ile B eşit sayıda (iki kişide: biri A, biri B). Böylece kimse aynı krokiyi iki kez görmez ve her kroki iki
kaynakla da düzeltilir. Kaynak yalnız sunucuda ve kayıtta; ekrana gönderilmez.
Isınma krokisi (02) canlı akışla açılır (`kaynak="canli"`), ölçüme sayılmaz.
"""

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from mimarlik.ekran.kayit import guvenli_ad

OLCUM_KAYNAKLARI = ("A", "B")


@dataclass
class Kisi:
    ad: str
    isinma: str
    sira: list[str]
    kaynak: dict[str, str]
    olcume_girmez: bool = False

    def krokiler(self) -> list[str]:
        return [self.isinma, *self.sira]


def rol(kisi: Kisi, kod: str) -> str:
    if kod == kisi.isinma:
        return "isinma"
    return "pilot" if kisi.olcume_girmez else "olcum"


def kaynak(kisi: Kisi, kod: str) -> str:
    """Krokinin okuma kaynağı; kişinin listesinde değilse KeyError."""
    if kod == kisi.isinma:
        return "canli"
    return kisi.kaynak[kod]


def _dogrula(kisiler: dict[str, Kisi]) -> None:
    for k in kisiler.values():
        guvenli_ad(k.ad, "kişi")
        if set(k.sira) != set(k.kaynak) or len(k.sira) != len(set(k.sira)):
            raise ValueError(f"{k.ad}: sıra ile kaynak listesi aynı krokiler olmalı (sıra {k.sira}, "
                             f"kaynak {sorted(k.kaynak)})")
        if k.isinma in k.sira:
            raise ValueError(f"{k.ad}: ısınma krokisi {k.isinma} ölçüm sırasında da var")
        yanlis = {kod: v for kod, v in k.kaynak.items() if v not in OLCUM_KAYNAKLARI}
        if yanlis:
            raise ValueError(f"{k.ad}: bilinmeyen kaynak {yanlis} (yalnız A ya da B)")
    olcen = [k for k in kisiler.values() if not k.olcume_girmez]
    for kod in sorted({kod for k in olcen for kod in k.kaynak}):
        eksik = [k.ad for k in olcen if kod not in k.kaynak]
        if eksik:
            raise ValueError(f"kroki {kod}: {', '.join(eksik)} listesinde yok (çapraz düzen)")
        say = Counter(k.kaynak[kod] for k in olcen)
        if say["A"] != say["B"]:
            raise ValueError(f"kroki {kod}: A {say['A']} kişi, B {say['B']} kişi; eşit olmalı (çapraz düzen)")


def ayar_yukle(yol: Path) -> tuple[dict[str, Kisi], Path]:
    d = json.loads(yol.read_text(encoding="utf-8"))
    kisiler = {ad: Kisi(ad, v["isinma"], list(v["sira"]), dict(v["kaynak"]), bool(v.get("olcume_girmez", False)))
               for ad, v in d["kisiler"].items()}
    _dogrula(kisiler)
    yedek = Path(d.get("yedek_klasoru", "~/MimarlikYedek")).expanduser()
    if not yedek.is_absolute():
        yedek = yol.parent / yedek   # göreli yol ayar dosyasının yanına (sunucunun çalıştığı klasöre değil)
    return kisiler, yedek
