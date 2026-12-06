"""CubiCasa5K hazır modeliyle duvar bulma (ayrı deney; ürün kodu değişmez, m01'e dokunulmaz).

Model: CubiCasa5K (hg_furukawa_original, 44 kanal: 21 ısı haritası + 12 oda + 11 simge), ağırlık
`model_best_val_loss_var.pkl`. Kod ve ağırlık depoya girmez: `CUBICASA_KOK` (klonlanmış depo, içinde floortrans/)
ve `CUBICASA_AGIRLIK` ortam değişkenleri.

Ayarlar SONUÇ GÖRÜLMEDEN sabitlendi (2026-12-06), doğru iskeletlere bakılarak değiştirilmez:
- CubiCasa örnek defterindeki gibi: giriş RGB, 2·(img/255) − 1; 4 döndürmeli tahmin ortalaması; `get_polygons`
  eşiği 0,2, açıklık türleri [1, 2].
- Görüntü uzun kenarı 1024 px'e küçültülür (CubiCasa planlarının boyutuna yakın; GTX 1650 belleği), 32'nin katına
  beyazla doldurulur; sonuçlar asıl fotoğraf piksellerine geri ölçeklenir.
- Duvar çokgeni → orta çizgi: en küçük alanlı dikdörtgenin uzun ekseni (kısa kenarların orta noktaları).
- Ölçüt: v1 Aşama 1 ile aynı (`deneyler/faz3_prototip/olc.asama1_olc`: Macar eşleme, iki uç ortalaması ≤ 3 h, açı
  ≤ 10°, yalnız çizgili duvarlar). Başarı kümesi 9 kroki; 07 ayrı.
- İki koşul: ham fotoğraf; defter çizgisi silinmiş (`mimarlik.on_isleme.cizgileri_sil`, renk tabanlı; çağrılır,
  değiştirilmez).

    CUBICASA_KOK=... CUBICASA_AGIRLIK=... PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.cubicasa.calistir
"""

import json
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F

from deneyler.faz3_prototip.olc import BASARI_KUMESI, FOTO, REPO, asama1_olc, dogru_iskelet, h_degeri
from mimarlik.faz3.iskelet import Duvar, Iskelet
from mimarlik.on_isleme import cizgileri_sil

KLASOR = Path(__file__).resolve().parent
UZUN_KENAR = 1024
ESIK = 0.2
SPLIT = [21, 12, 11]


def model_yukle():
    import types
    sys.path.insert(0, os.environ["CUBICASA_KOK"])
    for ad in ("lmdb", "svgpathtools"):              # veri yükleyicisinin bağımlılıkları; kullanılmıyor (NC lisanslı
        m = types.ModuleType(ad)                     # kod depoya kopyalanmasın diye yer tutucu)
        m.parse_path = None
        sys.modules.setdefault(ad, m)
    from scipy import stats                          # güncel scipy: mode() tek değer döndürüyor; CubiCasa dizi bekler
    if not getattr(stats.mode, "_cubicasa", False):
        eski = stats.mode
        stats.mode = lambda a, *k, **kw: eski(a, *k, keepdims=True, **kw)
        stats.mode._cubicasa = True
    from floortrans.models.hg_furukawa_original import hg_furukawa_original
    m = hg_furukawa_original(n_classes=51)           # get_model, eğitim başlangıç ağırlığını (model_1427.pth) arar
    m.conv4_ = torch.nn.Conv2d(256, 44, bias=True, kernel_size=1)
    m.upsample = torch.nn.ConvTranspose2d(44, 44, kernel_size=4, stride=4)
    ck = torch.load(os.environ["CUBICASA_AGIRLIK"], map_location="cpu", weights_only=False)
    m.load_state_dict(ck["model_state"])
    return m.eval().cuda()


def tahmin(model, bgr):
    from floortrans.loaders import RotateNTurns
    from floortrans.post_prosessing import get_polygons, split_prediction
    rot = RotateNTurns()
    H, W = bgr.shape[:2]
    s = UZUN_KENAR / max(H, W)
    k = cv2.resize(bgr, (round(W * s), round(H * s)), interpolation=cv2.INTER_AREA)
    h, w = k.shape[:2]
    ph, pw = -(-h // 32) * 32, -(-w // 32) * 32
    k = cv2.copyMakeBorder(k, 0, ph - h, 0, pw - w, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    x = torch.from_numpy(2 * (cv2.cvtColor(k, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0) - 1).permute(2, 0, 1)[None]
    x = x.cuda()
    with torch.no_grad():
        ps = []
        for ileri, geri in [(0, 0), (1, -1), (2, 2), (-1, 1)]:
            p = model(rot(x, "tensor", ileri))
            p = rot(p, "tensor", geri)
            p = rot(p, "points", geri)
            ps.append(F.interpolate(p, size=(ph, pw), mode="bilinear", align_corners=True).cpu())
        pred = torch.mean(torch.cat(ps), 0, True)
    heat, rooms, icons = split_prediction(pred, (ph, pw), SPLIT)
    pol, tur, _, _ = get_polygons((heat, rooms, icons), ESIK, [1, 2])
    duvarlar = []
    for i, (p, t) in enumerate(zip(pol, tur)):
        if t["type"] != "wall":
            continue
        (cx, cy), (a, b), aci = cv2.minAreaRect(np.array(p, np.float32))
        uzun, kisa = (a, b) if a >= b else (b, a)
        r = np.radians(aci if a >= b else aci + 90)
        dx, dy = np.cos(r) * uzun / 2, np.sin(r) * uzun / 2
        A, B = ((cx - dx) / s, (cy - dy) / s), ((cx + dx) / s, (cy + dy) / s)
        duvarlar.append(Duvar(f"c{i}", A, B, "cift", kisa / s))
    return Iskelet("cubicasa", duvarlar)


def main(argv):
    t0 = time.time()
    model = model_yukle()
    kodlar = argv or BASARI_KUMESI + ["07"]
    v1 = json.loads((REPO / "deneyler" / "faz3_prototip" / "sonuclar" / "asama1.json").read_text(encoding="utf-8"))
    sonuc = {}
    print(f"{'kroki':<6}{'v1 F1':>7}{'ham F1':>8}{'P':>6}{'R':>6}{'bulunan':>8}{'sil F1':>8}{'P':>6}{'R':>6}{'bulunan':>8}{'doğru':>6}")
    for kod in kodlar:
        bgr = cv2.imread(str(REPO / FOTO[kod]))
        h, sekil = h_degeri(kod)
        d = dogru_iskelet(kod)
        r = {}
        for ad, girdi in (("ham", bgr), ("cizgi_silinmis", cizgileri_sil(bgr))):
            isk = tahmin(model, girdi)
            o = asama1_olc(isk, d, h, sekil)
            r[ad] = o["duvar"]
        r["v1_f1"] = v1.get(kod, {}).get("duvar", {}).get("f1")
        sonuc[kod] = r
        a, b = r["ham"], r["cizgi_silinmis"]
        print(f"{kod:<6}{str(r['v1_f1']):>7}{a['f1']:>8}{a['kesinlik']:>6}{a['duyarlilik']:>6}{a['bulunan']:>8}"
              f"{b['f1']:>8}{b['kesinlik']:>6}{b['duyarlilik']:>6}{b['bulunan']:>8}{a['dogru']:>6}", flush=True)
    ort = {k: round(float(np.mean([sonuc[x][k]["f1"] for x in BASARI_KUMESI if x in sonuc])), 3)
           for k in ("ham", "cizgi_silinmis")}
    ort["v1"] = round(float(np.mean([sonuc[x]["v1_f1"] for x in BASARI_KUMESI if x in sonuc and sonuc[x]["v1_f1"] is not None])), 3)
    print("başarı kümesi ortalama F1:", ort, f"süre {time.time() - t0:.0f} s")
    sonuc["_ozet"] = {"ortalama_f1": ort, "sure_s": round(time.time() - t0)}
    (KLASOR / "sonuclar").mkdir(exist_ok=True)
    (KLASOR / "sonuclar" / "duvar_f1.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
