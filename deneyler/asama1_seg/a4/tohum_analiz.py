"""RAPOR_A4 §12 Deney 4: tohumlu ince ayar tekrarının özeti (birleştirmesiz ve birleştirmeli).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.tohum_analiz
"""

import json
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")
T_975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776}
ESIK = 0.0005


def kazanc_ozeti(n5: dict, ref: dict, krokiler, tekrar: int = 10000) -> dict:
    """n5[tohum][kroki] F1; ref ya ref[kroki] (v4) ya ref[tohum][kroki] (aynı tohumun denetimi).
    Kazanç g[t][k] = n5 − ref. Tohum başına ortalama, tohumlar ortalaması, krokiler üzerinden bootstrap %95 GA
    (kroki kazancı tohumların ortalaması), tohumlar üzerinden t aralığı, tutarlı iyileşen / kötüleşen kroki."""
    ts = sorted(n5)
    r = (lambda t, k: ref[t][k]) if isinstance(next(iter(ref.values())), dict) else (lambda t, k: ref[k])
    g = np.array([[n5[t][k] - r(t, k) for k in krokiler] for t in ts])     # tohum × kroki
    tohum = {t: float(g[i].mean()) for i, t in enumerate(ts)}
    kroki = g.mean(0)
    rng = np.random.default_rng(0)
    bs = kroki[rng.integers(0, len(krokiler), (tekrar, len(krokiler)))].mean(1)
    ort = float(g.mean())
    ga_t = None
    if len(ts) > 1:
        m = g.mean(1)
        yar = T_975[len(ts) - 1] * float(m.std(ddof=1)) / np.sqrt(len(ts))
        ga_t = (ort - yar, ort + yar)
    return {"tohum": tohum, "ortalama": ort, "ga_bootstrap": (float(np.percentile(bs, 2.5)),
                                                             float(np.percentile(bs, 97.5))),
            "ga_t": ga_t, "kroki": {k: float(kroki[i]) for i, k in enumerate(krokiler)},
            "tutarli_iyilesen": int((g > ESIK).all(0).sum()), "tutarli_kotulesen": int((g < -ESIK).all(0).sum())}


def _veri(birlesik: bool, hm: str):
    """(n5[t][k], n0[t][k], v4[k]) — Deney 2 (tohum 0) ve Deney 4 (tohum 1–3)."""
    from deneyler.asama1_seg.a4.ince_ayar import TOHUMLAR, model_adi
    if birlesik:
        B = json.loads((KOK / "sonuclar" / "a4_birlestirme.json").read_text(encoding="utf-8"))
        S, v4 = B["ince_ayar"], {k: B["gelistirme"][hm][k]["v4_birlestirme"]["duvar"]["f1"] for k in GELISTIRME}
    else:
        S = json.loads((KOK / "sonuclar" / "a4_ince_ayar.json").read_text(encoding="utf-8"))["olcum"]
        G = json.loads((KOK / "sonuclar" / "a4_gelistirme_olc.json").read_text(encoding="utf-8"))["sonuc"]
        v4 = {k: G[f"{hm}:kesikli_dahil"]["v4"][k]["duvar"]["f1"] for k in GELISTIRME}
    n5 = {t: {k: S[f"{model_adi(t, 5, k)}:{k}"][hm]["duvar"]["f1"] for k in GELISTIRME} for t in (0, *TOHUMLAR)}
    n0 = {t: {k: S[f"{model_adi(t, 0)}:{k}"][hm]["duvar"]["f1"] for k in GELISTIRME} for t in (0, *TOHUMLAR)}
    return n5, n0, v4


def _f(x):
    return f"{x:+.3f}".replace(".", ",")


def _ga(x):
    return "—" if x is None else f"{_f(x[0])} … {_f(x[1])}"


def tablolar(birlesik_de: bool = True) -> str:
    from deneyler.asama1_seg.a4.ince_ayar import TOHUMLAR
    L = []
    for birlesik in ((False, True) if birlesik_de else (False,)):
        for hm in ("kroki_h", "sabit_h"):
            n5, n0, v4 = _veri(birlesik, hm)
            L += [f"#### {'birleştirmeli' if birlesik else 'birleştirmesiz'}, {hm}", "",
                  "| Kroki | v4 | " + " | ".join(f"n5 t{t}" for t in (0, *TOHUMLAR)) + " | "
                  + " | ".join(f"n0 t{t}" for t in (0, *TOHUMLAR)) + " |",
                  "|---|---|" + "---|" * (2 * (1 + len(TOHUMLAR)))]
            for k in GELISTIRME:
                L.append(f"| {k} | {v4[k]:.3f} | " + " | ".join(f"{n5[t][k]:.3f}" for t in (0, *TOHUMLAR)) + " | "
                         + " | ".join(f"{n0[t][k]:.3f}" for t in (0, *TOHUMLAR)) + " |")
            L += ["", "| Karşılaştırma | tohum 1 | tohum 2 | tohum 3 | 3 tohum ort. | %95 GA (bootstrap, kroki) | "
                  "%95 GA (t, tohum) | tutarlı iyileşen / kötüleşen | 4 tohum ort. (0 dahil) | %95 GA (t, 4) |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
            for ad, ref in (("n5 − v4", v4), ("n5 − n0", n0), ("n0 − v4", v4)):
                ust = n0 if ad == "n0 − v4" else n5
                o = kazanc_ozeti({t: ust[t] for t in TOHUMLAR}, ref if ad != "n5 − n0" else
                                 {t: ref[t] for t in TOHUMLAR}, GELISTIRME)
                o4 = kazanc_ozeti({t: ust[t] for t in (0, *TOHUMLAR)}, ref if ad != "n5 − n0" else
                                  {t: ref[t] for t in (0, *TOHUMLAR)}, GELISTIRME)
                L.append(f"| {ad} | " + " | ".join(_f(o["tohum"][t]) for t in TOHUMLAR) +
                         f" | **{_f(o['ortalama'])}** | {_ga(o['ga_bootstrap'])} | {_ga(o['ga_t'])} | "
                         f"{o['tutarli_iyilesen']} / {o['tutarli_kotulesen']} (6) | {_f(o4['ortalama'])} | "
                         f"{_ga(o4['ga_t'])} |")
            L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    import sys
    print(tablolar("--birlesiksiz" not in sys.argv))
