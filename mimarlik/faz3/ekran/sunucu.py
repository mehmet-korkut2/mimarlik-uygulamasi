"""Faz 3 ekranı, yöntem v2 (ayrı sayfa, port 8001; ölçüm ekranından bağımsız, onun kodunu değiştirmez).

    python -m mimarlik.faz3.ekran <foto> <okuma.json> [--port 8001]

Akış (`mimarlik/faz3/oturum.py`): 1) çizim: kullanıcı köşelere tıklayarak duvarları çizer (mürekkebe oturur), her
duvar çizilince yanındaki okuma v3 sayıları önerilir (Enter: kabul); Aşama 1'in bulduğu duvarlar soluk öneri; kapı /
pencere / boşluk, zincir ölçü, geri al; 2) denetim: yalnız tutarsızlıklar sorulur; 3) bitti: plan, DXF / DWG.
Her olay süresiyle ve oturumun başından geçen toplam süreyle `kayitlar/faz3/<ad>.jsonl`'a (gizlilik hook'unda) yazılır.
v1 akışı (otomatik iskelet + düzeltme): git `0769454`.
"""

import json
import time
import uuid
from pathlib import Path

import cv2
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from mimarlik.faz3.asama1.iskelet_bul import iskelet_bul
from mimarlik.faz3.asama2.akis import Yer
from mimarlik.faz3.asama2.cozucu import parca_bolutleri
from mimarlik.faz3.iskelet import karakter_yuksekligi, koyuluk
from mimarlik.faz3.oneri import oneri_duvarlari
from mimarlik.faz3.oturum import Oturum

SAYFA = Path(__file__).with_name("sayfa.html")


def _yerler(okuma: dict) -> list[Yer]:
    return [Yer(y["id"], y["kutu"], y["yon"], y["deger"], y.get("adaylar", []), y["emin"], y.get("tur", "olcu"))
            for y in okuma["yerler"]]


def _nokta(v) -> tuple[float, float]:
    try:
        x, y = float(v[0]), float(v[1])
    except (TypeError, ValueError, IndexError):
        raise HTTPException(422, "nokta [x, y] olmalı")
    return x, y


def _sayi(v) -> float | None:
    if v in (None, ""):
        return None
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        raise HTTPException(422, "sayı yazın (ör. 86,5)")


def uygulama(foto: Path, okuma: dict, cikti: Path, kayit_kok: Path, ad: str = "kroki",
             asama1: bool = True, rehber: dict | None = None) -> FastAPI:
    app = FastAPI()
    # yalnız yerel adla erişim (DNS rebinding ile müşteri fotoğrafı okunamasın); testte "testserver"
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
    bgr = cv2.imread(str(foto))
    try:
        h = karakter_yuksekligi(bgr)
    except ValueError:                       # el yazısı bulunamadı: görsel boyutundan kaba değer
        h = max(bgr.shape[:2]) / 120
    yerler = _yerler(okuma)
    ot = Oturum(koyuluk(bgr), h, yerler, kroki=ad)
    oneri_duvar = []
    if asama1:                               # Aşama 1: yalnız soluk öneri
        try:
            ham = [(w.a, w.b) for w in iskelet_bul(bgr, [y.kutu for y in yerler], h, ad).duvarlar if w.cizgi != "yok"]
            oneri_duvar = [{"a": a, "b": b} for a, b in oneri_duvarlari(ham, h)]
        except Exception:                    # öneri olmadan da çizilebilir
            oneri_duvar = []
    S = {"t": time.time(), "t0": None, "sayac": 0, "oturum": uuid.uuid4().hex[:8], "soru": None, "sonuc": None}
    kayit_kok.mkdir(parents=True, exist_ok=True)
    kayit = kayit_kok / f"{ad}.jsonl"

    def olay(tur, **v):
        simdi = time.time()
        with kayit.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"oturum": S["oturum"], "tur": tur, "sure_ms": int((simdi - S["t"]) * 1000),
                                "toplam_ms": int((simdi - (S["t0"] or simdi)) * 1000), **v},
                               ensure_ascii=False) + "\n")
        S["t"] = simdi

    def islem(tur, **v):
        S["sayac"] += 1
        olay(tur, **v)

    def oneri_json(P, Q):
        return [{"yer": o.yer_id, "metin": o.metin, "deger": o.deger_cm, "alternatifler": o.alternatifler[:4],
                 "kutu": next(y.kutu for y in yerler if y.id == o.yer_id)} for o in ot.oneriler(P, Q)]

    def sonraki_soru():
        S["soru"] = ot.soru()
        if S["soru"] is None and ot.asama == "denetim":
            S["sonuc"] = ot.bitir(cikti, ad)
            S["notlar"] = ot.notlar(ot.coz())
            olay("bitti", islem=S["sayac"])

    def durum(**ek):
        q = S["soru"]
        pb = parca_bolutleri(ot.isk) if ot.isk.duvarlar else {}
        return {"asama": ot.asama, "boyut": [bgr.shape[1], bgr.shape[0]], "h": h,
                "duvarlar": [{"id": w.id, "a": w.a, "b": w.b, "cizgi": w.cizgi, "kalinlik_px": w.kalinlik_px,
                              "kalinlik_cm": ot.kalinlik_yazili.get(w.id),
                              "parcalar": [{"P": p, "Q": q_, "tur": t} for p, q_, t in pb.get(w.id, [])]}
                             for w in ot.isk.duvarlar],
                "acikliklar": [{"id": o.id, "duvar": o.duvar, "a": o.a, "b": o.b, "tur": o.tur}
                               for o in ot.isk.acikliklar],
                "atamalar": [{"P": x.P, "Q": x.Q, "deger": x.deger, "kaynak": x.kaynak, "yer": x.yer}
                             for x in ot.atamalar],
                "mesafeler": [{"w1": m.w1, "w2": m.w2, "deger": m.deger} for m in ot.mesafeler],
                "oneri_duvarlar": [o for o in oneri_duvar if ot._cakisan(o["a"], o["b"]) is None]
                if ot.asama == "cizim" else [],
                "acik_uclar": ot.acik_uclar() if ot.asama == "cizim" else [],
                "odalar": [o.ad for o in ot.isk.odalar],
                "soru": None if q is None else {
                    "id": q.id, "tur": q.tur, "metin": q.metin, "hedef": q.hedef,
                    "secenekler": [s if isinstance(s, str) else list(s) if isinstance(s, tuple) else s
                                   for s in q.secenekler],
                    "atamalar": {s[0]: {"P": ot.atamalar[int(s[0][1:])].P, "Q": ot.atamalar[int(s[0][1:])].Q,
                                        "deger": ot.atamalar[int(s[0][1:])].deger}
                                 for s in q.secenekler if isinstance(s, tuple)}},
                "sonuc": S["sonuc"] and {k: v for k, v in S["sonuc"].items() if k != "rapor_json"},
                "notlar": S.get("notlar", []), "sayac": S["sayac"],
                "toplam_s": round(time.time() - S["t0"]) if S["t0"] else 0, **ek}

    def cizim():
        if ot.asama != "cizim":
            raise HTTPException(409, "çizim aşaması bitti")

    @app.get("/", response_class=HTMLResponse)
    def ana():
        return SAYFA.read_text(encoding="utf-8")

    @app.get("/foto")
    def foto_ver():
        return FileResponse(foto)

    @app.get("/durum")
    def durum_ver():
        if S["t0"] is None:                  # süre sayacı sayfa ilk açıldığında başlar
            S["t0"] = S["t"] = time.time()
            olay("basla")
        return durum()

    @app.post("/duvar")
    def duvar(g: dict):
        cizim()
        try:
            w = ot.duvar_ekle(_nokta(g.get("a")), _nokta(g.get("b")), otur=bool(g.get("otur", True)),
                              uzat=bool(g.get("oneri1")))
        except ValueError as e:
            raise HTTPException(422, str(e))
        islem("duvar_ekle", id=w.id, tik=[g.get("a"), g.get("b")], oneri1=bool(g.get("oneri1")))
        return durum(son=w.id, oneri=oneri_json(w.a, w.b))

    @app.post("/duvar/uc")
    def uc(g: dict):
        cizim()
        try:
            ot.uc_tasi(g.get("id"), g.get("uc"), _nokta(g.get("p")))
        except (ValueError, StopIteration) as e:
            raise HTTPException(422, str(e) or "duvar yok")
        islem("uc_tasi", id=g["id"], uc=g["uc"])
        return durum()

    @app.get("/rehber")
    def rehber_ver():
        return rehber or {"adimlar": []}

    @app.post("/rehber/olay")
    def rehber_olay(g: dict):
        olay("rehber", adim=str(g.get("adim"))[:40])
        return {"ok": True}

    @app.post("/duvar/sil")
    def sil(g: dict):
        cizim()
        if not any(w.id == g.get("id") for w in ot.isk.duvarlar):
            raise HTTPException(422, "duvar yok")
        ot.duvar_sil(g["id"])
        islem("duvar_sil", id=g["id"])
        return durum()

    @app.post("/duvar/tur")
    def tur(g: dict):
        cizim()
        try:
            ot.tur_degistir(g.get("id"), g.get("cizgi"), _sayi(g.get("kalinlik_cm")))
        except (ValueError, StopIteration) as e:
            raise HTTPException(422, str(e) or "duvar yok")
        islem("duvar_tur", id=g["id"], cizgi=g["cizgi"], kalinlik_cm=g.get("kalinlik_cm"))
        return durum()

    @app.post("/aciklik")
    def aciklik(g: dict):
        cizim()
        try:
            o = ot.aciklik_ekle(g.get("duvar"), _nokta(g.get("a")), _nokta(g.get("b")), g.get("tur"))
        except (ValueError, StopIteration) as e:
            raise HTTPException(422, str(e) or "duvar yok")
        islem("aciklik", id=o.id, duvar=o.duvar, aciklik_turu=o.tur)
        return durum()

    @app.post("/oneri")
    def oneri(g: dict):
        cizim()
        return {"oneri": oneri_json(_nokta(g.get("P")), _nokta(g.get("Q")))}

    @app.post("/ata")
    def ata(g: dict):
        cizim()
        try:
            ot.ata(_nokta(g.get("P")), _nokta(g.get("Q")), _sayi(g.get("deger")), str(g.get("kaynak", "yaz")),
                   g.get("yer"))
        except ValueError as e:
            raise HTTPException(422, str(e))
        islem("ata", kaynak=g.get("kaynak", "yaz"), deger=g.get("deger"), yer=g.get("yer"))
        return durum()

    @app.post("/mesafe")
    def mesafe(g: dict):
        cizim()
        v = _sayi(g.get("deger"))
        if v is None:
            raise HTTPException(422, "sayı yazın")
        try:
            ot.mesafe_ekle(g.get("w1"), g.get("w2"), v)
        except StopIteration:
            raise HTTPException(422, "duvar yok")
        islem("mesafe", w1=g["w1"], w2=g["w2"], deger=v)
        return durum()

    @app.post("/geri")
    def geri(g: dict):
        cizim()
        if ot.geri_al():
            islem("geri")
        return durum()

    @app.post("/cizim/tamam")
    def tamam(g: dict):
        cizim()
        if not ot.isk.duvarlar:
            raise HTTPException(422, "önce duvar çizin")
        try:
            ot.cizim_tamam(acik_uc_kabul=bool(g.get("acik_uc_kabul")))
        except ValueError as e:
            olay("cizim_tamam_red", neden=str(e))
            raise HTTPException(422, str(e))
        islem("cizim_tamam", duvar=len(ot.isk.duvarlar), oda=len(ot.isk.odalar), atama=len(ot.atamalar))
        sonraki_soru()
        return durum()

    @app.post("/cevap")
    def cevap(g: dict):
        q = S["soru"]
        if q is None or g.get("id") != q.id:
            raise HTTPException(409, "soru değişti")
        v = g.get("cevap")
        if q.tur == "boy":
            v = _sayi(v)
        try:
            ot.cevapla(q, v)
        except ValueError as e:
            raise HTTPException(422, str(e))
        islem("cevap", soru=q.id, soru_turu=q.tur, cevap=str(v))
        sonraki_soru()
        return durum()

    @app.get("/dosya/{tur}")
    def dosya(tur: str):
        if tur not in ("dxf", "dwg", "png") or not S["sonuc"] or not S["sonuc"].get(tur) \
                or not Path(S["sonuc"][tur]).exists():
            raise HTTPException(404)
        if tur in ("dxf", "dwg"):
            olay("indir", dosya=tur, islem=S["sayac"])
        return FileResponse(S["sonuc"][tur])

    return app
