# A4: kolaydan zora — eşli zorluk seviyeleri, morfoloji, iskelet → duvar F1, Canny — Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Aynı sentetik planı artan zorlukta (temizden fotoğrafa) üretip `unet24_v4` maskesinden morfoloji ve iskelet
yoluyla duvar çizgileri çıkarmak; her seviyede asıl ölçütü (duvar F1, uç noktası) ölçerek hangi bozulmanın ne kadar
zarar verdiğini ayırmak; Canny'yi üç ayrı kullanımda (taban, ek kanal, kâğıt kenarı) ayrı ayrı ölçmek.

**Architecture:** Üretici tek bir `seviye` anahtarıyla bozulma ailelerini (el titremesi, kâğıt, fotoğraf) açıp kapar;
içerik (plan, duvar stili, ölçüler, yazılar) ayrı bir rastgele akıştan geldiği için bütün seviyelerde doğru cevap
aynıdır. Boru hattı: olasılık haritası (tek ya da çok ölçekli) → maske morfolojisi → iskelet → çizgi parçaları →
mevcut `iskelet_bul.grafik` (kesişim, düğüm, açıklık) → mevcut `asama1_olc` (Macar eşleşmesi, duvar F1). Bütün
parametreler sentetik **doğrulama** kümesinin temiz seviyesinde seçilir, dondurulur; sonuç sentetik **test**
kümesinde, her seviyede raporlanır.

**Tech Stack:** Python, OpenCV 4.10 (ximgproc dahil), scikit-image 0.26, scipy, networkx, PyTorch (`.venv-deney`,
GTX 1650 4 GB). **Yeni bağımlılık yok.**

**Spec:** Kullanıcı isteği ve hocanın görüşü (2026-12-09), aşağıda "0. İstek" bölümünde özetlendi. Önceki
bağlam: `deneyler/asama1_seg/RAPOR_A3.md`, `RAPOR_A3b.md`, `VERI_SETI.md`.

## 0. İstek (özet)

1. Eşli veri: aynı plan (a) temiz (SVG gibi), (b) ara seviyeler: yalnız el titremesi / yalnız kâğıt deseni / yalnız
   fotoğraf bozulması, (c) fotoğraf (v4 gibi gerçekçi). Aynı doğru cevap.
2. Morfoloji: ön işlemde ve çıkış maskesinde (açma / kapama, aşındırma / genişletme, küçük bileşen silme, boşluk
   kapatma, iskelet). Parametreler temiz görüntülerde, sentetik doğru cevaplara göre.
3. A4: maske → morfoloji → iskelet → duvar çizgileri → duvar F1; çok ölçekli tahmin dahil.
4. Canny: (a) Canny + Hough taban, modelle yan yana F1; (b) U-Net'e Canny ek kanal (ince / soluk çizgide fark);
   (c) Canny + dörtgen ile kâğıt bulma, perspektif, kâğıt dışını maskeleme. Her biri ayrı ölçülür.
5. Sıra: temiz → ara seviyeler ve fotoğraf → en sonda geliştirme seti (i01, i02, i06–i09) görsel.
6. Ayrıca: ince duvar duyarlılığı (i02; mimarın ince kalemli krokileri); aynı kalemli ölçü çizgilerini morfoloji ve
   Canny tek başına ayıramayabilir: bunu ayrıca raporla.

## Global Constraints

- Gerçek test krokilerinde (01–07, i03–i05) ve m01'de ÇALIŞTIRMA. Geliştirme seti yalnız i01, i02, i06, i07, i08, i09
  (`gelistirme_tahmin.GELISTIRME` izin listesi); yalnız görsel, ayar yok.
- Ürün kodu (`mimarlik/`), OCR, Aşama 2, DXF/DWG'ye dokunma. `mimarlik.faz3` yalnız İÇE AKTARILIR (`iskelet_bul.grafik`,
  `Iskelet`), değiştirilmez.
- Temel model `unet24_v4` (`dataset/modeller/unet24_v4/en_iyi.pt`); eşik 0,5 sabit (A3'teki gibi, ayarlanmaz).
- Parametre seçimi yalnız sentetik `dogrulama` kümesinde (temiz seviye); rapor `test` kümesinde. Seçimden sonra
  parametreler dosyaya yazılıp commit'lenir (`a4/ayarlar.json`), sonra test ölçülür.
- Görseller ve veri git dışı (`dataset/`, `deneyler/**/gorseller/`). Lisans: yeni veri / kod yok.
- Eğitim: GTX 1650, fp32, `lr_sure` takvimi, 130 dk; 3 saati aşan iş için sor.
- Her aşamadan sonra dur ve raporla (aşamalar aşağıda). Main'e birleştirme yalnız kullanıcı onayıyla. Dal `asama1-a4`
  (`asama1-segmentasyon`'dan açıldı).
- Commit sonu: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Komutlar: `PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m ...` (repo kökünden).

## Review Focus

1. Aynı plan, farklı seviye → doğru duvarlar (kâğıt koordinatında) birebir aynı; fotoğrafsız seviyelerde maske birebir
   aynı (Görev 1 testi).
2. Doğru iskelet ve bulunan iskelet aynı birimle sayılmalı: duvarlar kesişimlerde ve açıklıklarda bölünür, 1 h'den
   kısa parçalar iki tarafta da sayılmaz (Görev 2 testleri; tutarsızlık F1'i sessizce bozar).
3. Kırpık kâğıt / görüntü dışına taşan duvar: doğru duvar görüntü sınırında kırpılır, tamamen dışarıdaki sayılmaz
   (Görev 2 testi).
4. Boş tahmin (hiç duvar yok) ve tek piksellik gürültü: çökme yok, F1 = 0 (Görev 4 testi).
5. Çok ölçekli tahminde büyük girdi (2048) GTX 1650'ye sığmazsa karolu tahmine düşer; sonuç karosuzla aynı (Görev 5
   testi, CPU'da küçük görüntü).

---

## Dosya yapısı

| Dosya | Sorumluluk |
|---|---|
| `deneyler/asama1_seg/sentetik/seviye.py` (yeni) | `SEVIYELER`: seviye adı → bozulma anahtarları |
| `deneyler/asama1_seg/sentetik/__init__.py` (değişir) | `uret(..., seviye=)`; içerik ve görünüm için ayrı rastgele akış; etikete `kagit_koseleri` |
| `deneyler/asama1_seg/sentetik/kalem.py`, `kagit.py`, `sahne.py` (küçük) | el / kâğıt / fotoğraf bozulmalarını kapatma bayrakları |
| `deneyler/asama1_seg/seviye_veri.py` (yeni) | aynı plan tohumlarıyla seviye veri setleri |
| `deneyler/asama1_seg/a4/dogru.py` | etiket → doğru `Iskelet` (bölme, kırpma, kısa parça) |
| `deneyler/asama1_seg/a4/morfoloji.py` | ön işlem ve maske morfolojisi, iskelet |
| `deneyler/asama1_seg/a4/cizgi.py` | iskelet → parçalar → `Iskelet` (`grafik` ile) |
| `deneyler/asama1_seg/a4/cok_olcek.py` | çok ölçekli / karolu olasılık haritası, önbellek |
| `deneyler/asama1_seg/a4/olc.py` | duvar F1, ince duvar duyarlılığı, yanlış pozitif nedeni |
| `deneyler/asama1_seg/a4/canny.py` | (a) Canny + Hough taban, (c) kâğıt bulma; (b) için kenar kanalı |
| `deneyler/asama1_seg/a4/calistir.py` | ayar araması, seviye ölçümü, geliştirme seti görseli (CLI) |
| `deneyler/asama1_seg/model.py`, `egit.py` (değişir, Görev 9) | `giris` kanal sayısı, `--kanal canny` |
| `deneyler/asama1_seg/test_a4.py` (yeni), `test_sentetik.py` (ekler) | testler |
| `deneyler/asama1_seg/RAPOR_A4.md` (yeni) | her aşamanın raporu (aşama aşama büyür) |

---

## Aşama 1 — Eşli veri ve doğru cevap (Görev 1–2) → DUR

### Task 1 (Görev 1): Zorluk seviyeleri ve eşli veri setleri

**Files:** Create `sentetik/seviye.py`, `seviye_veri.py`; Modify `sentetik/__init__.py`, `kalem.py`, `kagit.py`,
`sahne.py`; Test `test_sentetik.py`.

**Interfaces:**
- Produces: `SEVIYELER: dict[str, dict]` (anahtarlar `icerik`, `el`, `kagit`, `foto`, bool); `uret(plan_tohumu,
  gorunum_tohumu=0, negatif=None, seviye="gercekci") -> dict` (etikete `seviye`, `kagit_koseleri` [4 × (x, y)]
  eklenir); `seviye_veri_uret(seviye: str, plan_sayisi_kume: int = 300, uzun_kenar: int = 2048, surec: int = 10) ->
  Path` (`dataset/seviye_<seviye>/`, yalnız `dogrulama` ve `test` kümesi planları, hepsinde aynı plan tohumları). Etikete
  ayrıca `duvarlar_kagit` (duvarların kâğıt koordinatı; seviyeler arası karşılaştırma); fotoğrafsız seviyelerde
  `kagit_koseleri` = görüntü köşeleri.

Seviyeler (kararlar):

| Seviye | İçerik (ölçü, yazı, negatif) | El (titreme, kalınlık/yoğunluk değişimi, taşma, kopukluk, renk) | Kâğıt (renk, desen, katlanma) | Foto (sahne, perspektif, ışık, gürültü, bulanıklık, JPEG, çözünürlük) |
|---|---|---|---|---|
| `yalin` | yok (yalnız duvar, açıklık, kolon) | yok | yok | yok |
| `temiz` | var | yok | yok | yok |
| `el` | var | var | yok | yok |
| `kagit` | var | yok | var | yok |
| `foto` | var | yok | yok | var |
| `gercekci` | var | var | var | var (= v4 dağılımı) |

- El kapalı: kalem siyah (0, 0, 0), yoğunluk 1, kalınlık seçilen değer ama sabit (değişim yok), titreme / kopukluk /
  leke / taşma 0, harf titremesi yok. Kalınlık **içerik akışından** seçilir (ince duvar analizi seviyeler arasında
  karşılaştırılabilsin). Yazı tipi (üslup) içerik akışından, aynı.
- Kâğıt kapalı: düz beyaz (255). Foto kapalı: kâğıt görüntüsü doğrudan, kayıpsız.
- Rastgele akışlar: `rng_icerik = default_rng([plan, gorunum, 4, 0])` (stil, kalınlıklar, ölçü yerleşimi, negatif
  seçimi, yazı), `rng_gorunum = default_rng([plan, gorunum, 4, 1])` (kalem gürültüsü, kâğıt, sahne, fotoğraf).
  `SURUM = 4`. v4 veri seti ve `unet24_v4` değişmez (eski görüntüler yeniden üretilemez; dağılım aynı).
- Kayıt: uzun kenar 2048 (çok ölçekli tahmin gerçek ayrıntı görsün; 1024'te kaydedilirse 1536 / 2048 yalnız büyütme
  olur). 300 doğrulama + 300 test planı / seviye, 6 seviye ≈ 3 600 görüntü (~4 GB; disk boş 31 GB).

- [ ] **Step 1: Failing tests** (`test_sentetik.py`):
  - `test_seviyeler_ayni_dogru_cevap`: plan 0–3 için 6 seviyede `etiket["duvarlar"]`ın kâğıt koordinatları (yeni
    `etiket["duvarlar_kagit"]`) ve `acikliklar` birebir aynı; `yalin`, `temiz`, `el`, `kagit` maskeleri birebir aynı
    (`np.array_equal`).
  - `test_temiz_seviye_bozulmasiz`: `temiz` görüntüde kâğıt pikselleri 255 (mürekkepten 3 px uzakta), mürekkep
    renkleri yalnız gri (B = G = R); `yalin` görüntüde `sayilar == []` ve `olcu_cizgileri == []`.
  - `test_seviye_yalniz_kendi_bozulmasi`: `el` beyaz zeminli; `kagit` düz çizgili (titreme 0: duvar çizgisinin orta
    çizgiden sapması < 1 px); `foto` siyah kalemli; parametrelerde ilgili bayraklar.
  - `test_kagit_koseleri`: `gercekci` ve `foto`da köşeler görüntü koordinatında; kâğıt pikseli bu dörtgenin içinde.
- [ ] **Step 2:** `pytest deneyler/asama1_seg/test_sentetik.py -k "seviye or kagit_koseleri" -v` → FAIL.
- [ ] **Step 3:** Uygula (yukarıdaki kararlar). Eski testler (v3 dağılım testleri) yeni akışla da geçmeli.
- [ ] **Step 4:** Bütün testler → PASS (`pytest deneyler/asama1_seg/ -q`).
- [ ] **Step 5:** Üret: `python -m deneyler.asama1_seg.seviye_veri --hepsi` → 6 klasör; aynı planın 6 seviyesini yan
  yana gösteren görsel `gorseller/a4/seviyeler/<plan>.jpg` (5 plan). Gözle kontrol.
- [ ] **Step 6: Commit.**

### Task 2 (Görev 2): Etiketten doğru iskelet (ölçüm birimi)

**Files:** Create `a4/__init__.py`, `a4/dogru.py`; Test `test_a4.py`.

**Interfaces:**
- Consumes: etiket (Görev 1), `mimarlik.faz3.iskelet.Iskelet, Duvar, Aciklik`.
- Produces: `dogru_iskelet(etiket: dict, en_kisa_h: float = 1.0) -> Iskelet` (görüntü koordinatında);
  `kahin_maske_f1(ornek: dict) -> dict` (doğru maskeyi boru hattına sokar; Görev 4'ten sonra çalışır).

Kurallar (kararlar): duvarlar (1) başka bir duvarın ucu üstüne düştüğü yerde (≤ 0,5 h; T ve artı birleşimleri)
bölünür, (2) açıklık aralığında bölünür, açıklık parçası sayılmaz (maskede duvar değil), (3) görüntü sınırında
kırpılır, (4) 1 h'den kısa parçalar atılır (kapı yanı kırpıntıları; bulunan tarafta da aynı kural, Görev 4).
`Duvar.cizgi` = "tek" / "cift"; `kalinlik_px` etiketten; ek alan `kalem_px` (çizgi kalınlığı, ince duvar analizi).

- [ ] **Step 1: Failing tests** (`test_a4.py`):
  - `test_dogru_iskelet_kapi_boler`: tek odalı, bir duvarında kapı olan elle kurulmuş etiket → o duvar 2 parça; toplam
    duvar sayısı 5.
  - `test_dogru_iskelet_t_birlesim`: T birleşimi → üstteki duvar 2 parça.
  - `test_dogru_iskelet_kisa_parca_ve_kirpma`: kapı yanında 0,6 h'lik parça atılır; görüntü dışına taşan duvar sınırda
    kırpılır; tamamen dışarıdaki atılır.
  - `test_dogru_iskelet_kendisiyle_f1_bir`: `asama1_olc(dogru, dogru, h, sekil)["duvar"]["f1"] == 1.0` (5 sentetik
    örnek).
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5: Commit.**

**Aşama 1 raporu (`RAPOR_A4.md` §1):** seviye tanımı ve görseller, veri sayıları. **DUR.**

---

## Aşama 2 — Temiz görüntüde yöntemi oturtmak (Görev 3–5) → DUR

### Task 3 (Görev 3): Morfoloji ve iskelet

**Files:** Create `a4/morfoloji.py`; Test `test_a4.py`.

**Interfaces:**
- Produces: `maske_temizle(p: np.ndarray, h: float, ayar: dict) -> np.ndarray[uint8]` (eşik 0,5 → açma → yönlü
  kapama → küçük bileşen silme → delik doldurma); `iskelet(m: np.ndarray, yontem: str = "zhang") -> np.ndarray[uint8]`
  (`"zhang"`: `cv2.ximgproc.thinning`, `"lee"`: `skimage.morphology.skeletonize(method="lee")`);
  `on_morfoloji(bgr: np.ndarray, h: float, ayar: dict) -> np.ndarray` (aydınlık düzeltme: gri / kapama · 255;
  isteğe bağlı siyah şapka ile ince çizgi güçlendirme; modele girmeden önce).
- `ayar` anahtarları (bütün uzunluklar h katı): `acma_h` (0 = kapalı), `kapama_h` (yatay ve dikey çizgi elemanı;
  kırık duvarı birleştirir), `en_kucuk_alan_h2`, `delik_h2`, `on_isleme` ("yok" | "aydinlik" | "aydinlik+siyah_sapka").

- [ ] **Step 1: Failing tests:**
  - `test_kapama_kirik_duvari_birlestirir`: 0,3 h boşluklu yatay şerit, `kapama_h=0.5` → tek bileşen; `kapama_h=0` → 2.
  - `test_kucuk_bilesen_silinir`: 0,2 h²'lik leke silinir, duvar şeridi kalır.
  - `test_iskelet_tek_piksel_ve_baglanti`: L biçimli kalın şerit → iskelet 1 px kalınlıkta (8-komşuluk), tek bileşen,
    uçlar ≤ 0,5 h kısalır.
  - `test_on_morfoloji_aydinlik`: eğimli aydınlatmalı yapay kâğıtta kâğıt bölgesinin std'si ≥ 3 kat düşer.
- [ ] **Step 2–4:** FAIL → uygula → PASS. **Step 5: Commit.**

### Task 4 (Görev 4): İskelet → duvar çizgileri → `Iskelet` ve ölçüm

**Files:** Create `a4/cizgi.py`, `a4/olc.py`; Test `test_a4.py`.

**Interfaces:**
- Consumes: `iskelet_bul.grafik(cs, h, kroki)` ve `_C(p, q, kal, koy, cift)` (içe aktarılır, değişmez); `asama1_olc`,
  `duvar_eslesmesi` (`deneyler/faz3_prototip/olc.py`); `dogru_iskelet` (Görev 2).
- Produces: `parcalar(isk_px: np.ndarray, h: float, ayar: dict) -> list[tuple[pt, pt]]` (iskelet piksel grafiği:
  `skan` ile düğüm / uç; dallar → `cv2.approxPolyDP(eps = ayar["dp_h"]·h)` → düz parçalar; `ayar["dal_h"]`'den kısa
  uç dalları (iskelet sakalı) budanır; doğrudaş parçalar açı ≤ 6°, boşluk ≤ `ayar["bosluk_h"]`·h birleşir; ≥
  `ayar["en_kisa_h"]`·h kalır); `maske_iskelet(m, h, ayar) -> Iskelet` (parçalar → `_C` → `grafik`);
  `duvar_olc(bulunan: Iskelet, dogru: Iskelet, h, sekil, etiket) -> dict` (`asama1_olc["duvar"]` + aşağıdakiler).
- `duvar_olc` ekleri (kararlar):
  - **ikincil ölçüt (kullanıcı kararı 2026-12-09, sonuçlardan ÖNCE yazıldı):** ana ölçüt AYNEN kalır (bütün
    parçalarla duvar F1; ayar araması ve beklenen eşikler bununla). Yanına yalnız ≥ 2 h uzunluktaki parçalarla duvar
    F1 raporlanır (`duvar_2h`): doğru tarafta < 2 h parçalar çıkarılır, bulunan tarafta da < 2 h parçalar çıkarılır,
    sonra aynı eşleşme (≤ 3 h, ≤ 10°). Amaç kısa parçaların etkisini ayırmak; ana ölçüt sonuca göre değiştirilmez.
  - **ince duvar duyarlılığı:** doğru duvarlar modele giren çözünürlükteki çizgi kalınlığına göre kovalara ayrılır:
    < 1,5 px, 1,5–2,5, 2,5–4, ≥ 4 px; ayrıca `soluk` kalem; her kovada duyarlılık. (i02 ve mimarın ince kalemli
    krokileri için.)
  - **yanlış pozitif nedeni:** eşleşmeyen her bulunan duvar, etiketteki negatif çizgilerden birine (uç ortalama
    uzaklığı ≤ 1,5 h, açı ≤ 10°) yakınsa o türle (`duvar_olcu`, `cephe_olcu`, `uzatma`, `kagit_cercevesi`, `arsa`),
    değilse kâğıt kenarı / görüntü kenarı (≤ 1 h) ya da `diger` sayılır.

- [ ] **Step 1: Failing tests:**
  - `test_maske_iskelet_dikdortgen_oda`: doğru maskeden çizilmiş 4 duvarlı oda → 4 duvar, F1 = 1.
  - `test_maske_iskelet_cift_duvar_orta_cizgi`: gövdeli çift duvar maskesi → orta çizgide tek duvar (uçlar ≤ 0,5 h).
  - `test_bos_tahmin`: sıfır maske ve tek piksel → `duvar_olc` F1 = 0, hata yok.
  - `test_yp_nedeni_olcu_cizgisi`: duvara paralel, etikette `cephe_olcu` olan sahte duvar → neden `cephe_olcu`.
  - `test_ince_duvar_kovalari`: 1 px ve 5 px kalemli iki duvar → iki ayrı kova, duyarlılıklar doğru.
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5: Kâhin maske ölçümü:** `python -m deneyler.asama1_seg.a4.calistir kahin --seviye yalin temiz --kume
  dogrulama` (doğru maske → iskelet → F1; modelden bağımsız, yöntemin tavanı). **Beklenen ≥ 0,97**; değilse sorun
  çizgi çıkarmada: düzelt, sonra devam.
- [ ] **Step 6: Commit.**

### Task 5 (Görev 5): Çok ölçekli tahmin, ayar araması, temiz seviyede A4

**Files:** Create `a4/cok_olcek.py`, `a4/calistir.py`; Test `test_a4.py`.

**Interfaces:**
- Consumes: `egit.tahmin`, `egit.yukle_model`; Görev 3–4.
- Produces: `olasilik(model, bgr, uzunlar: tuple[int, ...], birlestir: str = "ort", karo: int | None = None) -> np.ndarray`
  (her uzun kenarda tahmin, asıl boyuta geri ölçekleme, "ort" ya da "max"; bellek hatasında 1024 karo, %25 örtüşme);
  önbellek `dataset/a4_onbellek/<model>/<seviye>/<id>_<uzun>.npz` (fp16; ayar araması tahmini tekrarlamaz).
- `calistir.py` alt komutları: `kahin`, `ayar` (ızgara arama), `olc` (seviye × küme), `gelistirme` (görsel).
- Ayar araması (karar): `temiz` + `yalin` seviyesi, `dogrulama` kümesi (300 plan). Izgara (~200 birleşim):
  `on_isleme` {yok, aydinlik}, `uzunlar` {(1024), (1536), (2048), (1024, 1536), (1024, 1536, 2048)}, `birlestir`
  {ort, max}, `acma_h` {0, 0,1}, `kapama_h` {0, 0,3, 0,6}, `en_kucuk_alan_h2` {0, 0,5, 2}, `iskelet` {zhang, lee},
  `dp_h` {0,2, 0,4}, `dal_h` {0,5, 1}, `bosluk_h` {0,5, 1,5}, `en_kisa_h` {1,0, 2,0}. Önce tahmin parametreleri
  (ölçek, birleştirme, ön işlem), sonra morfoloji, sonra çizgi parametreleri (sıralı arama; tam ızgara değil). Ölçüt:
  ortalama duvar F1 (görüntü başına). Seçilen ayar `a4/ayarlar.json`'a yazılır, **commit'lenir**, sonra `test` ölçülür.

- [ ] **Step 1: Failing tests:**
  - `test_olasilik_tek_olcek_ayni`: `uzunlar=(W,)` ile `egit.tahmin` aynı (küçük rastgele model, CPU).
  - `test_karolu_ayni`: `karo=64` ile karosuz sonuç farkı < 1e-3 (CPU, 160 × 200 görüntü).
  - `test_ayar_json_yuvarlak`: `ayarlar.json` yaz / oku aynı.
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5:** `calistir ayar --model unet24_v4` → `ayarlar.json`; commit.
- [ ] **Step 6:** `calistir olc --model unet24_v4 --seviye yalin temiz --kume test`.
  **Beklenen:** `yalin` F1 ≥ 0,95, `temiz` ≥ 0,90 (hocanın "neredeyse tam başarı"). Tutmazsa DUR ve tanıla:
  kâhin maske iyi ama model kötü → model temiz görüntüyü hiç görmedi (alan farkı: v4 eğitiminde düz beyaz / siyah
  kalem yok); kâhin de kötü → çizgi çıkarma.
- [ ] **Step 7: Commit.**

**Aşama 2 raporu (§2):** kâhin F1, seçilen ayar (ve ayarın F1'e etkisi: ölçek, morfoloji, çizgi adımlarının her biri
açılıp kapanınca), temiz / yalın test F1, ince duvar kovaları, YP nedenleri. **DUR.**

---

## Aşama 3 — Seviyeler ve geliştirme seti (Görev 6) → DUR

### Task 6 (Görev 6): Bütün seviyelerde ölçüm, ölçü çizgisi raporu, geliştirme seti görseli

**Files:** Modify `a4/calistir.py`; Create `RAPOR_A4.md` §3.

- [ ] **Step 1:** `calistir olc --model unet24_v4 --seviye el kagit foto gercekci --kume test` (dondurulmuş ayar).
- [ ] **Step 2:** Rapor tablosu: seviye × {duvar P / R / F1, piksel IoU, ince duvar kovaları, soluk kalem, YP nedeni
  dağılımı}; temizden her seviyeye F1 düşüşü ("hangi bozulma ne kadar zarar"). Ayrıca `yalin` − `temiz` farkı =
  yalnız ölçü / yazı / negatif içeriğinin zararı.
- [ ] **Step 3: Ölçü çizgisi ayrı başlık:** YP'lerin ne kadarı `duvar_olcu` / `cephe_olcu` / `uzatma` (hangi
  seviyede); morfoloji adımlarının (açma, en küçük bileşen, en kısa duvar) bu YP'leri ne kadar azalttığı ve aynı
  anda kaç gerçek duvarı kaybettirdiği (aynı kalemli, duvara paralel uzun çizgi morfolojiyle ayrılamaz: beklenen).
- [ ] **Step 4:** `calistir gelistirme --model unet24_v4` → i01, i02, i06–i09 üzerinde bulunan duvar çizgileri
  (renkli, düğümlü) `gorseller/a4/gelistirme/<k>.jpg`; i02 ince dış duvarları ve i08 dış çizgisi ("belirsiz: bahçe
  duvarı olabilir") ayrıca not.
- [ ] **Step 5: Commit.**

**DUR.**

---

## Aşama 4 — Canny: taban ve kâğıt kenarı (Görev 7–8; eğitim yok) → DUR

### Task 7 (Görev 7): Canny + Hough taban (4a)

**Files:** Create `a4/canny.py`; Test `test_a4.py`.

**Interfaces:**
- Produces: `canny_kenar(gri: np.ndarray, sigma: float = 0.33) -> np.ndarray[uint8]` (eşikler medyandan: (1 ∓ σ) ·
  medyan; Gauss 3 × 3 önce); `canny_hough_iskelet(bgr, h, ayar) -> Iskelet` (Canny → `HoughLinesP` (en kısa
  `hough_h`·h, boşluk 0,5 h) → bir kalem çizgisinin iki kenarı: paralel (≤ 6°), aralığı ≤ `cift_kenar_h`·h, örtüşmesi
  ≥ %50 → orta çizgi; çift duvar yüzleri `iskelet_bul.cift_eslestir` gibi birleşir → `_C` → `grafik`).
- Ayar: aynı protokol (temiz `dogrulama`, ~40 birleşim: σ, `on_isleme`, `hough_h`, `cift_kenar_h`); `ayarlar.json`
  ayrı anahtar `canny_taban`.
- [ ] **Step 1: Failing tests:** `test_canny_iki_kenar_tek_duvar` (3 px siyah çizgi → 1 duvar, orta çizgide);
  `test_canny_bos_goruntu` (düz beyaz → 0 duvar, hata yok).
- [ ] **Step 2–4:** FAIL → uygula → PASS; ayar; commit.
- [ ] **Step 5:** Ölç: bütün seviyeler, `test`; tabloya model ile yan yana (duvar F1, ince kovalar, YP nedeni).
  Ek taban: mevcut kural tabanlı `iskelet_bul.iskelet_bul(bgr, [], h)` aynı seviyelerde (ücretsiz; v1 Aşama 1).

### Task 8 (Görev 8): Kâğıt bulma, perspektif ve kâğıt dışı maske (4c)

**Files:** Modify `a4/canny.py`; Test `test_a4.py`.

**Interfaces:**
- Produces: `kagit_bul(bgr) -> np.ndarray | None` (4 × 2 köşe; Canny → genişletme → en büyük dışbükey 4 köşeli kontur;
  A1 `on_isleme.perspektif` kurallarıyla: alan %50–98, köşeler kenardan ≥ %1 içeride; yoksa `None`);
  `kagida_duzelt(bgr, koseler) -> (bgr, M)` (perspektif düzeltme + kâğıt dışı beyaz); ölçümde doğru iskelet `M` ile
  taşınır.
- Ölçüm (karar): `foto` ve `gercekci` `test`: bulma oranı, köşe hatası (köşegen yüzdesi; ≤ %2 = doğru), yanlış
  bulma (köşe hatası > %5), kırpık kâğıtta `None` oranı; sonra `unet24_v4` boru hattı düzeltmeli / düzeltmesiz duvar
  F1 ve kâğıt / görüntü kenarı YP sayısı.
- [ ] **Step 1: Failing tests:** `test_kagit_bul_sentetik_dortgen` (koyu zeminde döndürülmüş beyaz dörtgen → köşe
  hatası < %1); `test_kagit_bul_kirpik_none` (kâğıt kadrajdan taşıyor → `None`).
- [ ] **Step 2–4:** FAIL → uygula → PASS. **Step 5:** ölç; geliştirme seti görseli (bulunan dörtgen). **Step 6:** Commit.

**Aşama 4 raporu (§4):** Canny tabanı model karşısında; kâğıt bulma doğruluğu ve F1'e etkisi; Canny'nin aynı kalemli
ölçü çizgisini ayıramaması (YP nedeni tablosu). **DUR.**

---

## Aşama 5 — Canny ek kanal (Görev 9; 130 dk eğitim) → DUR

### Task 9 (Görev 9): U-Net'e Canny kanalı (4b)

**Files:** Modify `model.py` (`HafifUNet(taban=24, giris=3)`; `model_kur("unet24c_v4")` → `giris=4`), `egit.py`
(`Kesitler(..., kanal=None|"canny")`: Canny artırmalardan SONRA kesit üstünde; `tahmin` aynı çözünürlükte Canny
ekler; checkpoint'e `kanal` yazılır, `yukle_model` okur); Test `test_model.py`.

- [ ] **Step 1: Failing tests:** `test_unet_dort_kanal` (çıktı boyutu; parametre farkı yalnız ilk katman);
  `test_kesit_canny_kanali` (4 × 512 × 512, 4. kanal ikili); `test_tahmin_kanal_checkpointten` (kaydet / yükle
  sonrası `tahmin` 4 kanal kullanır).
- [ ] **Step 2–4:** FAIL → uygula → PASS; commit.
- [ ] **Step 5:** Eğit: `egit egit unet24c_v4 --veri dataset/sentetik_v4_10k --sure-dk 130 --kanal canny` (ayrık
  süreç: `Start-Process`; oturum kapanınca ölmesin).
- [ ] **Step 6:** Ölç: sentetik v4 test IoU; bütün seviyeler duvar F1 (Görev 5 ayarı, dondurulmuş); **ince ve soluk
  kovalarda** `unet24_v4` ile fark; geliştirme seti yan yana (`karsilastir_gorsel unet24_v4 unet24c_v4`; tahmin
  kanalı checkpoint'ten).
- [ ] **Step 7: Commit.**

**Aşama 5 raporu (§5):** ek kanal ince / soluk çizgide fark yarattı mı; tek değişken (aynı veri, süre, mimari, yalnız
giriş). **DUR.** Sonra: ölçü çizgisi ayrı sınıf deneyi (kullanıcı kararı, A4'ten sonra).

---

## A4 ek: ölçü çizgisi ayrı sınıf (`unet24_v6`; kullanıcı kararı 2026-12-10) — ölçüt SONUÇLARDAN ÖNCE

> Bu bölüm, eğitim ve ölçüm yapılmadan, sonuçlar görülmeden yazıldı ve commit'lendi. Ölçüt sonuca göre değiştirilmez.

**Başarı ölçütü (kullanıcı, 2026-12-10; hepsi test kümesi, seviye başına 300 plan, Aşama 2 ayarı, ayar araması yok;
karşılaştırma `unet24_v4` ile):**

1. **ANA:** `gercekci` seviyede ana F1 (görüntü başına ortalama duvar F1, bütün parçalar) v4'e göre **en az +0,03**
   artmalı **ve** görüntü başına eşli farkın bootstrap %95 güven aralığı (5 000 tekrar, `a4/eslesik.py` yöntemi)
   sıfırı içermemeli. (v4: 0,7396.)
2. `gercekci` seviyede **ölçü çizgisi kaynaklı sahte duvar** sayısı (`yp_nedeni` ∈ {duvar_olcu, cephe_olcu, uzatma};
   v4'ün etiketindeki `olcu_cizgileri`yle) v4'e göre **en az %40 azalmalı** (v4: 1 318 → en çok 790).
3. **Hiçbir seviyede** (yalin, temiz, el, kagit, foto, gercekci) ana F1 v4'e göre **0,01'den fazla gerilememeli**
   (nokta tahmini: v6 − v4 ≥ −0,010).
4. `gercekci` seviyede duvar **duyarlılığı 0,85'in altına düşmemeli** (toplanmış duyarlılık; v4: 0,8714).

Dördü birlikte tutarsa "başarılı". Biri tutmazsa "başarısız" yazılır; hangisinin tuttuğu ayrı ayrı raporlanır.

**Önceden sabitlenen deney kararları:**

- **Tek değişken:** eğitim verisi `sentetik_v4_10k` ile aynı planlar ve aynı görüntüler (aynı tohum, `SURUM` 4
  değişmez; üretici yalnız etikete yazar, görüntü piksel piksel aynı olmalı: testle denetlenir). Değişen yalnız
  maskede yeni sınıf 5 (ölçü) ve modelin 2. çıkış kanalı. Eğitim ayarları v4 ile aynı (130 dk, toplu 4, lr 1e-3,
  fp32, 512 kesit, aynı doğrulama alt kümesi; en iyi checkpoint duvar kanalı piksel IoU'suyla).
- **Düzeltme (2026-12-10, eğitimden ve sonuçlardan ÖNCE):** "aynı görüntüler" uygulanamadı. Aşama 1'de içerik ve
  görünüm rastgele akışları ayrıldığı için (Aşama 1 kararı; bu planın "Gerçekçi seviye ≠ v4 görüntüleri" riski)
  şimdiki üretici aynı tohumla `sentetik_v4_10k` görüntülerini vermiyor (test: v4 görüntüsüyle eşitlik ölçü
  değişikliğinden ÖNCE de tutmuyordu). Bunun yerine `sentetik_v6_10k`: aynı plan tohumları (0–9 999, görünüm 0),
  aynı küme bölünmesi, `gercekci` seviye, şimdiki üretici → dağılım v4 ile aynı, örnekler farklı. Ölçü etiketi
  eklemenin görüntüyü değiştirmediği Aşama 1 seviye görüntüleriyle piksel piksel denetlendi
  (`test_olcu.test_goruntu_degismez`). Bedeli: v4 / v6 farkına "aynı ayarla iki eğitim arası" oynaklık da karışır
  (ölçülmedi; v4 / v5 farkları bu büyüklükte bir oynaklık için ~±0,01 fikri veriyor, kesin değil).
- **Maske sınıf 5:** ölçü çizgisi (duvar ölçüsü, cephe ölçüsü), uzatma çizgileri (cephe ve duvar ölçüsündeki kısa
  uzatmalar), tik işaretleri (eğik, dik, nokta, ok), oda içi oklu ölçü çizgisi. İdeal geometri etrafında
  G = max(3 px, 0,3 h) şerit. Yalnız sınıf 0 olan piksellere yazılır: duvar / kapı / pencere / kolon maskesi v4 ile
  birebir aynı kalır. Çerçeve, arsa, yazı, sayı 0 kalır.
- **Kayıp:** duvar kanalı BCE + Dice (v4 ile aynı) + 0,5 × ölçü kanalı BCE + Dice.
- **Değerlendirilen model çıktısı (ANA):** yalnız duvar kanalı, v4 ile aynı son işlem (eşik 0,5, Aşama 2 ayarı).
  İkincil (ölçüte girmez, yalnız raporlanır): `p_ölçü > p_duvar` olan pikselde duvar olasılığını 0 yapmak.
- **Ek rapor (ölçüte girmez):** ölçü kanalı piksel IoU ve F1 (Dice) seviye başına; gerçek duvar piksellerinin ve
  doğru duvar parçalarının ne kadarının "ölçü" sayıldığı (piksel: duvar maskesinde `p_ölçü ≥ 0,5`; parça: şeridinin
  yarısından fazlası öyle olan doğru duvar).
- **Sonraki iş için "en iyi model":** dört ölçüt tutarsa `unet24_v6`, tutmazsa `unet24_v4` (temel model). Aşama 3'te
  kalan iki iş (morfolojinin ölçü YP etkisi, geliştirme seti görselleri) bununla yapılır.

---

## Süre tahmini

| Aşama | İş | Süre (yaklaşık) |
|---|---|---|
| 1 | kod + 6 seviye × 600 görüntü üretim | kod ½ gün, üretim ~30 dk |
| 2 | kod + tahmin önbelleği (600 × 5 ölçek) + ayar araması | ½–1 gün, hesap ~1 saat |
| 3 | ölçüm + görsel | ~1 saat |
| 4 | Canny taban + kâğıt | ½ gün |
| 5 | eğitim 130 dk + ölçüm | ~3 saat |

## Riskler ve açık kararlar

- **Alan farkı:** `unet24_v4` hiç düz beyaz / siyah kalemli görüntü görmedi; temiz seviyede beklenenden kötü olabilir
  (bu durumda "yöntem" değil "eğitim verisi" sorunu; ayrıştırmak için kâhin maske var). Gerekirse ayrı karar: temiz
  seviyeleri eğitime katmak.
- **F1 birimi:** duvar parçalaması (kesişim, açıklık, 1 h kuralı) iki tarafta aynı olmalı; yoksa F1 yanıltır (Görev 2,
  4 testleri).
- **Gerçekçi seviye ≠ v4 görüntüleri:** akışlar ayrıldığı için aynı tohum farklı görüntü verir; dağılım aynı.
- **Ayar aşırı uyumu:** 300 doğrulama planında ~200 birleşim; seçilen ayar test kümesinde raporlanır, test sonucu
  ayara geri beslenmez.
- **Ölçü çizgisi:** aynı kalemli, duvara paralel uzun çizgiler morfoloji ve Canny ile ayrılamayabilir; YP nedeni
  ölçümü bunu sayıyla gösterecek (ayrı sınıf deneyinin gerekçesi).
