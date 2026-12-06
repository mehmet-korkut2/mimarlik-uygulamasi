"""Görev 3 ölçümü: doğru iskelette her yazılı sayının hedefi (duvar ya da parça) için öneri sırası.

Kullanıcı doğru ölçünün sayı sırasıyla hedefleri çizer; her hedefte okuma v3 yerlerinden öneri (kullanılmışlar hariç):
ilk önerinin ilk değeri yazılı değerse "kabul" (Enter), ilk 3 önerinin herhangi bir alternatifi yazılı değerse "seç",
değilse "yaz" (elle). Kabul / seçilen yer kullanılmış olur. Üst sınır: yazılı değeri hiçbir yer okumuyor ("okunmamış").
Ölçü çizgisi uyumu (bonus 3) ilk çalıştırmada v1 puanıyla birebir aynı sonucu verdi ve kaldırıldı (oneri.py).
"Yakında okunmuş": yazılı değeri, hedefe puanı ≤ 10 olan bir yer okuyor (önerinin ulaşabileceği üst sınır).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_v2.oneri_olc
"""

import json
from pathlib import Path

import mimarlik.faz3.oneri as on
from deneyler.faz3_prototip.asama2_dogru import deger, parca_esle
from deneyler.faz3_prototip.dogru_olcu import yukle_olcu
from deneyler.faz3_prototip.olc import REPO, TUM, dogru_iskelet, h_degeri
from mimarlik.faz3.asama2.akis import Yer
from mimarlik.faz3.asama2.cozucu import parca_bolutleri, parcalar
from mimarlik.faz3.asama2.sayilar import birim_tahmini

KLASOR = Path(__file__).resolve().parent


def _tutar(a, v):
    """Kullanıcı fotoğraftaki sayıyı okur: öneri ancak yazılı değerin kendisiyse doğru (v1 kâhinindeki %3 tolerans
    410 yazılı yerde 400'ü kabul ediyordu)."""
    return abs(a - v) <= 0.5


def hedefler(kod, isk, olcu):
    """[(yazılı cm, p, q, kalınlık px)] — hedefi tek duvar ya da parça olan sayılar."""
    pb, par = parca_bolutleri(isk), parcalar(isk)
    ws = {w.id: w for w in isk.duvarlar}
    out = []
    for yazilan, hedef, *_ in olcu["sayilar"]:
        v = deger(yazilan, kod)
        if v is None:
            continue
        if isinstance(hedef, str) and hedef in ws:
            w = ws[hedef]
            out.append((v, w.a, w.b, w.kalinlik_px or 0.0))
        elif isinstance(hedef, tuple) and hedef[0] in ws and isinstance(hedef[1], int):
            k = parca_esle(olcu["duvarlar"][hedef[0]], par[hedef[0]]).get(hedef[1])
            if k is not None:
                p, q, _ = pb[hedef[0]][k]
                out.append((v, p, q, ws[hedef[0]].kalinlik_px or 0.0))
    return out


def olc(kod):
    isk, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    h, _ = h_degeri(kod)
    d = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))
    yerler = [Yer(y["id"], y["kutu"], y["yon"], y["deger"], y.get("adaylar", []), y["emin"], y.get("tur", "olcu"))
              for y in d["yerler"]]
    birim = birim_tahmini([y.deger for y in yerler if y.deger])
    sayac = {"kabul": 0, "sec": 0, "yaz": 0, "yakinda_okunmus": 0}
    kullanilan = set()
    for v, p, q, k in hedefler(kod, isk, olcu):
        if any(_tutar(a, v) for x in on.oneriler(p, q, yerler, h, birim, n=999) for a in x.alternatifler):
            sayac["yakinda_okunmus"] += 1
        o = on.oneriler(p, q, yerler, h, birim, kullanilan)
        if o and o[0].deger_cm is not None and _tutar(o[0].deger_cm, v):
            sayac["kabul"] += 1
            kullanilan.add(o[0].yer_id)
            continue
        sec = next((x for x in o if any(_tutar(a, v) for a in x.alternatifler)), None)
        if sec:
            sayac["sec"] += 1
            kullanilan.add(sec.yer_id)
        else:
            sayac["yaz"] += 1
    sayac["hedef"] = sum(sayac[x] for x in ("kabul", "sec", "yaz"))
    return sayac


def main():
    sonuc = {}
    print(f"{'kroki':<6}{'hedef':>6}{'yakında okunmuş':>16}{'kabul':>7}{'seç':>5}{'yaz':>5}")
    top = [0, 0, 0, 0, 0]
    for kod in TUM:
        r = sonuc[kod] = olc(kod)
        print(f"{kod:<6}{r['hedef']:>6}{r['yakinda_okunmus']:>16}{r['kabul']:>7}{r['sec']:>5}{r['yaz']:>5}")
        if kod != "07":
            top = [a + r[k] for a, k in zip(top, ("hedef", "yakinda_okunmus", "kabul", "sec", "yaz"))]
    print("toplam (07 hariç): hedef, yakında okunmuş, kabul, seç, yaz =", top)
    (KLASOR / "sonuclar" / "oneri.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
