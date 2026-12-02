"""Sayı–duvar bağlamasını kapanmayla seçmek ("seçici") ya da elemek ("eleyici"). Saf mantık, ürün kodu kullanmaz.

Problem: dış hattın kenarları (sırasıyla, yön vektörü ve parçaları) ve sayılar (değer, aday parçalar, bugünkü
bağlama, doğru parça). Bir atama her sayıyı adaylarından birine koyar; iki sayı aynı parçaya gidemez. Atama
"tam"dır, dış hattın her kenarında en az bir sayı varsa (bir sayı bütün kenarı ölçebilir: 02'nin "300"ü iki
parçalı kenarda). Kapanma artığı (rx, ry) = Σ yön × kenar boyu (kenar boyu = parçalarına atanan değerlerin
toplamı; parçalarından biri boş kalan kenar eksik ölçülür ve kötü skor alır); kapalı dik açılı odada (0, 0).
Skor = |rx| + |ry| (cm).

Seçici: en küçük skorlu tam atama. Eşitlikte (skor farkı ≤ TOL) farklı parçaya giden sayılar "belirsiz" (seçilmez,
None). En küçük skor > TOL ise "tam kapanmadı" işareti.

Eleyici: eşik = max(çevrenin %5'i, 50 cm) (önceden sabit, kullanıcı 2026-12-02; mimarın röleve toleransı gelince
güncellenecek). max(|rx|, |ry|) > eşik olan tam atamalar elenir. Kalanlardan bugünkü bağlamayla en çok sayıda
uyuşanlar alınır; hepsinde aynı olan sayı o parçaya, farklı olanlar "sor". Hiç kalan yoksa bugünkü bağlama korunur,
"hiçbiri kalmadı" işareti.
"""

from dataclasses import dataclass, field

TOL = 1.0          # cm: eşitlik / tam kapanma toleransı (yuvarlama)
ESIK_ORAN, ESIK_EN_AZ = 0.05, 50.0


@dataclass
class Kenar:
    id: str
    yon: tuple[int, int]
    parcalar: list[str]


@dataclass
class Sayi:
    ad: str
    deger: float
    adaylar: list[str]
    bugunku: str | None
    dogru: str | None


@dataclass
class Problem:
    kod: str
    kenarlar: list[Kenar]
    sayilar: list[Sayi]


@dataclass
class Kombinasyon:
    atama: dict[str, str]
    rx: float
    ry: float

    @property
    def skor(self) -> float:
        return abs(self.rx) + abs(self.ry)


@dataclass
class Secim:
    atama: dict[str, str | None]
    skor: float | None = None
    belirsiz: set = field(default_factory=set)
    tam_kapanmadi: bool = False
    kombinasyon_yok: bool = False


@dataclass
class Eleme:
    atama: dict[str, str | None]
    sor: set = field(default_factory=set)
    esik: float = 0.0
    kalan: int = 0
    hicbiri_kalmadi: bool = False


def artik(p: Problem, atama: dict[str, str | None]) -> tuple[float, float] | None:
    """(rx, ry) ya da None (dış hatta sayısız parça var: kapanma ölçülemez)."""
    deger = {s.ad: s.deger for s in p.sayilar}
    parca = {}
    for ad, pid in atama.items():
        if pid is not None:
            parca[pid] = parca.get(pid, 0.0) + deger[ad]
    rx = ry = 0.0
    for k in p.kenarlar:
        if not any(pid in parca for pid in k.parcalar):
            return None
        boy = sum(parca.get(pid, 0.0) for pid in k.parcalar)
        rx += k.yon[0] * boy
        ry += k.yon[1] * boy
    return rx, ry


def kombinasyonlar(p: Problem) -> list[Kombinasyon]:
    """Bütün tam ve bire bir atamalar, skora göre sıralı."""
    out, atama, kullanilan = [], {}, set()

    def dolas(i):
        if i == len(p.sayilar):
            r = artik(p, atama)
            if r is not None:
                out.append(Kombinasyon(dict(atama), *r))
            return
        s = p.sayilar[i]
        for pid in dict.fromkeys(s.adaylar):
            if pid not in kullanilan:
                atama[s.ad] = pid
                kullanilan.add(pid)
                dolas(i + 1)
                kullanilan.discard(pid)
                del atama[s.ad]

    dolas(0)
    return sorted(out, key=lambda k: k.skor)


def secici(p: Problem, ks: list[Kombinasyon] | None = None) -> Secim:
    ks = kombinasyonlar(p) if ks is None else ks
    if not ks:
        return Secim({s.ad: s.bugunku for s in p.sayilar}, kombinasyon_yok=True)
    en = ks[0].skor
    esit = [k for k in ks if k.skor <= en + TOL]
    atama, belirsiz = {}, set()
    for s in p.sayilar:
        secenek = {k.atama[s.ad] for k in esit}
        if len(secenek) == 1:
            atama[s.ad] = secenek.pop()
        else:
            atama[s.ad] = None
            belirsiz.add(s.ad)
    return Secim(atama, en, belirsiz, en > TOL)


def esik(cevre: float) -> float:
    return max(ESIK_ORAN * cevre, ESIK_EN_AZ)


def eleyici(p: Problem, ks: list[Kombinasyon] | None = None) -> Eleme:
    ks = kombinasyonlar(p) if ks is None else ks
    t = esik(sum(s.deger for s in p.sayilar))
    kalan = [k for k in ks if max(abs(k.rx), abs(k.ry)) <= t]
    bugunku = {s.ad: s.bugunku for s in p.sayilar}
    if not kalan:
        return Eleme(dict(bugunku), esik=t, hicbiri_kalmadi=True)
    uyum = [sum(k.atama[ad] == b for ad, b in bugunku.items()) for k in kalan]
    en_uyumlu = [k for k, u in zip(kalan, uyum) if u == max(uyum)]
    atama, sor = {}, set()
    for s in p.sayilar:
        secenek = {k.atama[s.ad] for k in en_uyumlu}
        if len(secenek) == 1:
            atama[s.ad] = secenek.pop()
        else:
            atama[s.ad] = None
            sor.add(s.ad)
    return Eleme(atama, sor, t, len(kalan))


def tani(p: Problem, ks: list[Kombinasyon] | None = None) -> dict:
    """Doğru atamanın kapanma skoru, kombinasyonlar içindeki sırası ve ondan daha iyi kapatan yanlış sayısı."""
    ks = kombinasyonlar(p) if ks is None else ks
    dogru = {s.ad: s.dogru for s in p.sayilar}
    r = artik(p, dogru)
    d_skor = None if r is None else abs(r[0]) + abs(r[1])
    adaylarda = all(s.dogru in s.adaylar for s in p.sayilar)
    daha_iyi = esit = None
    sira = None
    if d_skor is not None:
        daha_iyi = sum(k.skor < d_skor - TOL for k in ks if k.atama != dogru)
        esit = sum(abs(k.skor - d_skor) <= TOL for k in ks if k.atama != dogru)
        sira = 1 + daha_iyi if adaylarda else None
    return {"kombinasyon": len(ks), "dogru_adaylarda": adaylarda, "dogru_skor": d_skor,
            "dogru_artik": r, "dogru_sira": sira, "daha_iyi_yanlis": daha_iyi, "esit_yanlis": esit}
