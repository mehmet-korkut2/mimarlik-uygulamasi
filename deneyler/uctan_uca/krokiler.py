"""Uçtan uca v1: yalnız geliştirme krokileri açılır (izin listesi). Test krokileri (01–07, i03–i05) ve m01 reddedilir."""

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")
UCTAN_UCA = Path(__file__).resolve().parent


def kroki_yolu(kod: str) -> Path:
    if kod not in GELISTIRME:
        raise PermissionError(f"{kod}: uçtan uca v1 yalnız geliştirme krokilerini açar {GELISTIRME}")
    (y,) = (REPO / "ornekler" / "internet").glob(f"{kod}_*")
    return y
