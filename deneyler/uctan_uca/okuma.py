"""Okuma v3, geliştirme krokilerinde (uçtan uca v1 G2). Florence karo okuması zaten kayıtlı
(`internet_krokileri/sonuclar/karo.json`); yalnız GLM kesit adımı çalışır. `okuma_v3` değişmez, içe aktarılır.
Çıktı `veri/okuma_v3/<kod>.json` (ham) ve `<kod>_v3_ekran.json` (özgün piksel; git dışı).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -u -m deneyler.uctan_uca.okuma i09
"""

import json
import sys
from pathlib import Path

from deneyler.uctan_uca.krokiler import REPO, kroki_yolu
from mimarlik.faz3.asama2.akis import Yer

HAM = REPO / "veri" / "okuma_v3"
KARO = REPO / "deneyler" / "internet_krokileri" / "sonuclar" / "karo.json"


def yerler_yukle(yol: Path, olcek: float) -> list[Yer]:
    """Ekran biçimindeki okuma → faz3 `Yer` listesi, kutular `olcek` ile (2048 çerçevesi)."""
    d = json.loads(Path(yol).read_text(encoding="utf-8"))
    return [Yer(y["id"], [v * olcek for v in y["kutu"]], y["yon"], y["deger"], y.get("adaylar", []), y["emin"],
                y.get("tur", "olcu")) for y in d["yerler"]]


def okuma_yerleri(kod: str, olcek: float) -> list[Yer]:
    return yerler_yukle(HAM / f"{kod}_v3_ekran.json", olcek)


def oku(kodlar: list[str]) -> None:
    isler = {k: kroki_yolu(k) for k in kodlar}                 # izin listesi: test krokisi PermissionError
    sys.path.insert(0, str(REPO / "deneyler" / "okuma_modelleri"))
    import okuma_v3 as V
    from mimarlik.ekran.veri import kaydet
    hazir = {k: v["tespitler"] for k, v in json.loads(KARO.read_text(encoding="utf-8")).items() if k in isler}
    ham = V._oku_hepsi(isler, hazir)
    for k, p in isler.items():
        v = V.ekran_verisi(k, p.relative_to(REPO).as_posix(), ham[k]["florence"], ham[k]["glm"], "A")
        kaydet(v, HAM / f"{k}_v3_ekran.json")
        print(f"{k}: {len(v.yerler)} yer, {sum(y.emin for y in v.yerler)} emin", flush=True)


if __name__ == "__main__":
    oku(sys.argv[1:])
