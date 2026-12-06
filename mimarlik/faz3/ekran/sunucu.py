"""Faz 3 prototip soru ekranı (ayrı sayfa, port 8001; ölçüm ekranından bağımsız, onun kodunu değiştirmez).

    python -m mimarlik.faz3.ekran <foto> <okuma.json> [--port 8001]

Akış (B planı, tasarım 6): 1) iskelet: Aşama 1'in bulduğu duvarlar fotoğrafın üstünde; kullanıcı duvar siler (tıkla),
ekler (iki nokta), "İskelet tamam" der (odalar yeniden bulunur); 2) sorular: Aşama 2'nin soruları tek tek;
3) bitti: plan önizlemesi, oda kapanması, DXF/DWG. Her olay süresiyle `kayitlar/faz3/<ad>.jsonl`'a (gizlilik
hook'unda) yazılır.
"""

import json
import math
import time
import uuid
from pathlib import Path

import cv2
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from mimarlik.faz3.asama1.iskelet_bul import DUGUM_PAYI, iskelet_bul, odalar
from mimarlik.faz3.asama2.akis import Aşama2, Yer
from mimarlik.faz3.asama2.kalinlik import kalinliklar, varsayilanlar
from mimarlik.faz3.cizim import ciz
from mimarlik.faz3.iskelet import Duvar, karakter_yuksekligi

SAYFA = Path(__file__).with_name("sayfa.html")


def _yerler(okuma: dict) -> list[Yer]:
    return [Yer(y["id"], y["kutu"], y["yon"], y["deger"], y.get("adaylar", []), y["emin"], y.get("tur", "olcu"))
            for y in okuma["yerler"]]


def uygulama(foto: Path, okuma: dict, cikti: Path, kayit_kok: Path, ad: str = "kroki") -> FastAPI:
    app = FastAPI()
    # yalnız yerel adla erişim (DNS rebinding ile müşteri fotoğrafı okunamasın); testte "testserver"
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
    bgr = cv2.imread(str(foto))
    try:
        h = karakter_yuksekligi(bgr)
    except ValueError:                       # el yazısı bulunamadı: görsel boyutundan kaba değer
        h = max(bgr.shape[:2]) / 120
    yerler = _yerler(okuma)
    S = {"asama": "iskelet", "isk": iskelet_bul(bgr, [y.kutu for y in yerler], h, ad), "a2": None, "soru": None,
         "sonuc": None, "t": time.time(), "sayac": 0, "oturum": uuid.uuid4().hex[:8], "basladi": False}
    kayit_kok.mkdir(parents=True, exist_ok=True)
    kayit = kayit_kok / f"{ad}.jsonl"

    def olay(tur, **v):
        simdi = time.time()
        with kayit.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"oturum": S["oturum"], "tur": tur, "sure_ms": int((simdi - S["t"]) * 1000), **v},
                               ensure_ascii=False) + "\n")
        S["t"] = simdi

    def sonraki():
        a = S["a2"]
        qs = a.sorular()
        if qs:
            S["soru"] = qs[0]
            return
        t = kalinliklar(S["isk"])
        c = a.coz(a.secim)
        notlar = [f"Kalınlık varsayım: {', '.join(varsayilanlar(S['isk']))}"] if varsayilanlar(S["isk"]) else []
        S["sonuc"] = ciz(S["isk"], c, t, cikti, ad, notlar) | {"kapanma": c.kapanma}
        S["asama"], S["soru"] = "bitti", None
        olay("bitti")

    @app.get("/", response_class=HTMLResponse)
    def ana():
        return SAYFA.read_text(encoding="utf-8")

    @app.get("/foto")
    def foto_ver():
        return FileResponse(foto)

    @app.get("/durum")
    def durum():
        if not S["basladi"]:                       # süre sayacı sayfa ilk açıldığında başlar
            S["basladi"], S["t"] = True, time.time()
            olay("basla")
        isk = S["isk"]
        q = S["soru"]
        return {"asama": S["asama"], "boyut": [bgr.shape[1], bgr.shape[0]],
                "duvarlar": [{"id": w.id, "a": w.a, "b": w.b, "cizgi": w.cizgi} for w in isk.duvarlar],
                "odalar": [o.ad for o in isk.odalar],
                "soru": None if q is None else {"id": q.id, "tur": q.tur, "metin": q.metin,
                                                "secenekler": [str(s) for s in q.secenekler]},
                "sonuc": S["sonuc"] and {k: v for k, v in S["sonuc"].items() if k != "rapor_json"},
                "sayac": S["sayac"]}

    def iskelet_asamasi():
        if S["asama"] != "iskelet":
            raise HTTPException(409, "iskelet aşaması bitti")

    @app.post("/iskelet/sil")
    def sil(g: dict):
        iskelet_asamasi()
        S["isk"].duvarlar = [w for w in S["isk"].duvarlar if w.id != g["id"]]
        S["isk"].acikliklar = [a for a in S["isk"].acikliklar if a.duvar != g["id"]]
        S["sayac"] += 1
        olay("duvar_sil", id=g["id"])
        return durum()

    def yapistir(p):
        """Ucu DUGUM_PAYI·h içindeki duvar ucuna yapıştırır; bir duvarın ortasına düşerse o duvarı böler."""
        pay = DUGUM_PAYI * h
        for w in S["isk"].duvarlar:
            for q in (w.a, w.b):
                if math.dist(p, q) <= pay:
                    return q
        for w in list(S["isk"].duvarlar):
            L = w.boy_px or 1e-9
            ux, uy = (w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L
            t = (p[0] - w.a[0]) * ux + (p[1] - w.a[1]) * uy
            if pay < t < L - pay and abs(-(p[0] - w.a[0]) * uy + (p[1] - w.a[1]) * ux) <= pay:
                q = (w.a[0] + t * ux, w.a[1] + t * uy)
                S["isk"].duvarlar.remove(w)
                S["isk"].duvarlar += [Duvar(w.id + "a", w.a, q, w.cizgi, w.kalinlik_px),
                                      Duvar(w.id + "b", q, w.b, w.cizgi, w.kalinlik_px)]
                return q
        return p

    @app.post("/iskelet/ekle")
    def ekle(g: dict):
        iskelet_asamasi()
        wid = f"e{S['sayac']}"
        a, b = yapistir(tuple(map(float, g["a"]))), yapistir(tuple(map(float, g["b"])))
        S["isk"].duvarlar.append(Duvar(wid, a, b, g.get("cizgi", "tek")))
        S["sayac"] += 1
        olay("duvar_ekle", id=wid, a=g["a"], b=g["b"])
        return durum()

    @app.post("/iskelet/tamam")
    def tamam(g: dict):
        iskelet_asamasi()
        S["isk"].odalar = odalar(S["isk"], h)
        S["sayac"] += 1
        olay("iskelet_tamam", oda=len(S["isk"].odalar))
        S["a2"] = Aşama2(S["isk"], yerler, h, kalinliklar(S["isk"]))
        S["a2"].ara()
        S["asama"] = "sorular"
        sonraki()
        return durum()

    @app.post("/cevap")
    def cevap(g: dict):
        q = S["soru"]
        if q is None or g.get("id") != q.id:
            raise HTTPException(409, "soru değişti")
        v = g.get("cevap")
        if q.tur in ("okuma", "boy"):
            try:
                v = None if v in (None, "") else float(str(v).replace(",", "."))
            except ValueError:
                raise HTTPException(422, "sayı yazın (ör. 86,5)")
        elif q.tur == "aci":
            v = v in (True, "True", "evet", "dik")
        elif q.tur == "baglama":
            v = next((s for s in q.secenekler if str(s) == v), None)
        S["a2"].cevapla(q, v)
        S["sayac"] += 1
        olay("cevap", soru=q.id, soru_turu=q.tur, cevap=str(v))
        S["a2"].ara()
        sonraki()
        return durum()

    @app.get("/dosya/{tur}")
    def dosya(tur: str):
        if tur not in ("dxf", "dwg", "png") or not S["sonuc"] or not S["sonuc"].get(tur) \
                or not Path(S["sonuc"][tur]).exists():
            raise HTTPException(404)
        return FileResponse(S["sonuc"][tur])

    return app
