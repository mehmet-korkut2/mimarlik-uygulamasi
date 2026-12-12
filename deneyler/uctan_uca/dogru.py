"""Doğru planlar (uçtan uca v1): iskelet `dogru/<kod>.json` (uzun kenar 2048 çerçevesi), ölçü `dogru/o<kod>.py`
(`faz3_prototip/dogru_olcu` biçimi + "birim" ve "egik" alanları). YALNIZ ölçüm ve kâhin okur.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.uctan_uca.dogru ciz i09
"""

import importlib.util
import re
import sys

from deneyler.faz3_prototip.asama2_dogru import parca_esle
from deneyler.faz3_prototip.dogru_olcu import sayi
from deneyler.uctan_uca.krokiler import REPO, UCTAN_UCA
from mimarlik.faz3.asama2.cozucu import Cozum, Kisit, cozu, parcalar, sapmalar
from mimarlik.faz3.asama2.kalinlik import kalinliklar
from mimarlik.faz3.iskelet import Iskelet, iskelet_yukle

DOGRU = UCTAN_UCA / "dogru"
CIKTI = REPO / "output" / "uctan_uca"


def dogru_iskelet(kod: str) -> Iskelet:
    return iskelet_yukle(DOGRU / f"{kod}.json")


def olcum_disi(kod: str) -> set[str]:
    """RAPOR 5.10: kullanıcı onayında "ölçüm dışı" bırakılan doğru duvarlar (i06 ST)."""
    import json
    d = json.loads((DOGRU / "dondurma.json").read_text(encoding="utf-8"))
    return set(d.get("onay", {}).get(kod, {}).get("olcum_disi", []))


def yukle_olcu(kod: str) -> dict:
    spec = importlib.util.spec_from_file_location(f"uctan_uca_olcu_{kod}", DOGRU / f"o{kod}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.OLCU


def deger(yazilan: str, birim: str) -> float | None:
    """Krokide yazılan → cm (yükseklik / kod önekliler None)."""
    m = re.search(r"\d+(?:[.,]\d+)?", yazilan)
    if not m or yazilan.startswith(("H", "h", "K")):
        return None
    v = float(m.group().replace(",", "."))
    return v * 100 if birim == "m" else v


def sayi_degeri(s: tuple, olcu: dict) -> float | None:
    """Doğru plandaki bir sayının cm değeri. Karışık birimli krokide (i02) sayının 6. alanı birimi verir."""
    return deger(s[0], s[5] if len(s) > 5 else olcu["birim"])


def _hedefler(hedef, olcu, par):
    hs = [hedef] if isinstance(hedef, (str, tuple)) else hedef
    hs = [(h, None) if isinstance(h, str) else h for h in hs]
    es = [(d, None if p is None else parca_esle(olcu["duvarlar"][d], par[d]).get(p)) for d, p in hs]
    return None if any(p is not None and e is None for (_, p), (_, e) in zip(hs, es)) else es


def kisitlar(isk: Iskelet, olcu: dict, tum_parcalar: bool = False) -> tuple[list[Kisit], dict[str, float]]:
    """Yazılı sayılardan kısıtlar (`asama2_dogru.kisitlar` düzeni, birim ölçü dosyasından). tum_parcalar: doğru plan
    DXF'i için her duvar parçasının değeri (T ve B varsayılanı dahil) de kısıt olur."""
    par = parcalar(isk)
    out, yazili_t = [], dict(olcu.get("kalinlik", {}))
    for s in olcu["sayilar"]:
        yazilan, hedef, v = s[0], s[1], sayi_degeri(s, olcu)
        if v is None or hedef is None:
            continue
        if isinstance(hedef, tuple) and hedef[0] == "t":
            yazili_t[hedef[1]] = v
            continue
        if isinstance(hedef, tuple) and hedef[0] == "mesafe":
            out.append(Kisit([(hedef[1], None), (hedef[2], None)], v, yazilan, "mesafe"))
            continue
        es = _hedefler(hedef, olcu, par)
        if es is not None:
            out.append(Kisit(es, v, yazilan))
    if tum_parcalar:
        for w, ps in olcu["duvarlar"].items():
            es = parca_esle(ps, par[w])
            for i, p in enumerate(ps):
                if p[1] != "kesisim" and i in es:
                    out.append(Kisit([(w, es[i])], sayi(p[0]), f"dogru:{w}.{i}"))
    return out, yazili_t


def dik_hepsi(isk: Iskelet, olcu: dict) -> dict[str, bool]:
    """Eğik listesinde olmayan her duvar dik (kâhinin açı cevabı)."""
    eg = set(olcu.get("egik", []))
    return {w: w not in eg for w in sapmalar(isk)}


def dogru_coz(kod: str) -> Cozum:
    isk, o = dogru_iskelet(kod), yukle_olcu(kod)
    ks, yt = kisitlar(isk, o, tum_parcalar=True)
    return cozu(isk, ks, kalinliklar(isk, yt), dik=dik_hepsi(isk, o))


def dogru_ciz(kod: str) -> dict:
    from mimarlik.faz3.cizim import ciz
    isk, o = dogru_iskelet(kod), yukle_olcu(kod)
    _, yt = kisitlar(isk, o)
    return ciz(isk, dogru_coz(kod), kalinliklar(isk, yt), CIKTI, f"{kod}_dogru")


if __name__ == "__main__":
    if sys.argv[1] == "ciz":
        for k in sys.argv[2:]:
            print(k, dogru_ciz(k))
