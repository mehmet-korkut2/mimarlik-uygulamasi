"""Okuma v3 (karar 2026-12-06): Florence-2 karolu okuma yeri bulur, GLM-OCR kesiti okur. Yalnız yerel; ürün koduna
ve ekranın davranışına dokunmaz; yalnız ekranın okuma verisini (`mimarlik.ekran.veri` biçimi) üretir.

    # mimarın krokileri (ornekler/mimar_evi/m01_*.jpg …) → veri/ekran/<kod>_A.json ve _B.json (aynı içerik)
    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -u deneyler/okuma_modelleri/okuma_v3.py mimar_evi
    # 03–07'de doğrulama (kayıtlı Florence karo okuması + GLM) → veri/okuma_v3/, puan ekrana yazılır
    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -u deneyler/okuma_modelleri/okuma_v3.py dogrula

Kural (karar):
- Yerler: Florence karolu okuma (640 px %30 örtüşen karo × 0/90/180/270°), `hafif_b_03_07.f_yerler` kümeleri; yön
  `kesit_b_03_07.yon` (ekran A'nın aynısı).
- Her yerde GLM-OCR kesiti okur: kutu merkezli 3 × kutu, en az 192 px, yöne döndürülmüş; sınır 40, tekrar cezası 1,3.
- GLM tek sayı okursa değer onun; değilse Florence'ın 1. adayı. GLM'nin okuduğu diğer sayılar aday (en çok 3 aday).
- **Emin** yalnız Florence'ın 1. adayı tek sayıysa ve GLM'nin okuduğu tek sayıyla aynıysa.
- Tür: Florence ham okumasında ya da GLM metninde yükseklik öneki ("H=", "h2:") ve aynı değer → `yukseklik`.
Bellek (GTX 1650, 4 GB): iki model birlikte sığıyor ama tepe 3,88 GB; güvenli olsun diye sırayla (önce bütün
Florence okumaları, model bırakılır, sonra GLM).
Ekran yalnız A/B kaynak ve çapraz düzen (her krokide A ve B eşit kişi) kabul ettiği için yeni krokilerin v3 okuması
`<kod>_A.json` ve `<kod>_B.json`'a AYNI içerikle yazılır: ölçüm v2'de A = B = okuma v3.
Ham okumalar `veri/okuma_v3/` (git'e girmez; veri/ gizlilik hook'unda).
"""

import ctypes
import json
import re
import sys
import time
from pathlib import Path

import cv2

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
sys.path.insert(0, str(REPO / "deneyler" / "konum_florence"))
sys.path.insert(0, str(KLASOR))
sys.path.insert(0, str(REPO))

from kesit_tanima import ACILAR, degerler, kesit  # noqa: E402

HAM = REPO / "veri" / "okuma_v3"
EKRAN = REPO / "veri" / "ekran"
MIMAR = REPO / "ornekler" / "mimar_evi"
YUKSEKLIK = re.compile(r"[hH]\s*\d{0,2}\s*[.:=]")


def yaz(x) -> str:
    """Decimal → ekran biçimi ('25,5', '40')."""
    return format(x, "f").replace(".", ",")


def birlestir(f_adaylar: list[str], glm: list[str]) -> tuple[str, list[str], bool]:
    """Florence adayları (ilk = 1. aday; bir aday birden çok sayı olabilir: '105,5 83') + GLM'nin kesitte okuduğu
    sayılar → (değer, adaylar (en çok 3, ilki değer), emin)."""
    f1 = f_adaylar[0] if f_adaylar else None
    if len(glm) == 1:
        deger = glm[0]
    elif f1 is not None:
        deger = f1
    elif glm:
        deger = glm[0]
    else:
        return None, [], False
    adaylar = list(dict.fromkeys([deger, *glm, *f_adaylar]))[:3]
    emin = len(glm) == 1 and f1 == glm[0]
    return deger, adaylar, emin


def uyuma():
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except (AttributeError, OSError):
        pass


def florence_karo(bgr, model) -> list[dict]:
    """internet_krokileri/oku.py ile aynı karo × açı okuması → tespitler (özgün piksel)."""
    from karo_dondurme_03_07 import KARO, geri_cevir, konumlar
    yuk, gen = bgr.shape[:2]
    out = []
    karolar = [[x, y, min(gen, x + KARO), min(yuk, y + KARO)] for y in konumlar(yuk) for x in konumlar(gen)]
    for i, (x0, y0, x1, y1) in enumerate(karolar):
        parca = bgr[y0:y1, x0:x1]
        for aci, kod_cv in ACILAR.items():
            g = parca if kod_cv is None else cv2.rotate(parca, kod_cv)
            for t in model.oku(g):
                k = geri_cevir(t["kutu"], aci, x1 - x0, y1 - y0)
                out.append({"metin": t["metin"], "kutu": [k[0] + x0, k[1] + y0, k[2] + x0, k[3] + y0],
                            "aci": aci, "karo": i})
    return out


def glm_kesitler(bgr, yerler: list[dict], glm) -> list[dict]:
    """Her Florence yeri için GLM kesit okuması → [{aci, kesit, metin, sure_s}]."""
    from kesit_b_03_07 import yon
    yuk, gen = bgr.shape[:2]
    out = []
    for y in yerler:
        aci = yon(y)
        x0, y0, x1, y1 = kesit(y["kutu"], gen, yuk)
        parca = bgr[y0:y1, x0:x1]
        g = parca if ACILAR[aci] is None else cv2.rotate(parca, ACILAR[aci])
        t0 = time.perf_counter()
        metin = " ".join(t["metin"] for t in glm.oku(g))
        out.append({"aci": aci, "kesit": [x0, y0, x1, y1], "metin": metin,
                    "sure_s": round(time.perf_counter() - t0, 2)})
    return out


def ekran_verisi(kod: str, fotograf: str, f_tespitler: list[dict], glm_okuma: list[dict], kaynak: str):
    """Florence tespitleri + GLM kesit okumaları → KrokiVerisi (ekranın ortak biçimi)."""
    from ekran_verisi import tur as f_tur
    from hafif_b_03_07 import f_yerler
    from kesit_b_03_07 import yon
    from mimarlik.ekran.veri import KrokiVerisi, Yer
    yerler = []
    fy = f_yerler({"tespitler": f_tespitler})
    assert len(fy) == len(glm_okuma), "GLM okuması Florence yerleriyle aynı sırada olmalı"
    for i, (y, g) in enumerate(zip(fy, glm_okuma)):
        f_ad = [" ".join(a) for a in y["aday"][:3]]
        glm = list(dict.fromkeys(yaz(x) for x in degerler(g["metin"])))
        deger, adaylar, emin = birlestir(f_ad, glm)
        if deger is None:
            continue
        tur = f_tur(y["kutu"], deger, f_tespitler)
        if tur == "olcu" and YUKSEKLIK.search(g["metin"]) and deger in glm:
            tur = "yukseklik"
        yerler.append(Yer(id=f"y{i:02d}", kutu=[round(float(v), 1) for v in y["kutu"]], yon=int(yon(y)),
                          deger=deger, adaylar=adaylar, emin=emin, tur=tur))
    return KrokiVerisi(kroki=kod, kaynak=kaynak, fotograf=fotograf, plan_kurulabilir=False, yerler=yerler)


def _oku_hepsi(isler: dict[str, Path], f_hazir: dict[str, list] | None = None) -> dict[str, dict]:
    """{kod: foto} → {kod: {"florence": tespitler, "glm": kesit okumaları}}; ham kayıt veri/okuma_v3/<kod>.json,
    kaldığı yerden devam. Sırayla: önce Florence (gerekirse), model bırakılır, sonra GLM."""
    import torch
    from hafif_b_03_07 import f_yerler
    HAM.mkdir(parents=True, exist_ok=True)
    uyuma()
    ham = {k: json.loads((HAM / f"{k}.json").read_text(encoding="utf-8")) if (HAM / f"{k}.json").exists() else {}
           for k in isler}
    for k, v in (f_hazir or {}).items():
        ham[k].setdefault("florence", v)
    eksik_f = [k for k in isler if "florence" not in ham[k]]
    if eksik_f:
        from calistir import Florence
        model = Florence()
        for k in eksik_f:
            t0 = time.perf_counter()
            ham[k]["florence"] = florence_karo(cv2.imread(str(isler[k])), model)
            ham[k]["florence_s"] = round(time.perf_counter() - t0, 1)
            (HAM / f"{k}.json").write_text(json.dumps(ham[k], ensure_ascii=False), encoding="utf-8")
            print(f"florence {k}: {len(ham[k]['florence'])} tespit, {ham[k]['florence_s']} s", flush=True)
        del model
        torch.cuda.empty_cache()
    eksik_g = [k for k in isler if "glm" not in ham[k]]
    if eksik_g:
        from modeller import Glm
        glm = Glm(sinir=40, ceza=1.3)
        for k in eksik_g:
            yerler = f_yerler({"tespitler": ham[k]["florence"]})
            ham[k]["glm"] = glm_kesitler(cv2.imread(str(isler[k])), yerler, glm)
            s = sum(g["sure_s"] for g in ham[k]["glm"])
            (HAM / f"{k}.json").write_text(json.dumps(ham[k], ensure_ascii=False), encoding="utf-8")
            print(f"glm {k}: {len(yerler)} yer, {s:.0f} s ({s / max(1, len(yerler)):.2f} s/yer)", flush=True)
        del glm
        torch.cuda.empty_cache()
    return ham


def mimar_evi():
    from mimarlik.ekran.veri import kaydet
    isler = {p.name[:3]: p for p in sorted(MIMAR.glob("m[0-9][0-9]_*")) if p.suffix.lower() in (".jpg", ".jpeg", ".png")}
    if not isler:
        print(f"{MIMAR} içinde m01_*.jpg biçiminde fotoğraf yok")
        return
    ham = _oku_hepsi(isler)
    for k, p in isler.items():
        foto = p.relative_to(REPO).as_posix()
        for kaynak in ("A", "B"):
            v = ekran_verisi(k, foto, ham[k]["florence"], ham[k]["glm"], kaynak)
            kaydet(v, EKRAN / f"{k}_{kaynak}.json")
        print(f"{k}: {len(v.yerler)} yer, {sum(not y.emin for y in v.yerler)} soru, "
              f"{sum(y.tur == 'yukseklik' for y in v.yerler)} yükseklik → veri/ekran/{k}_A.json, _B.json (aynı)")


def dogrula():
    """03–07: kayıtlı Florence karo okuması (yeniden okunmaz) + GLM; okuma v3 ile ekran A'yı doğru listeye göre
    karşılaştırır (konumsuz: değerler çoklu kümesi; emin yerlerin isabeti)."""
    from collections import Counter
    from okuma_03_07 import ADLAR
    from puanla_karo import KAYIT as F_KAYIT
    from mimarlik.ekran.veri import kaydet, yukle
    import importlib.util
    spec = importlib.util.spec_from_file_location("okuma_ortak_puan", KLASOR / "puanla.py")
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    fk = json.loads(F_KAYIT.read_text(encoding="utf-8"))
    isler = {k: REPO / "ornekler" / f"{ADLAR[k]}.jpg" for k in fk}
    ham = _oku_hepsi(isler, {k: fk[k]["tespitler"] for k in isler})
    top = {"A": Counter(), "v3": Counter()}
    print(f"{'kroki':<6}{'kaynak':<7}{'yer':>5}{'doğru':>7}{'liste':>7}{'fazla':>7}{'emin':>6}{'emin✓':>7}{'soru':>6}")
    for k in isler:
        v3 = ekran_verisi(k, f"ornekler/{ADLAR[k]}.jpg", ham[k]["florence"], ham[k]["glm"], "A")
        kaydet(v3, HAM / f"{k}_v3_ekran.json")
        a = yukle(EKRAN / f"{k}_A.json")
        puanli, _ = P.dogru(k)
        for ad, v in (("A", a), ("v3", v3)):
            okunan = Counter(x for y in v.yerler for x in P.degerler(y.deger or "") if x is not None)
            p = P.puan(k, okunan)
            emin = [y for y in v.yerler if y.emin]
            emin_d = sum(1 for y in emin if all(puanli[x] > 0 for x in P.degerler(y.deger or "")))
            c = Counter({"yer": len(v.yerler), "dogru": p["dogru"], "liste": p["liste"], "fazla": p["fazla"],
                         "emin": len(emin), "emin_dogru": emin_d, "soru": len(v.yerler) - len(emin)})
            top[ad].update(c)
            print(f"{k:<6}{ad:<7}{c['yer']:>5}{c['dogru']:>7}{c['liste']:>7}{c['fazla']:>7}{c['emin']:>6}"
                  f"{c['emin_dogru']:>7}{c['soru']:>6}")
    for ad, c in top.items():
        print(f"{'toplam':<6}{ad:<7}{c['yer']:>5}{c['dogru']:>7}{c['liste']:>7}{c['fazla']:>7}{c['emin']:>6}"
              f"{c['emin_dogru']:>7}{c['soru']:>6}")
    sure = {k: sum(g["sure_s"] for g in ham[k]["glm"]) for k in isler}
    print("GLM süre (s/kroki):", {k: round(s) for k, s in sure.items()})
    (KLASOR / "sonuclar" / "okuma_v3_dogrula.json").write_text(json.dumps(
        {ad: dict(c) for ad, c in top.items()} | {"glm_sure_s": sure}, ensure_ascii=False, indent=1),
        encoding="utf-8")


def hazirla():
    """Faz 3 için: 01, 02 (Florence karo yeniden), i03–i05 (kayıtlı internet karo okuması) + GLM → ekran biçimi
    veri/okuma_v3/<kod>_v3_ekran.json (03–07 `dogrula` ile zaten var)."""
    from mimarlik.ekran.veri import kaydet
    ornek = REPO / "ornekler"
    isler = {"01": ornek / "01_kolay_tek_oda_180x140.jpg", "02": ornek / "02_kolay_tek_oda_300x240.jpg",
             **{p.name[:3]: p for p in sorted((ornek / "internet").glob("i0[345]_*"))}}
    ik = REPO / "deneyler" / "internet_krokileri" / "sonuclar" / "karo.json"
    hazir = {k: v["tespitler"] for k, v in json.loads(ik.read_text(encoding="utf-8")).items() if k in isler}
    ham = _oku_hepsi(isler, hazir)
    for k, p in isler.items():
        v = ekran_verisi(k, p.relative_to(REPO).as_posix(), ham[k]["florence"], ham[k]["glm"], "A")
        kaydet(v, HAM / f"{k}_v3_ekran.json")
        print(f"{k}: {len(v.yerler)} yer", flush=True)


if __name__ == "__main__":
    {"mimar_evi": mimar_evi, "dogrula": dogrula, "hazirla": hazirla}[sys.argv[1]]()
