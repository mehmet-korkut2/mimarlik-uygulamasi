"""Ekranın okuduğu ortak biçim. Ekran okumanın kaynağını (A, B, canlı) bilmez; üreticiler bu biçime çevirir.

Kutular ve noktalar özgün fotoğrafın pikselinde. `deger` bir okumanın sayıları boşlukla birleşik ("1,5 20");
`adaylar` en çok 3, ilki `deger`. `yon`: yazının okunması için gereken döndürme (0/90/180/270).
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

KAYNAKLAR = ("A", "B", "canli")
YER_TURLERI = ("olcu", "yukseklik")


@dataclass
class Yer:
    id: str
    kutu: list[float]
    yon: int
    deger: str | None
    adaylar: list[str]
    emin: bool
    duvar: list[list[float]] | None = None   # 01–02: bağlı duvarın fotoğraftaki iki ucu
    tur: str = "olcu"                        # "olcu" | "yukseklik" (H=, h1, K.H=: duvar ölçüsü değil, bağlanmaz)


@dataclass
class KapiSorusu:
    id: str
    nokta: list[float]


@dataclass
class KrokiVerisi:
    kroki: str
    kaynak: str
    fotograf: str              # repo köküne göre, ör. "ornekler/04_orta_oda2_wc.jpg"
    plan_kurulabilir: bool
    yerler: list[Yer]
    kapi_sorulari: list[KapiSorusu] = field(default_factory=list)


def sozluk(v: KrokiVerisi) -> dict:
    return asdict(v)


def sozlukten(d: dict) -> KrokiVerisi:
    if d["kaynak"] not in KAYNAKLAR:
        raise ValueError(f"bilinmeyen kaynak: {d['kaynak']}")
    return KrokiVerisi(d["kroki"], d["kaynak"], d["fotograf"], d["plan_kurulabilir"],
                       [Yer(**y) for y in d["yerler"]], [KapiSorusu(**k) for k in d.get("kapi_sorulari", [])])


def kaydet(v: KrokiVerisi, yol: Path) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(sozluk(v), ensure_ascii=False, indent=1), encoding="utf-8")


def yukle(yol: Path) -> KrokiVerisi:
    return sozlukten(json.loads(yol.read_text(encoding="utf-8")))
