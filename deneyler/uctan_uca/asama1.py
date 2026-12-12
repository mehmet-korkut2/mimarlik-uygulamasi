"""Aşama 1 → faz3 iskeleti (uçtan uca v1 G3). A5 adayı (v4 + birleştirme, sabit h; §15) değişmeden; çerçeve uzun
kenar 2048. Ürünün `odalar` işlevi oda bulur. Kapı bulunmadığı için açıklık ADAYI: aynı hatta iki SERBEST uç
(kavşakta bitmeyen uç) arasındaki 1–15 h boşluk; boşluk dolgu duvarı olur, bütün boyu "kapı mı?" adayı (emin değil).
"""

import math

from mimarlik.faz3.asama1.iskelet_bul import DUGUM_PAYI, odalar
from mimarlik.faz3.iskelet import Aciklik, Duvar, Iskelet

ACI, DIK_H, EN_AZ_H, EN_COK_H = 6.0, 0.6, 1.0, 15.0      # birlestirme.gelistirme_bosluklari ile aynı eşikler


def _aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180


def _af(x, y):
    d = abs(x - y) % 180
    return min(d, 180 - d)


def _dik(p, a, b):
    L = math.dist(a, b)
    return abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L


def _serbest_uclar(isk: Iskelet, h: float):
    """(duvar, uç, diğer uç): başka hiçbir duvarın ucu ya da gövdesi ≤ 0,8 h yakınında olmayan uçlar."""
    out = []
    for w in isk.duvarlar:
        for p, q in ((w.a, w.b), (w.b, w.a)):
            yakin = False
            for v in isk.duvarlar:
                if v.id == w.id:
                    continue
                if min(math.dist(p, v.a), math.dist(p, v.b)) <= DUGUM_PAYI * h or _govdede(p, v, DUGUM_PAYI * h):
                    yakin = True
                    break
            if not yakin:
                out.append((w, p, q))
    return out


def _govdede(p, v, tol):
    L2 = (v.b[0] - v.a[0]) ** 2 + (v.b[1] - v.a[1]) ** 2
    if L2 == 0:
        return False
    t = ((p[0] - v.a[0]) * (v.b[0] - v.a[0]) + (p[1] - v.a[1]) * (v.b[1] - v.a[1])) / L2
    return 0 < t < 1 and _dik(p, v.a, v.b) <= tol


def _ortulu(a, b, isk: Iskelet, h: float, haric) -> bool:
    """Boşluğun orta noktası başka bir duvarın gövdesinde mi (≤ 0,5 h)?"""
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return any(_govdede(m, v, 0.5 * h) for v in isk.duvarlar if v.id not in haric)


def aciklik_adaylari(isk: Iskelet, h: float) -> Iskelet:
    """Serbest uç çiftleri arasında açıklık adayı (dolgu duvar + emin olmayan kapı). Her uç en çok bir adayda (en kısa)."""
    S = _serbest_uclar(isk, h)
    ciftler = []
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            (w, p, pq), (v, r, rq) = S[i], S[j]
            if w.id == v.id or _af(_aci(w.a, w.b), _aci(v.a, v.b)) > ACI:
                continue
            g = math.dist(p, r)
            if not EN_AZ_H * h <= g <= EN_COK_H * h:
                continue
            if _dik(r, w.a, w.b) > DIK_H * h or _dik(p, v.a, v.b) > DIK_H * h:
                continue
            # uçlar birbirine bakmalı: p, w'nin r'ye yakın ucu; r, v'nin p'ye yakın ucu
            if math.dist(pq, r) <= g or math.dist(rq, p) <= g:
                continue
            if _ortulu(p, r, isk, h, {w.id, v.id}):
                continue
            ciftler.append((g, i, j))
    kullanilan, duvarlar, acik = set(), list(isk.duvarlar), list(isk.acikliklar)
    for g, i, j in sorted(ciftler):
        if i in kullanilan or j in kullanilan:
            continue
        kullanilan |= {i, j}
        k = len([a for a in acik if a.id.startswith("aday")])
        p, r = S[i][1], S[j][1]
        duvarlar.append(Duvar(f"g{k}", tuple(p), tuple(r), "tek", emin=False, not_="açıklık adayı dolgusu"))
        acik.append(Aciklik(f"aday{k}", f"g{k}", tuple(p), tuple(r), "kapi", emin=False))
    return Iskelet(isk.kroki, duvarlar, acik, list(isk.kolonlar), list(isk.odalar))


def odalari_bul(isk: Iskelet, h: float) -> Iskelet:
    return Iskelet(isk.kroki, isk.duvarlar, isk.acikliklar, isk.kolonlar, odalar(isk, h))


def olasilik_al(kod: str, model: str = "unet24_v4"):
    """Duvar olasılığı (2048 çerçevesi): v4 A4 geliştirme önbelleğinden; ince ayarlı model (a4ia_*, kroki dışarıda
    bırakılarak eğitilmiş) A4 ince ayar önbelleğinden (RAPOR 1.5 C)."""
    if model.startswith("a4ia"):
        from deneyler.asama1_seg.a4.ince_ayar import olasilik as ia_olasilik
        return ia_olasilik(model, kod)
    from deneyler.asama1_seg.a4.gelistirme_etiket import olasilik
    return olasilik(kod, model)["p_d"]


def iskelet_ham(kod: str, model: str = "unet24_v4", son_islem: bool | dict = False):
    """→ (yalnız duvarlar: açıklık adayı ve oda yok, sabit h, temizlenmiş maske), 2048 çerçevesi.
    son_islem: düzeltme (a), RAPOR 5.1 (`paralel.json`'daki sentetik seçim: paralel birleştirme + kalınlık etiketi);
    sözlükse seçimi ezer (RAPOR 6.3 b tanısı: {"P": {"aci", "dik_h"}})."""
    from deneyler.asama1_seg.a4.birlestirme import ayar_oku_b, birlesik_iskelet
    from deneyler.asama1_seg.a4.calistir import ayar_oku
    from deneyler.asama1_seg.a4.gelistirme_etiket import H_ORAN, UZUN
    from deneyler.asama1_seg.a4.morfoloji import maske_temizle
    from deneyler.uctan_uca.krokiler import kroki_yolu
    kroki_yolu(kod)                                            # izin listesi
    a, b = ayar_oku(), ayar_oku_b()
    h = H_ORAN * UZUN
    m = maske_temizle(olasilik_al(kod, model), h, a)
    if not son_islem:
        isk = birlesik_iskelet(m, h, a, b)
        isk = Iskelet(kod, [Duvar(w.id, tuple(map(float, w.a)), tuple(map(float, w.b)), "tek") for w in isk.duvarlar])
        return isk, h, m
    from deneyler.asama1_seg.a4.cizgi import parcalar
    from deneyler.asama1_seg.a4.morfoloji import iskelet as iskelet_
    from deneyler.uctan_uca import paralel
    s = {**paralel.ayar_oku(), **(son_islem if isinstance(son_islem, dict) else {})}
    ps0 = parcalar(iskelet_(m, a.get("iskelet", "zhang")), h, {**a, "en_kisa_h": 0.0}, m)
    isk, orta = paralel.ham_ve_son_islem(ps0, h, (m.shape[1], m.shape[0]), a, b, s["P"])
    isk = Iskelet(kod, [Duvar(w.id, tuple(map(float, w.a)), tuple(map(float, w.b)), "tek") for w in isk.duvarlar])
    return paralel.kalinlik_etiketle(isk, m, h, s["W"], orta), h, m


def iskelet_cikar(kod: str, model: str = "unet24_v4", son_islem: bool | dict = False) -> tuple[Iskelet, float]:
    """Geliştirme krokisi → (bulunan iskelet: duvarlar + açıklık adayları + odalar, sabit h), 2048 çerçevesi."""
    isk, h, _ = iskelet_ham(kod, model, son_islem)
    return odalari_bul(aciklik_adaylari(isk, h), h), h
