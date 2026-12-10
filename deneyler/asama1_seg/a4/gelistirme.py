"""A4 (plan Görev 6 Step 4): geliştirme seti krokilerinde (i01, i02, i06–i09) bulunan duvar çizgileri, yalnız gözle.

Doğru cevap yok, ayar yapılmaz. Test krokileri (01–07, i03–i05) ve m01 açılamaz (`gelistirme_tahmin.GELISTIRME`
izin listesi). Görüntü uzun kenarı 2048'e getirilir (seviye veri setleri gibi), Aşama 2 ayarı (`a4/ayarlar.json`).
`h` gerçek krokide bilinmediği için sentetik `gercekci` seviyenin ortanca oranından: h = 0,0138 · 2048 ≈ 28 px.

Çıktı `gorseller/a4/gelistirme/<model>/<k>.jpg` (git dışı): solda duvar olasılığı bindirmesi (kırmızı; 2 kanallı
modelde ölçü kanalı mavi), sağda bulunan duvar parçaları (renkli çizgi, uçlar siyah nokta).

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.a4.gelistirme unet24_v4
"""

import sys
from pathlib import Path

import cv2
import numpy as np

from deneyler.asama1_seg.gelistirme_tahmin import gelistirme_dosyalari

UZUN = 2048
H_ORAN = 0.0138
KLASOR = Path(__file__).resolve().parents[1] / "gorseller" / "a4" / "gelistirme"


def ciz(g, p_d, p_o, isk):
    gri = cv2.cvtColor(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    sol = (gri * 0.6 + 100).clip(0, 255).astype(np.uint8)
    if p_o is not None:
        sol[p_o >= 0.5] = (220, 120, 20)
    sol[p_d >= 0.5] = (30, 30, 230)
    sag = (gri * 0.45 + 140).clip(0, 255).astype(np.uint8)
    rng = np.random.default_rng(0)
    for w in isk.duvarlar:
        r = tuple(int(x) for x in rng.integers(40, 220, 3))
        a, b = tuple(int(round(v)) for v in w.a), tuple(int(round(v)) for v in w.b)
        cv2.line(sag, a, b, r, 4, cv2.LINE_AA)
    for w in isk.duvarlar:
        for q in (w.a, w.b):
            cv2.circle(sag, tuple(int(round(v)) for v in q), 6, (0, 0, 0), -1, cv2.LINE_AA)
    return np.hstack([sol, sag])


def calistir(model_ad: str) -> list[Path]:
    import torch
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.cizgi import maske_iskelet
    from deneyler.asama1_seg.a4.cok_olcek import birlestir_, olcekli
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    from deneyler.asama1_seg.egit import yukle_model
    ayar = ayar_oku()
    m, _ = yukle_model(model_ad)
    iki = m.son.out_channels == 2
    out_d = KLASOR / model_ad
    out_d.mkdir(parents=True, exist_ok=True)
    yazilan = []
    for f in gelistirme_dosyalari():
        g = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_COLOR)
        k = UZUN / max(g.shape[:2])
        g = cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)),
                       interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        h = H_ORAN * UZUN
        with torch.no_grad():
            p_d = birlestir_([olcekli(m, g, u) for u in ayar["uzunlar"]], ayar["birlestir"])
            p_o = birlestir_([olcekli(m, g, u, kanal=1) for u in ayar["uzunlar"]], ayar["birlestir"]) if iki else None
        isk = maske_iskelet(maske_temizle(p_d, h, ayar), h, ayar)
        y = out_d / f"{f.name[:3]}.jpg"
        cv2.imwrite(str(y), ciz(g, p_d, p_o, isk), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(f.name[:3], len(isk.duvarlar), "duvar", flush=True)
        yazilan.append(y)
    return yazilan


if __name__ == "__main__":
    calistir(sys.argv[1] if len(sys.argv) > 1 else "unet24_v4")
