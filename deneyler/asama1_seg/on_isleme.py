"""A1: el çizimi röleve fotoğrafı ön işleme (deney; ürün kodu değişmez).

ÖNCEDEN YAZILDI (2026-12-06, 9 test krokisinde çalıştırılmadan önce commit'lendi). Eşikler aşağıda, gerekçesiyle;
test krokilerine bakılarak değiştirilmez. Bir adım gerçek duvar kaybettiriyorsa eşik kurcalanmaz: raporlanır.
h: karakter yüksekliği (px, `karakter_yuksekligi`); bütün uzunluk eşikleri h'nin ya da görüntü boyutunun katı.

Kurallar: orijinal görsel hiç değiştirilmez (her adım kopya üretir); her adımın önceki ve sonraki görüntüsü
kaydedilebilir (`kaydet` klasörü verilirse); geometrik dönüşüm (eğim / perspektif) 3×3 matrisle döner (ölçümde
doğru iskelet aynı matrisle taşınır).

Adımlar ve eşikler:
1. orijinal: kopya.
2. perspektif: kâğıt dörtgeni (Canny → en büyük dışbükey 4 köşeli kontur). Yalnız alanı görüntünün ≥ %50'si VE
   %98'inden küçükse VE bütün köşeler kenardan ≥ %1 içerideyse uygulanır (kâğıt kadrajı doldurmuyorsa ya da iki
   sayfa / masa kenarı varsa güvenilmez → uygulanmaz). Gerekçe: yanlış dörtgen bütün planı bozar; kaçırılan düzeltme
   yalnız eğimi bırakır.
2b. kâğıt bölgesi (A1 düzeltmesi, 2026-12-07): gri görüntü büyük Gauss ile bulanıklaştırılır (σ = 0,01 · büyük kenar:
    mürekkep çizgileri ve yazı kaybolur, kâğıt / masa kalır), Otsu ile parlak bölge, en büyük bağlantılı bileşen, dışbükey
    kabuk; kenar çizgisi için 0,5 h içe aşındırma. Yalnız kabuk alanı görüntünün %20–%98'iyse uygulanır (daha küçükse
    kâğıt bulunamadı, daha büyükse kâğıt kadrajı dolduruyor → maske yok). Mürekkep maskesi (6) bu bölgeyle kesilir;
    kâğıt çizgisi ailesi (8) ve eğim (3) yalnız bu bölgede aranır. Gerekçe: ilk A1'de adaptif eşik masa / kumaş dokusunu mürekkep
    yaptı ve bir krokide ahşap damarı "kâğıt çizgisi ailesi" sanıldı.
3. eğim: uzun mürekkep çizgilerinin (Hough, uzunluk ≥ 0,1 · büyük kenar) açılarının 90°'lik moda (0,5° kova) göre
   baskın ekseni; |sapma| 0,5°–10° ise döndürülür (< 0,5° gereksiz, > 10° çizim gerçekten eğik ya da yanlış tespit).
4. gri + aydınlık düzeltme: gri / kapanış(gri, k) · 255, k = tek(max(15, 0,015 · büyük kenar)) (mevcut `koyuluk` ile
   aynı çekirdek; kâğıt gölgesini düzler, ince çizgiyi korur). + 3×3 medyan (tuz-biber gürültüsü).
5. kontrast: CLAHE (clipLimit 2,0, 8 × 8 karo; OpenCV'de yaygın varsayılan).
6. adaptif eşik: Gauss, blok = tek(2 h + 1), C = 10 (blok bir karakterden büyük: harf içi boşluk delinmez; C = 10:
   kâğıt dokusunu bastırır). Çıktı: mürekkep maskesi (1 = mürekkep).
7. mürekkep renkleri (bilgi, silme yok): maskedeki piksellerin HSV'si; doygunluk < 60 → "siyah/gri", değilse ton
   kovası (mavi 95–135, kırmızı < 10 ya da > 165, yeşil 35–85, diğer). Siyah, mavi ve diğer renkler desteklenir:
   silme kararları renge değil, kâğıt çizgisinin kendi rengine ve koyuluğuna göre (8).
8. kâğıt çizgisi silme (yalnız düzenli, kenardan kenara): maskede Hough (uzunluk ≥ 0,5 · küçük kenar, boşluk ≤ 0,02 ·
   büyük kenar). Çizgi ailesi: aynı açı (± 2°), en az 5 çizgi, aralık ortancası 0,5 h–6 h, aralık değişim katsayısı
   ≤ 0,25 (düzenli) ve çizgilerin ortanca boyu ≥ ilgili görüntü kenarının %60'ı (kenardan kenara). En çok iki aile
   (çizgili / kareli). Silme yalnız aile çizgisinin bandında (± 0,1 h) ve yalnız kâğıt çizgisine BENZEYEN piksellerde:
   Lab renk farkı ≤ max(12, 2σ) VE koyuluğu ailenin %90'lık dilimini aşmayan. Duvar mürekkebi daha koyu ya da farklı
   renkte olduğu için korunur (birinci öncelik: gerçek duvar silinmesin).
9. noktalı kâğıt: en büyük kenarı ≤ 0,2 h olan bileşenler ≥ 200 tane VE en yakın komşu uzaklıklarının değişim
   katsayısı ≤ 0,3 ise (düzenli ızgara) bu bileşenler silinir. Ayrıca her krokide en büyük kenarı ≤ 0,1 h olan
   bileşenler (leke) silinir.
10. sayı kutuları (A1 düzeltmesi, 2026-12-07, alternatif a): okuma v3 kutusu (± 0,3 h) içine TAMAMEN düşen
    bağlantılı bileşenler (8 komşuluk) silinir; kutu sınırını kesen her bileşen (duvar, ölçü çizgisi, duvara yapışık
    rakam) kalır. Gerekçe: ilk A1 ölçümünde kutunun tamamını silmek 5/9 krokide gerçek duvarı sildi (korunma 0,05–0,09
    düştü); birinci öncelik duvar. Bedel: duvara değen rakamlar maskede kalır (modele bırakılır). Kutuların yanındaki
    ölçü çizgileri SİLİNMEZ.
11. kopuk çizgi birleştirme: kapanış, elips çekirdek tek(max(3, 0,15 h)) (çift duvarın yüzleri ≥ 0,4 h ayrık:
    birleşmez; kalem kopukluğu birleşir).
"""

import math
from pathlib import Path

import cv2
import numpy as np

from mimarlik.faz3.iskelet import koyuluk


def _tek(x):
    x = int(round(x))
    return x if x % 2 else x + 1


class Kayit:
    """Adım görsellerini `klasor/NN_ad_once.png` ve `_sonra.png` olarak kaydeder (büyük kenar ≤ 1600 px)."""

    def __init__(self, klasor: Path | None):
        self.klasor, self.n = (Path(klasor) if klasor else None), 0
        if self.klasor:
            self.klasor.mkdir(parents=True, exist_ok=True)

    def _yaz(self, ad, img):
        if img.dtype == bool:
            img = np.where(img, 0, 255).astype(np.uint8)      # mürekkep siyah, zemin beyaz
        s = 1600 / max(img.shape[:2])
        if s < 1:
            img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(self.klasor / ad), img)

    def adim(self, ad, once, sonra):
        self.n += 1
        if self.klasor:
            self._yaz(f"{self.n:02d}_{ad}_once.png", once)
            self._yaz(f"{self.n:02d}_{ad}_sonra.png", sonra)


def perspektif(bgr):
    H, W = bgr.shape[:2]
    g = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    e = cv2.dilate(cv2.Canny(g, 50, 150), np.ones((3, 3), np.uint8))
    cs, _ = cv2.findContours(e, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    en = None
    for c in sorted(cs, key=cv2.contourArea, reverse=True)[:5]:
        a = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)
        if len(a) == 4 and cv2.isContourConvex(a):
            en = a.reshape(4, 2).astype(np.float32)
            break
    if en is None:
        return None, "kâğıt dörtgeni yok"
    alan = cv2.contourArea(en) / (H * W)
    pay = 0.01 * min(H, W)
    if not (0.5 <= alan < 0.98) or any(x < pay or y < pay or x > W - pay or y > H - pay for x, y in en):
        return None, f"dörtgen güvenilmez (alan %{alan * 100:.0f})"
    s = en.sum(1)
    d = np.diff(en, axis=1).ravel()
    kaynak = np.array([en[np.argmin(s)], en[np.argmin(d)], en[np.argmax(s)], en[np.argmax(d)]], np.float32)
    hedef = np.array([[0, 0], [W - 1, 0], [W - 1, H - 1], [0, H - 1]], np.float32)
    return cv2.getPerspectiveTransform(kaynak, hedef), f"uygulandı (alan %{alan * 100:.0f})"


def kagit_bolgesi(bgr, h):
    """→ (bölge maskesi | None, açıklama)."""
    H, W = bgr.shape[:2]
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    b = cv2.GaussianBlur(g, (0, 0), 0.01 * max(H, W))
    _, parlak = cv2.threshold(b, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    n, et, st, _ = cv2.connectedComponentsWithStats(parlak, 8)
    if n < 2:
        return None, "kâğıt bulunamadı"
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    cs, _ = cv2.findContours((et == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    kabuk = cv2.convexHull(np.vstack(cs))
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [kabuk], 1)
    oran = m.mean()
    if not (0.2 <= oran <= 0.98):
        return None, f"uygulanmadı (alan %{oran * 100:.0f})"
    e = _tek(max(3, h))
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e)))
    return m > 0, f"uygulandı (alan %{oran * 100:.0f})"


def egim(maske_kaba, h):
    L = 0.1 * max(maske_kaba.shape)
    ham = cv2.HoughLinesP(maske_kaba.astype(np.uint8) * 255, 1, np.pi / 720, threshold=int(L / 2),
                          minLineLength=int(L), maxLineGap=int(max(2, h / 4)))
    if ham is None:
        return 0.0
    aci = np.array([math.degrees(math.atan2(y2 - y1, x2 - x1)) % 90 for x1, y1, x2, y2 in ham.reshape(-1, 4)])
    aci = np.where(aci > 45, aci - 90, aci)
    kova = np.round(aci / 0.5) * 0.5
    deg, say = np.unique(kova, return_counts=True)
    m = float(deg[np.argmax(say)])
    yakin = aci[np.abs(aci - m) <= 0.5]
    return float(np.median(yakin)) if yakin.size else 0.0


def adaptif(gri, h):
    return cv2.adaptiveThreshold(gri, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, _tek(2 * h + 1),
                                 10) > 0


def renkler(bgr, m):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[m]
    if hsv.size == 0:
        return {}
    ton, doy = hsv[:, 0].astype(int), hsv[:, 1].astype(int)
    out = {"siyah/gri": int((doy < 60).sum())}
    renkli = doy >= 60
    out["mavi"] = int((renkli & (ton >= 95) & (ton <= 135)).sum())
    out["kırmızı"] = int((renkli & ((ton < 10) | (ton > 165))).sum())
    out["yeşil"] = int((renkli & (ton >= 35) & (ton <= 85)).sum())
    out["diğer"] = int(renkli.sum()) - out["mavi"] - out["kırmızı"] - out["yeşil"]
    top = sum(out.values())
    return {k: round(v / top, 3) for k, v in out.items() if v}


def kagit_aileleri(m, h):
    """Düzenli, kenardan kenara kâğıt çizgisi aileleri → [(açı, [(p, q)])]."""
    H, W = m.shape
    ham = cv2.HoughLinesP(m.astype(np.uint8) * 255, 1, np.pi / 720, threshold=int(0.25 * min(H, W)),
                          minLineLength=int(0.5 * min(H, W)), maxLineGap=int(0.02 * max(H, W)))
    if ham is None:
        return []
    cizgiler = [((x1, y1), (x2, y2)) for x1, y1, x2, y2 in ham.reshape(-1, 4)]
    aci = np.array([math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180 for p, q in cizgiler])
    aileler, kullanildi = [], np.zeros(len(cizgiler), bool)
    for i in np.argsort(-np.array([math.dist(*c) for c in cizgiler])):
        if kullanildi[i]:
            continue
        fark = np.minimum(np.abs(aci - aci[i]), 180 - np.abs(aci - aci[i]))
        uye = np.where((fark <= 2) & ~kullanildi)[0]
        kullanildi[uye] = True
        a = math.radians(aci[i])
        n = (-math.sin(a), math.cos(a))
        ofs = {}
        for j in uye:                                         # aynı çizginin parçalarını ofsetle topla
            p, q = cizgiler[j]
            o = round(((p[0] + q[0]) / 2 * n[0] + (p[1] + q[1]) / 2 * n[1]) / max(1.0, 0.1 * h))
            ofs.setdefault(o, []).append(cizgiler[j])
        if len(ofs) < 5:
            continue
        sirali = sorted(ofs)
        ara = np.diff(np.array(sirali, float) * max(1.0, 0.1 * h))
        ara = ara[ara > 0.3 * h]
        if ara.size < 4:
            continue
        orta = float(np.median(ara))
        cv = float(np.std(ara[ara < 1.5 * orta]) / orta) if orta else 9
        kenar = W if abs(math.cos(a)) > abs(math.sin(a)) else H
        boy = float(np.median([max(math.dist(*c) for c in v) for v in ofs.values()]))
        if 0.5 * h <= orta <= 6 * h and cv <= 0.25 and boy >= 0.6 * kenar:
            aileler.append((float(aci[i]), [c for v in ofs.values() for c in v]))
        if len(aileler) == 2:
            break
    return aileler


def kagit_sil(bgr, m, h, aileler):
    """Aile çizgilerinin bandında, kâğıt çizgisine benzeyen (renk ve koyuluk) mürekkep piksellerini siler."""
    if not aileler:
        return m.copy(), np.zeros_like(m)
    bant = np.zeros(m.shape, np.uint8)
    for _, cs in aileler:
        for p, q in cs:
            cv2.line(bant, tuple(map(int, p)), tuple(map(int, q)), 1, max(1, int(round(0.2 * h))))
    bant = bant.astype(bool) & m
    if bant.sum() < 50:
        return m.copy(), np.zeros_like(m)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    k = koyuluk(bgr).astype(np.float32)
    orta = np.median(lab[bant], axis=0)
    fark = np.linalg.norm(lab - orta, axis=2)
    sigma = float(np.std(fark[bant]))
    ust_koy = float(np.percentile(k[bant], 90))
    sil = bant & (fark <= max(12.0, 2 * sigma)) & (k <= ust_koy)
    return m & ~sil, sil


def noktalar_ve_leke(m, h):
    n, et, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    buyuk = np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT])
    leke = [i for i in range(1, n) if buyuk[i] <= max(1, 0.1 * h)]
    nokta = [i for i in range(1, n) if buyuk[i] <= max(2, 0.2 * h)]
    sil = set(leke)
    noktali = False
    if len(nokta) >= 200:
        mer = np.array([[st[i, 0] + st[i, 2] / 2, st[i, 1] + st[i, 3] / 2] for i in nokta], np.float32)
        from scipy.spatial import cKDTree
        dd, _ = cKDTree(mer).query(mer, k=2)
        y = dd[:, 1]
        if y.mean() > 0 and y.std() / y.mean() <= 0.3:
            noktali = True
            sil |= set(nokta)
    silinen = np.isin(et, list(sil)) if sil else np.zeros_like(m)
    return m & ~silinen, silinen, noktali


def on_isle(bgr_orijinal, h, kutular=(), kaydet: Path | None = None) -> dict:
    """→ {"maske", "bgr" (dönüştürülmüş kopya), "gri", "M" (3×3: orijinal → işlenmiş), "bilgi", "ara" {adım: maske}}."""
    kay = Kayit(kaydet)
    bgr = bgr_orijinal.copy()                                  # 1. orijinal hiç değişmez
    H, W = bgr.shape[:2]
    bilgi, ara = {}, {}
    M = np.eye(3)
    # 2. perspektif
    P, neden = perspektif(bgr)
    bilgi["perspektif"] = neden
    if P is not None:
        yeni = cv2.warpPerspective(bgr, P, (W, H), borderValue=(255, 255, 255))
        kay.adim("perspektif", bgr, yeni)
        bgr, M = yeni, P @ M
    # 3. eğim (kaba maske: aydınlık düzeltilmiş gri + adaptif)
    kk = _tek(max(15, 0.015 * max(H, W)))
    g0 = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    duz0 = cv2.divide(g0, cv2.morphologyEx(g0, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk))),
                      scale=255)
    bolge0, _ = kagit_bolgesi(bgr, h)                       # eğim yalnız kâğıt içinden (masa damarı sayılmasın)
    kaba = adaptif(duz0, h)
    aci = egim(kaba & bolge0 if bolge0 is not None else kaba, h)
    bilgi["egim_derece"] = round(aci, 2)
    if 0.5 <= abs(aci) <= 10:
        R = cv2.getRotationMatrix2D((W / 2, H / 2), aci, 1.0)
        yeni = cv2.warpAffine(bgr, R, (W, H), borderValue=(255, 255, 255))
        kay.adim("egim", bgr, yeni)
        bgr, M = yeni, np.vstack([R, [0, 0, 1]]) @ M
    # 4. gri + aydınlık + medyan
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    duz = cv2.divide(g, cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk))),
                     scale=255)
    duz = cv2.medianBlur(duz, 3)
    kay.adim("gri_aydinlik", bgr, duz)
    # 5. CLAHE
    cl = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(duz)
    kay.adim("kontrast", duz, cl)
    # 6. adaptif eşik
    m = adaptif(cl, h)
    kay.adim("adaptif_esik", cl, m)
    ara["adaptif"] = m
    # 2b. kâğıt bölgesi (dönüştürülmüş görüntüde)
    bolge, neden = kagit_bolgesi(bgr, h)
    bilgi["kagit_bolgesi"] = neden
    if bolge is not None:
        isaret = bgr.copy()
        isaret[~bolge] = (isaret[~bolge] * 0.35).astype(np.uint8)
        kay.adim("kagit_bolgesi_disi_karartildi", bgr, isaret)
        m2_ = m & bolge
        kay.adim("kagit_bolgesi", m, m2_)
        m = m2_
    ara["kagit_bolgesi"] = m
    # 7. renkler
    bilgi["murekkep_renkleri"] = renkler(bgr, m)
    # 8. kâğıt çizgisi
    aileler = kagit_aileleri(m, h)
    bilgi["kagit_aileleri"] = [{"aci": round(a, 1), "cizgi": len(c)} for a, c in aileler]
    m2, sil = kagit_sil(bgr, m, h, aileler)
    if aileler:
        isaret = bgr.copy()
        isaret[sil.astype(bool)] = (0, 0, 255)
        kay.adim("kagit_cizgisi_silinen_kirmizi", bgr, isaret)
    kay.adim("kagit_cizgisi", m, m2)
    ara["kagit"] = m2
    # 9. nokta / leke
    m3, sil3, noktali = noktalar_ve_leke(m2, h)
    bilgi["noktali_kagit"] = noktali
    kay.adim("nokta_leke", m2, m3)
    ara["nokta"] = m3
    # 10. sayı kutuları (orijinal koordinatlar → dönüştürülmüş)
    kutu_m = np.zeros(m3.shape, np.uint8)
    pay = 0.3 * h
    for x0, y0, x1, y1 in kutular:
        kose = np.array([[x0 - pay, y0 - pay], [x1 + pay, y0 - pay], [x1 + pay, y1 + pay], [x0 - pay, y1 + pay]],
                        np.float32).reshape(-1, 1, 2)
        cv2.fillPoly(kutu_m, [cv2.perspectiveTransform(kose, M).reshape(-1, 2).astype(np.int32)], 1)
    m4 = m3.copy()
    if kutu_m.any():
        n, et = cv2.connectedComponents(m3.astype(np.uint8), connectivity=8)
        toplam = np.bincount(et.ravel(), minlength=n)
        icerde = np.bincount(et[kutu_m > 0].ravel(), minlength=n)
        sil = np.where((icerde == toplam) & (toplam > 0))[0]
        sil = sil[sil > 0]
        m4 = m3 & ~np.isin(et, sil)
    kay.adim("sayi_kutulari", m3, m4)
    ara["kutu"] = m4
    # 11. kapanış
    c = _tek(max(3, 0.15 * h))
    m5 = cv2.morphologyEx(m4.astype(np.uint8), cv2.MORPH_CLOSE,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (c, c))) > 0
    kay.adim("kopuk_birlestirme", m4, m5)
    ara["kapanis"] = m5
    return {"maske": m5, "bgr": bgr, "gri": cl, "M": M, "bilgi": bilgi, "ara": ara}
