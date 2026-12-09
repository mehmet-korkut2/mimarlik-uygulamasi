# A4: kolaydan zora — maske → iskelet → duvar F1 (rapor, aşama aşama büyür)

Plan: `docs/superpowers/plans/2026-12-09-a4-kolaydan-zora.md` (dal `asama1-a4`). Temel model `unet24_v4`, eşik 0,5.
Gerçek test krokileri (01–07, i03–i05) ve m01'de çalıştırılmadı.

## 1. Aşama 1: eşli veri ve doğru cevap (Görev 1–2)

### 1.1 Zorluk seviyeleri

Sentetik üretici sürüm 4 (`sentetik/seviye.py`, `uret(..., seviye=)`). İki ayrı rastgele akış var:

- **İçerik akışı:** plan yerleşimi, duvar stili, kalem kalınlığı, ölçü/yazı yerleri ve negatif seçimi.
- **Görünüm akışı:** el titremesi, kâğıt, sahne ve fotoğraf.

Bu yüzden aynı planın bütün seviyeleri **aynı doğru cevabı** paylaşır. Fotoğrafsız seviyelerin maskeleri birebir
aynıdır (testle doğrulandı).

| Seviye | İçerik (ölçü, yazı, negatif) | El | Kâğıt | Foto |
|---|---|---|---|---|
| `yalin` | yok (yalnız duvar, açıklık, kapı kanadı, kolon) | yok | yok | yok |
| `temiz` | var | yok | yok | yok |
| `el` | var | var | yok | yok |
| `kagit` | var | yok | var | yok |
| `foto` | var | yok | yok | var |
| `gercekci` | var | var | var | var (= v4 dağılımı) |

El kapalıyken çizim şöyle:

- Kalem siyah, yoğunluğu 1. Kalınlık içerik akışından gelir ve çizgi boyunca sabittir.
- Titreme, kopukluk, leke, uçta taşma ve harf düzensizliği yoktur.
- Görünüm SVG çizimine benzer.

El açıkken kalemin rengi de değişir (mavi, kurşun vb.).

Görsel: `gorseller/a4/seviyeler/p0000NN.jpg` (5 plan, git dışı; `python -m deneyler.asama1_seg.a4.seviye_gorsel`).
Gözle kontrol edildi: aynı plan ve aynı içerik görünüyor, her seviye yalnız kendi bozulmasını ekliyor.

### 1.2 Veri setleri

Klasörler `dataset/seviye_<seviye>/` (`python -m deneyler.asama1_seg.seviye_veri --hepsi`, toplam ~19 dk).

- **Planlar:** plan tohumu 0'dan başlayarak ilk 300 `dogrulama` ve ilk 300 `test` planı. Bunlar `unet24_v4`'ün eğitim
  kümesinde yok.
- **Boyut:** her seviyede aynı 600 plan, görünüm tohumu 0, uzun kenar 2048.

| Seviye | Görüntü | Tek / çift / taralı | Ort. sayı | Duvar pikseli | Negatifli | Boyut |
|---|---|---|---|---|---|---|
| yalin | 600 | 256 / 206 / 138 | 0 | %5,3 | %0 | 93 MB |
| temiz | 600 | 256 / 206 / 138 | 24,5 | %5,3 | %67,5 | 167 MB |
| el | 600 | aynı | 24,5 | %5,3 | %67,5 | 209 MB |
| kagit | 600 | aynı | 24,5 | %5,3 | %67,5 | 459 MB |
| foto | 600 | aynı | 24,5 | %3,6 | %67,5 | 301 MB |
| gercekci | 600 | aynı | 24,5 | %3,6 | %67,5 | 346 MB |

Fotoğraflı seviyelerde duvar payı daha düşük, çünkü kâğıt görüntünün bir kısmını kaplıyor.

**Not:** `gercekci`, v4 eğitim verisiyle aynı dağılımdan gelir ama aynı görüntüleri içermez. Yeni akışlar yüzünden
eski görüntüler yeniden üretilemez; v4 veri seti ve `unet24_v4` değişmedi.

### 1.3 Doğru iskelet (ölçüm birimi)

`a4/dogru.py` `dogru_iskelet(etiket)`, bulunan iskeletle aynı birimde sayılsın diye doğru duvarları şöyle hazırlar:

1. Duvar T ve artı birleşiminde bölünür: başka bir duvarın ucu ≤ 0,5 h yakındaysa ya da iki duvar içten kesişiyorsa.
2. Açıklıkta bölünür; açıklık parçası sayılmaz.
3. Görüntü sınırında kırpılır.
4. 1 h'den kısa parçalar atılır.

Ayrıca taralı duvar "cift" sayılır ve her duvara `kalem_px` (ince duvar analizi için) eklenir.

Testler (`test_a4.py`, 6 test) şunları kapsıyor: kapı bölme, T birleşimi ve 0,5 h sınırı, kısa parça ve kırpma, çizgi
türü, sentetik örneklerde kendisiyle F1 = 1.

Örnek (plan 0–7): 11–26 duvar, 17–40 doğru parçaya dönüşüyor. Parçaların yaklaşık üçte biri 2 h'den kısa (kapı ve T
arası parçalar).

Bulunan tarafın bu kısa parçaları da üretmesi gerekiyor. Üretemezse F1 düşer; bu, Aşama 2'de izlenecek bir risk.

### 1.4 Bu aşamada alınan kararlar

- **Bir test düzeltildi.** `test_negatif_cizgiler_goruntude_murekkep` yeni akışla düştü. Üretici doğru çiziyordu;
  sorun ölçütteydi: 7×7 pencere kalın kalemde tamamen mürekkep oluyor, medyan da koyu çıkıyor. Arka plan artık 25×25
  pencerenin medyanından alınıyor.
- **Daha önce de olan bir durum:** plan kâğıdı doldurduğunda cephe ölçü çizgileri kâğıt dışına taşabiliyor (v3'te de
  vardı). Değiştirilmedi; bu çizgiler maskede zaten arka plan.
- **Temiz seviyede kalan küçük sapmalar:** yazılarda küçük açı ve sayı yerinde ±%5 kayma var (içerik akışında).
  Temiz seviye "yazı da kusursuz" değil, "kalem ve kâğıt kusursuz" demek.
- **`kahin_maske_f1` Görev 4'e taşındı:** maske → çizgi boru hattı orada yazılıyor.

## 2. Aşama 2: temiz görüntüde yöntem (Görev 3–5)

### 2.0 Ölçüt (sonuçlardan önce yazıldı, 2026-12-09)

- **Ana ölçüt:** bütün parçalarla duvar F1 (§1.3 birimi; `asama1_olc`, ≤ 3 h, ≤ 10°). Ayar araması ve beklenen
  eşikler (kâhin ≥ 0,97, yalın ≥ 0,95, temiz ≥ 0,90) bununla. Sonuca göre değiştirilmez.
- **İkincil ölçüt (`duvar_2h`):** iki tarafta da yalnız ≥ 2 h parçalar, aynı eşleşme. Kısa parçaların (kapı ve T arası)
  etkisini ayırmak için; karar vermek için kullanılmaz.

### 2.1 Yöntem (Görev 3–4)

- **Morfoloji (`a4/morfoloji.py`):** önce eşik 0,5, sonra sırasıyla açma, yatay ve dikey kapama, küçük bileşen silme ve
  delik doldurma. İskelet için iki yöntem var: Zhang (`cv2.ximgproc`) ve Lee (skimage). İsteğe bağlı aydınlık
  düzeltmesi: gri görüntü, kendi kapamasına bölünür.
- **İskeletten çizgilere (`a4/cizgi.py`):**
  1. İskelet düğüm ve dallara ayrılır; sakallar budanır.
  2. Serbest uç, maskenin o noktadaki yarıçapı kadar uzatılır. İskelet uçta bu kadar kısalır; uzatılmazsa tam 1 h'lik
     parçalar kaybolur.
  3. `approxPolyDP` ile kırık çizgiye çevrilir, doğrudaş parçalar birleştirilir.
  4. **Bölme doğru taraftakiyle aynı işlevle yapılır (`dogru.bol`).** Ürün kodundaki `iskelet_bul.grafik`
     kullanılmadı, çünkü 1,5 h'den kısa sarkan ucu taşma sayıp siliyor. Doğru taraf bu parçaları tuttuğu için kâhin
     F1 `grafik` ile 0,886, `dogru.bol` ile 0,972. (A5'te ürüne geçerken bu fark not edilmeli.)
- **Kısa parça eşiği:** bulunan tarafta yöntem ayarı (aramada seçilen 1 h); doğru tarafta sabit 1 h. Üretici açıklığı
  duvar ucundan tam 1 h uzağa koyabiliyor; bu yüzden doğru parçaların %3'ü [1, 1,05) h aralığında.
- **Ölçüm (`a4/olc.py`):**
  - `duvar` (ana) ve `duvar_2h` (ikincil);
  - ince duvar kovaları: duvar kaleminin model girişindeki kalınlığı, `kalem_px · 1536/2048`;
  - yanlış pozitif nedeni: etiketteki negatif çizgilere göre.

### 2.2 Kâhin maske (doğru maske → yöntem; modelden bağımsız tavan)

| Doğrulama, 300 plan | Ana F1 | Kesinlik | Duyarlılık | `duvar_2h` F1 |
|---|---|---|---|---|
| yalın = temiz (maske aynı) | **0,972** | 0,993 | 0,945 | 0,991 |

Beklenen ≥ 0,97 tuttu. Yani maskeden çizgiye geçiş ve ölçüm birimi doğru çalışıyor.

### 2.3 Seçilen ayar (doğrulama, yalın + temiz, seviye başına ilk 100 plan) ve adımların etkisi

Arama süresini 3 saatin altında tutmak için seviye başına 100 plan kullanıldı (300 planla ~4,4 saat sürerdi).
Seçilen ayar `a4/ayarlar.json`'da; test ölçülmeden önce commit'lendi (05d41ec).

| Adım | Seçenekler → ortalama F1 (yalın ile temizin ortalaması) |
|---|---|
| Ölçek (morfoloji ve çizgi varsayılan) | 1024: 0,717 · 1536: 0,655 · 2048: 0,526 · 1024+1536 ort: 0,703 / **max: 0,725** · 1024+1536+2048 max: 0,673 |
| Ön işlem | aydınlık düzeltmesi = yok (temiz kâğıtta beklendiği gibi etkisiz) |
| Morfoloji | yok 0,725 → küçük bileşen 0,5 h² 0,741 → kapama 0,3 h 0,746 → **açma 0,1 + kapama 0,6 + küçük bileşen 0,5: 0,773** |
| Çizgi (en iyiye göre tek tek) | zhang 0,7985 / lee 0,790 · dp 0,2 ≈ 0,4 · sakal 0,5 h 0,7985 / 1 h 0,794 · birleştirme boşluğu 1,5 h 0,7985 / 0,5 h 0,793 · kısa parça 1 h **0,7985** / 0,75 h 0,777 / 2 h 0,739 |

Seçilen ayar: 1024+1536 max, ön işlem yok, açma 0,1 h, kapama 0,6 h, küçük bileşen 0,5 h², Zhang, dp 0,2 h,
sakal 0,5 h, birleştirme boşluğu 1,5 h, kısa parça 1 h.

**Büyük ölçek zarar veriyor.** 2048'de F1 0,53'e düşüyor. Model 1024'te eğitildi: duvar kalınlığı ve h ona göre
öğrenildi. 2048'de çizgiler iki kat kalın görünüyor ve model çift duvarın gövdesini parçalıyor.

### 2.4 Test (300 plan, seçilen ayar)

| Seviye | Ana F1 (ort.) | Kesinlik | Duyarlılık | `duvar_2h` F1 | Beklenen | Doğrulama (300) |
|---|---|---|---|---|---|---|
| yalın | **0,890** | 0,873 | 0,899 | 0,915 | ≥ 0,95 ✗ | 0,890 |
| temiz | **0,722** | 0,624 | 0,861 | 0,752 | ≥ 0,90 ✗ | 0,706 |

**İnce duvar duyarlılığı (test, model girişindeki kalem kalınlığı):**

| Kova | yalın | temiz |
|---|---|---|
| < 1,5 px | — (yok) | — |
| 1,5–2,5 px (889 duvar) | 0,90 | 0,87 |
| 2,5–4 px (2338 duvar) | 0,93 | 0,89 |
| ≥ 4 px (4109 duvar) | 0,88 | 0,84 |

İnce kalemde belirgin bir düşüş yok. Bu seviyelerde < 1,5 px ve soluk kalem bulunmuyor (el kapalı); asıl ince ve
soluk kalem testi Aşama 3'te (`el`, `gercekci`).

**Yanlış pozitif nedenleri (test):**

- **Yalın:** 958 yanlış pozitifin 954'ü `diger`.
- **Temiz:** 3813 yanlış pozitif:
  - `diger` 1766;
  - `duvar_olcu` 738;
  - `cephe_olcu` 509;
  - `kagit_cercevesi` 351;
  - `uzatma` 292;
  - `arsa` 126;
  - `kenar` 31.

### 2.5 Tanı (plan Görev 5 Step 6: "tutmazsa dur ve tanıla")

Kâhin iyi (0,97) ama model kötü. Planın ayrımına göre bu, **modelin temiz görüntüde zayıf** olduğu anlamına gelir;
çizgi çıkarma sorunu değil. En kötü örnekler (görsel, git dışı) iki ayrı nedeni gösteriyor:

1. **Yalın, 0,89 (içerik yok):** model çift çizgili duvarın içini (gövdesini) yer yer boş bırakıyor ve eğik duvarları
   (cumba) parçalıyor. Parçalanan bölümler kısa, zikzaklı sahte duvarlara dönüşüyor (`diger`). Pencere sembolünün
   bulunduğu yerde gövde kopuyor.
2. **Temiz, 0,72:**
   - Yalındaki sorunlara ek olarak model ince siyah düz çizgileri duvar sanıyor: kâğıt çerçevesi, duvar ve cephe ölçü
     çizgileri, uzatma ve arsa. Bunların toplamı yanlış pozitiflerin %53'ü.
   - Yazı ve semboller de etkili: `diger` yanlış pozitif sayısı yalında 954, temizde 1766.
   - v4 eğitim verisinde negatif çizgiler vardı, ama kâğıt, renk ve el titremesiyle birlikte. Hepsinin birebir
     siyah, düz ve aynı kalınlıkta olduğu görüntüler hiç yoktu. Bu, planda öngörülen **alan farkı**.
   - Not: Aynı kalemle çizilmiş tek çizgili bir ölçü çizgisi ile tek çizgili ince bir duvar görüntüde ayırt
     edilemeyebilir; kullanıcının önceden belirttiği ve bu sonucu kısmen açıklayan bir sınır. Ayrım ancak bağlamdan
     yapılabilir: tik işaretleri, sayı, duvara paralel kayma. Tek başına morfoloji ya da Canny bunu çözemez.

### 2.6 Öneri (uygulanmadı; kullanıcı kararı)

Plan gereği yeniden eğitilmedi. Öneri: eğitim verisine **temiz ve yalın seviyeden örnekler** eklenip `unet24` aynı
takvimle yeniden eğitilir (~130 dk, fp32).

- **Ne katar:** model siyah, düz ve aynı kalemdeki negatifleri ve çift duvar gövdesini temiz koşulda görür.
- **Ne kadar:** v4 + %20–30 temiz / yalın / el / kâğıt seviyesi (eğitim kümesi planları).
- **Artısı:** alan farkını doğrudan hedefler; kolaydan zora sırasına uyar; test seviyeleri ayrı plan tohumlarında
  kaldığı için sızıntı yok.
- **Eksisi:** ~2,5 saat (veri üretimi + eğitim). Gerçekçi seviyede küçük bir gerileme riski var (Aşama 3'te
  `gercekci` ile ölçülür). Aynı kalemli ölçü çizgisi sınırı kalabilir; o durumda Aşama 3 sonrasında planlanan ayrı
  ölçü çizgisi sınıfı denenir.
- **Alternatif:** yeniden eğitmeden Aşama 3'e geçmek (el, kâğıt, foto ve gerçekçi seviyeler, geliştirme seti). Gerçek
  krokiler `gercekci`ye daha yakın olduğu için asıl soru oradaki F1. Temizdeki düşüklük gerçek kullanımı ne kadar
  etkiliyor, Aşama 3 gösterir.

## Ürüne geçerken yapılacaklar

> Kullanıcı isteği (2026-12-09). Şimdi uygulanmadı; ürün kodu (`mimarlik/`) değişmedi.

- **Bölme işlevi farkı (`grafik` ↔ `dogru.bol`).** A4'te bulunan çizgiler ürünün
  `mimarlik/faz3/asama1/iskelet_bul.grafik` işleviyle değil, doğru taraftaki `deneyler/asama1_seg/a4/dogru.bol` ile
  bölündü. `grafik`, T/artı birleşimlerde bölerken 1,5 h'den (`KESISIM_PAYI = 1.5`) kısa sarkan uçları taşma sayıp
  siliyor; `dogru.bol` bunları tutuyor (yalnız 1 h'den kısa parçaları atıyor; bulunan tarafta eşik `en_kisa_h`
  ayarı). Kâhin maskede duvar F1: `grafik` 0,886, `dogru.bol` 0,972. A4'ün bütün sayıları `dogru.bol` ile; ürüne
  alınırken:
  1. Ya ürünün Aşama 1 çıktısı `dogru.bol` mantığıyla bölünür (kısa sarkan uçlar kalır), ya da `grafik` kullanılacaksa
     A4 sayıları onunla yeniden ölçülür (aynı fark ölçülmeden ürüne taşınmamalı).
  2. Kısa sarkan uçların gerçekte duvar mı (girinti, kısa duvar başı) yoksa çizim taşması mı olduğu gerçek krokide
     farklı olabilir: `grafik`in 1,5 h kuralı taşmayı silmek için konmuştu. Hangisinin doğru olduğu ürün ölçütüyle
     ("kaç düzeltmede doğru plan") seçilmeli; sentetik F1 tek başına karar vermemeli.
  3. Serbest ucun maske yarıçapı kadar uzatılması (`a4/cizgi.parcalar`) da ürün tarafına taşınmalı; iskelet uçta
     yarıçap kadar kısalır.
