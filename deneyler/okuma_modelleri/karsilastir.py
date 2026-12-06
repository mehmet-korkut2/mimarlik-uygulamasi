"""Okuma modelleri karşılaştırması: GLM-OCR, PaddleOCR-VL-1.6 (ve Florence tam görsel), 03–07 + i01–i09. Yalnız yerel.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -u deneyler/okuma_modelleri/karsilastir.py <glm|paddle|florence> <tam|karo>
Çıktı: sonuclar/<model>_<düzen>.json  {kod: {"tespitler": [{"metin", "kutu" | None, "aci", "karo"}], "sure_s", "cagri",
"kesik"}}. Kaldığı yerden devam eder (biten kroki atlanır). Çalışırken bilgisayarın uyuması engellenir.

Düzenler (Florence'la aynı): "tam" = bütün görsel, 0°; "karo" = 640 px %30 örtüşen karo × 0/90/180/270°
(`konum_florence/karo_dondurme_03_07.py`). Paddle "Spotting:" ile okur (kutu verir; 0–1000 ölçekli dört köşe),
GLM "Text Recognition:" ile (kutu vermez). Görseller yalnız bellekte; hiçbir yere gönderilmez.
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

from karo_dondurme_03_07 import ACILAR, KARO, geri_cevir, konumlar  # noqa: E402

SINIR = 1024        # token (Florence ile aynı)
KROKILER = {**{k: REPO / "ornekler" / f"{a}.jpg" for k, a in {
    "02": "02_kolay_tek_oda_300x240", "03": "03_orta_egik_duvar", "04": "04_orta_oda2_wc", "05": "05_zor_oda3_balkon",
    "06": "06_zor_salon_balkon", "07": "07_zor_sauna_yan_cekilmis"}.items()},
    **{p.name[:3]: p for p in sorted((REPO / "ornekler" / "internet").glob("i[0-9][0-9]_*"))
       if p.suffix.lower() in (".jpg", ".png")}}
_KUTULU = re.compile(r"(.*?)((?:<\|LOC_\d+\|>){8})", re.S)
_LOC = re.compile(r"<\|LOC_(\d+)\|>")


def uyuma():
    """Windows: çalışırken uyku yok (ES_CONTINUOUS | ES_SYSTEM_REQUIRED)."""
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    except (AttributeError, OSError):
        pass


def paddle_ayristir(ham: str, gen: int, yuk: int) -> list[dict]:
    """'350<|LOC_438|>…(8 belirteç)\\n0,15<|LOC…' → [{"metin", "kutu" (piksel)}]. Belirteçsiz kalan metin kutusuz."""
    ham = re.sub(r"</s>|<\|end_of_sentence\|>|<\|endoftext\|>", "", ham)
    out, son = [], 0
    for m in _KUTULU.finditer(ham):
        metin = m.group(1).strip()
        k = [int(v) for v in _LOC.findall(m.group(2))]
        xs, ys = k[0::2], k[1::2]
        kutu = [min(xs) * gen / 1000, min(ys) * yuk / 1000, max(xs) * gen / 1000, max(ys) * yuk / 1000]
        if metin:
            out.append({"metin": metin, "kutu": kutu})
        son = m.end()
    kalan = _LOC.sub("", ham[son:]).strip()
    out += [{"metin": s.strip(), "kutu": None} for s in kalan.splitlines() if s.strip()]
    return out


class Okuyucu:
    def __init__(self, ad):
        self.ad = ad
        if ad == "glm":
            from modeller import Glm
            self.m = Glm(sinir=SINIR)
        elif ad == "paddle":
            from modeller import Paddle
            self.m = Paddle(sinir=SINIR)
        else:
            from calistir import Florence as _F  # konum_florence/calistir.py
            self.m = _F()

    def oku(self, bgr) -> tuple[list[dict], bool]:
        """→ (tespitler, kesik mi: üretim sınırına vardı)."""
        yuk, gen = bgr.shape[:2]
        if self.ad == "paddle":
            ham = self.m.ham(bgr, "Spotting:")
            return paddle_ayristir(ham, gen, yuk), len(self.m.islemci.tokenizer(ham)["input_ids"]) >= SINIR - 2
        t = self.m.oku(bgr)
        return t, False


def main(argv):
    model, duzen = argv
    cikti = KLASOR / "sonuclar" / f"{model}_{duzen}.json"
    cikti.parent.mkdir(exist_ok=True)
    sonuc = json.loads(cikti.read_text(encoding="utf-8")) if cikti.exists() else {}
    uyuma()
    ok = Okuyucu(model)
    for kod, yol in KROKILER.items():
        if kod in sonuc:
            continue
        bgr = cv2.imread(str(yol))
        yuk, gen = bgr.shape[:2]
        karolar = ([[0, 0, gen, yuk]] if duzen == "tam" else
                   [[x, y, min(gen, x + KARO), min(yuk, y + KARO)] for y in konumlar(yuk) for x in konumlar(gen)])
        acilar = {"0": None} if duzen == "tam" else ACILAR
        tespitler, kesik, cagri, t0 = [], 0, 0, time.perf_counter()
        for i, (x0, y0, x1, y1) in enumerate(karolar):
            parca = bgr[y0:y1, x0:x1]
            for aci, kod_cv in acilar.items():
                g = parca if kod_cv is None else cv2.rotate(parca, kod_cv)
                tes, k = ok.oku(g)
                cagri, kesik = cagri + 1, kesik + k
                for t in tes:
                    kutu = None
                    if t["kutu"] is not None:
                        b = geri_cevir(t["kutu"], aci, x1 - x0, y1 - y0)
                        kutu = [b[0] + x0, b[1] + y0, b[2] + x0, b[3] + y0]
                    tespitler.append({"metin": t["metin"], "kutu": kutu, "aci": aci, "karo": i})
        s = round(time.perf_counter() - t0, 1)
        sonuc[kod] = {"tespitler": tespitler, "sure_s": s, "cagri": cagri, "kesik": kesik}
        print(f"{model} {duzen} {kod}: {cagri} çağrı, {len(tespitler)} tespit, kesik {kesik}, {s} s", flush=True)
        cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
