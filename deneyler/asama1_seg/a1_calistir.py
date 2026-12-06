"""A1 ölçümü: 9 test krokisinde (+ 07 ayrı) ön işleme, bir kez; eşikler `on_isleme.py`'de önceden sabit.

Her kroki: `on_isle` (görseller `gorseller/<kod>/`, git dışı), doğru iskelet aynı 3×3 matrisle taşınır. Ölçüler:
- adım adım "gerçek duvar çizgisi korunma" (`murekkep_kapsama`) ve "gürültü" (duvar bandı dışındaki mürekkep payı);
  bir adım korunmayı bir öncekine göre > 0,02 düşürürse KAYIP olarak işaretlenir (eşik kurcalanmaz, raporlanır);
- karşılaştırma: v1 maskesi (`iskelet_bul.maske`) aynı ölçülerle;
- son maske v1 boru hattından iki sırayla (v1: ince → çift; A0: çift → ince) geçirilir: kapsanan duvar (adım adım),
  duvar F1 (v1 ölçütü), oda. A0'ın iki sırası da raporlanır (sıra seçimi test verisine bakılarak yapılmaz).

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.asama1_seg.a1_calistir
"""

import copy
import json
import math
from pathlib import Path

import cv2
import numpy as np

import mimarlik.faz3.asama1.iskelet_bul as ib
from deneyler.asama1_seg.olcum import gurultu, murekkep_kapsama, v1_asamalari
from deneyler.asama1_seg.on_isleme import on_isle
from deneyler.faz3_prototip.olc import BASARI_KUMESI, FOTO, REPO, dogru_iskelet, h_degeri
from mimarlik.faz3.iskelet import koyuluk

KLASOR = Path(__file__).resolve().parent
KAYIP = 0.02


def tasi(d, M):
    d = copy.deepcopy(d)
    olcek = math.sqrt(abs(np.linalg.det(M[:2, :2]))) if M is not None else 1.0
    T = lambda p: tuple(cv2.perspectiveTransform(np.array([[p]], np.float32), M)[0, 0].tolist())  # noqa: E731
    for w in d.duvarlar:
        w.a, w.b = T(w.a), T(w.b)
        if w.kalinlik_px:
            w.kalinlik_px *= olcek
    for o in d.acikliklar:
        o.a, o.b = T(o.a), T(o.b)
    return d


def main():
    sonuc = {}
    for kod in BASARI_KUMESI + ["07"]:
        bgr = cv2.imread(str(REPO / FOTO[kod]))
        h, sekil = h_degeri(kod)
        d0 = dogru_iskelet(kod)
        yer = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))["yerler"]
        kutular = [y["kutu"] for y in yer]
        # v1 maskesi (orijinal koordinatlar)
        mv1 = ib.maske(bgr, kutular, h)
        r = {"v1_maske": {"korunma": round(murekkep_kapsama(mv1, d0, h), 3), "gurultu": round(gurultu(mv1, d0, h), 3)}}
        a1 = on_isle(bgr, h, kutular, KLASOR / "gorseller" / kod)
        d = tasi(d0, a1["M"])
        adimlar, onceki, kayip = {}, None, []
        for ad, m in a1["ara"].items():
            k_ = murekkep_kapsama(m, d, h)
            adimlar[ad] = {"korunma": round(k_, 3), "gurultu": round(gurultu(m, d, h), 3),
                           "murekkep_px": int(m.sum())}
            if onceki is not None and onceki - k_ > KAYIP:
                kayip.append(f"{ad}: {onceki:.3f} → {k_:.3f}")
            onceki = k_
        r["a1_adimlar"], r["kayip"], r["bilgi"] = adimlar, kayip, a1["bilgi"]
        k = koyuluk(a1["bgr"])
        r["a1_v1sira"] = v1_asamalari(a1["maske"], k, h, d, sekil, "v1", kod)
        r["a1_a0sira"] = v1_asamalari(a1["maske"], k, h, d, sekil, "a0", kod)
        sonuc[kod] = r
        s = adimlar
        print(f"{kod:<5} v1 maske korunma {r['v1_maske']['korunma']:.2f} gürültü {r['v1_maske']['gurultu']:.2f} | A1 "
              + " ".join(f"{a}:{v['korunma']:.2f}/{v['gurultu']:.2f}" for a, v in s.items())
              + f" | kayıp {kayip or '-'} | F1 v1sıra {r['a1_v1sira']['f1']} a0sıra {r['a1_a0sira']['f1']}"
              f" | {a1['bilgi']}", flush=True)
    (KLASOR / "sonuclar" / "a1.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=float),
                                                encoding="utf-8")


if __name__ == "__main__":
    main()
