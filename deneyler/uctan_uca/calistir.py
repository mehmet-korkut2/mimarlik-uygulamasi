"""Uçtan uca v1 G4–G5: kâhin merdiveni (K0, K1, K2, K3a, K3) bir krokide; soru sayıları, plan doğruluğu, DXF/DWG.
Kurallar RAPOR.md 1 (sonuçlardan önce). Çıktı `sonuclar/<kod>.json`, çizimler `output/uctan_uca/<kod>_<K>.*`.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.uctan_uca.calistir i09
"""

import json
import math
import sys
from collections import Counter

import cv2

from deneyler.faz3_prototip.olc import duvar_eslesmesi, geometri_olc
from deneyler.uctan_uca.dogru import CIKTI, dik_hepsi, dogru_iskelet, kisitlar, olcum_disi, yukle_olcu
from deneyler.uctan_uca.kahin import UKahin, kapi_cevabi
from deneyler.uctan_uca.krokiler import UCTAN_UCA, kroki_yolu
from mimarlik.faz3.asama2.akis import Aşama2, Yer
from mimarlik.faz3.asama2.cozucu import SORU_BANDI, YAKALAMA_DERECE, cozu, sapmalar
from mimarlik.faz3.asama2.kalinlik import kalinliklar
from mimarlik.faz3.iskelet import Iskelet, karakter_yuksekligi

UZUN = 2048
EN_COK = 1000                     # soru sınırı (ürününki 80; sayının tamamı görülsün diye yüksek)
SONUC = UCTAN_UCA / "sonuclar"
DUZ: set[str] = set()             # RAPOR 5: etkin düzeltmeler ("a", "b", "c", "d"); boş = 2. oturumun hattı


def olcek(kod: str) -> float:
    g = cv2.imread(str(kroki_yolu(kod)))
    return UZUN / max(g.shape[:2])


def karakter_h(kod: str) -> float:
    g = cv2.imread(str(kroki_yolu(kod)))
    k = UZUN / max(g.shape[:2])
    return karakter_yuksekligi(cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)),
                                          interpolation=cv2.INTER_CUBIC))


# ---------------------------------------------------------------- yerler (K1, K2, K3a)

def _kutu(s, k):
    return [v * k for v in s[3]]


def _kesisir(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def _merkez(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def dogru_degerli_yerler(yerler: list[Yer], olcu: dict, k: float, hc: float) -> tuple[list[Yer], dict]:
    """K2: okuma yeri bir doğru sayının kutusuyla örtüşüyorsa (kesişim ya da merkez ≤ 3 hc) o sayının kâğıttaki
    yazılışı, emin; değilse çıkarılır. Bir doğru sayıya en çok bir yer (en yakını)."""
    adaylar = []
    for y in yerler:
        for i, s in enumerate(olcu["sayilar"]):
            b = _kutu(s, k)
            d = math.dist(_merkez(y.kutu), _merkez(b))
            if _kesisir(y.kutu, b) or d <= 3 * hc:
                adaylar.append((d, y.id, i))
    kul_y, kul_s, es = set(), set(), {}
    for d, yid, i in sorted(adaylar):
        if yid in kul_y or i in kul_s:
            continue
        kul_y.add(yid)
        kul_s.add(i)
        es[yid] = i
    out = []
    for y in yerler:
        if y.id in es:
            m = olcu["sayilar"][es[y.id]][4]
            out.append(Yer(y.id, y.kutu, y.yon, m, [m], True, "olcu"))
    return out, {"eslesen_yer": len(es), "okuma_yeri": len(yerler), "dogru_sayi": len(olcu["sayilar"])}


def butun_dogru_yerler(olcu: dict, k: float) -> list[Yer]:
    """K3a: doğru planın bütün sayıları kendi kutularında, kâğıttaki yazılışıyla, emin."""
    out = []
    for i, s in enumerate(olcu["sayilar"]):
        b = _kutu(s, k)
        yon = 90 if (b[3] - b[1]) > (b[2] - b[0]) else 0
        out.append(Yer(f"d{i}", b, yon, s[4], [s[4]], True, "olcu"))
    return out


# ---------------------------------------------------------------- ölçüm

def _olc(c, olcu, es, kayit, kahin=None) -> dict:
    g = geometri_olc(c.ic_boy, olcu, eslesme=es, belirsiz=c.belirsiz)
    sessiz = sorted(d for d, v in g["hatalar"].items() if v is not None and v > 2.0)
    tur = Counter(q.tur for q, _ in kayit)
    return {"soru": len(kayit), "soru_tur": dict(tur), "sahte_soru": kahin.sahte_soru if kahin else 0,
            "bilinmez_cevap": kahin.bilinmez_cevap if kahin else 0,
            "boy": {x: g[x] for x in ("duvar", "ayni", "eksik", "mae_cm", "en_buyuk_cm")},
            "E": g["duvar"] - g["ayni"], "sessiz": sessiz, "hatalar": g["hatalar"],
            "kapanma": {o: round(math.hypot(*v), 1) for o, v in c.kapanma.items()},
            "dogrulanamadi": c.dogrulanamadi, "belirsiz": len(c.belirsiz)}


def _asama2(isk, yerler, hc, kahin) -> tuple:
    if DUZ & {"b", "c", "d"}:
        from deneyler.uctan_uca.asama2_ek import Aşama2E
        a = Aşama2E(isk, yerler, hc, kalinliklar(isk), duzeltme=DUZ)
    else:
        a = Aşama2(isk, yerler, hc, kalinliklar(isk))
    c, kayit = a.akis(kahin.cevapla, EN_COK)
    kahin.ek = getattr(a, "ek_rapor", lambda: {})()
    return c, kayit, a.birim


def kapi_turu(isk: Iskelet, dogru: Iskelet, h: float, karar: dict | None = None) -> tuple[Iskelet, dict]:
    """K0: her açıklık adayı bir "kapı mı?" sorusu (kâhin: kapi / duvar / yok). kapi → açıklık emin; duvar → dolgu
    duvar kalır, açıklık silinir; yok → dolgu ve açıklık silinir. Kapı düzeltmesi: doğru açıklıklardan hiçbir
    "kapi" adayıyla eşleşmeyenler (eklenmeli)."""
    karar = karar or {}
    gercek = {a.id: kapi_cevabi(isk.duvar(a.duvar), dogru, h) for a in isk.acikliklar if a.id.startswith("aday")}
    cevap = {k: v for k, v in gercek.items() if k not in karar}            # sorulanlar
    yanlis_emin = sum((karar[k] == "kapi" and gercek[k] != "kapi") or (karar[k] == "pencere" and gercek[k] != "duvar")
                      for k in karar)
    sil_duvar = {a.duvar for a in isk.acikliklar if cevap.get(a.id) == "yok"}
    acik = []
    for a in isk.acikliklar:
        if karar.get(a.id) == "kapi":
            a.emin = True
            acik.append(a)
        elif karar.get(a.id) == "pencere":
            a.tur, a.emin = "pencere", True
            acik.append(a)
        elif cevap.get(a.id) == "kapi":
            a.emin = True
            acik.append(a)
        elif a.id not in cevap:
            acik.append(a)
    yeni = Iskelet(isk.kroki, [w for w in isk.duvarlar if w.id not in sil_duvar], acik, isk.kolonlar, [])
    from deneyler.uctan_uca.asama1 import odalari_bul
    yeni = odalari_bul(yeni, h)
    bulunan_kapi = [isk.duvar(a.duvar) for a in acik if a.tur != "pencere"]
    from deneyler.uctan_uca.kahin import _izdusum
    eksik = 0
    for d in dogru.acikliklar:
        m = _merkez([*d.a, *d.b])
        if not any(-0.1 <= _izdusum(m, g.a, g.b)[0] <= 1.1 and _izdusum(m, g.a, g.b)[1] <= h for g in bulunan_kapi):
            eksik += 1
    return yeni, {"kapi_sorusu": len(cevap), "cevaplar": dict(Counter(cevap.values())), "kapi_duzeltmesi": eksik,
                  "dogru_aciklik": len(dogru.acikliklar), "emin_karar": dict(Counter(karar.values())),
                  "yanlis_emin": yanlis_emin}


def olcum_disi_soru(kayit: list, disi: set[str], es: dict | None) -> int:
    """RAPOR 5.10: hedefi ölçüm dışı doğru duvar olan boy soruları. es: {doğru id: bulunan id} (K0); None → K1."""
    ters = {b: d for d, b in es.items()} if es is not None else None
    return sum(q.tur == "boy" and (q.hedef if ters is None else ters.get(q.hedef)) in disi for q, _ in kayit)


def _k0_olc(kod: str, isk: Iskelet, h: float, yerler, hc: float) -> tuple[dict, object, dict]:
    """Bulunan (kapıları işlenmiş, odalı) iskelette eşleştirme + Aşama 2 + ölçüm. → (sonuç, çözüm, ek)"""
    d, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    es = duvar_eslesmesi(isk, d, h)                            # {doğru id: bulunan id}
    eb = set(es.values())
    sahte = [w.id for w in isk.duvarlar if w.cizgi != "yok" and w.id not in eb]
    eksik = [w.id for w in d.duvarlar if w.cizgi != "yok" and w.id not in es]
    kh = UKahin(kod, eslesme=es, program_iskeleti=isk)
    c, kayit, birim = _asama2(isk, yerler, hc, kh)
    r = _olc(c, olcu, es, kayit, kh)
    r["asama2_ek"] = getattr(kh, "ek", {})
    r.update(iskelet={"bulunan": len([w for w in isk.duvarlar if w.cizgi != "yok"]), "eslesen": len(es),
                      "sahte_sil": len(sahte), "eksik_ekle": len(eksik), "eksik_duvarlar": eksik,
                      "oda": len(isk.odalar), "dogru_oda": len(d.odalar)}, birim=birim)
    disi = olcum_disi(kod)                                     # RAPOR 5.10
    dus = {"duvarlar": sorted(disi), "boy_sorusu": olcum_disi_soru(kayit, disi, es),
           "eksik": sum(w in disi for w in eksik)}
    r["iskelet"]["eksik_ekle"] -= dus["eksik"]
    r["iskelet"]["eksik_duvarlar"] = [w for w in eksik if w not in disi]
    r["olcum_disi"] = dus
    r["toplam"] = r["soru"] + len(sahte) + len(eksik) - dus["boy_sorusu"] - dus["eksik"]
    return r, c, {"es": es, "kayit": kayit}


def olcu_cizgileri(kod: str) -> list:
    """A4 geliştirme etiketinin ölçü ve uzatma çizgileri (2048 çerçevesi)."""
    from deneyler.asama1_seg.a4.gelistirme_etiket import KOK
    e = json.loads((KOK / "gelistirme_etiket_v1" / f"{kod}.json").read_text(encoding="utf-8"))
    return [(tuple(o["a"]), tuple(o["b"])) for o in e["olcu_cizgileri"]]


def turler_ve_kazanc(kod: str, isk: Iskelet, h: float, r: dict, ek: dict, yerler, hc: float,
                     karsi_olgusal: bool = True) -> dict:
    """RAPOR 1.5 A–B: K0 işlemlerinin nedenlere dağılımı ve karşı-olgusal K0 toplamları."""
    from deneyler.uctan_uca.asama1 import odalari_bul
    from deneyler.uctan_uca.turler import dagilim, kf_iskeletleri
    d, olcu, k = dogru_iskelet(kod), yukle_olcu(kod), olcek(kod)
    g = dagilim(isk, d, ek["es"], ek["kayit"], olcu_cizgileri(kod), [_kutu(s, k) for s in olcu["sayilar"]], h)
    dus = r.get("olcum_disi", {})
    assert g["toplam"] - dus.get("boy_sorusu", 0) - dus.get("eksik", 0) == r["toplam"], (g["toplam"], r["toplam"])
    out = {"tablo": g["tablo"], "sahte": g["sahte"], "eksik": g["eksik"]}
    if karsi_olgusal:
        out["karsi_olgusal"] = {}
        for ad, ki in kf_iskeletleri(isk, d, ek["es"], g, h).items():
            rr, _, _ = _k0_olc(kod, odalari_bul(ki, h), h, yerler, hc)
            out["karsi_olgusal"][ad] = {"toplam": rr["toplam"], "kazanc": r["toplam"] - rr["toplam"],
                                        "soru": rr["soru"], "sahte_soru": rr["sahte_soru"],
                                        "sahte_sil": rr["iskelet"]["sahte_sil"],
                                        "eksik_ekle": rr["iskelet"]["eksik_ekle"],
                                        "boy_ayni": rr["boy"]["ayni"], "E": rr["E"], "oda": rr["iskelet"]["oda"]}
            print(f"  karşı-olgusal {ad}: toplam {rr['toplam']} (kazanç {r['toplam'] - rr['toplam']})", flush=True)
    return out


PARALEL_ZORLA = {"aci": 6.0, "dik_h": 2.0}                 # RAPOR 6.3 b: sentetik F1'i en yüksek, dar olan


def _son_islem() -> bool | dict:
    """(a) son işlemi; "p" → paralel birleştirme zorla açık (tanı, karar değil)."""
    return {"P": PARALEL_ZORLA} if "p" in DUZ else "a" in DUZ


def temizle(kod: str, model: str, d: Iskelet, yerler) -> tuple[Iskelet, float, dict, dict]:
    """RAPOR 6: kural tabanlı temizlik (DUZ'daki "5a"–"5d"). → (açıklık adaylı iskelet, h, rapor, kapı kararları)"""
    from deneyler.faz3_prototip.olc import duvar_eslesmesi as es_
    from deneyler.uctan_uca import temizlik as T
    from deneyler.uctan_uca.asama1 import aciklik_adaylari, iskelet_ham
    from deneyler.uctan_uca.kahin import duvar_cevabi
    from deneyler.uctan_uca.krokiler import kroki_yolu
    from deneyler.uctan_uca.temizlik_ara import AYAR
    ayar = json.loads(AYAR.read_text(encoding="utf-8"))
    if "5z" in DUZ:                                            # RAPOR 6.1 ek tanı: kapanan kurallar zorla açık
        ayar = {**ayar, "5a": ayar["5a"] or {"S": 1.5, "D": 4.0, "K": 2.0}, "5b": ayar["5b"] or {"M": 1.0},
                "5d": ayar["5d"] or {"C": 0.7}}
    isk, h, m = iskelet_ham(kod, model, son_islem=_son_islem())
    g = cv2.imread(str(kroki_yolu(kod)), cv2.IMREAD_GRAYSCALE)
    k = UZUN / max(g.shape[:2])
    ink = T.murekkep(cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)), interpolation=cv2.INTER_CUBIC), h)
    gercek = set(es_(isk, d, h).values())
    sil, sor = {}, {}
    if "5a" in DUZ and ayar["5a"]:
        sil["5a"] = T.olcu_cizgileri(isk, [y.kutu for y in yerler], ink, h, ayar["5a"])
    if "5b" in DUZ and ayar["5b"]:
        sil["5b"], sor["5b"] = T.zarf(isk, m, h, ayar["5b"])
    if "5c" in DUZ and ayar["5c"]:
        sor["5c"] = T.kesikli(isk, ink, h, ayar["5c"])
    if "5d" in DUZ:
        sil["5d_x"], sor["5d_x"] = T.x_isaretli(isk, ink, h)
    silinen = {w for v in sil.values() for w in v}
    sorulan = sorted({w for v in sor.values() for w in v} - silinen)
    cevap = {w: duvar_cevabi(isk.duvar(w), d, h) for w in sorulan}
    ws = []
    for w in isk.duvarlar:
        if w.id in silinen or cevap.get(w.id) == "hayir":
            continue
        if cevap.get(w.id) == "sinir":
            w = type(w)(w.id, w.a, w.b, "yok", None, w.emin, w.not_)
        ws.append(w)
    isk2 = aciklik_adaylari(Iskelet(isk.kroki, ws), h)
    karar = {}
    if "5d" in DUZ:
        P = ayar["5d"] or {"C": 9.0}                              # yay kuralı kapalıysa hiçbir yay yetmez
        sayilar = [(y.deger, y.kutu) for y in yerler if y.deger]
        for a in isk2.acikliklar:
            if a.id.startswith("aday"):
                x = T.kapi_pencere(a.a, a.b, ink, h, P, sayilar)
                if x == "pencere" and not ayar.get("5d_pencere"):
                    x = None
                if x:
                    karar[a.id] = x
    rapor = {"silinen": {r: len(v) for r, v in sil.items()},
             "silinen_gercek": {r: len(set(v) & gercek) for r, v in sil.items()},
             "soru": {r: len(set(v) - silinen) for r, v in sor.items()}, "soru_toplam": len(sorulan),
             "cevaplar": dict(Counter(cevap.values())),
             "hayir_gercek": sum(cevap[w] == "hayir" and w in gercek for w in cevap)}
    return isk2, h, rapor, karar


def k0(kod: str, yerler, hc: float, model: str = "unet24_v4", karsi_olgusal: bool = True
       ) -> tuple[dict, Iskelet, object]:
    from deneyler.uctan_uca.asama1 import iskelet_cikar
    d = dogru_iskelet(kod)
    tem, karar = None, None
    if any(x.startswith("5") for x in DUZ):
        isk0, h, tem, karar = temizle(kod, model, d, yerler)
    else:
        isk0, h = iskelet_cikar(kod, model, son_islem=_son_islem())
    isk, kapi = kapi_turu(isk0, d, h, karar)
    r, c, ek = _k0_olc(kod, isk, h, yerler, hc)
    r.update(kapi=kapi, h_asama1=h, model=model)
    r["turler"] = turler_ve_kazanc(kod, isk, h, r, ek, yerler, hc, karsi_olgusal)
    if tem is not None:
        r["temizlik"] = tem
        r["toplam"] += tem["soru_toplam"]
    return r, isk, c


def k_dogru_iskelet(kod: str, yerler, hc: float) -> tuple[dict, Iskelet, object]:
    d, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    kh = UKahin(kod)
    c, kayit, birim = _asama2(d, yerler, hc, kh)
    r = _olc(c, olcu, None, kayit, kh)
    r["asama2_ek"] = getattr(kh, "ek", {})
    dus = {"duvarlar": sorted(olcum_disi(kod)), "boy_sorusu": olcum_disi_soru(kayit, olcum_disi(kod), None)}
    r.update(birim=birim, toplam=r["soru"] - dus["boy_sorusu"], olcum_disi=dus)
    return r, d, c


def k3(kod: str) -> tuple[dict, Iskelet, object]:
    d, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    ks, yt = kisitlar(d, olcu)
    c = cozu(d, ks, kalinliklar(d, yt), dik=dik_hepsi(d, olcu))
    sp = sapmalar(d)
    aci = sum(YAKALAMA_DERECE < v <= SORU_BANDI for v in sp.values())
    boy = [w for w in c.belirsiz if d.duvar(w).cizgi != "yok"]
    kayit = [(type("Q", (), {"tur": "aci"})(), None)] * aci + [(type("Q", (), {"tur": "boy"})(), None)] * len(boy)
    r = _olc(c, olcu, None, kayit)
    r.update(toplam=r["soru"], kisit=len(ks))
    return r, d, c


def ciz_olc(kod: str, ad: str, isk: Iskelet, c) -> dict:
    """DXF / DWG çiz, doğru plan DXF'iyle karşılaştır (G5)."""
    from deneyler.faz3_v2.karsilastir import karsilastir
    from mimarlik.faz3.cizim import ciz
    r = ciz(isk, c, kalinliklar(isk), CIKTI, f"{kod}_{ad}")
    dogru_dxf = CIKTI / f"{kod}_dogru.dxf"
    try:
        k = karsilastir(r["dxf"], dogru_dxf)
    except Exception as e:                                    # karşılaştırıcı hatası raporlanır, hat durmaz
        k = {"hata": repr(e)}
    return {"dwg": bool(r.get("dwg")), "karsilastirma": k}


def calistir(kod: str) -> dict:
    from deneyler.uctan_uca.okuma import okuma_yerleri
    k, hc = olcek(kod), karakter_h(kod)
    olcu = yukle_olcu(kod)
    yerler = okuma_yerleri(kod, k)
    y2, y2_ozet = dogru_degerli_yerler(yerler, olcu, k, hc)
    out = {"kroki": kod, "olcek": k, "karakter_h": hc, "okuma_yeri": len(yerler), "k2_yerler": y2_ozet}
    from deneyler.asama1_seg.a4.ince_ayar import model_adi
    n5 = model_adi(1, 5, kod)                                  # RAPOR 1.5 C: yalnız K0, iyimser
    for ad, f in (("K0", lambda: k0(kod, yerler, hc)),
                  ("K0_n5", lambda: k0(kod, yerler, hc, model=n5, karsi_olgusal=False)),
                  ("K1", lambda: k_dogru_iskelet(kod, yerler, hc)),
                  ("K2", lambda: k_dogru_iskelet(kod, y2, hc)),
                  ("K3a", lambda: k_dogru_iskelet(kod, butun_dogru_yerler(olcu, k), hc)), ("K3", lambda: k3(kod))):
        r, isk, c = f()
        r["cizim"] = ciz_olc(kod, ad, isk, c)
        out[ad] = r
        print(f"{ad}: soru {r['soru']} {r['soru_tur']} toplam {r['toplam']} | boy doğru {r['boy']['ayni']}/"
              f"{r['boy']['duvar']} eksik {r['boy']['eksik']} E {r['E']} sessiz {len(r['sessiz'])}", flush=True)
    SONUC.mkdir(exist_ok=True)
    (SONUC / f"{kod}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return out


def calistir_duzeltme(kod: str, etiket: str) -> dict:
    """RAPOR 5.5: yalnız K0 (v4, karşı-olgusal yok) ve K1, etkin düzeltmelerle → `sonuclar/<kod>_<etiket>.json`."""
    from deneyler.uctan_uca.okuma import okuma_yerleri
    DUZ.clear()
    ana, _, t5 = etiket.partition("_")
    DUZ.update(set(ana) if ana != "yok" else set())
    DUZ.update({"5" + x for x in t5[1:]} if t5.startswith("5") else set())
    k, hc = olcek(kod), karakter_h(kod)
    yerler = okuma_yerleri(kod, k)
    out = {"kroki": kod, "duzeltme": sorted(DUZ), "olcek": k, "karakter_h": hc, "okuma_yeri": len(yerler)}
    adimlar = [("K0", lambda: k0(kod, yerler, hc, karsi_olgusal=False)),
               ("K1", lambda: k_dogru_iskelet(kod, yerler, hc))]
    if t5:                                                     # RAPOR 6: temizlik yalnız K0'ı değiştirir
        adimlar = adimlar[:1]
    for ad, f in adimlar:
        r, isk, c = f()
        r["cizim"] = ciz_olc(kod, f"{ad}_{etiket}", isk, c)
        out[ad] = r
        print(f"{kod} [{etiket}] {ad}: soru {r['soru']} {r['soru_tur']} toplam {r['toplam']} | boy doğru "
              f"{r['boy']['ayni']}/{r['boy']['duvar']} sessiz {len(r['sessiz'])} {r['sessiz']} | kapı "
              f"{r.get('kapi', {}).get('kapi_sorusu')} temizlik {r.get('temizlik')}", flush=True)
    SONUC.mkdir(exist_ok=True)
    (SONUC / f"{kod}_{etiket}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str),
                                                encoding="utf-8")
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--duzeltme":
        for kod in sys.argv[3:]:
            calistir_duzeltme(kod, sys.argv[2])
    else:
        for kod in sys.argv[1:]:
            calistir(kod)
