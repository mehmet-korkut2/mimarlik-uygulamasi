"""Düzeltme ekranının FastAPI uygulaması. Yalnız 127.0.0.1'de çalıştırılır (`__main__.py`).

Okuma verisi: `<veri_kok>/<kod>_<kaynak>.json` (ortak biçim). Fotoğraf: `<foto_kok>/<KrokiVerisi.fotograf>`.
Olaylar: `<kayit_kok>/<kişi>/<kroki>.jsonl`.
"""

from pathlib import Path

from fastapi import Body, FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from mimarlik.ekran.kayit import guvenli_ad, olay_yaz
from mimarlik.ekran.veri import KAYNAKLAR, sozluk, yukle

STATIK = Path(__file__).parent / "static"


def _hata(kod: int, mesaj: str) -> JSONResponse:
    return JSONResponse({"hata": mesaj}, status_code=kod)


def uygulama(veri_kok: Path, kayit_kok: Path, foto_kok: Path) -> FastAPI:
    app = FastAPI(title="Düzeltme ekranı")
    app.mount("/static", StaticFiles(directory=STATIK), name="static")

    def veri_yolu(kod: str, kaynak: str) -> Path | None:
        try:
            guvenli_ad(kod, "kroki")
        except ValueError:
            return None
        if kaynak not in KAYNAKLAR:
            return None
        yol = veri_kok / f"{kod}_{kaynak}.json"
        return yol if yol.exists() else None

    @app.get("/")
    def ana_sayfa():
        return FileResponse(STATIK / "index.html")

    @app.get("/api/kroki/{kod}")
    def kroki(kod: str, kaynak: str):
        yol = veri_yolu(kod, kaynak)
        if yol is None:
            return _hata(404, f"Okuma verisi yok: kroki {kod}")
        return sozluk(yukle(yol))

    @app.get("/foto/{kod}")
    def foto(kod: str):
        yol = next((y for k in KAYNAKLAR if (y := veri_yolu(kod, k))), None)
        if yol is None:
            return _hata(404, f"Okuma verisi yok: kroki {kod}")
        goreli = yukle(yol).fotograf
        dosya = (foto_kok / goreli).resolve()
        if foto_kok.resolve() not in dosya.parents or not dosya.is_file():
            return _hata(404, f"Fotoğraf bulunamadı: {goreli}")
        return FileResponse(dosya)

    @app.post("/api/olay")
    def olay(govde: dict = Body(...)):
        try:
            olay_yaz(kayit_kok, govde)
        except ValueError as e:
            return _hata(422, str(e))
        return {"tamam": True}

    return app
