"""01–02 için kapanma problemi: ürünün bugünkü bağlaması (ürün akışı, kayıtlı Qwen) -> gerçek parçalar -> adaylar.

Ürün kodu değişmez; adımlar `mimarlik.kroki.coz` ile aynı sırada çağrılır ki bulunan kenarlar da elde olsun.
- Gerçek: `../eslestirme/gercek_eslestirme.py` (parçalar, sayı -> parça), `../bul_kes_okut/konumlar.py` (kutular,
  değerler), `../kapi_kurali/olcum.py` GERCEK_DIS_HAT (dış hat sırası ve yönleri).
- Kapanma gerçek dış hatta ve GERÇEK değerlerle (okuma hataları bağlama sorusuna karışmasın).
- Bugünkü bağlama: ürünün ölçüsü (bölgesi gerçek kutuyla ≥ %50 örtüşen) -> bulunan parça -> gerçek parça
  (`parcalari_eslestir`, uçlar ≤ 25 px). Ürün o sayıyı bağlamadıysa ya da parça eşlenemediyse None.
- Adaylar (tekrarsız, bu sırayla): bugünkü, tik (ürünün geometrik bağlaması, neden "isaret"), gerçek kutunun
  merkezine en yakın iki gerçek parça.
Ürün çalıştırması `sonuclar/bugunku.json`'a yazılır; sonraki çalıştırmalar oradan okur (Qwen çağrılmaz).
"""

import json
import sys
import time
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
REPO = KLASOR.parents[1]
for yol in (REPO, KLASOR.parent / "eslestirme", KLASOR.parent / "bul_kes_okut", KLASOR.parent / "kapi_kurali"):
    if str(yol) not in sys.path:
        sys.path.insert(0, str(yol))

from gercek_eslestirme import ESLESME  # noqa: E402
from konumlar import GERCEK  # noqa: E402
from puanlama_eslestirme import gercek_kenarlar, parcalari_eslestir  # noqa: E402

from kapanma import Kenar, Problem, Sayi  # noqa: E402

ONBELLEK = KLASOR / "sonuclar" / "bugunku.json"
KROKI = {"01": "01_kolay_tek_oda_180x140", "02": "02_kolay_tek_oda_300x240"}


def _dis_hat():
    from olcum import GERCEK_DIS_HAT   # deneyler/kapi_kurali/olcum.py
    return GERCEK_DIS_HAT


def _ortusme(kutu, bolge):
    x1, y1, x2, y2 = kutu
    bx1, by1, bx2, by2 = bolge
    g = max(0.0, min(x2, bx2) - max(x1, bx1))
    y = max(0.0, min(y2, by2) - max(y1, by1))
    return g * y / ((x2 - x1) * (y2 - y1))


def urun_bagla(kod: str) -> dict:
    """Ürün akışını çalıştırır; {gerçek sayı adı: {"parca", "tik", "deger_okunan"}} + süre ve Y2 kaynağı."""
    import cv2
    from mimarlik import okuma
    from mimarlik.birlestirme import birlestir
    from mimarlik.bolge_bulma import bolgeleri_bul
    from mimarlik.eslestirme import degerleri_ata
    from mimarlik.kenar_bulma import kenarlari_bul
    from mimarlik.kroki import _gecis, _y2, kapi_ipuclari, kapi_parcalari
    from mimarlik.on_isleme import cizgileri_sil, karakter_yuksekligi, murekkep_maskesi

    t0 = time.perf_counter()
    bgr = cv2.imread(str(REPO / "ornekler" / f"{KROKI[kod]}.jpg"))
    kayit = json.loads((REPO / "output" / f"{KROKI[kod]}.json").read_text(encoding="utf-8"))["ham"]
    silinmis, maske = cizgileri_sil(bgr), murekkep_maskesi(bgr)
    h = karakter_yuksekligi(maske)
    sonuc0 = kenarlari_bul(maske, h)
    ogeler = okuma.sayilari_ayristir(kayit["sayilar"], bgr.shape[1], bgr.shape[0])
    atanmis0, _, _ = degerleri_ata(bolgeleri_bul(maske, sonuc0, h), ogeler, h)
    sonuc = kenarlari_bul(maske, h, tuple(kapi_ipuclari(kayit["sayilar"], atanmis0, bgr.shape[1], bgr.shape[0])))
    kroki = _gecis(maske, sonuc, ogeler, h)
    _, _, _, _, y2_kaynagi, y2 = _y2(silinmis, sonuc, okuma.qwen_sor, kayit)
    olculer, _ = birlestir(kroki.olculer, kroki.yeri_bulunamayan, y2, sonuc, h, kapi_parcalari(sonuc, h))
    es = parcalari_eslestir(sonuc, gercek_kenarlar(kod))
    bag = {}
    for o in olculer:
        if o.bolge is None:
            continue
        ad, en = max(((g[0], _ortusme(g[2], o.bolge)) for g in GERCEK[kod]), key=lambda x: x[1])
        if en < 0.5 or ad in bag:
            continue
        bag[ad] = {"parca": es.get(o.parca_id), "tik": es.get(o.geometrik) if o.neden == "isaret" else None,
                   "deger_okunan": o.deger, "parca_bulunan": o.parca_id}
    return {"bag": bag, "y2_kaynagi": y2_kaynagi, "sure_s": round(time.perf_counter() - t0, 1)}


def bugunku(kod: str) -> dict:
    hepsi = json.loads(ONBELLEK.read_text(encoding="utf-8")) if ONBELLEK.exists() else {}
    if kod not in hepsi:
        hepsi[kod] = urun_bagla(kod)
        ONBELLEK.parent.mkdir(exist_ok=True)
        ONBELLEK.write_text(json.dumps(hepsi, ensure_ascii=False, indent=1), encoding="utf-8")
    return hepsi[kod]


def kenarlar(kod: str) -> list[Kenar]:
    """Dış hat GERCEK_DIS_HAT'tan (sıra + yön); her girişin kenarı, sayılarının doğru parçasının kenarı.
    (KONTUR kullanılmaz: 02'de 10 kenar listeliyor, dış hat 12 kenar.)"""
    parca_kenar = {p.id: k for k in gercek_kenarlar(kod).kenarlar for p in k.parcalar}
    out = []
    for yon, adlar in _dis_hat()[kod]:
        ks = {parca_kenar[ESLESME[kod][a]].id for a in adlar}
        assert len(ks) == 1, (kod, adlar, ks)
        k = parca_kenar[ESLESME[kod][adlar[0]]]
        out.append(Kenar(k.id, tuple(yon), [p.id for p in k.parcalar]))
    assert len({k.id for k in out}) == len(out)
    return out


def en_yakin_parcalar(kod: str, kutu, n: int = 2) -> list[str]:
    from mimarlik.eslestirme import nokta_parca_mesafesi
    merkez = ((kutu[0] + kutu[2]) / 2, (kutu[1] + kutu[3]) / 2)
    parcalar = [p for k in gercek_kenarlar(kod).kenarlar for p in k.parcalar]
    return [p.id for p in sorted(parcalar, key=lambda p: nokta_parca_mesafesi(merkez, p))[:n]]


def problem(kod: str, degerler: dict[str, float] | None = None) -> Problem:
    """degerler: sayı adı -> değer (yapay kapatılmış kopyalar için); verilmezse gerçek değerler."""
    bag = bugunku(kod)["bag"]
    sayilar = []
    for ad, deger, kutu in GERCEK[kod]:
        b = bag.get(ad, {})
        adaylar = [x for x in (b.get("parca"), b.get("tik"), *en_yakin_parcalar(kod, kutu)) if x]
        sayilar.append(Sayi(ad, float((degerler or {}).get(ad, deger)), list(dict.fromkeys(adaylar)),
                            b.get("parca"), ESLESME[kod][ad]))
    return Problem(kod, kenarlar(kod), sayilar)
