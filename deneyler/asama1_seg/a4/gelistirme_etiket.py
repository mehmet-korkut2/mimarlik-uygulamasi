"""Geliştirme seti (i01, i02, i06–i09) için duvar etiketi: taslak → inceleme → kontrol görseli → sabit etiket.

Doğru cevap yoktu; bu betik insan onaylı bir etiket hazırlar (kullanıcı kararı, 2026-12-10):
1. `tahmin`: v4 ve v6 (2 kanal) olasılıkları, Aşama 2 ayarıyla, uzun kenar 2048 → `dataset/a4_gelistirme/` (git dışı).
2. `taslak`: iki modelin bulduğu parçalar aynı çizgideyse birleşir (`grupla`). İki model de duvarın ≥ %60'ını
   bulduysa ve v6'nın ölçü kanalı o çizgiyi < %50 kaplıyorsa "emin", değilse "emin_degil". v6 ölçü kanalının
   duvarla çakışmayan çizgileri ölçü çizgisi taslağıdır (3. adımdaki "ölçü kaynaklı sahte duvar" sayımı için).
3. `kontrol`: Claude'un gözle incelemesi (`gelistirme_etiket/inceleme/<k>.json`: sil, olcuye, emin, emin_degil,
   ekle, olcu_sil, olcu_ekle, duvara) uygulanır, numaralanır → `kontrol/<k>.json` + numaralı kontrol görseli
   (`gorseller/a4/gelistirme_etiket/`, git dışı). Kullanıcı numaralarla cevaplar.
4. `sabitle`: kullanıcının cevapları (`cevap/<k>.json`, aynı anahtarlar, kontrol numaralarıyla) →
   `gelistirme_etiket_v1/<k>.json` (yalnız koordinat; görsel yok).

Koordinatlar uzun kenarı 2048'e getirilmiş görüntüde; h = 0,0138 · 2048 (gelistirme.py ile aynı). Etiket biçimi
sentetik etiketle aynı alanları kullanır (`duvarlar`, `olcu_cizgileri`, `boyut`, `h`), ölçüm kodu değişmez.
Test krokileri (01–07, i03–i05) ve m01 açılamaz (`gelistirme_tahmin.GELISTIRME` izin listesi).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.gelistirme_etiket tahmin|taslak|kontrol|sabitle
"""

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ACI = 6.0             # derece: aynı çizgi sayılma
DIK_H = 0.6           # h: dik uzaklık
BOSLUK_H = 1.0        # h: aynı çizgide birleşen boşluk (kapı boşluğu bundan uzun)
KAPSAM_EMIN = 0.6
OLCU_KAPSAM = 0.5

KOK = Path(__file__).resolve().parents[1]
REPO = KOK.parents[1]
ETIKET = KOK / "gelistirme_etiket"
GORSEL = KOK / "gorseller" / "a4" / "gelistirme_etiket"
ONBELLEK = REPO / "dataset" / "a4_gelistirme"
UZUN = 2048
H_ORAN = 0.0138
MODELLER = ("unet24_v4", "unet24_v6")


def _aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def _af(x, y):
    d = abs(x - y) % 180
    return min(d, 180 - d)


def _ayni_cizgi(p, q, h):
    """p, q parçaları (a, b) aynı çizgide mi ve aradaki boşluk ≤ BOSLUK_H·h mi."""
    if _af(_aci(*p), _aci(*q)) > ACI:
        return False
    uz, kis = (p, q) if math.dist(*p) >= math.dist(*q) else (q, p)
    a, b = np.asarray(uz[0], float), np.asarray(uz[1], float)
    L = np.linalg.norm(b - a)
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    t = [float(np.dot(np.asarray(r, float) - a, u)) for r in kis]
    d = [abs(float(np.dot(np.asarray(r, float) - a, n))) for r in kis]
    if max(d) > DIK_H * h:
        return False
    bosluk = max(min(t) - L, -max(t), 0.0)
    return bosluk <= BOSLUK_H * h


def _birlesim(araliklar):
    out = []
    for s, e in sorted(araliklar):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


def _cizgi(parcalar):
    """Parça grubu → (merkez, birim yön, tmin, tmax)."""
    en_uzun = max(parcalar, key=lambda p: math.dist(p["a"], p["b"]))
    a, b = np.asarray(en_uzun["a"], float), np.asarray(en_uzun["b"], float)
    u = (b - a) / np.linalg.norm(b - a)
    if abs(u[0]) >= abs(u[1]):
        u = u if u[0] >= 0 else -u
    else:
        u = u if u[1] >= 0 else -u
    agirlik = np.array([math.dist(p["a"], p["b"]) for p in parcalar])
    orta = np.array([(np.asarray(p["a"], float) + np.asarray(p["b"], float)) / 2 for p in parcalar])
    c = (orta * agirlik[:, None]).sum(0) / agirlik.sum()
    t = [float(np.dot(np.asarray(r, float) - c, u)) for p in parcalar for r in (p["a"], p["b"])]
    return c, u, min(t), max(t)


def _kapsam(c, u, t0, t1, parcalar, h):
    """[t0, t1] çizgisinin, bu çizgide yatan parçalarca kaplanan oranı."""
    L = t1 - t0
    if L <= 0:
        return 0.0
    ref = (tuple(c + u * t0), tuple(c + u * t1))
    ar = []
    for p in parcalar:
        q = (p["a"], p["b"]) if isinstance(p, dict) else p
        if not _ayni_cizgi(ref, q, h):
            continue
        ts = sorted(float(np.dot(np.asarray(r, float) - c, u)) for r in q)
        s, e = max(ts[0], t0), min(ts[1], t1)
        if e > s:
            ar.append((s, e))
    return sum(e - s for s, e in _birlesim(ar)) / L


def grupla(parcalar: list[dict], h: float) -> list[dict]:
    """Parçalar ({a, b, kaynak}) → aynı çizgideki parçalar birleşmiş gruplar {a, b, kapsam: {kaynak: oran}}."""
    n = len(parcalar)
    ust = list(range(n))

    def kok(i):
        while ust[i] != i:
            ust[i] = ust[ust[i]]
            i = ust[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            if _ayni_cizgi((parcalar[i]["a"], parcalar[i]["b"]), (parcalar[j]["a"], parcalar[j]["b"]), h):
                ust[kok(i)] = kok(j)
    gruplar = {}
    for i in range(n):
        gruplar.setdefault(kok(i), []).append(parcalar[i])
    out = []
    for ps in gruplar.values():
        c, u, t0, t1 = _cizgi(ps)
        L = t1 - t0
        kapsam = {}
        for k in sorted({p["kaynak"] for p in ps}):
            ar = [sorted(float(np.dot(np.asarray(r, float) - c, u)) for r in (p["a"], p["b"]))
                  for p in ps if p["kaynak"] == k]
            kapsam[k] = round(sum(e - s for s, e in _birlesim(ar)) / L, 3) if L > 0 else 0.0
        out.append({"a": tuple(float(x) for x in c + u * t0), "b": tuple(float(x) for x in c + u * t1),
                    "kapsam": kapsam})
    return out


def taslak_olustur(v4: list, v6: list, o6: list, h: float) -> dict:
    """v4, v6 duvar parçaları ve v6 ölçü parçaları [(a, b)] → {duvarlar: [{id, a, b, durum, kapsam}],
    olcu_cizgileri: [{id, a, b}]}."""
    ps = [{"a": a, "b": b, "kaynak": "v4"} for a, b in v4] + [{"a": a, "b": b, "kaynak": "v6"} for a, b in v6]
    duvarlar = []
    for g in grupla(ps, h):
        c, u = np.asarray(g["a"], float), None
        L = math.dist(g["a"], g["b"])
        u = (np.asarray(g["b"], float) - c) / L
        ko = _kapsam(c, u, 0.0, L, o6, h)
        k4, k6 = g["kapsam"].get("v4", 0.0), g["kapsam"].get("v6", 0.0)
        durum = "emin" if k4 >= KAPSAM_EMIN and k6 >= KAPSAM_EMIN and ko < OLCU_KAPSAM else "emin_degil"
        duvarlar.append({"a": g["a"], "b": g["b"], "durum": durum,
                         "kapsam": {"v4": k4, "v6": k6, "v6_olcu": round(ko, 3)}})
    olcu = []
    for g in grupla([{"a": a, "b": b, "kaynak": "o6"} for a, b in o6], h):
        c = np.asarray(g["a"], float)
        L = math.dist(g["a"], g["b"])
        if L < 2 * h:
            continue
        u = (np.asarray(g["b"], float) - c) / L
        if _kapsam(c, u, 0.0, L, ps, h) >= OLCU_KAPSAM:
            continue
        olcu.append({"a": g["a"], "b": g["b"]})
    for i, w in enumerate(duvarlar):
        w["id"] = f"t{i + 1}"
    for i, o in enumerate(olcu):
        o["id"] = f"o{i + 1}"
    return {"duvarlar": duvarlar, "olcu_cizgileri": olcu}


def _t(p):
    return tuple(float(x) for x in p)


UZERINDE_H = 1.5      # h: eklenen duvarın üstünde sayılan taslak çizgisi (iki uç da bu uzaklıkta)
UZERINDE_ACI = 10.0


def _nokta_parca(p, a, b):
    a, b, p = np.asarray(a, float), np.asarray(b, float), np.asarray(p, float)
    d = b - a
    t = 0.0 if not d.any() else float(np.clip(np.dot(p - a, d) / np.dot(d, d), 0, 1))
    return float(np.linalg.norm(p - (a + t * d)))


def _uzerinde(p, w, h):
    return _af(_aci(p["a"], p["b"]), _aci(w["a"], w["b"])) <= UZERINDE_ACI and \
        max(_nokta_parca(r, w["a"], w["b"]) for r in (p["a"], p["b"])) <= UZERINDE_H * h


def inceleme_uygula(taslak: dict, inc: dict) -> dict:
    """Taslağa inceleme/cevap uygula. Anahtarlar: sil, olcuye (duvar → ölçü), emin, emin_degil, ekle [{a, b,
    durum?, not?}], olcu_sil, duvara (ölçü → duvar, emin_degil), olcu_ekle [{a, b, tur?}], not {id: metin},
    kalan ("olcu" | "sil": adı geçmeyen taslak duvarları ölçüye taşınır ya da silinir). Eklenen bir duvarın
    üstündeki taslak çizgileri (adı geçmiyorsa) düşer (`dusurme`: false ile kapatılır). Kullanıcı cevabı için:
    yoksay (duvar → yok sayılan bölge), olcu_yoksay (ölçü → yok sayılan bölge), yoksay_ekle [{a, b}], cerceveye
    (duvar → `cerceve_cizgileri`, tür `cerceve_turu`, varsayılan "teras_siniri"), ekle içinde isaret (ör.
    "kesikli_cizim"). Bilinmeyen kimlik → KeyError."""
    W = {w["id"]: w for w in taslak["duvarlar"]}
    O = {o["id"]: o for o in taslak["olcu_cizgileri"]}
    for k in ("sil", "olcuye", "emin", "emin_degil", "yoksay", "cerceveye"):
        for i in inc.get(k, []):
            if i not in W:
                raise KeyError(f"{k}: {i}")
    for k in ("olcu_sil", "duvara", "olcu_yoksay"):
        for i in inc.get(k, []):
            if i not in O:
                raise KeyError(f"{k}: {i}")
    for i in inc.get("not", {}):
        if i not in W:
            raise KeyError(f"not: {i}")
    h = float(taslak.get("h", 0.0))
    eklenen = [{"a": _t(e["a"]), "b": _t(e["b"]), "durum": e.get("durum", "emin"),
                **({"not": e["not"]} if "not" in e else {}), **({"isaret": e["isaret"]} if "isaret" in e else {})}
               for e in inc.get("ekle", [])]
    anilan = {i for k in ("sil", "olcuye", "emin", "emin_degil", "yoksay", "cerceveye") for i in inc.get(k, [])}
    dusur = eklenen if inc.get("dusurme", True) else []
    yoksay = [dict(taslak.get("yoksay", [])[j]) for j in range(len(taslak.get("yoksay", [])))]
    yoksay += [{"a": _t(W[i]["a"]), "b": _t(W[i]["b"]), "kaynak": "duvar"} for i in inc.get("yoksay", [])]
    yoksay += [{"a": _t(O[i]["a"]), "b": _t(O[i]["b"]), "kaynak": "olcu"} for i in inc.get("olcu_yoksay", [])]
    yoksay += [{"a": _t(e["a"]), "b": _t(e["b"]), "kaynak": "ek"} for e in inc.get("yoksay_ekle", [])]
    cerceve = list(taslak.get("cerceve_cizgileri", []))
    cerceve += [{"a": _t(W[i]["a"]), "b": _t(W[i]["b"]), "tur": inc.get("cerceve_turu", "teras_siniri")}
                for i in inc.get("cerceveye", [])]
    kalan = inc.get("kalan")
    olcuye = list(inc.get("olcuye", []))
    duvarlar = []
    for w in taslak["duvarlar"]:
        i = w["id"]
        if i in inc.get("sil", []) or i in inc.get("olcuye", []) or i in inc.get("yoksay", []) \
                or i in inc.get("cerceveye", []):
            continue
        if i not in anilan and any(_uzerinde(w, e, h) for e in dusur):
            continue
        if i not in anilan and kalan == "olcu":
            olcuye.append(i)
            continue
        if i not in anilan and kalan == "sil":
            continue
        d = dict(w, a=_t(w["a"]), b=_t(w["b"]))
        if i in inc.get("emin", []):
            d["durum"] = "emin"
        if i in inc.get("emin_degil", []):
            d["durum"] = "emin_degil"
        if i in inc.get("not", {}):
            d["not"] = inc["not"][i]
        duvarlar.append(d)
    for o in taslak["olcu_cizgileri"]:
        if o["id"] in inc.get("duvara", []):
            duvarlar.append({"a": _t(o["a"]), "b": _t(o["b"]), "durum": "emin_degil"})
    duvarlar += eklenen
    cik_o = set(inc.get("olcu_sil", [])) | set(inc.get("duvara", [])) | set(inc.get("olcu_yoksay", []))
    olcu = [dict(o, a=_t(o["a"]), b=_t(o["b"]), tur=o.get("tur", "olcu")) for o in taslak["olcu_cizgileri"]
            if o["id"] not in cik_o and not any(_uzerinde(o, e, h) for e in dusur)]
    olcu += [{"a": _t(W[i]["a"]), "b": _t(W[i]["b"]), "tur": "olcu",
              **({"ilk_durum": W[i]["ilk_durum"]} if "ilk_durum" in W[i] else {})} for i in olcuye]
    olcu += [{"a": _t(e["a"]), "b": _t(e["b"]), "tur": e.get("tur", "olcu")} for e in inc.get("olcu_ekle", [])]
    out = dict(taslak, duvarlar=duvarlar, olcu_cizgileri=olcu)
    if yoksay:
        out["yoksay"] = yoksay
    if cerceve:
        out["cerceve_cizgileri"] = cerceve
    return out


def ilk_durum_isle(e: dict) -> dict:
    """Kontrol aşamasındaki durumu (emin / emin_degil) `ilk_durum` olarak sakla: "gerçekten belirsiz" sayımı için."""
    return dict(e, duvarlar=[dict(w, ilk_durum=w["durum"]) for w in e["duvarlar"]])


def _harf(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _sira(w, h):
    my, mx = (w["a"][1] + w["b"][1]) / 2, (w["a"][0] + w["b"][0]) / 2
    return (round(my / (3 * h)), mx)


def numarala(e: dict, h: float) -> dict:
    """Duvarlar 1, 2, … ; ölçü çizgileri A, B, … (yukarıdan aşağı, aynı satırda soldan sağa)."""
    d = sorted(e["duvarlar"], key=lambda w: _sira(w, h))
    o = sorted(e["olcu_cizgileri"], key=lambda w: _sira(w, h))
    return dict(e, duvarlar=[dict(w, id=str(i + 1)) for i, w in enumerate(d)],
                olcu_cizgileri=[dict(w, id=_harf(i)) for i, w in enumerate(o)])


# ---------------------------------------------------------------- görüntü ve model (yalnız CLI)

RENK = {"emin": (40, 160, 0), "emin_degil": (0, 120, 255)}       # BGR: yeşil, turuncu
OLCU_RENK = (200, 90, 20)                                         # mavi


def _etiket_yaz(img, metin, p, renk, olcek):
    f = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), _ = cv2.getTextSize(metin, f, olcek, 2)
    x, y = int(p[0] - tw / 2), int(p[1] + th / 2)
    cv2.rectangle(img, (x - 4, y - th - 5), (x + tw + 4, y + 5), (255, 255, 255), -1)
    cv2.rectangle(img, (x - 4, y - th - 5), (x + tw + 4, y + 5), renk, 2)
    cv2.putText(img, metin, (x, y), f, olcek, renk, 2, cv2.LINE_AA)


def kontrol_ciz(g, e: dict, h: float):
    gri = cv2.cvtColor(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    img = (gri * 0.55 + 115).clip(0, 255).astype(np.uint8)
    yazilar = []
    for y in e.get("yoksay", []):                           # yok sayılan bölge: gri, kalın
        cv2.line(img, tuple(int(round(v)) for v in y["a"]), tuple(int(round(v)) for v in y["b"]), (150, 150, 150),
                 14, cv2.LINE_AA)
    for c in e.get("cerceve_cizgileri", []):                # teras sınırı vb.: mor
        cv2.line(img, tuple(int(round(v)) for v in c["a"]), tuple(int(round(v)) for v in c["b"]), (160, 40, 160),
                 4, cv2.LINE_AA)
    for o in e["olcu_cizgileri"]:
        a, b = tuple(int(round(v)) for v in o["a"]), tuple(int(round(v)) for v in o["b"])
        cv2.line(img, a, b, OLCU_RENK, 3, cv2.LINE_AA)
        yazilar.append((o, OLCU_RENK, 0.6))
    for w in e["duvarlar"]:
        a, b = tuple(int(round(v)) for v in w["a"]), tuple(int(round(v)) for v in w["b"])
        renk = (200, 200, 0) if w.get("isaret") == "kesikli_cizim" else RENK[w["durum"]]
        cv2.line(img, a, b, renk, 6, cv2.LINE_AA)
        for q in (a, b):
            cv2.circle(img, q, 6, (0, 0, 0), -1, cv2.LINE_AA)
        yazilar.append((w, RENK[w["durum"]], 0.75))
    for w, renk, olcek in yazilar:                          # yazılar en üstte, çizginin tam ortasında
        a, b = np.asarray(w["a"], float), np.asarray(w["b"], float)
        _etiket_yaz(img, w["id"], (a + b) / 2, renk, olcek)
    return img


def _goruntu(f):
    g = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_COLOR)
    k = UZUN / max(g.shape[:2])
    return cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)),
                      interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def _dosyalar():
    from deneyler.asama1_seg.gelistirme_tahmin import gelistirme_dosyalari
    return {f.name[:3]: f for f in gelistirme_dosyalari()}


def tahmin():
    import torch
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cok_olcek import birlestir_, olcekli
    from deneyler.asama1_seg.egit import yukle_model
    ayar = ayar_oku()
    ONBELLEK.mkdir(parents=True, exist_ok=True)
    for ad in MODELLER:
        m, _ = yukle_model(ad)
        iki = m.son.out_channels == 2
        for k, f in _dosyalar().items():
            g = _goruntu(f)
            with torch.no_grad():
                p_d = birlestir_([olcekli(m, g, u) for u in ayar["uzunlar"]], ayar["birlestir"])
                ek = {}
                if iki:
                    ek["p_o"] = birlestir_([olcekli(m, g, u, kanal=1) for u in ayar["uzunlar"]],
                                           ayar["birlestir"]).astype(np.float16)
            np.savez_compressed(ONBELLEK / f"{k}_{ad}.npz", p_d=p_d.astype(np.float16), **ek)
            print(ad, k, flush=True)


def olasilik(k: str, ad: str) -> dict:
    z = np.load(ONBELLEK / f"{k}_{ad}.npz")
    return {n: z[n].astype(np.float32) for n in z.files}


def parcalar_(p: np.ndarray, h: float, ayar: dict) -> list:
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    return [(tuple(w.a), tuple(w.b)) for w in maske_iskelet(maske_temizle(p, h, ayar), h, ayar).duvarlar]


def _yaz(yol: Path, veri: dict):
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")


def taslak():
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    ayar = ayar_oku()
    h = H_ORAN * UZUN
    for k, f in _dosyalar().items():
        g = _goruntu(f)
        a4, a6 = olasilik(k, "unet24_v4"), olasilik(k, "unet24_v6")
        t = taslak_olustur(parcalar_(a4["p_d"], h, ayar), parcalar_(a6["p_d"], h, ayar),
                           parcalar_(a6["p_o"], h, ayar), h)
        t = {"kroki": k, "boyut": [g.shape[1], g.shape[0]], "h": h, "uzun": UZUN, **t}
        _yaz(ETIKET / "taslak" / f"{k}.json", t)
        (GORSEL / "taslak").mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(GORSEL / "taslak" / f"{k}.jpg"), kontrol_ciz(g, t, h), [cv2.IMWRITE_JPEG_QUALITY, 88])
        n = sum(w["durum"] == "emin" for w in t["duvarlar"])
        print(k, len(t["duvarlar"]), "duvar (emin", n, ")", len(t["olcu_cizgileri"]), "ölçü", flush=True)


def kontrol():
    for k, f in _dosyalar().items():
        t = json.loads((ETIKET / "taslak" / f"{k}.json").read_text(encoding="utf-8"))
        inc_yol = ETIKET / "inceleme" / f"{k}.json"
        inc = json.loads(inc_yol.read_text(encoding="utf-8")) if inc_yol.exists() else {}
        e = numarala(inceleme_uygula(t, inc), t["h"])
        _yaz(ETIKET / "kontrol" / f"{k}.json", e)
        (GORSEL / "kontrol").mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(GORSEL / "kontrol" / f"{k}.jpg"), kontrol_ciz(_goruntu(f), e, t["h"]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        n = sum(w["durum"] == "emin" for w in e["duvarlar"])
        print(k, len(e["duvarlar"]), "duvar (emin", n, ")", len(e["olcu_cizgileri"]), "ölçü", flush=True)


def sabitle():
    for k in _dosyalar():
        e = json.loads((ETIKET / "kontrol" / f"{k}.json").read_text(encoding="utf-8"))
        cevap = json.loads((ETIKET / "cevap" / f"{k}.json").read_text(encoding="utf-8"))
        s = numarala(inceleme_uygula(ilk_durum_isle(e), cevap), e["h"])
        s["surum"] = "gelistirme_etiket_v1"
        _yaz(KOK / "gelistirme_etiket_v1" / f"{k}.json", s)
        print(k, len(s["duvarlar"]), "duvar", len(s["olcu_cizgileri"]), "ölçü", flush=True)


def v1_gorsel():
    """Sabit etiketin görseli (git dışı): yeşil duvar, camgöbeği kesikli çizilmiş duvar, mavi ölçü, mor teras
    sınırı, gri yok sayılan bölge."""
    (GORSEL / "v1").mkdir(parents=True, exist_ok=True)
    for k, f in _dosyalar().items():
        e = json.loads((KOK / "gelistirme_etiket_v1" / f"{k}.json").read_text(encoding="utf-8"))
        cv2.imwrite(str(GORSEL / "v1" / f"{k}.jpg"), kontrol_ciz(_goruntu(f), e, e["h"]),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__":
    {"tahmin": tahmin, "taslak": taslak, "kontrol": kontrol, "sabitle": sabitle, "v1_gorsel": v1_gorsel}[sys.argv[1]]()
