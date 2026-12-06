"""Görev 6: kâhinli benzetim. Kâhin, ekran oturumunu (`mimarlik.faz3.oturum.Oturum`) kullanıcı gibi kullanır.

Çizim: doğru iskeletin her duvarı, uçlara ±0,5 h düzgün gürültülü tıklamayla (zincir sürüyorsa tek tık); çizgi türü
yanlış oturduysa değiştirir (seç + düğme). Açıklıklar: duvar üstünde iki tık (+ kip). Sayılar (doğru ölçünün yazılı
sayıları, kâhin fotoğrafta yazılı değeri bilir): bütün duvar → öneri (yeni çizilmiş duvarda seçim gerekmez), parça →
seç + parça düğmesi; ilk öneri doğruysa Enter (kabul), ilk 3'ün alternatiflerinde varsa tık (seç), yoksa yazar.
Zincir toplamı → uçlarını kapsayan aralık; iki duvar arası → zincir ölçü (kip + 2 tık + yaz); kalınlık → seç + yaz.
Denetim soruları doğru cevaptan: açı (EGIK listesi), boy (doğru iç ölçü; Bilinmez → "bilmiyorum"), kapanma (değeri
yazılı değerden farklı olan şüpheli; yoksa "krokide böyle").

Ölçüler (tasarım 3, önceden): işlem sayısı ve tahmini süre (5,5 s/işlem, v1 ölçümünden; kaba), iskelet düzeyinde
oda eşleşmesi (IoU ≥ 0,5) ve yazılı/türetilmiş boylar ≤ 2 cm, sessiz hata (> 2 cm ve KONTROL'de adı geçmeyen), DXF
düzeyinde doğru sayılarla çizilmiş doğru plana karşı (`karsilastir`). 07 ölçüt dışı.
Yanlılık: kâhin hiç yanlış tıklamaz, öneriyi hep doğru tanır, iskeleti doğru bilir; gerçek kullanıcıda süre uzar.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_v2.benzetim [kod ...]
"""

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

from deneyler.faz3_prototip.asama2_dogru import deger, dik_cevaplari, kisitlar as dogru_kisitlar, parca_esle
from deneyler.faz3_prototip.dogru_olcu import B, sayi, yukle_olcu
from deneyler.faz3_prototip.dogru_olcu.egik import EGIK
from deneyler.faz3_prototip.olc import FOTO, REPO, TUM, asama1_olc, dogru_iskelet, geometri_olc, h_degeri
from deneyler.faz3_v2.karsilastir import karsilastir
from mimarlik.faz3.asama2.akis import Yer
from mimarlik.faz3.asama2.cozucu import cozu, parca_bolutleri, parcalar
from mimarlik.faz3.asama2.kalinlik import kalinliklar
from mimarlik.faz3.cizim import ciz
from mimarlik.faz3.iskelet import koyuluk
from mimarlik.faz3.oturum import Oturum, _izdusum

KLASOR = Path(__file__).resolve().parent
CIKTI = REPO / "output" / "faz3_v2"
SANIYE = 5.5
HEDEF_DK, KABUL_DK = 15, 30
CIZIM_HATALI = {"01", "02"}               # spec 3: "doğru" = kapanmama farkı işaretli (boy ölçütü yerine)
B_BAGIMLI = {"04": {"W6"}}                # türetilmiş (T) ama bir Bilinmez'in varsayılanından: ölçüme girmez


def _tutar(a, v):
    """Kullanıcı fotoğraftaki sayıyı okur: öneri ancak yazılı değerin kendisiyse doğru (v1 kâhinindeki %3 tolerans
    410 yazılı yerde 400'ü kabul ediyordu)."""
    return abs(a - v) <= 0.5


def _izd(p, A, B):
    return _izdusum(p, A, B)[3]


def t_bol(isk, tol):
    """Doğru iskeletin T birleşimlerinde bölünmüş kopyası ve yüzleri (odalar): çizilen iskeletle aynı tanım."""
    import copy

    from mimarlik.faz3.asama1.iskelet_bul import odalar
    from mimarlik.faz3.iskelet import Duvar
    k = copy.deepcopy(isk)
    uclar = {u for w in k.duvarlar for u in (w.a, w.b)}
    yeni = []
    for w in k.duvarlar:
        ara = sorted((_izdusum(u, w.a, w.b)[0], _izdusum(u, w.a, w.b)[3]) for u in uclar
                     if tol < _izdusum(u, w.a, w.b)[0] < _izdusum(u, w.a, w.b)[2] - tol and _izdusum(u, w.a, w.b)[1] <= tol)
        noktalar = [w.a, *[q for _, q in ara], w.b]
        for i, (a, b) in enumerate(zip(noktalar, noktalar[1:])):
            yeni.append(Duvar(f"{w.id}_{i}", a, b, w.cizgi, w.kalinlik_px))
    k.duvarlar, k.acikliklar = yeni, []
    k.odalar = odalar(k, tol / 0.8)
    return k


def dogru_dxf(kod) -> Path:
    """Doğru iskelet + doğru (yazılı) sayılar → doğru plan DXF'i (karşılaştırma referansı)."""
    isk, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    ks, yt = dogru_kisitlar(kod, isk, olcu)
    t = kalinliklar(isk, yt)
    dik, _ = dik_cevaplari(kod, isk)
    c = cozu(isk, ks, t, dik=dik)
    return Path(ciz(isk, c, t, CIKTI / "dogru", kod)["dxf"])


class Kahin:
    def __init__(self, kod, rng):
        self.kod, self.rng = kod, rng
        self.isk, self.olcu = dogru_iskelet(kod), yukle_olcu(kod)
        self.h, self.sekil = h_degeri(kod)
        d = json.loads((REPO / "veri" / "okuma_v3" / f"{kod}_v3_ekran.json").read_text(encoding="utf-8"))
        yerler = [Yer(y["id"], y["kutu"], y["yon"], y["deger"], y.get("adaylar", []), y["emin"], y.get("tur", "olcu"))
                  for y in d["yerler"]]
        self.ot = Oturum(koyuluk(cv2.imread(str(REPO / FOTO[kod]))), self.h, yerler, kroki=kod)
        self.islem = {}
        self.cizilen = {}                         # doğru duvar id → çizilen doğru (A, B)

    def say(self, tur, n=1):
        self.islem[tur] = self.islem.get(tur, 0) + n

    def _tik(self, p):
        r = 0.5 * self.h * math.sqrt(self.rng.random())
        a = self.rng.random() * 2 * math.pi
        return (p[0] + r * math.cos(a), p[1] + r * math.sin(a))

    # --- çizim ---
    def ciz(self):
        son = None
        for w in self.isk.duvarlar:
            zincir = son is not None and math.dist(son[0], w.a) < 1e-6
            a = son[1] if zincir else self._tik(w.a)
            self.say("tik", 1 if zincir else 2)
            if not zincir and son is not None:
                self.say("esc")
            try:
                d = self.ot.duvar_ekle(a, self._tik(w.b), otur=w.cizgi != "yok")
            except ValueError:
                self.say("cizilemedi")
                son = None
                continue
            self.cizilen[w.id] = (d.a, d.b)
            son = (w.b, d.b)
            if d.cizgi != w.cizgi:
                self.ot.tur_degistir(d.id, w.cizgi)
                self.say("tur", 2)
        for o in self.isk.acikliklar:
            if o.duvar not in self.cizilen:
                continue
            A, B_ = self.cizilen[o.duvar]
            pa, pb = _izd(o.a, A, B_), _izd(o.b, A, B_)
            m = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            w = min(self.ot.isk.duvarlar, key=lambda x: _izdusum(m, x.a, x.b)[1]
                    if 0 <= _izdusum(m, x.a, x.b)[0] <= x.boy_px else 1e9)
            self.ot.aciklik_ekle(w.id, pa, pb, o.tur)
            self.say("aciklik", 3)                # kip + 2 tık

    # --- sayılar ---
    def _aralik(self, hedef):
        """Doğru ölçü hedefi → çizilen doğru üstünde (P, Q), parça mı."""
        if isinstance(hedef, str):
            return (*self.cizilen[hedef], False) if hedef in self.cizilen else None
        if isinstance(hedef, tuple) and isinstance(hedef[1], int) and hedef[0] in self.cizilen:
            k = parca_esle(self.olcu["duvarlar"][hedef[0]], parcalar(self.isk)[hedef[0]]).get(hedef[1])
            if k is None:
                return None
            p, q, _ = parca_bolutleri(self.isk)[hedef[0]][k]
            A, B_ = self.cizilen[hedef[0]]
            return _izd(p, A, B_), _izd(q, A, B_), True
        if isinstance(hedef, list):               # zincir: uçları kapsayan aralık (aynı doğru üstündeyse)
            ps = [self._aralik(x if x[1] is not None else x[0]) for x in hedef]
            if any(p is None for p in ps):
                return None
            uclar = [u for p in ps for u in p[:2]]
            A, B_ = uclar[0], uclar[1]
            t = [_izdusum(u, A, B_)[0] for u in uclar]
            if max(_izdusum(u, A, B_)[1] for u in uclar) > self.h:
                return None
            return uclar[int(np.argmin(t))], uclar[int(np.argmax(t))], True
        return None

    def sayilar(self):
        for yazilan, hedef, *_ in self.olcu["sayilar"]:
            v = deger(yazilan, self.kod)
            if v is None or hedef is None:
                continue
            if isinstance(hedef, tuple) and hedef[0] == "mesafe":
                w1, w2 = self._cizilen_id(hedef[1]), self._cizilen_id(hedef[2])
                if w1 and w2:
                    self.ot.mesafe_ekle(w1, w2, v)
                    self.say("mesafe", 4)
                else:
                    self.say("girilemedi")
                continue
            if isinstance(hedef, tuple) and hedef[0] == "t":
                w = self._cizilen_id(hedef[1])
                if w:
                    self.ot.tur_degistir(w, self.ot.isk.duvar(w).cizgi, v)
                    self.say("kalinlik", 2)
                continue
            ar = self._aralik(hedef)
            if ar is None:
                self.say("girilemedi")
                continue
            P, Q, secim = ar
            if secim:                             # ekrandaki gibi: en yakın çizilmiş parça / duvar / zincir ucu
                P, Q = self._cizilmis_aralik(P, Q)
                self.say("hedef_sec", 2)
            o = self.ot.oneriler(P, Q)
            if o and o[0].deger_cm is not None and _tutar(o[0].deger_cm, v):
                self.ot.ata(P, Q, o[0].deger_cm, "kabul", o[0].yer_id)
                self.say("kabul")
                continue
            sec = next(((x, a) for x in o for a in x.alternatifler if _tutar(a, v)), None)
            if sec:
                self.ot.ata(P, Q, sec[1], "sec", sec[0].yer_id)
                self.say("sec")
            else:
                self.ot.ata(P, Q, v, "yaz")
                self.say("yaz")

    def _cizilmis_aralik(self, P, Q):
        """(P, Q)'ya en yakın çizilmiş parça ya da duvar; yoksa uçlar en yakın çizilmiş düğüme (zincir)."""
        adaylar = [(p, q) for ps in parca_bolutleri(self.ot.isk).values() for p, q, _ in ps] +                   [(w.a, w.b) for w in self.ot.isk.duvarlar]
        uz = lambda s: min(math.dist(s[0], P) + math.dist(s[1], Q), math.dist(s[0], Q) + math.dist(s[1], P))  # noqa
        en = min(adaylar, key=uz)
        if uz(en) <= 2 * self.h:
            return en
        dug = [u for w in self.ot.isk.duvarlar for u in (w.a, w.b)]
        return min(dug, key=lambda u: math.dist(u, P)), min(dug, key=lambda u: math.dist(u, Q))

    def _cizilen_id(self, wid):
        if wid not in self.cizilen:
            return None
        A, B_ = self.cizilen[wid]
        m = ((A[0] + B_[0]) / 2, (A[1] + B_[1]) / 2)
        hd = self.ot.hedefler(A, B_)
        ids = [w for w, _ in hd]
        if not ids:
            return None
        return min(ids, key=lambda i: _izdusum(m, self.ot.isk.duvar(i).a, self.ot.isk.duvar(i).b)[1])

    # --- denetim ---
    def _dogru_duvar(self, wid):
        w = self.ot.isk.duvar(wid)
        m = ((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)
        return min(self.cizilen, key=lambda d: _izdusum(m, *self.cizilen[d])[1]
                   if -self.h <= _izdusum(m, *self.cizilen[d])[0] <= _izdusum(m, *self.cizilen[d])[2] + self.h
                   else 1e9)

    def denetim(self):
        acik = self.ot.acik_uclar()
        self.ot.cizim_tamam(acik_uc_kabul=bool(acik))    # doğru planda açık uçlu duvar varsa bilerek kabul
        self.say("cizim_tamam", 2 if acik else 1)
        self.acik_uc = len(acik)
        n = 0
        q = self.ot.soru()
        while q is not None and n < 80:
            n += 1
            if q.tur == "aci":
                cev = self._dogru_duvar(q.hedef) not in EGIK[self.kod]
            elif q.tur == "boy":
                ps = self.olcu["duvarlar"].get(self._dogru_duvar(q.hedef), [])
                cev = None if not ps or any(isinstance(p[0], B) for p in ps) else sum(sayi(p[0]) for p in ps)
                if cev is not None and len(self.ot.hedefler(*self.cizilen[self._dogru_duvar(q.hedef)])) != 1:
                    cev = None                    # bölünmüş duvarın parçası: kâhin parça boyunu bilmiyor
            else:
                cev = "kroki"
                for s in q.secenekler:
                    if s == "kroki":
                        continue
                    x = self.ot.atamalar[int(s[0][1:])]
                    if x.kaynak in ("kabul", "sec") and x.yer:
                        yazili = self._yazili_mi(x)
                        if yazili is False:
                            cev = s[0]
                            break
            self.say(f"soru_{q.tur}")
            self.ot.cevapla(q, cev)
            q = self.ot.soru()
        self.sorular = n

    def _yazili_mi(self, x):
        """Atamanın değeri, o aralığa krokide yazılmış değer mi (doğru ölçüye göre)."""
        for yazilan, hedef, *_ in self.olcu["sayilar"]:
            v = deger(yazilan, self.kod)
            ar = self._aralik(hedef) if v is not None and hedef is not None and not (
                isinstance(hedef, tuple) and hedef[0] in ("mesafe", "t")) else None
            if ar and math.dist(ar[0], x.P) + math.dist(ar[1], x.Q) < self.h or \
                    ar and math.dist(ar[0], x.Q) + math.dist(ar[1], x.P) < self.h:
                return _tutar(x.deger, v)
        return None

    # --- ölçüm ---
    def olc(self):
        c = self.ot.coz()
        r = self.ot.bitir(CIKTI / "program", self.kod)
        notlar = " ".join(self.ot.notlar(c))
        boylar, belirsiz, coklu = {}, [], 0
        for wid, (A, B_) in self.cizilen.items():
            hd = self.ot.hedefler(A, B_)
            if len(hd) != 1:
                coklu += 1
                continue
            w, p = hd[0]
            boylar[wid] = c.ic_boy[w] if p is None else c.parca_ic[w][p]
            if w in c.belirsiz or (p is not None and (w, p) in c.parca_belirsiz):
                belirsiz.append(wid)
        olcu = dict(self.olcu, duvarlar={w: ([(B("bağımlı", 0), "duvar")] if w in B_BAGIMLI.get(self.kod, ()) else ps)
                                         for w, ps in self.olcu["duvarlar"].items()})
        g = geometri_olc(boylar, olcu, None, belirsiz)
        kap_oda = [o for o, f in c.kapanma.items() if math.hypot(*f) > 2]
        sessiz = []
        for d, e in g["hatalar"].items():
            if e is None or e <= 2:
                continue
            hd = self.ot.hedefler(*self.cizilen[d]) if d in self.cizilen else []
            ids = {w for w, _ in hd}
            isaretli = any(i in notlar for i in ids) or any(
                o.ad in kap_oda and ids & set(o.duvarlar) for o in self.ot.isk.odalar)
            if not isaretli:
                sessiz.append(d)
        a1 = asama1_olc(self.ot.isk, t_bol(self.isk, 0.8 * self.h), self.h, self.sekil)
        dx = karsilastir(r["dxf"], dogru_dxf(self.kod))
        islem = sum(v for k, v in self.islem.items() if k not in ("cizilemedi", "girilemedi"))
        olculen = g["duvar"] - g["eksik"]
        return {"islem": islem, "islem_tur": self.islem, "sure_dk": round(islem * SANIYE / 60, 1),
                "soru": self.sorular,
                "oda": f"{a1['oda']['eslesen']}/{a1['oda']['dogru']}", "oda_fazla": a1["oda"]["bulunan"] - a1["oda"]["eslesen"],
                "boy_le2": f"{g['ayni']}/{olculen}", "boy_oran": round(g["ayni"] / olculen, 2) if olculen else None,
                "boy_olculmeyen": g["eksik"], "coklu": coklu, "mae_cm": g["mae_cm"], "sessiz_hata": sessiz,
                "dxf": {"duvar": f"{dx['duvar']['eslesen']}/{dx['duvar']['dogru']}", "fazla": dx["duvar"]["fazla"],
                        "boy_le2": f"{dx['boy']['le_2cm']}/{dx['duvar']['eslesen']}",
                        "aciklik": f"{dx['aciklik']['eslesen']}/{dx['aciklik']['dogru']}"},
                "notlar": self.ot.notlar(c), "kapanma_notu": bool(kap_oda)}


def calistir(kod, tohum=0):
    k = Kahin(kod, np.random.default_rng(tohum))
    k.ciz()
    k.sayilar()
    k.denetim()
    return k.olc()


def main(argv):
    kodlar = argv or TUM
    sonuc = {}
    print(f"{'kroki':<6}{'işlem':>6}{'dk':>6}{'soru':>5}{'oda':>7}{'boy≤2':>8}{'oran':>6}{'ölçülmeyen':>11}"
          f"{'sessiz':>7}{'DXF duvar':>10}{'DXF boy≤2':>10}{'açıklık':>8}  başarı")
    for kod in kodlar:
        try:
            r = calistir(kod)
        except Exception as ex:                    # bir kroki çökerse kaydet, devam et
            print(f"{kod:<6} HATA: {type(ex).__name__}: {ex}")
            sonuc[kod] = {"hata": f"{type(ex).__name__}: {ex}"}
            continue
        oda_tam = r["oda"].split("/")[0] == r["oda"].split("/")[1] and r["oda_fazla"] == 0
        if kod in CIZIM_HATALI:
            boy_ok = any("Tutmayan" in n or "kapanmıyor" in n for n in r["notlar"]) or r["kapanma_notu"]
        else:
            boy_ok = (r["boy_oran"] or 0) >= 0.95
        basari = r["sure_dk"] <= HEDEF_DK and oda_tam and boy_ok and not r["sessiz_hata"]
        r["basari"] = "07 dışı" if kod == "07" else basari
        sonuc[kod] = r
        print(f"{kod:<6}{r['islem']:>6}{r['sure_dk']:>6}{r['soru']:>5}{r['oda']:>7}{r['boy_le2']:>8}"
              f"{str(r['boy_oran']):>6}{r['boy_olculmeyen']:>11}{len(r['sessiz_hata']):>7}{r['dxf']['duvar']:>10}"
              f"{r['dxf']['boy_le2']:>10}{r['dxf']['aciklik']:>8}  {r['basari']}")
    (KLASOR / "sonuclar" / "benzetim.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=str),
                                                      encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
