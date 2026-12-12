"""Saha krokisi etiketleme düzeni (RAPOR_A4 §17; kullanıcı kararı 2026-12-11).

İç mimar / mimardan gelen gerçek (izinli, belgeli) saha krokileri için insan onaylı duvar etiketi. Her şey
`dataset/saha/` altında, git dışı (gizlilik hook'u da engeller). Dosyalar k01, k02, … diye adlandırılır; kaynak
dosya adı hiçbir yere yazılmaz, fotoğrafın EXIF'i yeniden kodlamayla silinir. Test krokileri (01–07, i03–i05) ve m01
(`ornekler/` altı) reddedilir.

Akış (i01–i09'daki `gelistirme_etiket` düzeniyle aynı mantık):
Yeni fotoğraflar git dışı giriş klasörüne konur: `dataset/gelen/` (`ornekler/` altındakiler reddedilir). İnternet
krokisinde `--kaynak <bağlantı>` (yalnız http/https; telif takibi için). JPG/PNG okunur; HEIC (telefon) önce JPG'ye.

1. `ekle <foto> --cizen ic_mimar|mimar|diger [--kaynak <url>] [--cad <dxf|dwg>] [--katman DUVAR ...]`
   kopyala → v4 olasılığı (Aşama 2 ayarı) → **v4 + birleştirme** (A5 adayı, `birlestirme.json`) ile taslak.
   AutoCAD çizimi verilirse taslak ondan: kroki ölçekli olmadığı için çizim önce fotoğrafa afin hizalanır
   (`hizala`), sonra her duvar mürekkepteki karşılığına kaydırılır (`cad_taslak`); karşılığı olan "emin", olmayan
   "emin değil". Sonra numaralı kontrol görseli ve kontrol listesi.
2. (isteğe bağlı) Claude görsele bakıp `inceleme/<kod>.json` yazar → `kontrol <kod>` görseli ve listeyi yeniler.
3. `cevap <kod> "sil 3 5; ölçü 7; duvar B; üslup çift"` → kısa cevap işlenir, etiket sabitlenir
   (`etiket/<kod>.json`: duvarlar, ölçü çizgileri, yok sayılan, çizen, üslup, duvar başına kalınlık, kroki h).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.saha_etiket ekle <foto> --cizen mimar
    ... saha_etiket kontrol k01
    ... saha_etiket cevap k01 "sil 3 5; ölçü 7; üslup tek"
    ... saha_etiket liste
"""

import argparse
import datetime
import hashlib
import json
import math
import re
from pathlib import Path

import cv2
import numpy as np

KOK = Path(__file__).resolve().parents[1]
REPO = KOK.parents[1]
SAHA = REPO / "dataset" / "saha"
CIZENLER = ("ic_mimar", "mimar", "diger")
UZUN = 2048
H_ORAN = 0.0138
EMIN_P = 0.85           # taslak: parça boyunca ortalama olasılık ≥ bu ve boy ≥ 2 h → "emin"
EMIN_BOY_H = 2.0
DESTEK_EMIN = 0.6       # CAD duvarı: mürekkep (taslak) desteği ≥ bu → "emin"
DESTEK_KAYDIR = 0.3     # bu desteğin altında kaydırma yapılmaz (izdüşüm yerinde kalır)
KAYDIR_H = 3.0
YAKIN_H = 0.75
ARTAN_H = 1.5
ACI = 10.0

# ---------------------------------------------------------------- kayıt


def yeni_kod(mevcut) -> str:
    n = max([int(k[1:]) for k in mevcut if re.fullmatch(r"k\d+", k)] or [0])
    return f"k{n + 1:02d}"


def kayit_ekle(kayit: dict, kod: str, cizen: str, cad: bool, ozet: str, kaynak: str | None = None) -> dict:
    """Kaynak dosya adı TUTULMAZ (kişisel bilgi olabilir); yalnız içerik özeti (yineleme denetimi için).
    kaynak: internet krokisinin bağlantısı (yalnız http/https)."""
    if cizen not in CIZENLER:
        raise ValueError(f"çizen {CIZENLER} olmalı: {cizen}")
    if kaynak is not None and not re.match(r"https?://", kaynak):
        raise ValueError("kaynak yalnız bağlantı (http/https) olabilir, dosya adı değil")
    k = {"cizen": cizen, "cad": bool(cad), "ozet": ozet, "tarih": datetime.date.today().isoformat()}
    return {**kayit, kod: {**k, **({"kaynak": kaynak} if kaynak else {})}}


def yasak_yol(yol) -> bool:
    """Test krokileri ve m01 `ornekler/` altında: bu betik onları açmaz."""
    return "ornekler" in Path(str(yol).replace("\\", "/")).parts


# ---------------------------------------------------------------- kısa cevap

_TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
_ANAHTAR = {"sil": "sil", "olcu": "olcuye", "duvar": "duvara", "emin": "emin", "emin degil": "emin_degil",
            "belirsiz": "emin_degil", "yoksay": "yoksay", "bilmiyorum": "yoksay", "teras": "cerceveye",
            "cerceve": "cerceveye"}
_HARF = {"sil": "olcu_sil", "yoksay": "olcu_yoksay", "duvara": "duvara"}


def cevap_ayristir(metin: str) -> dict:
    """Kısa cevap → `gelistirme_etiket.inceleme_uygula` anahtarları. Ayraç ';' ya da satır. Sayı = duvar, harf =
    ölçü çizgisi. Komutlar: sil, ölçü (duvar → ölçü), duvar (ölçü → duvar), emin, emin değil / belirsiz,
    yoksay / bilmiyorum, teras / çerçeve, üslup tek|çift, kalan sil|ölçü, tamam."""
    out: dict = {}
    for parca in re.split(r"[;\n]+", metin):
        p = " ".join(parca.translate(_TR).lower().replace(",", " ").split())
        if not p or p == "tamam":
            continue
        m = re.fullmatch(r"(uslup|kalan)\s+(\w+)", p)
        if m:
            deg = m.group(2)
            if (m.group(1), deg) not in {("uslup", "tek"), ("uslup", "cift"), ("kalan", "sil"), ("kalan", "olcu")}:
                raise ValueError(f"anlaşılmadı: {parca}")
            out[m.group(1)] = deg
            continue
        komut = next((k for k in sorted(_ANAHTAR, key=len, reverse=True) if p == k or p.startswith(k + " ")), None)
        if komut is None:
            raise ValueError(f"anlaşılmadı: {parca}")
        for i in p[len(komut):].split():
            harf = i.isalpha()
            hedef = _ANAHTAR[komut]
            if harf:
                if komut not in _HARF and hedef != "duvara":
                    raise ValueError(f"'{komut}' ölçü çizgisine (harf) uygulanmaz: {parca}")
                hedef = _HARF.get(komut, hedef)
                i = i.upper()
            elif hedef == "duvara":
                raise ValueError(f"'duvar' yalnız ölçü çizgisine (harf) uygulanır: {parca}")
            out.setdefault(hedef, []).append(i)
    return out


# ---------------------------------------------------------------- AutoCAD

_BIRIM = {1: "inch", 2: "feet", 4: "mm", 5: "cm", 6: "m"}


def cad_duvarlari(yol, katmanlar=None) -> tuple[list, str]:
    """DXF (DWG ise önce ODA ile DXF'e) → duvar parçaları [((x, y), (x, y))] (çizim birimi) ve birim adı.
    Katman verilmezse adında DUVAR / WALL geçen katmanlar; hiçbiri yoksa bütün çizgiler."""
    import ezdxf
    yol = Path(yol)
    if yol.suffix.lower() == ".dwg":
        from ezdxf.addons import odafc
        from mimarlik.dwg import kurulu_mu
        if not kurulu_mu():
            raise RuntimeError("DWG için ODA File Converter gerekli (ya da DXF verin)")
        d = odafc.readfile(str(yol))
    else:
        d = ezdxf.readfile(str(yol))
    msp = d.modelspace()
    adlar = {e.dxf.layer for e in msp}
    if katmanlar:
        sec = {k.upper() for k in katmanlar}
    else:
        sec = {a.upper() for a in adlar if "DUVAR" in a.upper() or "WALL" in a.upper()} or {a.upper() for a in adlar}
    out = []
    for e in msp:
        if e.dxf.layer.upper() not in sec:
            continue
        if e.dxftype() == "LINE":
            out.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)))
        elif e.dxftype() in ("LWPOLYLINE", "POLYLINE"):
            ps = [(p[0], p[1]) for p in (e.get_points("xy") if e.dxftype() == "LWPOLYLINE" else
                                          [(v.dxf.location.x, v.dxf.location.y) for v in e.vertices])]
            kapali = e.closed if e.dxftype() == "LWPOLYLINE" else e.is_closed
            if kapali and len(ps) > 2:
                ps.append(ps[0])
            out += [(ps[i], ps[i + 1]) for i in range(len(ps) - 1) if math.dist(ps[i], ps[i + 1]) > 0]
    return out, _BIRIM.get(int(d.header.get("$INSUNITS", 0)), "bilinmiyor")


def _ornekle(ws, adim):
    P = []
    for a, b in ws:
        n = max(2, int(math.dist(a, b) / adim) + 1)
        P.append(np.linspace(a, b, n))
    return np.vstack(P) if P else np.zeros((0, 2))


def _afin(P, Q):
    X = np.hstack([P, np.ones((len(P), 1))])
    A, *_ = np.linalg.lstsq(X, Q, rcond=None)
    return A.T                                                     # 2 × 3


def _uygula(A, P):
    return P @ A[:, :2].T + A[:, 2]


def hizala(cad: list, taslak: list, h: float, tekrar: int = 40) -> tuple[np.ndarray, float]:
    """CAD duvarlarını (y yukarı) fotoğraftaki taslak parçalarına (y aşağı) afin hizala. 8 yön (4 dönme × ayna)
    kapsayan kutuyla başlatılır, ICP ile iyileştirilir. Skor: iki yönlü yakınlık (CAD → taslak ve taslak → CAD,
    ≤ 1,5 h oranlarının çarpımı); en iyi yön seçilir. Döner: (A 2×3: CAD → piksel, skor)."""
    from scipy.spatial import cKDTree
    uc = np.array([q for s in cad for q in s], float)
    P0 = _ornekle(cad, max(1e-9, float(np.linalg.norm(uc.max(0) - uc.min(0))) / 400))
    Q = _ornekle(taslak, 2.0)
    agac = cKDTree(Q)
    q0, q1 = np.percentile(Q, 2, 0), np.percentile(Q, 98, 0)
    capraz = float(np.linalg.norm(q1 - q0))
    en = (None, -1.0)
    for ayna in (False, True):
        for k in range(4):
            t = math.pi / 2 * k
            R = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]) @ np.diag([-1 if ayna else 1, -1])
            Pr = P0 @ R.T
            p0, p1 = Pr.min(0), Pr.max(0)
            s = (q1 - q0) / np.maximum(p1 - p0, 1e-9)
            A = np.hstack([R * s[:, None], (q0 - p0 * s)[:, None]])
            for i in range(tekrar):
                X = _uygula(A, P0)
                d, j = agac.query(X)
                esik = max(ARTAN_H * h, 0.15 * capraz * (1 - i / tekrar))
                m = d < esik
                if m.sum() < 6:
                    break
                A = _afin(P0[m], Q[j[m]])
            X = _uygula(A, P0)
            d1, _ = agac.query(X)
            d2, _ = cKDTree(X).query(Q)
            skor = float(np.mean(d1 <= ARTAN_H * h) * np.mean(d2 <= ARTAN_H * h))
            if skor > en[1]:
                en = (A, skor)
    return en


def _aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def _af(x, y):
    d = abs(x - y) % 180
    return min(d, 180 - d)


def cad_taslak(izdusum: list, taslak: list, h: float) -> dict:
    """Fotoğrafa izdüşmüş CAD duvarları + model taslak parçaları → taslak etiket. Her CAD duvarı ±3 h içinde
    paralel kaydırılarak mürekkep (taslak parçası) desteği en yüksek yere oturtulur. Destek ≥ 0,6 → emin. CAD'de
    karşılığı olmayan taslak parçaları ölçü çizgisi adayı (kontrolde sorulur)."""
    from scipy.spatial import cKDTree
    duvarlar = []
    for i, (a, b) in enumerate(izdusum):
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = float(np.linalg.norm(b - a))
        if L <= 0:
            continue
        u = (b - a) / L
        n = np.array([-u[1], u[0]])
        ayni = [s for s in taslak if _af(_aci(*s), _aci(a, b)) <= ACI]
        en = (0.0, 0.0)
        if ayni:
            agac = cKDTree(_ornekle(ayni, 2.0))
            P = np.linspace(a, b, max(2, int(L / 4) + 1))
            for o in np.arange(-KAYDIR_H * h, KAYDIR_H * h + 1e-9, 0.25 * h):
                dd, _ = agac.query(P + o * n)
                dst = float(np.mean(dd <= YAKIN_H * h))
                if dst > en[0] + 1e-9 or (abs(dst - en[0]) <= 1e-9 and abs(o) < abs(en[1])):
                    en = (dst, float(o))
        dst, o = en
        if dst < DESTEK_KAYDIR:
            o = 0.0
        duvarlar.append({"a": tuple(map(float, a + o * n)), "b": tuple(map(float, b + o * n)),
                         "durum": "emin" if dst >= DESTEK_EMIN else "emin_degil",
                         "kaynak": "cad", "cad_sira": i, "destek": round(dst, 3)})
    olcu = []
    if duvarlar:
        ag = cKDTree(_ornekle([(w["a"], w["b"]) for w in duvarlar], 2.0))
        for s in taslak:
            dd, _ = ag.query(np.linspace(s[0], s[1], max(2, int(math.dist(*s) / 4) + 1)))
            if np.mean(dd <= ARTAN_H * h) < 0.5:
                olcu.append({"a": tuple(map(float, s[0])), "b": tuple(map(float, s[1]))})
    for i, w in enumerate(duvarlar):
        w["id"] = f"t{i + 1}"
    for i, o in enumerate(olcu):
        o["id"] = f"o{i + 1}"
    return {"duvarlar": duvarlar, "olcu_cizgileri": olcu}


# ---------------------------------------------------------------- kontrol listesi


def kontrol_listesi(kod: str, e: dict) -> str:
    ed = [w for w in e["duvarlar"] if w["durum"] == "emin_degil"]
    L = [f"# {kod} kontrol listesi", "",
         f"Görsel: `dataset/saha/gorsel/{kod}_kontrol.jpg`. Yeşil = emin duvar, turuncu = emin değil, mavi harf = "
         "ölçü çizgisi (ya da AutoCAD'de karşılığı olmayan çizgi).", "",
         f"Duvar: {len(e['duvarlar'])} (emin değil {len(ed)}); ölçü çizgisi: {len(e['olcu_cizgileri'])}.", "",
         "## Sorular", "",
         "1. Turuncu duvarlar gerçekten duvar mı? (" + (", ".join(w["id"] for w in ed) or "yok") + ")",
         "2. Yeşillerden duvar OLMAYAN var mı (ölçü çizgisi, teras sınırı, kâğıt kenarı)?",
         "3. Mavi harflilerden duvar olan var mı? (" + (", ".join(o["id"] for o in e["olcu_cizgileri"]) or "yok") + ")",
         "4. Eksik duvar var mı? (yerini tarif edin; Claude ekler)",
         "5. Krokinin üslubu: duvarlar tek çizgi mi, çift çizgi / taralı mı? (`üslup tek` / `üslup çift`)", "",
         "## Cevap biçimi (kısa)", "",
         "`sil 3 5; ölçü 7; duvar B; emin 4; belirsiz 9; bilmiyorum 12; teras 14; üslup tek` — sayı duvar, harf ölçü "
         "çizgisi; değişiklik yoksa `tamam`. Komut: "
         f'`python -m deneyler.asama1_seg.a4.saha_etiket cevap {kod} "..."`']
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- dosyalar ve model (yalnız CLI)


def _yol(*p) -> Path:
    return SAHA.joinpath(*p)


def _oku(yol: Path, var=None):
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else var


def _yaz(yol: Path, veri) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1) if not isinstance(veri, str) else veri,
                   encoding="utf-8")


def _goruntu(kod: str) -> np.ndarray:
    g = cv2.imdecode(np.fromfile(str(_yol("kroki", f"{kod}.jpg")), np.uint8), cv2.IMREAD_COLOR)
    k = UZUN / max(g.shape[:2])
    return cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)),
                      interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def _olasilik(kod: str, g: np.ndarray) -> np.ndarray:
    f = _yol("onbellek", f"{kod}_v4.npz")
    if f.exists():
        return np.load(f)["p_d"].astype(np.float32)
    import torch
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cok_olcek import birlestir_, olcekli
    from deneyler.asama1_seg.egit import yukle_model
    a = ayar_oku()
    m, _ = yukle_model("unet24_v4")
    with torch.no_grad():
        p = birlestir_([olcekli(m, g, u) for u in a["uzunlar"]], a["birlestir"])
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f, p_d=p.astype(np.float16))
    return p


def model_taslak(p: np.ndarray, h: float) -> list:
    """A5 adayı: v4 + birleştirme → [(a, b, ortalama olasılık)]."""
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, birlesik_iskelet
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    a = ayar_oku()
    isk = birlesik_iskelet(maske_temizle(p, h, a), h, a, ayar_oku_b())
    out = []
    for w in isk.duvarlar:
        P = np.linspace(w.a, w.b, max(2, int(math.dist(w.a, w.b) / 3) + 1))
        x = np.clip(P[:, 0].round().astype(int), 0, p.shape[1] - 1)
        y = np.clip(P[:, 1].round().astype(int), 0, p.shape[0] - 1)
        out.append((tuple(map(float, w.a)), tuple(map(float, w.b)), float(p[y, x].mean())))
    return out


def _kontrol_yaz(kod: str) -> dict:
    from deneyler.asama1_seg.a4.gelistirme_etiket import inceleme_uygula, kontrol_ciz, numarala
    t = _oku(_yol("taslak", f"{kod}.json"))
    e = numarala(inceleme_uygula(t, _oku(_yol("inceleme", f"{kod}.json"), {})), t["h"])
    _yaz(_yol("kontrol", f"{kod}.json"), e)
    _yaz(_yol("kontrol", f"{kod}.md"), kontrol_listesi(kod, e))
    _yol("gorsel").mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(_yol("gorsel", f"{kod}_kontrol.jpg")), kontrol_ciz(_goruntu(kod), e, t["h"]),
                [cv2.IMWRITE_JPEG_QUALITY, 88])
    return e


def ekle(foto: str, cizen: str, cad: str | None = None, katmanlar=None, kaynak: str | None = None) -> str:
    if yasak_yol(foto) or (cad and yasak_yol(cad)):
        raise PermissionError("ornekler/ altındaki krokiler (test krokileri, m01) bu betikle açılmaz")
    if cizen not in CIZENLER:
        raise ValueError(f"çizen {CIZENLER} olmalı")
    ham = Path(foto).read_bytes()
    ozet = hashlib.sha256(ham).hexdigest()[:16]
    kayit = _oku(_yol("kayit.json"), {})
    if any(v["ozet"] == ozet for v in kayit.values()):
        raise FileExistsError("bu fotoğraf zaten eklenmiş")
    g0 = cv2.imdecode(np.frombuffer(ham, np.uint8), cv2.IMREAD_COLOR)       # yeniden kodlama: EXIF silinir
    if g0 is None:
        raise ValueError(f"görüntü okunamadı ({Path(foto).suffix or 'uzantısız'}): JPG ya da PNG olmalı "
                         "(telefonun HEIC fotoğrafını önce JPG'ye çevirin)")
    if kaynak is not None:
        kayit_ekle({}, "_", cizen, False, ozet, kaynak)                    # kaynak biçimini kopyalamadan önce denetle
    kod = yeni_kod(kayit)
    _yol("kroki").mkdir(parents=True, exist_ok=True)
    cv2.imencode(".jpg", g0, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tofile(str(_yol("kroki", f"{kod}.jpg")))
    g = _goruntu(kod)
    h = H_ORAN * UZUN
    p = _olasilik(kod, g)
    mt = model_taslak(p, h)
    t = {"kod": kod, "boyut": [g.shape[1], g.shape[0]], "h": h, "uzun": UZUN}
    if cad:
        cad_kopya = _yol("cad", f"{kod}{Path(cad).suffix.lower()}")
        cad_kopya.parent.mkdir(parents=True, exist_ok=True)
        cad_kopya.write_bytes(Path(cad).read_bytes())
        ws, birim = cad_duvarlari(cad_kopya, katmanlar)
        A, skor = hizala(ws, [(a, b) for a, b, _ in mt], h)
        iz = [tuple(map(tuple, _uygula(A, np.array([a, b], float)))) for a, b in ws]
        t.update(cad_taslak(iz, [(a, b) for a, b, _ in mt], h), kaynak="cad",
                 cad={"birim": birim, "donusum": A.tolist(), "hizalama_skoru": round(skor, 3),
                      "duvarlar": [[list(a), list(b)] for a, b in ws], "katmanlar": katmanlar})
        print(kod, "AutoCAD hizalama skoru", round(skor, 3), "(0,5'in altıysa hizalamaya gözle bakılmalı)")
    else:
        ws = [{"a": a, "b": b, "durum": "emin" if pm >= EMIN_P and math.dist(a, b) >= EMIN_BOY_H * h
               else "emin_degil", "kaynak": "v4_birlestirme", "p_ort": round(pm, 3)} for a, b, pm in mt]
        for i, w in enumerate(ws):
            w["id"] = f"t{i + 1}"
        t.update(duvarlar=ws, olcu_cizgileri=[], kaynak="v4_birlestirme")
    _yaz(_yol("taslak", f"{kod}.json"), t)
    _yaz(_yol("kayit.json"), kayit_ekle(kayit, kod, cizen, bool(cad), ozet, kaynak))
    e = _kontrol_yaz(kod)
    print(kod, len(e["duvarlar"]), "duvar,", sum(w["durum"] == "emin_degil" for w in e["duvarlar"]),
          "emin değil,", len(e["olcu_cizgileri"]), "ölçü adayı →", _yol("kontrol", f"{kod}.md"))
    return kod


def cevap(kod: str, metin: str) -> dict:
    from deneyler.asama1_seg.a4.gelistirme_etiket import ilk_durum_isle, inceleme_uygula, numarala
    from deneyler.asama1_seg.a4.kroki_h import duvar_kalinligi, koyuluk
    c = cevap_ayristir(metin)
    uslup = c.pop("uslup", None)
    e = _oku(_yol("kontrol", f"{kod}.json"))
    s = numarala(inceleme_uygula(ilk_durum_isle(e), c), e["h"])
    kayit = _oku(_yol("kayit.json"), {})[kod]
    d = koyuluk(_goruntu(kod))
    cift = uslup == "cift"
    for w in s["duvarlar"]:
        t = duvar_kalinligi(d, w["a"], w["b"], cift)
        w["kalinlik_px"] = None if t is None else round(float(t), 2)
    ts = [w["kalinlik_px"] for w in s["duvarlar"] if w["kalinlik_px"]]
    kal = _oku(KOK / "sonuclar" / "a4_kroki_h.json")["kalibrasyon"]
    T = float(np.median(ts)) if ts else None
    s.update(surum="saha_etiket_v1", cizen=kayit["cizen"], uslup=uslup or "bilinmiyor", T_px=T,
             h_kroki=round(T / kal["cift" if cift else "tek"]["oran_T_h"], 2) if T and uslup else None,
             cevap_metni=metin)
    _yaz(_yol("cevap", f"{kod}.json"), c)
    _yaz(_yol("etiket", f"{kod}.json"), s)
    print(kod, "sabitlendi:", len(s["duvarlar"]), "duvar,", len(s["olcu_cizgileri"]), "ölçü; çizen", kayit["cizen"],
          "; üslup", s["uslup"], "; h_kroki", s["h_kroki"])
    return s


def liste() -> None:
    for k, v in sorted(_oku(_yol("kayit.json"), {}).items()):
        durum = "etiketli" if _yol("etiket", f"{k}.json").exists() else "kontrolde"
        print(k, v["cizen"], "AutoCAD" if v["cad"] else "-", v["tarih"], durum, v.get("kaynak", ""))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    alt = a.add_subparsers(dest="komut", required=True)
    e = alt.add_parser("ekle")
    e.add_argument("foto")
    e.add_argument("--cizen", required=True, choices=CIZENLER)
    e.add_argument("--kaynak", help="internet krokisinin bağlantısı (http/https)")
    e.add_argument("--cad")
    e.add_argument("--katman", nargs="+")
    k = alt.add_parser("kontrol")
    k.add_argument("kod")
    c = alt.add_parser("cevap")
    c.add_argument("kod")
    c.add_argument("metin")
    alt.add_parser("liste")
    g = a.parse_args()
    if g.komut == "ekle":
        ekle(g.foto, g.cizen, g.cad, g.katman, g.kaynak)
    elif g.komut == "kontrol":
        _kontrol_yaz(g.kod)
    elif g.komut == "cevap":
        cevap(g.kod, g.metin)
    else:
        liste()
