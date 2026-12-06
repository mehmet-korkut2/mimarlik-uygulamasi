"""Doğru ölçüler (Faz 3 prototip, Görev 1): her doğru iskelet duvarının krokide yazan iç ölçüsü ve yazılı her sayının
neye ait olduğu. YALNIZ ölçüm (`olc.py`) ve kâhin (`kahin.py`) okur; `mimarlik/faz3` okumaz.

Biçim (`<kod>.py` içinde `OLCU`):
  kroki, durum ("kullanıcı onayı bekliyor" / ...), basari (07: False),
  kalinlik: {duvar_id: cm}   yalnız krokide YAZILMIŞ kalınlıklar
  duvarlar: {duvar_id: [(deger, tur, not?), ...]}   a→b yönünde iç ölçü parçaları
      tur: "duvar" | "kapi" | "pencere" | "bosluk" | "kesisim" (içinden geçen duvarın kalınlığı)
      deger: sayı | B(soru, varsayılan) (yazılmamış/şüpheli) | T(değer, açıklama) (başka sayılardan türetilmiş)
      "yok" türü (çizgisiz) duvarlar da yazılabilir (genişlik yazılmışsa)
  sayilar: [(yazilan, hedef, not?)]  krokide yazılı her ölçü sayısı:
      hedef: "W1" (bütün duvar) | ("W5", i) (parça) | [hedef, ...] (zincir toplamı) | ("t", "W3") (kalınlık)
             | ("mesafe", "W1", "W3") (iki paralel duvar arası iç mesafe) | None (duvar ölçüsü değil: yükseklik,
             köşegen, anlamı bilinmeyen)
Kural (tasarım 9): geometri duvar orta çizgisi üstünde; iç ölçü = orta çizgi boyu − uçlardaki komşu duvarların yarım
kalınlıkları. Kalınlık: yazılmışsa o; çift çizgili duvarda varsayım (dış 25 / iç 10); tek çizgili duvarda 0.
"""

import importlib.util
from dataclasses import dataclass
from pathlib import Path

from mimarlik.cok_oda.plan import Bilinmez as B  # noqa: F401  (dosyalarda B(...) olarak)

KLASOR = Path(__file__).resolve().parent
KROKILER = ["01", "02", "03", "04", "05", "06", "07", "i03", "i04", "i05"]


@dataclass(frozen=True)
class T:
    """Türetilmiş değer: krokide bu duvara yazılmamış, başka yazılı sayılardan hesaplanmış."""
    deger: float
    aciklama: str


def sayi(x) -> float:
    if isinstance(x, B):
        return float(x.varsayilan)
    if isinstance(x, T):
        return float(x.deger)
    return float(x)


def yukle_olcu(kod: str) -> dict:
    spec = importlib.util.spec_from_file_location(f"dogru_olcu_{kod}", KLASOR / f"o{kod}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.OLCU


def ic_boy(olcu: dict, duvar: str) -> float | None:
    p = olcu["duvarlar"].get(duvar)
    return None if p is None else sum(sayi(x[0]) for x in p)
