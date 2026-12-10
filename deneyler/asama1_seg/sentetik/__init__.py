"""Sentetik el çizimi röleve krokisi üreticisi, sürüm 4 (sürüm 3 + zorluk seviyeleri, `seviye.py`; 2026-12-09).
Sürüm 3: sürüm 2 + negatifler (cephe ölçüleri, uzatma çizgileri, kâğıt / arsa çerçevesi, sayfa kenarı, dokulu zemin).

Seviye (A4): yalin / temiz / el / kagit / foto / gercekci. İçerik akışı (plan yerleşimi, kalem seçimi, ölçü ve yazı
yerleri) seviyeden bağımsızdır; görünüm akışı (el titremesi, kâğıt, sahne, fotoğraf) ayrı tohumdan gelir. Böylece aynı
(plan, görünüm) tohumunun bütün seviyeleri aynı doğru cevabı paylaşır; fotoğrafsız seviyelerde maske birebir aynıdır.

    from deneyler.asama1_seg.sentetik import uret
    o = uret(plan_tohumu, gorunum_tohumu)   # → {"goruntu": BGR uint8, "maske": uint8 sınıf, "etiket": dict}

Plan tohumu: odalar, duvarlar, açıklıklar, ölçü ve yazı içeriği (`plan.py`). Görünüm tohumu: kâğıt, kalem, duvar
stili, yazar üslubu, çizim titremesi, sahne ve fotoğraf (`kagit.py`, `kalem.py`, `yazi.py`, `sahne.py`). Küme ayrımı
plan tohumuyla yapılır (`veri_seti.py`): aynı planın görünümleri hep aynı kümede.

Maske ortak tanımla (`maske.py`) SON görüntünün koordinatlarında ve ideal geometriden çizilir. Etiket bütün rastgele
seçimleri saklar (`parametreler`).
"""

import math

import cv2
import numpy as np

from deneyler.asama1_seg.sentetik import kagit as kg
from deneyler.asama1_seg.sentetik import kalem as kl
from deneyler.asama1_seg.sentetik import negatif as ng
from deneyler.asama1_seg.sentetik import sahne as sh
from deneyler.asama1_seg.sentetik.seviye import SEVIYELER
from deneyler.asama1_seg.sentetik import yazi as yz
from deneyler.asama1_seg.sentetik.maske import SINIFLAR, maske_ciz
from deneyler.asama1_seg.sentetik.plan import _sayi, plan_uret

SURUM = 4
STIL = {"tek": 0.45, "cift": 0.33, "tarali": 0.22}
TIK = {"egik": 0.45, "dik": 0.3, "nokta": 0.1, "ok": 0.15}

__all__ = ["uret", "SINIFLAR", "SURUM"]


def _sec(rng, d):
    k = list(d)
    p = np.array([d[x] for x in k], float)
    return k[int(rng.choice(len(k), p=p / p.sum()))]


def _cakisma(kutu, kutular):
    x0, y0, x1, y1 = kutu
    return sum(max(0.0, min(x1, k[2]) - max(x0, k[0])) * max(0.0, min(y1, k[3]) - max(y0, k[1])) for k in kutular)


def _yaz(rg, mur, kalem, uslup, metin, merkez, boy, aci, kacin=None):
    """Metni merkez noktasına basar → kutu [x0, y0, x1, y1] (kâğıt px). kacin: basılmış yazı kutuları listesi; verilirse
    merkez ve çevresindeki 8 aday konumdan en az çakışanı seçilir (oda adı, not, kod; sayılar duvarına bağlı kalır)."""
    a = yz.metin_alfa(rg, metin, boy, uslup, kalem.kalinlik)
    a = yz.dondur(a, aci) * kalem.yogunluk
    h, w = a.shape
    if kacin is not None:
        adaylar = [merkez] + [(merkez[0] + dx * w * 0.8, merkez[1] + dy * h * 1.2)
                              for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
        merkez = min(adaylar, key=lambda c: _cakisma((c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2), kacin))
    x0, y0 = int(merkez[0] - w / 2), int(merkez[1] - h / 2)
    mur.ekle(kalem.renk, a, x0, y0)
    ys, xs = np.nonzero(a > 0.1)
    if xs.size == 0:
        return None
    kutu = [float(x0 + xs.min()), float(y0 + ys.min()), float(x0 + xs.max()), float(y0 + ys.max())]
    if kacin is not None:
        kacin.append(kutu)
    return kutu


def _okuma_acisi(u):
    """Duvar yönüne göre yazı açısı (okunabilir yönde; dikeyde iki yön de olabilir)."""
    a = -math.degrees(math.atan2(u[1], u[0]))
    while a > 90:
        a -= 180
    while a <= -90:
        a += 180
    return a


def _tik(rg, mur, kalem, p, u, n, h, tur):
    s = 0.3 * h
    if tur == "egik":
        d = ((u[0] + n[0]) / math.sqrt(2), (u[1] + n[1]) / math.sqrt(2))
        kl.cizgi(rg, mur, kalem, [(p[0] - d[0] * s, p[1] - d[1] * s), (p[0] + d[0] * s, p[1] + d[1] * s)], h)
    elif tur == "dik":
        kl.cizgi(rg, mur, kalem, [(p[0] - n[0] * s, p[1] - n[1] * s), (p[0] + n[0] * s, p[1] + n[1] * s)], h)
    elif tur == "nokta":
        a = np.zeros((int(s * 2) + 4,) * 2, np.float32)
        cv2.circle(a, (a.shape[1] // 2, a.shape[0] // 2), max(2, int(0.1 * h)), 1.0, -1, cv2.LINE_AA)
        mur.ekle(kalem.renk, a * kalem.yogunluk, int(p[0]) - a.shape[1] // 2, int(p[1]) - a.shape[0] // 2)
    else:
        for sg in (1, -1):
            d = (u[0] + sg * n[0], u[1] + sg * n[1])
            kl.cizgi(rg, mur, kalem, [p, (p[0] + d[0] * s * 0.8, p[1] + d[1] * s * 0.8)], h)


def tik_parcalari(p, u, n, h, tur) -> list:
    """`_tik`in çizdiği işaretin ideal geometrisi (ölçü maskesi, sınıf 5): [(a, b)] parçalar. Nokta: kısa parça."""
    s = 0.3 * h
    if tur == "egik":
        d = ((u[0] + n[0]) / math.sqrt(2), (u[1] + n[1]) / math.sqrt(2))
        return [((p[0] - d[0] * s, p[1] - d[1] * s), (p[0] + d[0] * s, p[1] + d[1] * s))]
    if tur == "dik":
        return [((p[0] - n[0] * s, p[1] - n[1] * s), (p[0] + n[0] * s, p[1] + n[1] * s))]
    if tur == "nokta":
        r = 0.1 * h
        return [((p[0] - u[0] * r, p[1] - u[1] * r), (p[0] + u[0] * r, p[1] + u[1] * r))]
    return [(p, (p[0] + (u[0] + sg * n[0]) * s * 0.8, p[1] + (u[1] + sg * n[1]) * s * 0.8)) for sg in (1, -1)]


def uret(plan_tohumu: int, gorunum_tohumu: int = 0, negatif: dict | None = None, seviye: str = "gercekci") -> dict:
    """negatif: `ng.secim` sonucunun üstüne yazılacak alanlar (testlerde zorlamak için). seviye: `SEVIYELER` anahtarı."""
    S = SEVIYELER[seviye]
    plan = plan_uret(plan_tohumu)
    rng = np.random.default_rng([plan_tohumu, gorunum_tohumu, SURUM, 0])          # içerik
    rg = kl.GorunumRng(np.random.default_rng([plan_tohumu, gorunum_tohumu, SURUM, 1]), el=S["el"])  # görünüm
    el = 1.0 if S["el"] else 0.0
    # kâğıt boyutu ve ölçek: plan kâğıdın %40–90'ı (sınırlayıcı kutu alanı)
    dolu = sh.dolu_sec(rng)
    oran = rng.uniform(1.3, 1.45)
    dikey = rng.random() < 0.7
    uzun = sh.IC_CERCEVE * dolu * 0.95
    Wp, Hp = (int(uzun / oran), int(uzun)) if dikey else (int(uzun), int(uzun / oran))
    x0, y0, x1, y1 = plan["kutu"]
    pw, ph = x1 - x0, y1 - y0
    kaplama = rng.uniform(0.4, 0.9)
    s = math.sqrt(kaplama * Wp * Hp / (pw * ph))
    s = min(s, 0.9 * Wp / pw, 0.9 * Hp / ph)              # h (px): plan birimi = karakter yüksekliği
    ox = rng.uniform(0.04 * Wp, Wp - pw * s - 0.04 * Wp) if Wp - pw * s > 0.08 * Wp else (Wp - pw * s) / 2
    oy = rng.uniform(0.04 * Hp, Hp - ph * s - 0.04 * Hp) if Hp - ph * s > 0.08 * Hp else (Hp - ph * s) / 2
    P = lambda p: (ox + (p[0] - x0) * s, oy + (p[1] - y0) * s)  # noqa: E731
    h = s
    if S["kagit"]:
        kagit, kp = kg.kagit_uret(rg, Wp, Hp, h)
    else:
        kagit = np.full((Hp, Wp, 3), 255, np.uint8)
        kp = {"renk": "saf_beyaz", "tur": "yok", "desen_belirgin": False}
    mur = kl.Murekkep(Hp, Wp)
    # üslup
    stil = _sec(rng, STIL)
    kalin_tek = rng.random() < 0.4                         # kalın tek çizgi (keçeli / bastırılmış)
    kd = kl.kalem_sec(rng, h, kalin_kat=rng.uniform(1.4, 2.4) if (stil == "tek" and kalin_tek) else 1.0)
    olcu_tur = _sec(rng, kl.OLCU_KALEMI)
    ko = kd if olcu_tur == "ayni" else kl.kalem_sec(rng, h, olcu_tur)
    sec = ng.secim(rng)
    sec.update(negatif or {})
    if not S["icerik"]:                                    # yalın: ölçü, yazı, negatif yok (akış yine aynı çekildi)
        sec = {**sec, "cephe_kenarlari": [], "kagit_cercevesi": False, "arsa": False, "uzatma": False}
    if not S["el"]:
        kd = kl.duz_kalem(kd)
        ko = kd if olcu_tur == "ayni" else kl.duz_kalem(ko)
    ayni_kalinlik = olcu_tur == "ayni" and sec["tek_olcu_ayni_kalinlik"]
    ko_ince = ko if ayni_kalinlik else kl.Kalem(ko.renk_adi, ko.renk, max(1.0, ko.kalinlik * 0.7), ko.yogunluk,
                                                ko.kursun)
    uslup = yz.uslup_sec(rng)
    if not S["el"]:
        uslup = {**uslup, "duzensizlik": 0.0}
    titreme = rng.uniform(0.0, 0.15)
    kopuk = rng.uniform(0.0, 0.3)
    olcu_cizgisi_orani = rng.uniform(0.3, 0.95)
    tik = _sec(rng, TIK)
    yazi_olcek = rng.uniform(0.75, 1.35)
    dis_k = rng.uniform(0.45, 1.1) * h
    ic_k = rng.uniform(0.3, 0.75) * h if rng.random() < 0.6 else dis_k
    # duvarlar (kâğıt koordinatları)
    acik = {o["duvar"]: o for o in plan["acikliklar"]}
    duvar_et, aciklik_et, kolon_et, sayilar, yazilar = [], [], [], [], []
    geom = {}
    for w in plan["duvarlar"]:
        a, b = P(w["a"]), P(w["b"])
        L = math.dist(a, b)
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-u[1], u[0])
        k = (dis_k if w["dis"] else ic_k) if stil != "tek" else 0.0
        geom[w["id"]] = (a, b, L, u, n, k)
        duvar_et.append({"id": w["id"], "a": a, "b": b, "cizgi": stil, "kalinlik_px": k, "dis": w["dis"],
                         "kalem_px": kd.kalinlik})
        araliklar = [(0.0, L)]
        o = acik.get(w["id"])
        if o:
            t0, t1 = o["t0"] * s, o["t1"] * s
            araliklar = [(0.0, t0), (t1, L)]
        Pw = lambda t, sp=0.0: (a[0] + u[0] * t + n[0] * sp, a[1] + u[1] * t + n[1] * sp)  # noqa: E731
        for s0, s1 in araliklar:
            uz0 = (k / 2 if s0 == 0 else 0) + (el * rg.uniform(-0.4, 0.6) * h if s0 == 0 else 0)
            uz1 = (k / 2 if s1 == L else 0) + (el * rg.uniform(-0.4, 0.6) * h if s1 == L else 0)
            egr = el * rg.normal(0, 0.1)
            if stil == "tek":
                kl.cizgi(rg, mur, kd, kl.el_cizgisi(rg, Pw(s0), Pw(s1), h, titreme, egr, (uz0, uz1)), h, kopuk,
                         0.05)
            else:
                for sg in (1, -1):
                    kl.cizgi(rg, mur, kd, kl.el_cizgisi(rg, Pw(s0, sg * k / 2), Pw(s1, sg * k / 2), h, titreme * 0.6,
                                                         egr * 0.5, (uz0, uz1)), h, kopuk, 0.03)
                for tt in [x for x in (s0, s1) if 0 < x < L]:        # açıklık kenarında kapak
                    kl.cizgi(rg, mur, kd, kl.el_cizgisi(rg, Pw(tt, k / 2), Pw(tt, -k / 2), h, 0.02), h)
                if stil == "tarali":
                    if rng.random() < 0.3:
                        poli = np.array([Pw(s0, k / 2), Pw(s1, k / 2), Pw(s1, -k / 2), Pw(s0, -k / 2)], np.float32)
                        bx, by = int(poli[:, 0].min()) - 2, int(poli[:, 1].min()) - 2
                        al = np.zeros((int(poli[:, 1].max()) - by + 4, int(poli[:, 0].max()) - bx + 4), np.float32)
                        cv2.fillPoly(al, [np.round((poli - (bx, by)) * 4).astype(np.int32)], 0.9, cv2.LINE_AA, 2)
                        mur.ekle(kd.renk, al * kd.yogunluk, bx, by)
                    else:
                        adim = rng.uniform(0.25, 0.55) * h
                        for tt in np.arange(s0 + adim / 2, s1 - k, adim):
                            kl.cizgi(rg, mur, kd, [Pw(tt, -k / 2), Pw(tt + k, k / 2)], h)
        if o:
            t0, t1 = o["t0"] * s, o["t1"] * s
            aciklik_et.append({"duvar": w["id"], "tur": o["tur"], "a": Pw(t0), "b": Pw(t1)})
            ince = kl.Kalem(kd.renk_adi, kd.renk, max(1.0, kd.kalinlik * 0.6), kd.yogunluk, kd.kursun)
            if o["tur"] == "kapi":
                r = t1 - t0
                yon = o["kanat"]
                kanat = Pw(t0, yon * r)
                kl.cizgi(rg, mur, ince, kl.el_cizgisi(rg, Pw(t0), kanat, h, 0.02), h)
                if rng.random() < 0.75:                    # yay
                    bas = math.atan2(u[1], u[0])
                    son = math.atan2(yon * n[1], yon * n[0])
                    fark = ((son - bas + math.pi) % (2 * math.pi)) - math.pi
                    ac = np.linspace(bas, bas + fark, 24)
                    c0 = Pw(t0)
                    kl.cizgi(rg, mur, ince, [(c0[0] + r * math.cos(x), c0[1] + r * math.sin(x)) for x in ac], h)
                if o["kod"]:
                    yazilar.append(("K" + str(o["genislik_cm"]), Pw((t0 + t1) / 2, -yon * (k / 2 + 0.9 * h)), "kod"))
            else:
                yz_ = k / 2 if stil != "tek" else 0.3 * h
                if rng.random() < 0.5:                     # ince paralel çizgiler
                    for sp in np.linspace(-yz_, yz_, 3):
                        kl.cizgi(rg, mur, ince, [Pw(t0, sp), Pw(t1, sp)], h)
                else:                                      # duvardan taşan küçük dikdörtgen
                    d = max(yz_, 0.35 * h)
                    kl.cizgi(rg, mur, ince, [Pw(t0, -d), Pw(t1, -d), Pw(t1, d), Pw(t0, d), Pw(t0, -d)], h)
                for tt in (t0, t1):
                    kl.cizgi(rg, mur, ince, [Pw(tt, -yz_), Pw(tt, yz_)], h)
                if o["kod"]:
                    yazilar.append(("P" + str(o["genislik_cm"]), Pw((t0 + t1) / 2, k / 2 + 0.9 * h), "kod"))
    # kolonlar
    for c in plan["kolonlar"]:
        m = P(c["merkez"])
        r = c["boy"] * s / 2
        kose = [(m[0] - r, m[1] - r), (m[0] + r, m[1] - r), (m[0] + r, m[1] + r), (m[0] - r, m[1] + r)]
        al = np.zeros((int(2 * r) + 6, int(2 * r) + 6), np.float32)
        cv2.rectangle(al, (3, 3), (int(2 * r) + 3, int(2 * r) + 3), 0.95, -1)
        mur.ekle(kd.renk, al * kd.yogunluk, int(m[0] - r) - 3, int(m[1] - r) - 3)
        kolon_et.append({"kose": kose})
    # kesikli çizgi (teras / saçak; maskede 0)
    for kc in (plan["kesikli"] if S["icerik"] else []):
        a, b, L, u, n, k = geom[kc["duvar"]]
        mx = sum(g[0][0] for g in geom.values()) / len(geom), sum(g[0][1] for g in geom.values()) / len(geom)
        sg = 1 if ((a[0] - mx[0]) * n[0] + (a[1] - mx[1]) * n[1]) > 0 else -1
        d = kc["ofset"] * h * sg
        kl.kesikli(rg, mur, ko_ince, (a[0] + n[0] * d, a[1] + n[1] * d), (b[0] + n[0] * d, b[1] + n[1] * d), h, titreme)
    # ölçüler
    basili = []                                            # basılmış yazı kutuları (çakışma önleme)
    merkez = (ox + pw * s / 2, oy + ph * s / 2)
    kutu_px = (ox, oy, ox + pw * s, oy + ph * s)
    olcu_cizgileri = []
    olcu_ogeleri = []                                      # ölçü maskesi (sınıf 5): bütün ölçü çizimleri, ideal geometri

    def _tik_k(rg_, mur_, kalem_, p_, u_, n_, h_, tur_):   # çizer ve geometriyi kaydeder (rastgele akış değişmez)
        olcu_ogeleri.extend((a_, b_, "tik") for a_, b_ in tik_parcalari(p_, u_, n_, h_, tur_))
        _tik(rg_, mur_, kalem_, p_, u_, n_, h_, tur_)
    for ol in (plan["olculer"] if S["icerik"] else []):
        a, b, L, u, n, k = geom[ol["duvar"]]
        if any(ng.kenar_duvari_mi(a, b, kutu_px, kn, h) for kn in sec["cephe_kenarlari"]):
            continue                                       # o kenarda cephe ölçüsü var
        dis = 1 if (((a[0] + b[0]) / 2 - merkez[0]) * n[0] + ((a[1] + b[1]) / 2 - merkez[1]) * n[1]) > 0 else -1
        if rng.random() < 0.25:
            dis = -dis
        nn = (n[0] * dis, n[1] * dis)
        deger_mi = rng.random() < 0.15
        kesen = rng.random() < 0.04
        yakin = sec["yakin"] and ol["sira"] == 1
        ofs = k / 2 + (0.2 * h if deger_mi else rng.uniform(0.35, 0.6) * h if yakin else rng.uniform(0.6, 1.6) * h) +             (ol["sira"] - 1) * rng.uniform(1.5, 2.5) * h
        if kesen:
            ofs = 0.0
        Q = lambda t, sp: (a[0] + u[0] * t + nn[0] * sp, a[1] + u[1] * t + nn[1] * sp)  # noqa: E731
        cizgili = rng.random() < olcu_cizgisi_orani and not deger_mi and not kesen
        kesim = ol.get("kesim", [0.0, 1.0])
        if cizgili:
            kl.cizgi(rg, mur, ko_ince, kl.el_cizgisi(rg, Q(0, ofs), Q(L, ofs), h, titreme * 0.4), h)
            olcu_cizgileri.append((Q(0, ofs), Q(L, ofs), "duvar_olcu"))
            olcu_ogeleri.append((Q(0, ofs), Q(L, ofs), "duvar_olcu"))
            for t in kesim:
                _tik_k(rg, mur, ko, Q(t * L, ofs), u, nn, h, tik)
                if rng.random() < 0.25:
                    kl.cizgi(rg, mur, ko_ince, [Q(t * L, k / 2 + 0.2 * h), Q(t * L, ofs + 0.3 * h)], h)
                    olcu_ogeleri.append((Q(t * L, k / 2 + 0.2 * h), Q(t * L, ofs + 0.3 * h), "kisa_uzatma"))
        boy = h * yazi_olcek * rng.uniform(0.8, 1.2)
        aci = _okuma_acisi(u) + (180 if rng.random() < 0.1 else 0)
        for (t0, t1), metin in zip(zip(kesim, kesim[1:]), ol["metinler"]):
            mrk = Q((t0 + t1) / 2 * L + rng.normal(0, 0.05) * L, ofs + (0.6 * boy if cizgili else 0.3 * boy))
            kutu = _yaz(rg, mur, ko, uslup, metin, mrk, boy, aci)
            if kutu:
                sayilar.append({"metin": metin, "kutu": kutu, "hedef": ol["duvar"]})
                basili.append(kutu)
    # cephe ölçüleri, uzatma çizgileri, çerçeveler (negatifler; maskede 0)
    def yaz_fn(kalem, metin, mrk, boy, aci):
        kutu = _yaz(rg, mur, kalem, uslup, metin, mrk, boy, aci)
        if kutu:
            basili.append(kutu)
        return kutu
    c_ciz, c_say, cerceve_cizgileri = [], [], []
    if S["icerik"]:
        c_ciz, c_say = ng.cephe_olculeri(rng, mur, kd, ko, sec, [(g[0], g[1]) for g in geom.values()], kutu_px,
                                         dis_k if stil != "tek" else 0.0, h, _tik_k, tik, yaz_fn, _sayi, rg=rg)
        cerceve_cizgileri = ng.cerceveler(rng, mur, kd, ko, sec, (Wp, Hp), kutu_px, h, rg=rg)
    olcu_cizgileri += c_ciz
    olcu_ogeleri += c_ciz
    sayilar += c_say
    # etiketler ve karıştırıcılar
    for e in (plan["etiketler"] if S["icerik"] else []):
        c = P(e["yer"])
        if e["tur"] == "esya":
            r = e["boy"] * s / 2
            if e["bicim"] == "elips":
                pts = [(c[0] + r * 0.7 * math.cos(x), c[1] + r * math.sin(x)) for x in np.linspace(0, 2 * np.pi, 30)]
            else:
                pts = [(c[0] - r, c[1] - r * 0.6), (c[0] + r, c[1] - r * 0.6), (c[0] + r, c[1] + r * 0.6),
                       (c[0] - r, c[1] + r * 0.6), (c[0] - r, c[1] - r * 0.6)]
            kl.cizgi(rg, mur, ko_ince if rng.random() < 0.5 else kd, pts, h)
        elif e["tur"] == "x":
            r = 0.6 * h * e["boy"]
            kl.cizgi(rg, mur, kd, kl.el_cizgisi(rg, (c[0] - r, c[1] - r), (c[0] + r, c[1] + r), h, titreme), h)
            kl.cizgi(rg, mur, kd, kl.el_cizgisi(rg, (c[0] - r, c[1] + r), (c[0] + r, c[1] - r), h, titreme), h)
        else:
            if e["tur"] == "oda_olcu":                     # oda içi ölçü: oklu çizgi + sayı
                r = e["ok"] * s * 0.35
                kl.cizgi(rg, mur, ko_ince, [(c[0] - r, c[1] + 0.5 * h), (c[0] + r, c[1] + 0.5 * h)], h)
                olcu_ogeleri.append(((c[0] - r, c[1] + 0.5 * h), (c[0] + r, c[1] + 0.5 * h), "oda_olcu"))
                for sg in (1, -1):
                    _tik_k(rg, mur, ko, (c[0] + sg * r, c[1] + 0.5 * h), (sg * 1.0, 0.0), (0.0, 1.0), h, "ok")
            kalem = kd if e["tur"] == "oda" else ko
            kutu = _yaz(rg, mur, kalem, uslup, e["metin"], c, h * e["boy"] * yazi_olcek, rng.normal(0, 4), basili)
            if kutu:
                (sayilar if e["tur"] == "oda_olcu" else yazilar).append(
                    {"metin": e["metin"], "kutu": kutu, "hedef": None} if e["tur"] == "oda_olcu" else (e["metin"], kutu,
                                                                                                         e["tur"]))
    yazi_kutulari = []
    for y in (yazilar if S["icerik"] else []):
        if isinstance(y[1], list):
            yazi_kutulari.append({"metin": y[0], "kutu": y[1], "tur": y[2]})
        else:
            kutu = _yaz(rg, mur, ko, uslup, y[0], y[1], h * 0.85 * yazi_olcek, _okuma_acisi((1, 0)), basili)
            if kutu:
                yazi_kutulari.append({"metin": y[0], "kutu": kutu, "tur": y[2]})
    kagit_ciz = mur.birlestir(kagit)
    # sahne ve fotoğraf
    if S["foto"]:
        foto, M, sp = sh.sahne_kur(rg, kagit_ciz, kagit[Hp // 2, 5].tolist(), dolu)
        foto, T, fp = sh.fotograf_bitir(rg, foto, M)
    else:                                                  # taranmış gibi: kâğıdın kendisi, dönüşüm yok
        foto, T = kagit_ciz, np.eye(3)
        sp = {"zemin": "yok", "kagit_dolulugu": 1.0, "sayfa_kenari": False, "kirpik": False}
        fp = {"cikis_uzun_kenar": max(Wp, Hp), "dusuk_cozunurluk": False}

    def tasi(p):
        v = T @ np.array([p[0], p[1], 1.0])
        return [float(v[0] / v[2]), float(v[1] / v[2])]

    def tasi_kutu(k_):
        x0_, y0_, x1_, y1_ = k_
        ps = np.array([tasi(q) for q in ((x0_, y0_), (x1_, y0_), (x1_, y1_), (x0_, y1_))])
        return [float(ps[:, 0].min()), float(ps[:, 1].min()), float(ps[:, 0].max()), float(ps[:, 1].max())]

    mx, my = Wp / 2, Hp / 2
    p0, p1 = np.array(tasi((mx, my))), np.array(tasi((mx + h, my)))
    p2 = np.array(tasi((mx, my + h)))
    lin = float((np.linalg.norm(p1 - p0) + np.linalg.norm(p2 - p0)) / 2) / h   # kâğıt → foto yerel ölçek
    h_son = h * lin
    duvarlar_kagit = [{k_: (list(v) if isinstance(v, tuple) else v) for k_, v in w.items()} for w in duvar_et]
    kagit_koseleri = [tasi(q) for q in ((0, 0), (Wp, 0), (Wp, Hp), (0, Hp))]
    for w in duvar_et:
        w["a"], w["b"], w["kalinlik_px"] = tasi(w["a"]), tasi(w["b"]), w["kalinlik_px"] * lin
        w["kalem_px"] = w["kalem_px"] * lin
    for o in aciklik_et:
        o["a"], o["b"] = tasi(o["a"]), tasi(o["b"])
    for c in kolon_et:
        c["kose"] = [tasi(q) for q in c["kose"]]
    for y in sayilar + yazi_kutulari:
        y["kutu"] = tasi_kutu(y["kutu"])
    olcu_et = [{"a": tasi(a), "b": tasi(b), "tur": t} for a, b, t in olcu_cizgileri]
    cerceve_et = [{"a": tasi(a), "b": tasi(b), "tur": t} for a, b, t in cerceve_cizgileri]
    olcu_oge_et = [{"a": tasi(a), "b": tasi(b), "tur": t} for a, b, t in olcu_ogeleri]
    maske = maske_ciz(foto.shape[:2], duvar_et, h_son, aciklik_et, kolon_et, olcu=olcu_oge_et)
    parametreler = {"seviye": dict(S), "plan": plan["parametreler"], "kagit": kp, "sahne": sp, "fotograf": fp,
                    "cizim": {"duvar_stili": stil, "kalin_tek": bool(kalin_tek and stil == "tek"),
                              "duvar_kalemi": kd.parametreler(), "olcu_kalemi": olcu_tur, "olcu_kalem": ko.parametreler(),
                              "yazar": uslup, "titreme_h": round(titreme, 3), "kopukluk": round(kopuk, 3),
                              "olcu_cizgisi_orani": round(olcu_cizgisi_orani, 2), "tik": tik,
                              "yazi_olcek": round(yazi_olcek, 2), "plan_kaplama": round(kaplama, 2),
                              "dis_kalinlik_h": round(dis_k / h, 2) if stil != "tek" else 0,
                              "ic_kalinlik_h": round(ic_k / h, 2) if stil != "tek" else 0},
                    "negatif": {**sec, "tek_olcu_ayni_kalinlik": bool(ayni_kalinlik),
                                "cephe_cizgi": sum(c[2] == "cephe_olcu" for c in c_ciz),
                                "uzatma_cizgi": sum(c[2] == "uzatma" for c in c_ciz)}}
    etiket = {"surum": SURUM, "seviye": seviye, "plan_tohumu": plan_tohumu, "gorunum_tohumu": gorunum_tohumu, "h": h_son,
              "boyut": [foto.shape[1], foto.shape[0]], "siniflar": SINIFLAR, "duvarlar": duvar_et,
              "acikliklar": aciklik_et, "kolonlar": kolon_et, "sayilar": sayilar, "yazilar": yazi_kutulari,
              "olcu_cizgileri": olcu_et, "cerceve_cizgileri": cerceve_et, "olcu_ogeleri": olcu_oge_et,
              "duvarlar_kagit": duvarlar_kagit,
              "kagit_koseleri": kagit_koseleri,
              "parametreler": parametreler}
    return {"goruntu": foto, "maske": maske, "etiket": etiket}
