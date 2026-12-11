"""Geliştirme setinde gerçek ölçüm (RAPOR_A4 §7; plan sonuçlardan önce yazıldı).

Etiket `gelistirme_etiket_v1` (insan onaylı). Olasılıklar `dataset/a4_gelistirme/` önbelleğinden (uzun kenar 2048,
Aşama 2 ayarı; model girdisi h'den bağımsız). h iki türlü: sabit (0,0138 · 2048) ve kroki başına (duvar
kalınlığından, `kroki_h.py`; ANA sonuç). h morfolojiyi, çizgi çıkarmayı, eşleştirmeyi (3 h) ve sahte duvar
nedenini etkiler.

Sürümler: v4, v6, v6 + bastırma (p_ölçü > p_duvar), v6 + temkinli bastırma (p_ölçü > 0,7 ve fark > 0,2),
v4 + açma 0,2 h. "Bilinmiyor" bölgeleri (`yoksay`): yarısından fazlası bölgede olan bulunan parça sayılmaz.
i02'nin kesikli çizilmiş iki duvarı dahil / hariç (hariç = yok sayılan bölge).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.gelistirme_olc
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np

from mimarlik.faz3.iskelet import Iskelet

KOK = Path(__file__).resolve().parents[1]
SONUC = KOK / "sonuclar" / "a4_gelistirme_olc.json"
YOKSAY_H = 1.5
YOKSAY_ACI = 10.0
OLCU_TURLERI = {"olcu", "uzatma", "alt_cizgi", "tik", "duvar_olcu", "cephe_olcu"}
SURUMLER = ("v4", "v6", "v6_bastir", "v6_temkinli", "v4_acma02")
TEMEL = {"v4": "v4", "v6": "v4", "v6_bastir": "v6", "v6_temkinli": "v6", "v4_acma02": "v4"}
SORU_ALT = 0.3
SORU_ARALIKLARI = (0.1, 0.2, 0.3)
SORU_ANA = 0.2


def temkinli_bastir(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    return np.where((q > 0.7) & (q - p > 0.2), 0.0, p).astype(np.float32)


def _aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def _af(x, y):
    d = abs(x - y) % 180
    return min(d, 180 - d)


def _uzaklik(p, a, b):
    a, b, p = np.asarray(a, float), np.asarray(b, float), np.asarray(p, float)
    d = b - a
    t = 0.0 if not d.any() else float(np.clip(np.dot(p - a, d) / np.dot(d, d), 0, 1))
    return float(np.linalg.norm(p - (a + t * d)))


def _bolgede_pay(w, y, h):
    if _af(_aci(w.a, w.b), _aci(y["a"], y["b"])) > YOKSAY_ACI:
        return 0.0
    n = max(2, int(math.dist(w.a, w.b) / 2))
    ps = [(w.a[0] + (w.b[0] - w.a[0]) * i / (n - 1), w.a[1] + (w.b[1] - w.a[1]) * i / (n - 1)) for i in range(n)]
    return sum(_uzaklik(p, y["a"], y["b"]) <= YOKSAY_H * h for p in ps) / n


def yoksay_suz(isk: Iskelet, yoksay: list, h: float) -> tuple[Iskelet, list]:
    kalan, dusen = [], []
    for w in isk.duvarlar:
        if any(_bolgede_pay(w, y, h) > 0.5 for y in yoksay):
            dusen.append(w.id)
        else:
            kalan.append(w)
    return Iskelet(isk.kroki, kalan, isk.acikliklar, isk.kolonlar), dusen


def birini_disarida_birak(farklar: list) -> dict:
    n = len(farklar)
    ort = [(sum(farklar) - f) / (n - 1) for f in farklar]
    return {"en_kucuk": min(ort), "en_buyuk": max(ort),
            "tutarli": bool(all(x > 0 for x in ort) or all(x < 0 for x in ort))}


def soru_mu(p_d: float, p_o: float, aralik: float) -> bool:
    return p_o >= SORU_ALT and abs(p_d - p_o) <= aralik


# ---------------------------------------------------------------- ölçüm

def _etiket(k):
    return json.loads((KOK / "gelistirme_etiket_v1" / f"{k}.json").read_text(encoding="utf-8"))


def dogru_kur(e: dict, h: float, kesikli_haric: bool):
    from deneyler.asama1_seg.a4.dogru import bol
    ws, yoksay = [], list(e.get("yoksay", []))
    for i, w in enumerate(e["duvarlar"]):
        if kesikli_haric and w.get("isaret") == "kesikli_cizim":
            yoksay.append({"a": w["a"], "b": w["b"], "kaynak": "kesikli"})
            continue
        ws.append({"id": f"d{w['id']}", "a": tuple(w["a"]), "b": tuple(w["b"]), "cizgi": "tek"})
    duvarlar, _ = bol(ws, [], h, e["boyut"])
    ilk = {f"d{w['id']}": w.get("ilk_durum", "emin") for w in e["duvarlar"]}
    for d in duvarlar:
        d.ilk_durum = ilk[d.id.rsplit("_", 1)[0]]
    et = {"olcu_cizgileri": e["olcu_cizgileri"], "cerceve_cizgileri": e.get("cerceve_cizgileri", []),
          "boyut": e["boyut"]}
    return Iskelet(e["kroki"], duvarlar), yoksay, et


def olasilik_surumu(k: str, surum: str) -> tuple[np.ndarray, dict]:
    from deneyler.asama1_seg.a4.gelistirme_etiket import olasilik
    from deneyler.asama1_seg.a4.olcu_olc import olcu_bastir
    if surum.startswith("v4"):
        p = olasilik(k, "unet24_v4")["p_d"]
    else:
        a = olasilik(k, "unet24_v6")
        p = a["p_d"]
        if surum == "v6_bastir":
            p = olcu_bastir(p, a["p_o"])
        elif surum == "v6_temkinli":
            p = temkinli_bastir(p, a["p_o"])
    return p, ({"acma_h": 0.2} if surum == "v4_acma02" else {})


def bulunan_iskelet(p, h, ayar):
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    return maske_iskelet(maske_temizle(p, h, ayar), h, ayar)


def _neden_grubu(n):
    if n in OLCU_TURLERI:
        return "olcu"
    return n


def olc_bir(k: str, surum: str, h: float, kesikli_haric: bool, ayar0: dict) -> dict:
    from deneyler.asama1_seg.a4.olc import duvar_olc
    e = _etiket(k)
    dogru, yoksay, et = dogru_kur(e, h, kesikli_haric)
    p, ek = olasilik_surumu(k, surum)
    isk = bulunan_iskelet(p, h, {**ayar0, **ek})
    isk, dusen = yoksay_suz(isk, yoksay, h)
    r = duvar_olc(isk, dogru, h, (e["boyut"][1], e["boyut"][0]), et)
    neden = {}
    for n, c in r["yp_nedeni"].items():
        neden[_neden_grubu(n)] = neden.get(_neden_grubu(n), 0) + c
    return {"duvar": r["duvar"], "eslesen_dogru": sorted(r["eslesme"]), "yp_nedeni": neden,
            "yok_sayilan_bulunan": len(dusen)}


def _f1(e, b, d):
    p = e / b if b else 0.0
    r = e / d if d else 0.0
    return 2 * p * r / (p + r) if p + r else 0.0


def ozet(sonuc: dict, krokiler: list) -> dict:
    """sonuc[surum][k] → toplamlar ve v4'e göre fark özeti."""
    out = {}
    for s in SURUMLER:
        R = [sonuc[s][k] for k in krokiler]
        E = sum(x["duvar"]["eslesen"] for x in R)
        B = sum(x["duvar"]["bulunan"] for x in R)
        D = sum(x["duvar"]["dogru"] for x in R)
        neden = {}
        for x in R:
            for n, c in x["yp_nedeni"].items():
                neden[n] = neden.get(n, 0) + c
        sil_v4 = sum(len(set(sonuc["v4"][k]["eslesen_dogru"]) - set(sonuc[s][k]["eslesen_dogru"])) for k in krokiler)
        t = TEMEL[s]
        sil_t = sum(len(set(sonuc[t][k]["eslesen_dogru"]) - set(sonuc[s][k]["eslesen_dogru"])) for k in krokiler)
        fark = [sonuc[s][k]["duvar"]["f1"] - sonuc["v4"][k]["duvar"]["f1"] for k in krokiler]
        out[s] = {"f1_ort": round(float(np.mean([x["duvar"]["f1"] for x in R])), 3),
                  "f1_toplam": round(_f1(E, B, D), 3), "kesinlik_toplam": round(E / B if B else 0, 3),
                  "duyarlilik_toplam": round(E / D if D else 0, 3), "eslesen": E, "bulunan": B, "dogru": D,
                  "silinen_v4e_gore": sil_v4, "silinen_temele_gore": sil_t, "temel": t, "yp_nedeni": neden,
                  "fark_v4": [round(f, 3) for f in fark],
                  "iyilesen": sum(f > 0.0005 for f in fark), "kotulesen": sum(f < -0.0005 for f in fark),
                  "bdb": ({kk: round(v, 3) if isinstance(v, float) else v
                           for kk, v in birini_disarida_birak(fark).items()} if s != "v4" else None)}
    return out


# ---------------------------------------------------------------- adım 4: soru sayımı

def _serit_ort(p, w, h):
    a, b = np.asarray(w.a, float), np.asarray(w.b, float)
    L = float(np.linalg.norm(b - a))
    if L < 1:
        return 0.0
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    ts = np.arange(0, L + 1e-6, 2.0)
    ss = np.linspace(-0.25 * h, 0.25 * h, 5)
    px = a[0] + u[0] * ts[:, None] + n[0] * ss[None, :]
    py = a[1] + u[1] * ts[:, None] + n[1] * ss[None, :]
    v = cv2.remap(p, px.astype(np.float32), py.astype(np.float32), cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return float(v.mean())


def _olcu_cizgisi(w, et, h):
    """yp_nedeni ile aynı kural: ilk uyan ölçü/çerçeve çizgisi (yoksa None)."""
    from deneyler.asama1_seg.a4.olc import ACI_ESIK, YP_ESIK_H, _aci as aci_, _af as af_, _nokta_parca
    for c in et["olcu_cizgileri"] + et["cerceve_cizgileri"]:
        if af_(aci_(w.a, w.b), aci_(c["a"], c["b"])) <= ACI_ESIK and \
                max(_nokta_parca(r, c["a"], c["b"]) for r in (w.a, w.b)) <= YP_ESIK_H * h:
            return c
    return None


def soru_say(k: str, h: float, ayar0: dict, kesikli_haric: bool = False) -> dict:
    from deneyler.asama1_seg.a4.gelistirme_etiket import olasilik
    from deneyler.asama1_seg.a4.olc import duvar_olc
    e = _etiket(k)
    dogru, yoksay, et = dogru_kur(e, h, kesikli_haric)
    a = olasilik(k, "unet24_v6")
    isk = bulunan_iskelet(a["p_d"], h, ayar0)
    _, dusen = yoksay_suz(isk, yoksay, h)
    kalan = Iskelet(isk.kroki, [w for w in isk.duvarlar if w.id not in dusen])
    r = duvar_olc(kalan, dogru, h, (e["boyut"][1], e["boyut"][0]), et)
    es_ters = {v: kk for kk, v in r["eslesme"].items()}
    ilk = {d.id: d.ilk_durum for d in dogru.duvarlar}
    parcalar = []
    for w in isk.duvarlar:
        pd, po = _serit_ort(a["p_d"], w, h), _serit_ort(a["p_o"], w, h)
        if w.id in dusen:
            sinif, belirsiz = "yoksay", True
        elif w.id in es_ters:
            sinif, belirsiz = "duvar", ilk[es_ters[w.id]] == "emin_degil"
        else:
            c = _olcu_cizgisi(w, et, h)
            if c is not None and c.get("tur") in OLCU_TURLERI:
                sinif, belirsiz = "olcu", c.get("ilk_durum") == "emin_degil"
            else:
                sinif, belirsiz = "diger", False
        parcalar.append({"p_d": round(pd, 3), "p_o": round(po, 3), "sinif": sinif, "belirsiz": belirsiz,
                         "boy": round(math.dist(w.a, w.b), 1)})
    out = {"parca": len(parcalar)}
    for ar in SORU_ARALIKLARI:
        sor = [x for x in parcalar if soru_mu(x["p_d"], x["p_o"], ar)]
        yanlis = lambda x: (x["sinif"] == "duvar" and x["p_o"] > x["p_d"]) or \
            (x["sinif"] == "olcu" and x["p_o"] <= x["p_d"])  # noqa: E731
        out[str(ar)] = {"soru": len(sor),
                        "sinif": {s: sum(x["sinif"] == s for x in sor) for s in ("duvar", "olcu", "diger", "yoksay")},
                        "soru_yerinde": sum(yanlis(x) for x in sor),
                        "gercekten_belirsiz": sum(x["belirsiz"] for x in sor),
                        "kacirilan": sum(yanlis(x) for x in parcalar if x not in sor)}
    out["duz_kural_yanlis_toplam"] = sum((x["sinif"] == "duvar" and x["p_o"] > x["p_d"]) or
                                         (x["sinif"] == "olcu" and x["p_o"] <= x["p_d"]) for x in parcalar)
    out["parcalar"] = parcalar
    return out


def calistir() -> dict:
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.gelistirme_etiket import H_ORAN, UZUN, _dosyalar
    ayar0 = ayar_oku()
    kh = json.loads((KOK / "sonuclar" / "a4_kroki_h.json").read_text(encoding="utf-8"))["krokiler"]
    krokiler = list(_dosyalar())
    hs = {"kroki_h": {k: kh[k]["h"] for k in krokiler}, "sabit_h": {k: H_ORAN * UZUN for k in krokiler}}
    out = {"h": hs, "sonuc": {}, "ozet": {}, "soru": {}}
    for hm, H in hs.items():
        for kes in (False, True):
            ad = f"{hm}:{'kesikli_haric' if kes else 'kesikli_dahil'}"
            S = {s: {k: olc_bir(k, s, H[k], kes, ayar0) for k in krokiler} for s in SURUMLER}
            out["sonuc"][ad] = S
            out["ozet"][ad] = ozet(S, krokiler)
            print(ad, {s: out["ozet"][ad][s]["f1_ort"] for s in SURUMLER}, flush=True)
        out["soru"][hm] = {k: soru_say(k, H[k], ayar0) for k in krokiler}
    SONUC.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


AD = {"v4": "v4", "v6": "v6", "v6_bastir": "v6 + bastırma", "v6_temkinli": "v6 + temkinli",
      "v4_acma02": "v4 + açma 0,2 h"}


def _v(x):
    return f"{x:.3f}".replace(".", ",")


def tablolar(ad: str = "kroki_h:kesikli_dahil") -> str:
    d = json.loads(SONUC.read_text(encoding="utf-8"))
    S, O = d["sonuc"][ad], d["ozet"][ad]
    kr = list(S["v4"])
    L = [f"#### {ad}", "", "| Sürüm | F1 ort. | F1 toplam | Kesinlik | Duyarlılık | Silinen gerçek (temel / v4) | "
         "Ölçü YP | Teras YP | Kenar YP | Diğer YP | İyileşen / kötüleşen (v4'e göre) | Birini dışarıda bırak "
         "(en küçük … en büyük) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in SURUMLER:
        o = O[s]
        n = o["yp_nedeni"]
        b = o["bdb"]
        L.append(f"| {AD[s]} | {_v(o['f1_ort'])} | {_v(o['f1_toplam'])} | {_v(o['kesinlik_toplam'])} | "
                 f"{_v(o['duyarlilik_toplam'])} | {o['silinen_temele_gore']} / {o['silinen_v4e_gore']} | "
                 f"{n.get('olcu', 0)} | {n.get('teras_siniri', 0)} | {n.get('kenar', 0)} | {n.get('diger', 0)} | "
                 + (f"{o['iyilesen']} / {o['kotulesen']} | " if s != "v4" else "— | ")
                 + (f"{b['en_kucuk']:+.3f} … {b['en_buyuk']:+.3f}{' (tutarlı)' if b['tutarli'] else ''} |"
                    if b else "— |"))
    L += ["", "Kroki kroki (F1; parantezde kesinlik / duyarlılık; sonra ölçü kaynaklı YP):", "",
          "| Kroki | " + " | ".join(AD[s] for s in SURUMLER) + " |", "|---" * (len(SURUMLER) + 1) + "|"]
    for k in kr:
        hucre = []
        for s in SURUMLER:
            x = S[s][k]
            hucre.append(f"{_v(x['duvar']['f1'])} ({_v(x['duvar']['kesinlik'])} / {_v(x['duvar']['duyarlilik'])}); "
                         f"ö {x['yp_nedeni'].get('olcu', 0)}")
        L.append(f"| {k} | " + " | ".join(hucre) + " |")
    return "\n".join(L)


def soru_tablosu(hm: str = "kroki_h") -> str:
    d = json.loads(SONUC.read_text(encoding="utf-8"))
    Q = d["soru"][hm]
    L = [f"#### Soru sayımı ({hm}, v6 parçaları)", "",
         "| Kroki | Parça | Soru (0,1 / **0,2** / 0,3) | Soruların sınıfı (0,2): duvar / ölçü / diğer / bilinmiyor | "
         "Soru yerinde (0,2) | Gerçekten belirsiz (0,2) | Kaçırılan (0,2) | Düz kural yanlış (toplam) |",
         "|---|---|---|---|---|---|---|---|"]
    top = {}
    for k, q in Q.items():
        a = q["0.2"]
        c = a["sinif"]
        L.append(f"| {k} | {q['parca']} | {q['0.1']['soru']} / **{a['soru']}** / {q['0.3']['soru']} | "
                 f"{c['duvar']} / {c['olcu']} / {c['diger']} / {c['yoksay']} | {a['soru_yerinde']} | "
                 f"{a['gercekten_belirsiz']} | {a['kacirilan']} | {q['duz_kural_yanlis_toplam']} |")
        for kk, v in (("parca", q["parca"]), ("s1", q["0.1"]["soru"]), ("s2", a["soru"]), ("s3", q["0.3"]["soru"]),
                      ("d", c["duvar"]), ("o", c["olcu"]), ("g", c["diger"]), ("y", c["yoksay"]),
                      ("yer", a["soru_yerinde"]), ("bel", a["gercekten_belirsiz"]), ("kac", a["kacirilan"]),
                      ("dz", q["duz_kural_yanlis_toplam"])):
            top[kk] = top.get(kk, 0) + v
    t = top
    L.append(f"| Toplam | {t['parca']} | {t['s1']} / **{t['s2']}** / {t['s3']} | {t['d']} / {t['o']} / {t['g']} / "
             f"{t['y']} | {t['yer']} | {t['bel']} | {t['kac']} | {t['dz']} |")
    return "\n".join(L)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "tablo":
        for ad in ("kroki_h:kesikli_dahil", "kroki_h:kesikli_haric", "sabit_h:kesikli_dahil", "sabit_h:kesikli_haric"):
            print(tablolar(ad), "\n")
        print(soru_tablosu("kroki_h"), "\n")
        print(soru_tablosu("sabit_h"))
    else:
        calistir()
