"""Duvar kalınlığı (cm) kuralı (tasarım 9): krokide yazılmışsa o; çift çizgili duvarda varsayım (tek odaya ait =
dış duvar 25, iki odaya ait = iç duvar 10; `varsayimlar.py`); tek çizgili ve çizgisiz duvarda 0 (çizgi yüz kabul
edilir). Varsayım kullanılan duvarlar ayrıca döner (KONTROL'de işaretlenir, mimara soru D4)."""

from mimarlik import varsayimlar
from mimarlik.faz3.iskelet import Iskelet


def kalinliklar(isk: Iskelet, yazili: dict[str, float] | None = None) -> dict[str, float]:
    yazili = yazili or {}
    out = {}
    for w in isk.duvarlar:
        if w.id in yazili:
            out[w.id] = float(yazili[w.id])
        elif w.cizgi == "cift":
            out[w.id] = float(varsayimlar.IC_DUVAR_KALINLIGI if len(isk.odalari(w.id)) >= 2
                              else varsayimlar.DIS_DUVAR_KALINLIGI)
        else:
            out[w.id] = 0.0
    return out


def varsayilanlar(isk: Iskelet, yazili: dict[str, float] | None = None) -> list[str]:
    yazili = yazili or {}
    return [w.id for w in isk.duvarlar if w.cizgi == "cift" and w.id not in yazili]
