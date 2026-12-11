"""RAPOR_A4 §11 Deney 3: parça birleştirme (son işlem, eğitim yok). Kural ve arama sonuçlardan önce §11'de.

Hat: `cizgi.parcalar` (en kısa parça süzgeci KAPALI, kısa kırıntılar da birleşebilsin) → `parca_birlestir`
(açı ≤ A, dik ≤ D·h, boşluk ≤ G·h; negatif boşluk = bindiren kopya) → 1 h süzgeci → `iskelet_kur` (doğru taraftakiyle
aynı `dogru.bol`; T koruma açıksa yalnız boyu ≥ T·h parçaların uçları bir duvarı böler).

Ayar araması YALNIZ sentetik doğrulamada (seviye_gercekci + seviye_el); geliştirme krokilerinde arama yok.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.birlestirme ara
    ... birlestirme test        # sentetik test, 6 seviye: v4 ve v4 + birleştirme (seçili ayar)
    ... birlestirme gelistirme  # geliştirme krokileri (i01, i02, i06–i09)
    ... birlestirme tablo
"""

import argparse
import itertools
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from mimarlik.faz3.iskelet import Iskelet

KOK = Path(__file__).resolve().parents[1]
SONUC = KOK / "sonuclar" / "a4_birlestirme.json"
AYAR_DOSYA = Path(__file__).resolve().parent / "birlestirme.json"
IZGARA = {"aci": [6, 10, 15], "dik_h": [0.5, 0.75, 1.0, 1.5], "bosluk_h": [1.5, 1.75], "t_kisa_h": [0, 2, 3, 4]}
ARAMA_SEVIYELERI = ("gercekci", "el")
TEST_SEVIYELERI = ("yalin", "temiz", "kagit", "el", "gercekci", "foto")
KABUL = 0.005            # seçilen ayar doğrulamada v4'ten en az bu kadar iyi değilse "birleştirme yok"
ESITLIK = 0.001
KAPATMA_PAYI = 0.01      # doğrulamada kapatılan açıklık oranı v4'e göre en çok +1 puan
ACIK_ACI, ACIK_DIK_H, ACIK_PAY, ADIM = 10.0, 1.0, 0.5, 2.0
GB_ACI, GB_DIK_H, GB_EN_AZ_H, GB_EN_COK_H = 6.0, 0.6, 1.0, 15.0


def _aci(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180


def _af(a, b):
    d = abs(a - b) % 180
    return min(d, 180 - d)


def _birlesebilir(p, q, h, aci, dik_h, bosluk_h):
    """İki parça birleşebiliyorsa uzun parçanın hattında birleşik parça, değilse None."""
    if _af(_aci(*p), _aci(*q)) > aci:
        return None
    (p0, p1), (k0, k1) = (p, q) if math.dist(*p) >= math.dist(*q) else (q, p)
    L = math.dist(p0, p1)
    if L <= 0:
        return None
    u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
    t = lambda r: (r[0] - p0[0]) * u[0] + (r[1] - p0[1]) * u[1]  # noqa: E731
    dik = lambda r: abs(-(r[0] - p0[0]) * u[1] + (r[1] - p0[1]) * u[0])  # noqa: E731
    if max(dik(k0), dik(k1)) > dik_h * h:
        return None
    ti, tj = (0.0, L), tuple(sorted((t(k0), t(k1))))
    if max(ti[0], tj[0]) - min(ti[1], tj[1]) > bosluk_h * h:
        return None
    t0, t1 = min(ti[0], tj[0]), max(ti[1], tj[1])
    return ((p0[0] + u[0] * t0, p0[1] + u[1] * t0), (p0[0] + u[0] * t1, p0[1] + u[1] * t1))


def parca_birlestir(ps: list, h: float, aci: float, dik_h: float, bosluk_h: float) -> list:
    """Aynı doğrultu (≤ aci°), aynı hat (kısa parçanın iki ucu uzun parçanın doğrusuna ≤ dik_h·h) ve arası kısa
    (≤ bosluk_h·h; bindirme negatif) parçaları tekrarlı birleştir. Uzun parça önce: birleşik parça onun hattında."""
    ps = sorted((tuple(map(tuple, p)) for p in ps), key=lambda p: -math.dist(*p))
    degisti = True
    while degisti:
        degisti = False
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                yeni = _birlesebilir(ps[i], ps[j], h, aci, dik_h, bosluk_h)
                if yeni is not None:
                    ps = sorted([p for k, p in enumerate(ps) if k not in (i, j)] + [yeni], key=lambda p: -math.dist(*p))
                    degisti = True
                    break
            if degisti:
                break
    return ps


def iskelet_kur(ps: list, h: float, boyut, en_kisa_h: float = 1.0, t_kisa_h: float = 0.0) -> Iskelet:
    """Parçalar → `Iskelet`, doğru taraftaki `dogru.bol` ile. t_kisa_h > 0: boyu < t_kisa_h·h parçanın ucu / kesişimi
    başka duvarı bölmez (kısa parçanın kendisi yine bölünür)."""
    from deneyler.asama1_seg.a4.dogru import bol
    ws = [{"id": f"b{i}", "a": p, "b": q, "cizgi": "tek"} for i, (p, q) in enumerate(ps)]
    if t_kisa_h <= 0:
        duvarlar, _ = bol(ws, [], h, boyut, en_kisa_h)
        return Iskelet("", duvarlar)
    uzun = [w for w in ws if math.dist(w["a"], w["b"]) >= t_kisa_h * h]
    kisa = {w["id"] for w in ws} - {w["id"] for w in uzun}
    d_uzun, _ = bol(uzun, [], h, boyut, en_kisa_h)
    d_hepsi, _ = bol(ws, [], h, boyut, en_kisa_h)
    return Iskelet("", d_uzun + [d for d in d_hepsi if d.id.rsplit("_", 1)[0] in kisa])


def birlesik_iskelet(m: np.ndarray, h: float, ayar: dict, b: dict | None) -> Iskelet:
    """İkili maske → `Iskelet`. b None → v4 hattı (`cizgi.maske_iskelet`) değişmeden."""
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet, parcalar
    from deneyler.asama1_seg.a4.morfoloji import iskelet as iskelet_cikar
    if b is None:
        return maske_iskelet(m, h, ayar)
    ps = parcalar(iskelet_cikar(m, ayar.get("iskelet", "zhang")), h, {**ayar, "en_kisa_h": 0.0}, m)
    return _ham_iskelet(ps, h, (m.shape[1], m.shape[0]), ayar, b)


def _ham_iskelet(ps, h, boyut, ayar, b):
    ps = parca_birlestir(ps, h, b["aci"], b["dik_h"], b["bosluk_h"])
    en_kisa = ayar.get("en_kisa_h", 1.0)
    ps = [p for p in ps if math.dist(*p) >= en_kisa * h]
    return iskelet_kur(ps, h, boyut, en_kisa, b["t_kisa_h"])


def acik_kapali(bulunan: Iskelet, acikliklar: list, h: float) -> list:
    """Her açıklık (a, b) için: noktalarının ≥ %50'si, açısı ≤ 10° bir bulunan duvarın üstüne izdüşen ve ona ≤ 1 h
    uzaklıktaysa kapalı (True)."""
    out = []
    for a, b in acikliklar:
        L = math.dist(a, b)
        n = max(2, int(L / ADIM) + 1)
        P = np.linspace(a, b, n)
        yakin = np.zeros(n, bool)
        for w in bulunan.duvarlar:
            if _af(_aci(w.a, w.b), _aci(a, b)) > ACIK_ACI:
                continue
            A, B = np.asarray(w.a, float), np.asarray(w.b, float)
            d = B - A
            dd = float(d @ d)
            if dd <= 0:
                continue
            t = ((P - A) @ d) / dd                                   # izdüşüm duvarın üstünde olmalı (uç payı yok)
            yakin |= (t >= 0) & (t <= 1) & (np.linalg.norm(P - (A + t[:, None] * d), axis=1) <= ACIK_DIK_H * h)
        out.append(bool(yakin.mean() >= ACIK_PAY))
    return out


def gelistirme_bosluklari(duvarlar: list, h: float) -> list:
    """Geliştirme etiketinde açıklık yok; vekil: aynı hatta (açı ≤ 6°, dik ≤ 0,6 h) iki doğru duvar arasındaki
    1–15 h boşluk (kapı / pencere / geçit adayı). Her çift için en yakın uçlar arası parça."""
    out = []
    for p, q in itertools.combinations(duvarlar, 2):
        a, b, c, d = (tuple(map(float, x)) for x in (p["a"], p["b"], q["a"], q["b"]))
        if _af(_aci(a, b), _aci(c, d)) > GB_ACI:
            continue
        (p0, p1), (k0, k1) = ((a, b), (c, d)) if math.dist(a, b) >= math.dist(c, d) else ((c, d), (a, b))
        L = math.dist(p0, p1)
        u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
        t = lambda r: (r[0] - p0[0]) * u[0] + (r[1] - p0[1]) * u[1]  # noqa: E731
        if max(abs(-(r[0] - p0[0]) * u[1] + (r[1] - p0[1]) * u[0]) for r in (k0, k1)) > GB_DIK_H * h:
            continue
        tk = sorted((t(k0), t(k1)))
        if tk[0] >= L:
            g0, g1 = L, tk[0]
        elif tk[1] <= 0:
            g0, g1 = tk[1], 0.0
        else:
            continue
        if not GB_EN_AZ_H * h <= g1 - g0 <= GB_EN_COK_H * h:
            continue
        out.append(((p0[0] + u[0] * g0, p0[1] + u[1] * g0), (p0[0] + u[0] * g1, p0[1] + u[1] * g1)))
    return out


# ---------------------------------------------------------------- sentetik ölçüm (arama ve test)

def ayarlar_listesi() -> list:
    return [dict(zip(IZGARA, d)) for d in itertools.product(*IZGARA.values())]


def _anahtar(b):
    return "v4" if b is None else "a{aci}_d{dik_h}_g{bosluk_h}_t{t_kisa_h}".format(**b)


def _sentetik_bir(arg):
    """Bir sentetik görüntü: her ayar için (eşleşen, bulunan, doğru, F1, kapatılan açıklık, açıklık)."""
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet, parcalar
    from deneyler.asama1_seg.a4.cok_olcek import onbellek_oku
    from deneyler.asama1_seg.a4.dogru import dogru_iskelet
    from deneyler.asama1_seg.a4.morfoloji import iskelet as iskelet_cikar, maske_temizle
    from deneyler.asama1_seg.a4.olc import _cizgili, _f1
    model_ad, s, kid, bler = arg
    ayar = ayar_oku()
    d = veri_seti.KOK / f"seviye_{s}"
    e = json.loads((d / "annotations" / f"{kid}.json").read_text(encoding="utf-8"))
    h = e["h"]
    p = onbellek_oku(model_ad, s, ayar["on_isleme"], kid, ayar["uzunlar"], ayar["birlestir"])
    m = maske_temizle(p, h, ayar)
    D = dogru_iskelet(e)
    ac = [(o.a, o.b) for o in D.acikliklar]
    Dc = _cizgili(D)
    ps0 = parcalar(iskelet_cikar(m, ayar.get("iskelet", "zhang")), h, {**ayar, "en_kisa_h": 0.0}, m)
    out = {}
    for b in bler:
        B = maske_iskelet(m, h, ayar) if b is None else _ham_iskelet(ps0, h, (m.shape[1], m.shape[0]), ayar, b)
        r, _ = _f1(_cizgili(B), Dc, h)
        out[_anahtar(b)] = (r["eslesen"], r["bulunan"], r["dogru"], r["f1"], sum(acik_kapali(B, ac, h)), len(ac))
    return out


def sentetik_olc(model_ad: str, seviyeler, kume: str, bler: list, surec: int = 4) -> dict:
    """Seviye başına, ayar başına özet: f1_ort (ana), kesinlik, duyarlılık, YP+YN, kapatılan açıklık."""
    from deneyler.asama1_seg import veri_seti
    out = {}
    with ProcessPoolExecutor(surec) as ex:
        for s in seviyeler:
            t0 = time.time()
            ids = veri_seti.kimlikler(veri_seti.KOK / f"seviye_{s}", kume)
            R = list(ex.map(_sentetik_bir, [(model_ad, s, k, bler) for k in ids], chunksize=2))
            oz = {}
            for a in R[0]:
                X = np.array([r[a] for r in R], float)
                E, B, D = X[:, 0].sum(), X[:, 1].sum(), X[:, 2].sum()
                oz[a] = {"f1_ort": round(float(X[:, 3].mean()), 4), "kesinlik": round(E / B, 4) if B else 0.0,
                         "duyarlilik": round(E / D, 4) if D else 0.0, "eslesen": int(E), "bulunan": int(B),
                         "dogru": int(D), "yp_yn": int(B - E + D - E), "kapali_aciklik": int(X[:, 4].sum()),
                         "aciklik": int(X[:, 5].sum())}
            out[s] = {"ornek": len(ids), "ayar": oz}
            print(s, kume, len(ids), f"{time.time() - t0:.0f} s", flush=True)
    return out


def sec(ara_sonuc: dict) -> dict:
    """§11 seçim kuralı: iki seviyenin f1_ort ortalaması en yüksek ayar; kapatılan açıklık oranı v4'e göre en çok
    +KAPATMA_PAYI; ESITLIK içindekilerden en dar (küçük T, D, A, G). v4'ten KABUL kadar iyi değilse None."""
    S = ara_sonuc

    def skor(a):
        return float(np.mean([S[s]["ayar"][a]["f1_ort"] for s in S]))

    def kapama(a):
        return sum(S[s]["ayar"][a]["kapali_aciklik"] for s in S) / max(1, sum(S[s]["ayar"][a]["aciklik"] for s in S))

    adaylar = [b for b in ayarlar_listesi() if kapama(_anahtar(b)) <= kapama("v4") + KAPATMA_PAYI]
    en = max(skor(_anahtar(b)) for b in adaylar)
    esit = [b for b in adaylar if skor(_anahtar(b)) >= en - ESITLIK]
    secilen = min(esit, key=lambda b: (b["t_kisa_h"], b["dik_h"], b["aci"], b["bosluk_h"]))
    return {"secilen": secilen if en >= skor("v4") + KABUL else None, "skor": round(skor(_anahtar(secilen)), 4),
            "skor_v4": round(skor("v4"), 4), "en_yuksek": round(en, 4),
            "kapama": round(kapama(_anahtar(secilen)), 4), "kapama_v4": round(kapama("v4"), 4)}


def _sonuc_oku():
    return json.loads(SONUC.read_text(encoding="utf-8")) if SONUC.exists() else {}


def _sonuc_yaz(S):
    SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")


def ara(surec: int = 4, n: int | None = None) -> dict:
    bler = [None] + ayarlar_listesi()
    if n:                                               # yalnız süre denemesi; sonuç yazılmaz
        from deneyler.asama1_seg import veri_seti
        t0 = time.time()
        ids = veri_seti.kimlikler(veri_seti.KOK / "seviye_gercekci", "dogrulama")[:n]
        for k in ids:
            _sentetik_bir(("unet24_v4", "gercekci", k, bler))
        print(f"{(time.time() - t0) / n:.1f} s / görüntü")
        return {}
    r = sentetik_olc("unet24_v4", ARAMA_SEVIYELERI, "dogrulama", bler, surec)
    S = _sonuc_oku()
    S["arama"] = r
    S["secim"] = sec(r)
    _sonuc_yaz(S)
    print(json.dumps(S["secim"], ensure_ascii=False))
    return S["secim"]
