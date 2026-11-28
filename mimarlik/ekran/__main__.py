"""python -m mimarlik.ekran [--port 8000]: düzeltme ekranını yalnız bu bilgisayarda (127.0.0.1) başlatır."""

import argparse
from pathlib import Path

import uvicorn

from mimarlik.ekran.sunucu import uygulama

REPO = Path(__file__).resolve().parents[2]


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="python -m mimarlik.ekran", description="Düzeltme ekranı (yerel)")
    ap.add_argument("--port", type=int, default=8000)
    arg = ap.parse_args(argv)
    app = uygulama(REPO / "veri" / "ekran", REPO / "kayitlar", REPO)
    print(f"Düzeltme ekranı: http://127.0.0.1:{arg.port}  (kapatmak için Ctrl+C)")
    uvicorn.run(app, host="127.0.0.1", port=arg.port, log_level="warning")


if __name__ == "__main__":
    main()
