"""Duvar grafiği (iskelet): Aşama 1'in çıktısı, Aşama 2'nin girdisi. Koordinatlar fotoğraf pikseli.

Biçim (ölçüm tarafındaki el işaretli iskeletlerle aynı JSON): duvar = köşeden köşeye bir
kenar ("tek" / "cift" çizgili ya da "yok": çizgisiz oda sınırı), açıklık = duvar üstünde aralık, oda = çevre
duvarları, ortak duvar = iki odanın listesinde geçen duvar.
"""

import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

import cv2
import numpy as np

Nokta = tuple[float, float]


@dataclass
class Duvar:
    id: str
    a: Nokta
    b: Nokta
    cizgi: str = "tek"              # "tek" | "cift" | "yok"
    kalinlik_px: float | None = None
    emin: bool = True
    not_: str = ""

    @property
    def boy_px(self) -> float:
        return math.dist(self.a, self.b)

    @property
    def aci(self) -> float:
        """0–180 derece."""
        return math.degrees(math.atan2(self.b[1] - self.a[1], self.b[0] - self.a[0])) % 180


@dataclass
class Aciklik:
    id: str
    duvar: str
    a: Nokta
    b: Nokta
    tur: str = "kapi"               # "kapi" | "pencere" | "bosluk"
    emin: bool = True


@dataclass
class Kolon:
    id: str
    a: Nokta
    b: Nokta
    emin: bool = True


@dataclass
class Oda:
    ad: str
    duvarlar: list[str]
    emin: bool = True


@dataclass
class Iskelet:
    kroki: str
    duvarlar: list[Duvar]
    acikliklar: list[Aciklik] = field(default_factory=list)
    kolonlar: list[Kolon] = field(default_factory=list)
    odalar: list[Oda] = field(default_factory=list)

    def duvar(self, i: str) -> Duvar:
        return next(w for w in self.duvarlar if w.id == i)

    def odalari(self, duvar_id: str) -> list[str]:
        return [o.ad for o in self.odalar if duvar_id in o.duvarlar]


def sozlukten(d: dict) -> Iskelet:
    return Iskelet(
        kroki=d.get("kroki", ""),
        duvarlar=[Duvar(w["id"], tuple(w["a"]), tuple(w["b"]), w.get("cizgi", "tek"), w.get("kalinlik_px"),
                        bool(w.get("emin", True)) and not w.get("varsayim"), w.get("not", "")) for w in d["duvarlar"]],
        acikliklar=[Aciklik(a["id"], a["duvar"], tuple(a["a"]), tuple(a["b"]), a.get("tur", "kapi"),
                            bool(a.get("emin", True))) for a in d.get("acikliklar", [])],
        kolonlar=[Kolon(k["id"], tuple(k["a"]), tuple(k["b"]), bool(k.get("emin", True))) for k in d.get("kolonlar", [])],
        odalar=[Oda(o["ad"], list(o["duvarlar"]), bool(o.get("emin", True))) for o in d.get("odalar", [])])


def iskelet_yukle(yol: Path) -> Iskelet:
    return sozlukten(json.loads(Path(yol).read_text(encoding="utf-8")))


def iskelet_yaz(isk: Iskelet, yol: Path) -> None:
    d = asdict(isk)
    for w in d["duvarlar"]:
        w["not"] = w.pop("not_")
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    Path(yol).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def oda_cokgeni(isk: Iskelet, oda: Oda) -> list[Nokta]:
    """Çevre duvarlarının sırasıyla köşeler: ardışık iki duvarın birbirine en yakın uçlarının ortası."""
    ws = [isk.duvar(i) for i in oda.duvarlar]
    out = []
    for w, s in zip(ws, ws[1:] + ws[:1]):
        cift = min(((p, q) for p in (w.a, w.b) for q in (s.a, s.b)), key=lambda pq: math.dist(*pq))
        out.append(((cift[0][0] + cift[1][0]) / 2, (cift[0][1] + cift[1][1]) / 2))
    return out


def koyuluk(bgr: np.ndarray) -> np.ndarray:
    """Renkten bağımsız mürekkep koyuluğu (0–255): kâğıt arka planı (kapanış) − gri."""
    gri = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    k = max(15, int(0.015 * max(gri.shape))) | 1
    zemin = cv2.morphologyEx(gri, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return cv2.GaussianBlur(cv2.subtract(zemin, gri), (3, 3), 0)


def murekkep_maskesi(bgr: np.ndarray) -> np.ndarray:
    """Koyuluğun Otsu eşiği (en az 25): mürekkep True."""
    k = koyuluk(bgr)
    esik, _ = cv2.threshold(k, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return k > max(25, esik)


def karakter_yuksekligi(bgr: np.ndarray) -> float:
    """El yazısı karakter yüksekliği (px): küçük mürekkep bileşenlerinin medyan yüksekliği (on_isleme ile aynı
    mantık, renkten bağımsız maskeyle)."""
    from mimarlik.on_isleme import karakter_yuksekligi as _h
    return _h(murekkep_maskesi(bgr))
