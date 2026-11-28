"""python -m mimarlik.ekran [--port 8000]: düzeltme ekranını yalnız bu bilgisayarda (127.0.0.1) başlatır."""

import argparse
from pathlib import Path

import uvicorn

from mimarlik.ekran.ayar import ayar_yukle
from mimarlik.ekran.sunucu import eksik_veriler, uygulama

REPO = Path(__file__).resolve().parents[2]


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="python -m mimarlik.ekran", description="Düzeltme ekranı (yerel)")
    ap.add_argument("--port", type=int, default=8000)
    arg = ap.parse_args(argv)
    ayar = REPO / "ayarlar" / "olcum.json"
    veri = REPO / "veri" / "ekran"
    app = uygulama(veri, REPO / "kayitlar", REPO, ayar)   # ayar bozuksa burada durur, nedenini söyler
    eksik = eksik_veriler(veri, ayar_yukle(ayar)[0])
    if eksik:
        print("Uyarı: okuma verisi henüz yok (bu krokiler atlanır): " + ", ".join(eksik))
    print(f"Düzeltme ekranı: http://127.0.0.1:{arg.port}  (kapatmak için Ctrl+C)")
    uvicorn.run(app, host="127.0.0.1", port=arg.port, log_level="warning")


if __name__ == "__main__":
    main()
