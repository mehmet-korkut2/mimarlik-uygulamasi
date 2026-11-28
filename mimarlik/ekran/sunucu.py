"""Düzeltme ekranının FastAPI uygulaması. Yalnız 127.0.0.1'de çalıştırılır (`__main__.py`).

Okuma verisi: `<veri_kok>/<kod>_<kaynak>.json` (ortak biçim). Fotoğraf: `<foto_kok>/<KrokiVerisi.fotograf>`.
Olaylar: `<kayit_kok>/<kişi>/<kroki>.jsonl`. Kişi başına sıra ve kaynak: ayar dosyası (`ayar.py`).
**Kaynak (A/B) ekrana hiçbir yanıtta gönderilmez;** olaya sunucu ekler (istemcinin gönderdiği yok sayılır).
"""

import json
from pathlib import Path

from fastapi import Body, FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from mimarlik.ekran import ayar as ayar_mod
from mimarlik.ekran.kayit import Cakisma, guvenli_ad, olay_yaz
from mimarlik.ekran.veri import KAYNAKLAR, sozluk, yukle

STATIK = Path(__file__).parent / "static"


def _hata(kod: int, mesaj: str) -> JSONResponse:
    return JSONResponse({"hata": mesaj}, status_code=kod)


def eksik_veriler(veri_kok: Path, kisiler: dict) -> list[str]:
    """Ayardaki kroki × kaynak için okuma dosyası olmayanlar (başlangıçta uyarı)."""
    gerek = {(kod, ayar_mod.kaynak(k, kod)) for k in kisiler.values() for kod in k.krokiler()}
    return sorted(f"{kod}_{kay}.json" for kod, kay in gerek if not (veri_kok / f"{kod}_{kay}.json").exists())


def uygulama(veri_kok: Path, kayit_kok: Path, foto_kok: Path, ayar_yolu: Path) -> FastAPI:
    kisiler, _yedek = ayar_mod.ayar_yukle(ayar_yolu)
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

    def kisi_kroki(kisi: str, kod: str):
        """(Kisi, kaynak) ya da hata metni."""
        k = kisiler.get(kisi)
        if k is None:
            return None, f"Bilinmeyen kişi: {kisi}"
        if kod not in k.krokiler():
            return None, f"Kroki {kod} bu kişinin listesinde yok"
        return (k, ayar_mod.kaynak(k, kod)), None

    def bitti_mi(kisi: str, kod: str) -> bool:
        ozet = kayit_kok / kisi / f"{kod}_ozet.json"
        return ozet.exists() and bool(json.loads(ozet.read_text(encoding="utf-8")).get("bitis"))

    @app.get("/")
    def ana_sayfa():
        return FileResponse(STATIK / "index.html")

    @app.get("/api/kisiler")
    def kisi_listesi():
        return list(kisiler)

    @app.get("/api/oturum/{kisi}")
    def oturum(kisi: str):
        k = kisiler.get(kisi)
        if k is None:
            return _hata(404, f"Bilinmeyen kişi: {kisi}")
        return [{"kod": kod, "rol": ayar_mod.rol(k, kod),
                 "hazir": veri_yolu(kod, ayar_mod.kaynak(k, kod)) is not None, "bitti": bitti_mi(kisi, kod)}
                for kod in k.krokiler()]

    @app.get("/api/kroki/{kod}")
    def kroki(kod: str, kisi: str):
        sonuc, hata = kisi_kroki(kisi, kod)
        if hata:
            return _hata(404, hata)
        yol = veri_yolu(kod, sonuc[1])
        if yol is None:
            return _hata(404, f"Okuma verisi yok: kroki {kod}")
        d = sozluk(yukle(yol))
        del d["kaynak"]
        return d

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
        sonuc, hata = kisi_kroki(str(govde.get("kisi")), str(govde.get("kroki")))
        if hata:
            return _hata(422, hata)
        k, kaynak = sonuc
        try:
            olay_yaz(kayit_kok, {**govde, "kaynak": kaynak, "rol": ayar_mod.rol(k, govde["kroki"])})
        except Cakisma as e:
            return _hata(409, str(e))
        except ValueError as e:
            return _hata(422, str(e))
        return {"tamam": True}

    return app
