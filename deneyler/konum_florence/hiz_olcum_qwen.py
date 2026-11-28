"""Qwen çağrısının süresi nereye gidiyor (`RAPOR_03_07.md` bölüm 13). Bir krokinin karoları, yalnız 0°, bölüm 12'nin
çağrısıyla aynı (sınır 300). Ollama'nın sayaçları kaydedilir: görseli + istemi işleme (prompt_eval) ve yazı üretme
(eval, token sayısı). Görseller yalnız bellekte.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -u deneyler/konum_florence/hiz_olcum_qwen.py [kod] [sınır]
Çıktı: sonuclar/hiz_olcum_qwen.json
"""

import json
import sys
import time

from karo_dondurme_03_07 import KARO, konumlar
from okuma_03_07 import KLASOR, REPO, gorsel

sys.path.insert(0, str(REPO))
CIKTI = KLASOR / "sonuclar" / "hiz_olcum_qwen.json"


def main():
    import ollama
    from mimarlik import okuma
    kod = sys.argv[1] if len(sys.argv) > 1 else "04"
    sinir = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    bgr = gorsel(kod)
    yuk, gen = bgr.shape[:2]
    karolar = [[x, y, min(gen, x + KARO), min(yuk, y + KARO)] for y in konumlar(yuk) for x in konumlar(gen)]
    kayit = []
    for i, (x0, y0, x1, y1) in enumerate(karolar):
        t0 = time.perf_counter()
        c = ollama.chat(model=okuma.MODEL,
                        messages=[{"role": "user", "content": okuma.ISTEM_SAYILAR,
                                   "images": [okuma.png(bgr[y0:y1, x0:x1])]}],
                        options={"num_ctx": okuma.NUM_CTX, "num_predict": sinir}, keep_alive="10m")
        s = {"karo": i, "duvar_s": round(time.perf_counter() - t0, 1),
             "yukleme_s": round((c.load_duration or 0) / 1e9, 1),
             "girdi_token": c.prompt_eval_count, "girdi_s": round((c.prompt_eval_duration or 0) / 1e9, 1),
             "cikti_token": c.eval_count, "cikti_s": round((c.eval_duration or 0) / 1e9, 1),
             "kesik": c.done_reason == "length", "ham": c.message.content}
        kayit.append(s)
        print({k: v for k, v in s.items() if k != "ham"}, flush=True)
    CIKTI.write_text(json.dumps({"kod": kod, "sinir": sinir, "cagrilar": kayit}, ensure_ascii=False, indent=1),
                     encoding="utf-8")


if __name__ == "__main__":
    main()
