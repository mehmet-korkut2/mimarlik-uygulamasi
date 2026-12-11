"""RAPOR_A4 §9 Deney 2: gerçek krokiyle ince ayarın değeri (birini dışarıda bırak). Yalnız ölçüm.

Ayarlar `a4/ince_ayar.json` (sonuçlardan önce commit'lendi; turlar arasında değişmez). Gerçek krokiler yalnız
geliştirme seti (i01, i02, i06–i09); maske `gelistirme_etiket_v1` + kroki başına h (`a4_kroki_h.json`).
Modeller `dataset/modeller/a4ia_*` (git dışı), dışarıdaki kroki olasılıkları `dataset/a4_ince_ayar/` (git dışı).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.ince_ayar ana       # 6 tur + denetim
    ... ince_ayar sentetik     # seviye_gercekci test, ana 6 model + denetim
    ... ince_ayar egri         # n = 1, 3
    ... ince_ayar tohumlar     # §12 Deney 4: tohum 1–3, n = 5 + denetim
"""

import argparse
import json
import math
import random
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

KOK = Path(__file__).resolve().parents[1]
REPO = KOK.parents[1]
AYAR_DOSYA = Path(__file__).resolve().parent / "ince_ayar.json"
SONUC = KOK / "sonuclar" / "a4_ince_ayar.json"
ONBELLEK = REPO / "dataset" / "a4_ince_ayar"
MODELLER = REPO / "dataset" / "modeller"
GELISTIRME = ("i01", "i02", "i06", "i07", "i08", "i09")
CIFT = {"i06", "i07", "i08"}
GECERSIZ = 255


def ayar_oku() -> dict:
    return json.loads(AYAR_DOSYA.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- maske ve kesit

def gercek_maske(e: dict, h: float, T: float, cift: bool, ayar: dict | None = None) -> np.ndarray:
    """Etiket (2048 ölçeği) → sınıf maskesi: 1 duvar, 0 arka plan, 255 kayba girmeyen (yok sayılan + halka)."""
    from deneyler.asama1_seg.sentetik.maske import maske_ciz
    ayar = ayar or {"yoksay_serit_h": 1.5, "duvar_halka_h": 0.25}
    W, H = e["boyut"]
    ws = [{"id": w["id"], "a": tuple(w["a"]), "b": tuple(w["b"]), "cizgi": "cift" if cift else "tek",
           "kalinlik_px": float(T) if cift else None} for w in e["duvarlar"]]
    m = maske_ciz((H, W), ws, h)
    duvar = (m == 1).astype(np.uint8)
    r = max(1, int(round(ayar["duvar_halka_h"] * h)))
    halka = cv2.dilate(duvar, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) & (1 - duvar)
    out = duvar.copy()
    out[halka == 1] = GECERSIZ
    y = np.zeros((H, W), np.uint8)
    t = max(1, int(round(2 * ayar["yoksay_serit_h"] * h)))
    for s in e.get("yoksay", []):
        cv2.line(y, tuple(int(round(v)) for v in s["a"]), tuple(int(round(v)) for v in s["b"]), 1, t)
    out[y == 1] = GECERSIZ
    return out


def gercek_kesit(g: np.ndarray, m: np.ndarray, ayar: dict, rng) -> tuple:
    """Ölçek, 90° + çevirme + serbest döndürme, parlaklık / kontrast, 512 kesit → (x, y, v) tensörleri."""
    b = ayar["kesit"]
    H, W = m.shape
    f = rng.uniform(*ayar["gercek_uzun_aralik"]) / max(H, W)
    g = cv2.resize(g, (round(W * f), round(H * f)), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR)
    m = cv2.resize(m, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_NEAREST)
    k = int(rng.integers(4))
    g, m = np.rot90(g, k), np.rot90(m, k)
    if rng.random() < 0.5:
        g, m = g[:, ::-1], m[:, ::-1]
    if rng.random() < 0.5:
        g, m = g[::-1], m[::-1]
    g, m = np.ascontiguousarray(g), np.ascontiguousarray(m)
    a = rng.uniform(-ayar["serbest_dondurme_derece"], ayar["serbest_dondurme_derece"])
    H, W = m.shape
    R = cv2.getRotationMatrix2D((W / 2, H / 2), a, 1.0)
    g = cv2.warpAffine(g, R, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    m = cv2.warpAffine(m, R, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=GECERSIZ)
    if H < b or W < b:
        py, px = max(0, b - H), max(0, b - W)
        g = cv2.copyMakeBorder(g, 0, py, 0, px, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        m = cv2.copyMakeBorder(m, 0, py, 0, px, cv2.BORDER_CONSTANT, value=GECERSIZ)
        H, W = m.shape
    for _ in range(5):
        y0, x0 = int(rng.integers(0, H - b + 1)), int(rng.integers(0, W - b + 1))
        if (m[y0:y0 + b, x0:x0 + b] == 1).any() or rng.random() > ayar["duvar_kesit_yegle"]:
            break
    g, m = g[y0:y0 + b, x0:x0 + b], m[y0:y0 + b, x0:x0 + b]
    g = np.clip(g.astype(np.float32) * rng.uniform(*ayar["parlaklik_carpan"]) + rng.uniform(*ayar["parlaklik_ek"]),
                0, 255).astype(np.uint8)
    x = torch.from_numpy(cv2.cvtColor(g, cv2.COLOR_BGR2RGB)).permute(2, 0, 1).float() / 255
    v = (m != GECERSIZ)
    y = (m == 1) & v
    return x, torch.from_numpy(y[None].astype(np.float32)), torch.from_numpy(v[None].astype(np.float32))


def maskeli_kayip(logit, y, v):
    """v4 kaybı (BCE + Dice), yalnız geçerli (v = 1) piksellerde."""
    bce = (F.binary_cross_entropy_with_logits(logit, y, reduction="none") * v).sum() / v.sum().clamp(min=1)
    p = torch.sigmoid(logit) * v
    yy = y * v
    kes = (p * yy).sum((1, 2, 3))
    dice = 1 - (2 * kes + 1) / (p.sum((1, 2, 3)) + yy.sum((1, 2, 3)) + 1)
    return bce + dice.mean()


def egri_secimi(dis: str, krokiler, n: int) -> list:
    return sorted(random.Random(dis).sample(sorted(k for k in krokiler if k != dis), n))


# ---------------------------------------------------------------- veri

def gercek_veri(k: str) -> tuple:
    from deneyler.asama1_seg.a4.gelistirme_etiket import _dosyalar, _goruntu
    from deneyler.asama1_seg.a4.gelistirme_olc import _etiket
    kh = json.loads((KOK / "sonuclar" / "a4_kroki_h.json").read_text(encoding="utf-8"))["krokiler"][k]
    e = _etiket(k)
    g = _goruntu(_dosyalar()[k])
    assert [g.shape[1], g.shape[0]] == list(e["boyut"]), k
    return g, gercek_maske(e, kh["h"], kh["T_px"], k in CIFT, ayar_oku())


class GercekKume(Dataset):
    def __init__(self, veriler, ayar):
        self.veriler, self.ayar = veriler, ayar

    def __len__(self):
        return 10 ** 7

    def __getitem__(self, i):
        rng = np.random.default_rng()
        g, m = self.veriler[int(rng.integers(len(self.veriler)))]
        return gercek_kesit(g, m, self.ayar, rng)


class SentetikKume(Dataset):
    def __init__(self, d, ids):
        from deneyler.asama1_seg.egit import Kesitler
        self.k = Kesitler(d, ids)

    def __len__(self):
        return len(self.k)

    def __getitem__(self, i):
        x, y = self.k[i]
        return x, y, torch.ones_like(y)


def _dongu(yukle):
    while True:
        for b in yukle:
            yield b


# ---------------------------------------------------------------- eğitim ve ölçüm

def egit_bir(ad: str, egitim_krokileri: list, tohum: int = 0) -> dict:
    from deneyler.asama1_seg import veri_seti
    from deneyler.asama1_seg.egit import yukle_model
    A = ayar_oku()
    torch.backends.cudnn.benchmark = False
    torch.manual_seed(tohum)
    model, _ = yukle_model("unet24_v4")
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=A["lr"], weight_decay=A["agirlik_curume"])
    sd = REPO / A["sentetik_veri"]
    n_g = A["toplu_gercek"] if egitim_krokileri else 0
    n_s = A["toplu_sentetik"] + (0 if egitim_krokileri else A["toplu_gercek"])
    it_s = _dongu(DataLoader(SentetikKume(sd, veri_seti.kimlikler(sd, "egitim")), batch_size=n_s, shuffle=True,
                             num_workers=2, drop_last=True, persistent_workers=True))
    it_g = None
    if egitim_krokileri:
        veriler = [gercek_veri(k) for k in egitim_krokileri]
        it_g = _dongu(DataLoader(GercekKume(veriler, A), batch_size=n_g, num_workers=2, persistent_workers=True))
    t0, kayiplar = time.time(), []
    for adim in range(A["adim"]):
        o = adim / A["adim"]
        lr = A["lr"] * (max(o / A["isinma"], 0.02) if o < A["isinma"]
                        else 0.5 * (1 + math.cos(math.pi * (o - A["isinma"]) / (1 - A["isinma"]))))
        for gr in opt.param_groups:
            gr["lr"] = lr
        xs, ys, vs = next(it_s)
        if it_g is not None:
            xg, yg, vg = next(it_g)
            xs, ys, vs = torch.cat([xg, xs]), torch.cat([yg, ys]), torch.cat([vg, vs])
        xs, ys, vs = xs.cuda(), ys.cuda(), vs.cuda()
        L = maskeli_kayip(model(xs)[:, :1], ys, vs)
        opt.zero_grad(set_to_none=True)
        L.backward()
        opt.step()
        kayiplar.append(float(L))
    dk = round((time.time() - t0) / 60, 2)
    kayit = {"tur": 0, "tohum": tohum, "adim": A["adim"], "dk": dk, "kayip_ilk50": round(float(np.mean(kayiplar[:50])), 4),
             "kayip_son50": round(float(np.mean(kayiplar[-50:])), 4), "egitim_krokileri": egitim_krokileri}
    out = MODELLER / ad
    out.mkdir(parents=True, exist_ok=True)
    torch.save({"model": model.state_dict(), "ad": "unet24_v4", "kayit": kayit, "cikis": 1}, out / "en_iyi.pt")
    print(ad, kayit, flush=True)
    return kayit


def olasilik(ad: str, k: str) -> np.ndarray:
    f = ONBELLEK / f"{ad}_{k}.npz"
    if f.exists():
        return np.load(f)["p_d"].astype(np.float32)
    from deneyler.asama1_seg.a4.calistir import ayar_oku as asama2
    from deneyler.asama1_seg.a4.cok_olcek import birlestir_, olcekli
    from deneyler.asama1_seg.a4.gelistirme_etiket import _dosyalar, _goruntu
    from deneyler.asama1_seg.egit import yukle_model
    a = asama2()
    m, _ = yukle_model(ad)
    g = _goruntu(_dosyalar()[k])
    with torch.no_grad():
        p = birlestir_([olcekli(m, g, u) for u in a["uzunlar"]], a["birlestir"])
    ONBELLEK.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, p_d=p.astype(np.float16))
    del m
    torch.cuda.empty_cache()
    return p


def olc_p(k: str, p: np.ndarray, h: float, ayar0: dict) -> dict:
    from deneyler.asama1_seg.a4.gelistirme_olc import (_etiket, _neden_grubu, bulunan_iskelet, dogru_kur,
                                                       yoksay_suz)
    from deneyler.asama1_seg.a4.olc import duvar_olc
    e = _etiket(k)
    dogru, yoksay, et = dogru_kur(e, h, False)
    isk, _ = yoksay_suz(bulunan_iskelet(p, h, ayar0), yoksay, h)
    r = duvar_olc(isk, dogru, h, (e["boyut"][1], e["boyut"][0]), et)
    neden = {}
    for n, c in r["yp_nedeni"].items():
        neden[_neden_grubu(n)] = neden.get(_neden_grubu(n), 0) + c
    return {"duvar": r["duvar"], "yp_nedeni": neden}


def _hs():
    from deneyler.asama1_seg.a4.gelistirme_etiket import H_ORAN, UZUN
    kh = json.loads((KOK / "sonuclar" / "a4_kroki_h.json").read_text(encoding="utf-8"))["krokiler"]
    return {"kroki_h": {k: kh[k]["h"] for k in GELISTIRME}, "sabit_h": {k: H_ORAN * UZUN for k in GELISTIRME}}


def _sonuc_oku():
    return json.loads(SONUC.read_text(encoding="utf-8")) if SONUC.exists() else {"egitim": {}, "olcum": {}}


def _sonuc_yaz(S):
    SONUC.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")


def tur(ad: str, egitim: list, olculecek: list, tohum: int = 0) -> None:
    from deneyler.asama1_seg.a4.calistir import ayar_oku as asama2
    S = _sonuc_oku()
    if ad not in S["egitim"]:
        S["egitim"][ad] = egit_bir(ad, egitim, tohum)
        _sonuc_yaz(S)
    ayar0, hs = asama2(), _hs()
    for k in olculecek:
        anahtar = f"{ad}:{k}"
        if anahtar in S["olcum"]:
            continue
        p = olasilik(ad, k)
        S["olcum"][anahtar] = {hm: olc_p(k, p, H[k], ayar0) for hm, H in hs.items()}
        print(anahtar, {hm: v["duvar"]["f1"] for hm, v in S["olcum"][anahtar].items()}, flush=True)
        _sonuc_yaz(S)


def ana():
    tur("a4ia_n0", [], list(GELISTIRME))
    for k in GELISTIRME:
        tur(f"a4ia_n5_{k}", [x for x in GELISTIRME if x != k], [k])


TOHUMLAR = (1, 2, 3)


def model_adi(tohum: int, n: int, kroki: str | None = None) -> str:
    """Deney 2 (tohum 0) adları değişmez; Deney 4 (§12) a4ia_t{tohum}_..."""
    on = "a4ia" if tohum == 0 else f"a4ia_t{tohum}"
    return f"{on}_n0" if n == 0 else f"{on}_n{n}_{kroki}"


def tohumlar():
    """RAPOR_A4 §12 Deney 4: ayarlar aynı, tohum 1–3; yalnız n = 5 (6 tur) ve denetim."""
    for t in TOHUMLAR:
        tur(model_adi(t, 0), [], list(GELISTIRME), t)
        for k in GELISTIRME:
            tur(model_adi(t, 5, k), [x for x in GELISTIRME if x != k], [k], t)


def egri():
    A = ayar_oku()
    for n in A["egri_n"]:
        for k in GELISTIRME:
            tur(f"a4ia_n{n}_{k}", egri_secimi(k, GELISTIRME, n), [k])


def sentetik():
    """seviye_gercekci test (300 plan), Aşama 2 hattı; v4'ün aynı ölçümüyle yan yana (a4_olc_unet24_v4.json)."""
    import subprocess
    import sys
    for ad in ["a4ia_n0"] + [f"a4ia_n5_{k}" for k in GELISTIRME]:
        f = KOK / "sonuclar" / f"a4_olc_{ad}.json"
        if f.exists() and "gercekci:test" in json.loads(f.read_text(encoding="utf-8")):
            continue
        for komut in (["tahmin", "--secili"], ["olc", "--surec", "4"]):   # 8 süreç RAM'e sığmadı (2026-12-11)
            subprocess.run([sys.executable, "-m", "deneyler.asama1_seg.a4.calistir", komut[0], "--model", ad,
                            "--seviye", "gercekci", "--kume", "test", *komut[1:]], check=True, cwd=REPO)


def _f(x):
    return "—" if x is None else f"{x:.3f}".replace(".", ",")


def tablolar() -> str:
    """Rapor tabloları: kroki kroki F1 (v4, denetim n0, n1, n3, n5) ve sentetik gerileme."""
    S = _sonuc_oku()["olcum"]
    G = json.loads((KOK / "sonuclar" / "a4_gelistirme_olc.json").read_text(encoding="utf-8"))["sonuc"]
    L = []
    for hm in ("kroki_h", "sabit_h"):
        v4 = {k: G[f"{hm}:kesikli_dahil"]["v4"][k]["duvar"]["f1"] for k in GELISTIRME}
        sut = {"v4": v4, "n0": {k: S.get(f"a4ia_n0:{k}", {}).get(hm, {}).get("duvar", {}).get("f1") for k in GELISTIRME}}
        for n in (1, 3, 5):
            sut[f"n{n}"] = {k: S.get(f"a4ia_n{n}_{k}:{k}", {}).get(hm, {}).get("duvar", {}).get("f1")
                           for k in GELISTIRME}
        L += [f"#### {hm}", "", "| Kroki | v4 | denetim (n=0) | n=1 | n=3 | n=5 | n=5 − v4 | n=5 − denetim |",
              "|---|---|---|---|---|---|---|---|"]
        for k in GELISTIRME:
            a, d, b = sut["v4"][k], sut["n0"][k], sut["n5"][k]
            L.append(f"| {k} | " + " | ".join(_f(sut[c][k]) for c in ("v4", "n0", "n1", "n3", "n5")) +
                     f" | {'—' if b is None else f'{b - a:+.3f}'} | {'—' if None in (b, d) else f'{b - d:+.3f}'} |")
        ort = {c: (float(np.mean(list(v.values()))) if None not in v.values() else None) for c, v in sut.items()}
        L.append("| **Ortalama** | " + " | ".join(_f(ort[c]) for c in ("v4", "n0", "n1", "n3", "n5")) + " | | |")
        for c in ("n0", "n1", "n3", "n5"):
            if None in sut[c].values():
                continue
            fark = [sut[c][k] - v4[k] for k in GELISTIRME]
            L.append(f"- {c} − v4: iyileşen {sum(f > 0.0005 for f in fark)}, kötüleşen {sum(f < -0.0005 for f in fark)}, "
                     f"ortalama {np.mean(fark):+.3f}, birini dışarıda bırak "
                     f"{min((sum(fark) - f) / 5 for f in fark):+.3f} … {max((sum(fark) - f) / 5 for f in fark):+.3f}")
        L.append("")
    L += ["#### Sentetik gerçekçi test (300 plan, ana duvar F1 ortalaması)", "", "| Model | F1 ort. | Fark (v4) |",
          "|---|---|---|"]
    v4s = json.loads((KOK / "sonuclar" / "a4_olc_unet24_v4.json").read_text(encoding="utf-8"))["gercekci:test"]
    L.append(f"| v4 | {_f(v4s['duvar']['f1_ort'])} | — |")
    for ad in ["a4ia_n0"] + [f"a4ia_n5_{k}" for k in GELISTIRME]:
        f = KOK / "sonuclar" / f"a4_olc_{ad}.json"
        if f.exists():
            x = json.loads(f.read_text(encoding="utf-8")).get("gercekci:test")
            if x:
                L.append(f"| {ad} | {_f(x['duvar']['f1_ort'])} | {x['duvar']['f1_ort'] - v4s['duvar']['f1_ort']:+.3f} |")
    return "\n".join(L)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("is_", choices=["ana", "egri", "sentetik", "tablo", "tohumlar"])
    g = a.parse_args()
    if g.is_ == "tablo":
        print(tablolar())
    else:
        {"ana": ana, "egri": egri, "sentetik": sentetik, "tohumlar": tohumlar}[g.is_]()
