"""Düzeltme ekranının FastAPI uygulaması. Yalnız 127.0.0.1'de çalıştırılır (`__main__.py`).

Okuma verisi: `<veri_kok>/<kod>_<kaynak>.json` (ortak biçim). Fotoğraf: `<foto_kok>/<KrokiVerisi.fotograf>`.
Olaylar: `<kayit_kok>/<kişi>/<kroki>.jsonl`. Kişi başına sıra ve kaynak: ayar dosyası (`ayar.py`).
**Kaynak (A/B) ekrana hiçbir yanıtta gönderilmez;** olaya sunucu ekler (istemcinin gönderdiği yok sayılır).
"""

import json
import re
from pathlib import Path

import cv2

from fastapi import Body, FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from mimarlik.ekran import ayar as ayar_mod
from mimarlik.ekran import kayit as kayit_mod
from mimarlik.ekran.kayit import Cakisma, guvenli_ad, olay_yaz
from mimarlik.ekran import canli as canli_mod
from mimarlik.ekran.veri import KAYNAKLAR, sozluk, yukle

STATIK = Path(__file__).parent / "static"
PLAN_YOK = "Bu kroki için plan henüz kurulamıyor (çok oda / eğik duvar, Faz 3)"
GIZLI = ("kaynak", "rol")   # ekrana hiçbir yanıtta gitmez
HAZIR_ONAYI_GEREK = ("Bitirmek için onay gerekli: \"Eksik sayıları ekledim, yanlışları düzelttim, bu liste AutoCAD'e "
                     "aktarılmaya hazır.\"")


def _hata(kod: int, mesaj: str) -> JSONResponse:
    return JSONResponse({"hata": mesaj}, status_code=kod)


def eksik_veriler(veri_kok: Path, kisiler: dict) -> list[str]:
    """Ayardaki kroki × kaynak için okuma dosyası olmayanlar (başlangıçta uyarı)."""
    gerek = {(kod, ayar_mod.kaynak(k, kod)) for k in kisiler.values() for kod in k.krokiler()}
    return sorted(f"{kod}_{kay}.json" for kod, kay in gerek if not (veri_kok / f"{kod}_{kay}.json").exists())


_INDIR = re.compile(r"^[\w ]+_\d+(_plan\.png|\.dxf|\.dwg)$")


def uygulama(veri_kok: Path, kayit_kok: Path, foto_kok: Path, ayar_yolu: Path, cikti_kok: Path | None = None,
             onizleme_kok: Path | None = None, sor=None, dwg_yazici=None) -> FastAPI:
    """cikti_kok: canlı krokilerin DXF/DWG'si (varsayılan <foto_kok>/output/ekran); onizleme_kok: plan PNG'si
    (varsayılan <foto_kok>/yuklenen). sor: Y2 gerekirse Qwen (varsayılan okuma.qwen_sor)."""
    if cikti_kok is None:
        cikti_kok = foto_kok / "output" / "ekran"
    if onizleme_kok is None:
        onizleme_kok = foto_kok / "yuklenen"
    if sor is None:
        from mimarlik import okuma
        sor = okuma.qwen_sor
    if dwg_yazici is None:
        from mimarlik.dwg import dwg_yaz as dwg_yazici
    kisiler, yedek = ayar_mod.ayar_yukle(ayar_yolu)
    app = FastAPI(title="Düzeltme ekranı")
    app.mount("/static", StaticFiles(directory=STATIK), name="static")

    @app.middleware("http")
    async def onbellek(request, call_next):
        """Ekran dosyaları (sayfa, CSS, JS) her açılışta sunucuya sorulur; değişmediyse 304. Pilotta (2026-12-06)
        tarayıcı güncellemeden sonra eski CSS/JS'i kullandı ve ekran bozuk açıldı."""
        yanit = await call_next(request)
        if request.url.path == "/" or request.url.path.startswith("/static/"):
            yanit.headers["Cache-Control"] = "no-cache"
        return yanit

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
        return kayit_mod.bitti_mi(kayit_kok, kisi, kod)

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

    def govdeden(govde: dict):
        """(Kisi, kod, kaynak) ya da hata yanıtı."""
        kisi, kod = str(govde.get("kisi")), str(govde.get("kroki"))
        sonuc, hata = kisi_kroki(kisi, kod)
        if hata:
            return None, _hata(422, hata)
        return (sonuc[0], kod, sonuc[1]), None

    @app.post("/api/acilis")
    def acilis(govde: dict = Body(...)):
        s, hata = govdeden(govde)
        if hata:
            return hata
        k, kod, kaynak = s
        o = kayit_mod.acilis(kayit_kok, k.ad, kod, kaynak, ayar_mod.rol(k, kod))
        return {"ilk_acilis": o["ilk_acilis"], "acilislar": o["acilislar"]}

    @app.get("/api/gecmis/{kod}")
    def gecmis(kod: str, kisi: str):
        """Önceki olaylar (kaldığın yerden devam için); kaynak ve rol çıkarılır."""
        sonuc, hata = kisi_kroki(kisi, kod)
        if hata:
            return _hata(404, hata)
        olaylar = kayit_mod._onceki(kayit_kok / kisi / f"{kod}.jsonl")
        return [{a: v for a, v in o.items() if a not in GIZLI} for o in olaylar]

    @app.post("/api/ara")
    def ara(govde: dict = Body(...)):
        s, hata = govdeden(govde)
        if hata:
            return hata
        if bitti_mi(s[0].ad, s[1]):
            return _hata(409, "Bu kroki bitirildi")
        try:
            kayit_mod.ara(kayit_kok, s[0].ad, s[1], govde.get("ms"))
        except ValueError as e:
            return _hata(422, str(e))
        return {"tamam": True}

    @app.post("/api/bitti")
    def bitti(govde: dict = Body(...)):
        s, hata = govdeden(govde)
        if hata:
            return hata
        k, kod, kaynak = s
        if bitti_mi(k.ad, kod):
            return _hata(409, "Bu kroki zaten bitirildi")
        if govde.get("hazir_onayi") is not True:   # ölçüm v2: onaysız "Bitti" yok (ekran da göstermez)
            return _hata(422, HAZIR_ONAYI_GEREK)
        try:
            o = kayit_mod.bitir(kayit_kok, k.ad, kod, govde.get("son_sayilar"), yedek,
                                kalan_ms=govde.get("kalan_ms", 0), hazir_onayi=True)
        except ValueError as e:
            return _hata(422, str(e))
        ek = {"toplam_ms": o["toplam_ms"], "yedek_hatasi": o.get("yedek_hatasi")}
        yol = veri_yolu(kod, kaynak)
        veri = yukle(yol) if yol is not None else None
        if veri is None or not veri.plan_kurulabilir or kaynak != "canli":
            return {"plan_mesaji": PLAN_YOK} | ek
        try:   # plan kurmak en iyi çaba: kroki zaten bitti, hata sebebi ekranda görünür
            return plan_uret(k.ad, kod, veri) | ek
        except Exception as e:  # noqa: BLE001
            return {"plan_mesaji": f"Plan kurulamadı: {type(e).__name__}: {e}"} | ek

    def plan_uret(kisi: str, kod: str, veri) -> dict:
        """Canlı kroki: düzeltmelerle planı yeniden kur, DXF (+ DWG) ve önizleme yaz."""
        from araclar.dxf_resim import dxf_resmi
        from mimarlik.dxf_yazici import kaydet as dxf_kaydet
        bgr = cv2.imread(str(foto_kok / veri.fotograf))
        ham_yolu = veri_kok / f"{kod}_canli_ham.json"
        ham = json.loads(ham_yolu.read_text(encoding="utf-8")) if ham_yolu.exists() else None
        olaylar = kayit_mod._onceki(kayit_kok / kisi / f"{kod}.jsonl")
        rapor, baglanamayan = canli_mod.yeniden_coz(bgr, veri, olaylar, ham, sor)
        ad = f"{kisi}_{kod}"
        dxf = dxf_kaydet(rapor["_doc"], cikti_kok / f"{ad}.dxf")
        dwg = dwg_yazici(dxf)
        onizleme_kok.mkdir(parents=True, exist_ok=True)
        dxf_resmi(dxf, onizleme_kok / f"{ad}_plan.png")
        return {"plan_mesaji": None, "kapanma": rapor["kapanma"], "kapali": rapor["kapali"],
                "kapanma_metni": canli_mod.kapanma_metni(rapor["kapanma"]), "baglanamayan": baglanamayan,
                "indir": {"dxf": f"/indir/{ad}.dxf", "dwg": f"/indir/{ad}.dwg" if dwg else None,
                          "png": f"/indir/{ad}_plan.png"}}

    @app.get("/indir/{dosya}")
    def indir(dosya: str):
        if not _INDIR.match(dosya):
            return _hata(404, "Dosya yok")
        yol = (onizleme_kok if dosya.endswith(".png") else cikti_kok) / dosya
        if not yol.is_file():
            return _hata(404, "Dosya yok")
        return FileResponse(yol, filename=None if dosya.endswith(".png") else dosya)

    @app.post("/api/olay")
    def olay(govde: dict = Body(...)):
        sonuc, hata = kisi_kroki(str(govde.get("kisi")), str(govde.get("kroki")))
        if hata:
            return _hata(422, hata)
        k, kaynak = sonuc
        if bitti_mi(k.ad, govde["kroki"]):
            return _hata(409, "Bu kroki bitirildi; değişiklik kaydedilmez")
        try:
            olay_yaz(kayit_kok, {**govde, "kaynak": kaynak, "rol": ayar_mod.rol(k, govde["kroki"])})
        except Cakisma as e:
            return _hata(409, str(e))
        except ValueError as e:
            return _hata(422, str(e))
        return {"tamam": True}

    return app
