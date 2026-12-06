"""python -m mimarlik.faz3.ekran <foto> <okuma.json> [--port 8001]  (okuma: okuma v3 çıktısı, ekran biçimi)"""

import argparse
import json
from pathlib import Path

import uvicorn

from mimarlik.faz3.ekran.sunucu import uygulama

KOK = Path(__file__).resolve().parents[3]

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("foto")
    p.add_argument("okuma")
    p.add_argument("--port", type=int, default=8001)
    a = p.parse_args()
    ad = Path(a.foto).stem[:20]
    app = uygulama(Path(a.foto), json.loads(Path(a.okuma).read_text(encoding="utf-8")), KOK / "output" / "faz3",
                   KOK / "kayitlar" / "faz3", ad)
    uvicorn.run(app, host="127.0.0.1", port=a.port)
