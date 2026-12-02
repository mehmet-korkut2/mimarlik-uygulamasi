"""Doğru plan dosyası: krokide yazanlar (iç ölçüler, kenar sırası, açılar, kalınlıklar, odalar arası ilişkiler).

Dosya bir Python modülüdür ve `PLAN` sözlüğünü tanımlar (yorum yazılabilsin diye; örnek:
`deneyler/faz3_geometri/dogru_planlar/plan_04.py`):

    PLAN = {"kroki": "04",
            "odalar": {"WC": {"kenarlar": [{"id": "WC.1", "parcalar": [(175, "duvar")], "donus": 90,
                                            "kalinlik": None, "kaynak": "üstte 175"}, ...]}},
            "iliskiler": [{"oda_a": ..., "kenar_a": ..., "oda_b": ..., "kenar_b": ..., "kalinlik": None,
                           "kayma": 0}],
            "notlar": {...}}

- Kenarlar iç yüzde, saat yönünde (DXF'te y yukarı), başlangıç sol üst köşe, ilk kenar doğuya.
- `donus`: bir sonraki kenara geçerken sağa dönüş açısı (derece); dik açılı odada 90 (varsayılan).
- Parça: `(boy, tur)` ya da `(boy, tur, kaynak)`; `tur` "duvar", "kapi", "pencere" ya da "bosluk"
  (duvarsız açıklık, ör. açık koridor ucu). Kenar boyu = parçaların
  toplamı.
- `kalinlik`: None ise krokide yazmıyor demektir; geometri varsayılanı kullanıp "varsayım" diye işaretler.
- Bilinmeyen değer `Bilinmez("S<n>", varsayılan)`: varsayılan kullanılır, soru numarasıyla işaretlenir.
"""

import runpy
from dataclasses import dataclass, field
from pathlib import Path

PARCA_TURLERI = ("duvar", "kapi", "pencere", "bosluk")   # bosluk: duvarsız açıklık (ör. koridor ucu)


@dataclass(frozen=True)
class Bilinmez:
    soru: str
    varsayilan: float


Deger = float | int | Bilinmez


def deger(x: Deger) -> tuple[float, str | None]:
    """(kullanılacak sayı, soru id ya da None)."""
    if isinstance(x, Bilinmez):
        return float(x.varsayilan), x.soru
    return float(x), None


@dataclass
class Parca:
    boy: Deger
    tur: str
    kaynak: str = ""


@dataclass
class Kenar:
    id: str
    parcalar: list[Parca]
    donus: Deger = 90
    kalinlik: Deger | None = None
    kaynak: str = ""

    @property
    def boy(self) -> float:
        return sum(deger(p.boy)[0] for p in self.parcalar)


@dataclass
class Oda:
    ad: str
    kenarlar: list[Kenar]

    def kenar(self, kid: str) -> Kenar:
        return next(k for k in self.kenarlar if k.id == kid)


@dataclass
class Iliski:
    oda_a: str
    kenar_a: str
    oda_b: str
    kenar_b: str
    kalinlik: Deger | None = None
    kayma: Deger | None = None      # None: krokide yazılmamış; geometri 0 kullanır ve "varsayım" diye işaretler


@dataclass
class Plan:
    kroki: str
    odalar: dict[str, Oda]
    iliskiler: list[Iliski] = field(default_factory=list)
    notlar: dict = field(default_factory=dict)


def _parca(oda: str, kid: str, p) -> Parca:
    if not isinstance(p, (tuple, list)) or len(p) not in (2, 3):
        raise ValueError(f"{oda} / {kid}: parça (boy, tür[, kaynak]) olmalı: {p!r}")
    boy, tur, *kaynak = p
    if tur not in PARCA_TURLERI:
        raise ValueError(f"{oda} / {kid}: bilinmeyen parça türü {tur!r} (yalnız {', '.join(PARCA_TURLERI)})")
    if deger(boy)[0] <= 0:
        raise ValueError(f"{oda} / {kid}: parça boyu pozitif olmalı: {boy!r}")
    return Parca(boy, tur, kaynak[0] if kaynak else "")


def plandan(d: dict) -> Plan:
    odalar = {}
    for ad, o in d["odalar"].items():
        kenarlar, idler = [], set()
        for k in o["kenarlar"]:
            if k["id"] in idler:
                raise ValueError(f"{ad}: kenar id tekrarlanıyor: {k['id']}")
            idler.add(k["id"])
            kenarlar.append(Kenar(k["id"], [_parca(ad, k["id"], p) for p in k["parcalar"]], k.get("donus", 90),
                                  k.get("kalinlik"), k.get("kaynak", "")))
        if len(kenarlar) < 3:
            raise ValueError(f"{ad}: en az 3 kenar gerekli ({len(kenarlar)} var)")
        odalar[ad] = Oda(ad, kenarlar)
    iliskiler = []
    for i in d.get("iliskiler", []):
        for oda_ad, kid in ((i["oda_a"], i["kenar_a"]), (i["oda_b"], i["kenar_b"])):
            if oda_ad not in odalar:
                raise ValueError(f"ilişki: oda yok: {oda_ad}")
            if kid not in {k.id for k in odalar[oda_ad].kenarlar}:
                raise ValueError(f"ilişki: {oda_ad} odasında kenar yok: {kid}")
        if i["oda_a"] == i["oda_b"]:
            raise ValueError(f"ilişki: bir oda kendisiyle ilişkilendirilemez: {i['oda_a']}")
        iliskiler.append(Iliski(i["oda_a"], i["kenar_a"], i["oda_b"], i["kenar_b"], i.get("kalinlik"),
                                i.get("kayma")))
    return Plan(str(d["kroki"]), odalar, iliskiler, dict(d.get("notlar", {})))


def yukle(yol: Path) -> Plan:
    """Plan dosyasını (Python modülü) çalıştırıp `PLAN` sözlüğünü yükler."""
    ad_alani = runpy.run_path(str(yol))
    if "PLAN" not in ad_alani:
        raise ValueError(f"{yol}: PLAN sözlüğü yok")
    return plandan(ad_alani["PLAN"])
