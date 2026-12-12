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

## 3. Aşama 3: bütün seviyeler, v4 taban ve v5 yeniden eğitim (kullanıcı kararı 2026-12-09)

Sıra kullanıcının kararıyla: (a) `unet24_v4` + Aşama 2 ayarı (değiştirilmedi) ile el / kâğıt / foto / gerçekçi
seviyeleri; (b) `unet24_v5` eğitimi; (c) v5 ile altı seviyenin hepsi, **aynı ayarla, ayar araması yok**; (d) bu rapor.
Hepsi `test` kümesi, seviye başına 300 plan (Aşama 2 ile aynı planlar). Gerçek kroki açılmadı.

### 3.1 `unet24_v5` nasıl eğitildi

- **Veri (`dataset/sentetik_v5_karisik`, `seviye_veri --karisik 600`):** `sentetik_v4_10k`'nin bütün örnekleri
  (sabit bağlantı) + yalnız **eğitim kümesi** planlarından yalın, temiz, el ve kâğıt seviyelerinde 600'er örnek
  (uzun kenar 1024). Eğitimde 10 397 görüntü; yeni seviyelerin payı **%23**. Test planlarına sızıntı yok
  (küme plan tohumundan; `test_karisik_planlar_egitim_ve_dengeli`).
- **Ayarlar v4 ile aynı:** `unet24`, 130 dk (süreye bağlı kosinüs), toplu 4, lr 1e-3, fp32, 512 kesit. Doğrulama
  kümesi de aynı (v4'ün gerçekçi görünümlü 1 059 doğrulama görüntüsünden 300'ü); en iyi checkpoint bununla seçildi.
  Eğitim sırasında makinede başka iş çalıştırılmadı (süreye bağlı eğitimde adım sayısı değişmesin diye): v4 15 329,
  v5 15 407 adım.
- **Doğrulama piksel IoU (v4'ün dağılımı):** v4 0,753, v5 0,735. Yeni seviyelere ayrılan adımlar gerçekçi görünümden
  alındı; aşağıdaki gerçekçi gerilemeyle tutarlı.

### 3.2 v4 ve v5, bütün seviyeler (test, 300 plan, Aşama 2 ayarı)

Ana F1 görüntü başına ortalama (ana ölçüt, değişmedi); kesinlik / duyarlılık bütün duvarlar üstünden toplanmış;
`duvar_2h` ikincil (yalnız ≥ 2 h parçalar).

| Seviye | Model | Ana F1 | Kesinlik | Duyarlılık | duvar_2h F1 |
|---|---|---|---|---|---|
| yalin | unet24_v4 | 0,890 | 0,873 | 0,899 | 0,915 |
| yalin | unet24_v5 | 0,927 | 0,915 | 0,927 | 0,945 |
| temiz | unet24_v4 | 0,722 | 0,624 | 0,861 | 0,752 |
| temiz | unet24_v5 | 0,731 | 0,614 | 0,891 | 0,760 |
| el | unet24_v4 | 0,728 | 0,595 | 0,899 | 0,764 |
| el | unet24_v5 | 0,730 | 0,596 | 0,897 | 0,762 |
| kagit | unet24_v4 | 0,717 | 0,610 | 0,867 | 0,751 |
| kagit | unet24_v5 | 0,729 | 0,602 | 0,893 | 0,762 |
| foto | unet24_v4 | 0,737 | 0,643 | 0,873 | 0,779 |
| foto | unet24_v5 | 0,734 | 0,632 | 0,873 | 0,775 |
| gercekci | unet24_v4 | 0,740 | 0,637 | 0,871 | 0,778 |
| gercekci | unet24_v5 | 0,729 | 0,624 | 0,870 | 0,769 |

**Eşli karşılaştırma** (aynı 300 plan, görüntü başına v5 − v4 ana F1; bootstrap %95 GA, 5 000 tekrar;
`a4/eslesik.py` → `sonuclar/a4_v4_v5_eslesik.json`):

| Seviye | Fark | %95 GA | v5 daha iyi / daha kötü (±0,01) |
|---|---|---|---|
| yalin | +0,037 | [+0,028; +0,047] | 160 / 64 |
| temiz | +0,009 | [−0,004; +0,022] | 144 / 128 |
| el | +0,002 | [−0,007; +0,010] | 120 / 139 |
| kagit | +0,011 | [−0,001; +0,024] | 137 / 125 |
| foto | −0,003 | [−0,014; +0,008] | 128 / 138 |
| **gercekci** | **−0,011** | **[−0,020; −0,003]** | **117 / 147** |

- **Gerçekçide gerileme VAR:** küçük (−0,011 F1; 0,740 → 0,729) ama güven aralığı sıfırı içermiyor, yani gürültü
  değil. Kesinlik düşüyor (0,637 → 0,624), duyarlılık aynı. Soluk kalem kovasında duyarlılık 0,826 → 0,794.
- **Yalında kazanç belirgin** (+0,037; sahte duvar 958 → 634, duyarlılık 0,899 → 0,927; hangi hata türünün azaldığına görselle bakılmadı).
  Temiz ve kâğıtta küçük, anlamlı olmayan kazanç; el ve fotoda fark yok.
- **Hedefler yine tutmadı:** yalın 0,927 (hedef 0,95), temiz 0,731 (hedef 0,90).

### 3.3 Hangi bozulma ne kadar zarar veriyor (v4)

- yalın → temiz (yalnız içerik: ölçü, yazı, negatif çizgiler): **0,890 → 0,722 (−0,168)**. Kaybın neredeyse tamamı bu.
- temiz → el / kâğıt / foto / gerçekçi: 0,728 / 0,717 / 0,737 / 0,740. El titremesi, kâğıt dokusu ve fotoğraf
  bozulmaları F1'i **düşürmüyor** (model zaten bunlarla eğitildi).
- İnce kalem kovalarında belirgin düşüş yok (1,5–2,5 px: 0,86–0,91; < 1,5 px yalnız foto / gerçekçide, 0,87–0,92).
  Soluk kalem en zayıf kova (0,79–0,85) ama tek başına büyük kayıp değil. **Bu yüzden plandaki Canny ek kanal
  eğitimi (Aşama 5, "ince/soluk duyarlılık belirgin düşükse") koşulu şu an sağlanmıyor.**

### 3.4 Sahte duvarlar türlerine göre

Sahte duvar = hiçbir doğru duvarla eşleşmeyen bulunan duvar (`olc.yp_nedeni`). Türler: **ölçü çizgisi** (duvar ölçüsü,
cephe ölçüsü, uzatma çizgisi), **çerçeve** (kâğıt çerçevesi, kâğıt / görüntü kenarı), **yazı** (orta noktası bir yazı ya
da sayı kutusunda; bu turda eklendi, Aşama 2'de "diğer" içindeydi), **diğer** (arsa çizgisi + kalanlar: eşya, X, kesikli
çizgi, gerçek duvarın parçalanmış / kaymış kopyası).

| Seviye | Model | Sahte duvar | ölçü çizgisi | çerçeve | yazı | diğer |
|---|---|---|---|---|---|---|
| yalin | unet24_v4 | 958 | 0 (%0) | 4 (%0) | 0 (%0) | 954 (%100) |
| yalin | unet24_v5 | 634 | 0 (%0) | 3 (%0) | 0 (%0) | 631 (%100) |
| temiz | unet24_v4 | 3813 | 1539 (%40) | 382 (%10) | 461 (%12) | 1431 (%38) |
| temiz | unet24_v5 | 4109 | 1924 (%47) | 329 (%8) | 526 (%13) | 1330 (%32) |
| el | unet24_v4 | 4486 | 2028 (%45) | 373 (%8) | 573 (%13) | 1512 (%34) |
| el | unet24_v5 | 4460 | 1950 (%44) | 361 (%8) | 718 (%16) | 1431 (%32) |
| kagit | unet24_v4 | 4060 | 1693 (%42) | 438 (%11) | 495 (%12) | 1434 (%35) |
| kagit | unet24_v5 | 4334 | 1932 (%45) | 339 (%8) | 521 (%12) | 1542 (%36) |
| foto | unet24_v4 | 3513 | 1138 (%32) | 481 (%14) | 483 (%14) | 1411 (%40) |
| foto | unet24_v5 | 3689 | 1276 (%35) | 504 (%14) | 516 (%14) | 1393 (%38) |
| gercekci | unet24_v4 | 3604 | 1318 (%37) | 401 (%11) | 560 (%16) | 1325 (%37) |
| gercekci | unet24_v5 | 3808 | 1385 (%36) | 421 (%11) | 627 (%16) | 1375 (%36) |

- İçerikli seviyelerde sahte duvarların **%32–47'si ölçü çizgisi**, %8–14'ü çerçeve, %12–16'sı yazı.
- **v5 ölçü çizgisi sahte duvarlarını azaltmadı, artırdı** (temiz 1 539 → 1 924, kâğıt 1 693 → 1 932, gerçekçi
  1 318 → 1 385). Temiz örnek eklemek duyarlılığı artırdı (temiz 0,861 → 0,891), ama model ölçü çizgisini duvardan
  ayırmayı öğrenmedi. Olası neden (yorum, deneyle sınanmadı) veri değil, etiket: ölçü çizgisi maskede "arka plan" (0); aynı kalemli tek
  çizgili ölçü çizgisi ile ince duvar arasındaki farkı (tik, sayı, duvara paralel kayma) modele öğretecek bir sinyal
  yok. Aşama 2'deki "alan farkı" tanısı yalında doğru çıktı, temizde ana neden değil.
- "Diğer"in büyük kısmı gerçek duvarın bölünmüş ya da kaymış kopyaları (yalında sahte duvarların hepsi "diğer":
  yalında negatif içerik yok).

### 3.5 İnce kalem kovaları (duyarlılık; parantezde doğru duvar sayısı)

| Seviye | Model | <1.5 | 1.5-2.5 | 2.5-4 | >=4 | soluk |
|---|---|---|---|---|---|---|
| yalin | unet24_v4 | – | 0,904 (889) | 0,925 (2338) | 0,884 (4109) | – |
| yalin | unet24_v5 | – | 0,932 (889) | 0,941 (2338) | 0,919 (4109) | – |
| temiz | unet24_v4 | – | 0,866 (889) | 0,894 (2338) | 0,841 (4109) | – |
| temiz | unet24_v5 | – | 0,903 (889) | 0,906 (2338) | 0,880 (4109) | – |
| el | unet24_v4 | – | 0,912 (889) | 0,920 (2338) | 0,883 (4109) | 0,849 (350) |
| el | unet24_v5 | – | 0,918 (889) | 0,912 (2338) | 0,885 (4109) | 0,854 (350) |
| kagit | unet24_v4 | – | 0,861 (889) | 0,896 (2338) | 0,852 (4109) | – |
| kagit | unet24_v5 | – | 0,894 (889) | 0,911 (2338) | 0,883 (4109) | – |
| foto | unet24_v4 | 0,869 (145) | 0,876 (1636) | 0,881 (2970) | 0,861 (2498) | – |
| foto | unet24_v5 | 0,855 (145) | 0,875 (1636) | 0,883 (2970) | 0,862 (2498) | – |
| gercekci | unet24_v4 | 0,901 (101) | 0,871 (1632) | 0,886 (3147) | 0,851 (2374) | 0,826 (344) |
| gercekci | unet24_v5 | 0,921 (101) | 0,868 (1632) | 0,885 (3147) | 0,850 (2374) | 0,794 (344) |

### 3.6 Sonuç

- `unet24_v5`: yalında açık kazanç, gerçekçide küçük ama gerçek gerileme. Gerçek krokiler gerçekçi seviyeye daha yakın
  olduğu için **v5 temel modelin yerine geçmemeli; temel model `unet24_v4` kalır** (v5 silinmedi, ikisi de
  `dataset/modeller/`).
- Asıl darboğaz içerik: ölçü çizgisi (ve daha az yazı, çerçeve). Yeniden eğitim bunu çözmedi; ayrı sınıf gerekiyor
  (plan: bölüm 4).
- Bu turda yapılmayanlar (plan Görev 6): morfoloji adımlarının ölçü çizgisi YP'lerine etkisi (Step 3) ve geliştirme
  seti görselleri (Step 4). Kullanıcının bu turdaki sırasında yoktu; ölçü çizgisi sınıfından sonra yapılması daha
  anlamlı.

## 4. Öneri: ölçü çizgisini ayrı sınıf yapmak (plan; bu turda başlanmadı)

**Amaç:** model ölçü çizgisini "duvar değil" diye değil, **"ölçü çizgisi"** diye öğrensin. Tik, yanındaki sayı ve
duvara paralel kayma bağlamı kayba girer; ölçü çizgisi sahte duvarları (%32–47) azalır.

1. **Sentetik üretici (`sentetik/__init__.py`, `negatif.py`):** ölçü geometrisinin hepsi etikete yazılmalı. Şu an
   duvar ölçüsü çizgisi, cephe ölçüleri, uzatma çizgileri ve çerçeveler `olcu_cizgileri` / `cerceve_cizgileri`de var;
   **eksik olanlar:** duvar ölçüsündeki kısa uzatma çizgileri (`ko_ince`, %25), tik işaretleri (`_tik`: eğik / dik /
   nokta / ok), oda içi oklu ölçü çizgisi (`oda_olcu`). Her biri için ideal geometri (titretmeden önce) ve kalem
   kalınlığı kaydedilir. Görüntü değişmez (aynı tohumla aynı piksel): yalnız etiket büyür → `SURUM` 5.
2. **Maske tanımı (`sentetik/maske.py`):** yeni sınıf **5 = ölçü** (ölçü çizgisi, uzatma, tik, oda içi ölçü).
   Genişlik duvarınkiyle aynı kural: ideal çizgi etrafında G = max(3 px, 0,3 h) şerit; tik için kısa şerit. Önce
   ölçü çizilir, sonra duvar: çakışan pikselde (duvarı kesen ölçü, duvara değen uzatma) **duvar kazanır**. Çerçeve,
   arsa, yazı ve sayı ilk denemede 0 kalır (ölçü sınıfının etkisi ayrı görünsün; işe yararsa çerçeve ikinci adım).
   Ortak maske tanımı değiştiği için A5'teki doğru iskelet / maske tanımına ek not gerekir; duvar (1) maskesi
   değişmez.
3. **Model ve kayıp (`model.py`, `egit.py`):** çıkış 1 → 2 kanal (duvar, ölçü), ikisi de sigmoid; kayıp her kanalda
   BCE + Dice (ölçü kanalı ağırlığı 0,5'ten başlar). Duvar kanalı ve sonrası (eşik 0,5, morfoloji, iskelet, çizgi)
   aynı kalır; isteğe bağlı tek kural: `p_ölçü > p_duvar` olan piksel duvar sayılmaz (ayar araması yok, iki hâli
   de ölçülür).
4. **Ölçüm:** ana ölçüt aynı (bütün parçalarla duvar F1); yanına ölçü çizgisi sahte duvar sayısı ve ölçü kanalı
   piksel IoU. Karşılaştırma bu raporun tablosu gibi v4 / ölçülü model, altı seviye, eşli bootstrap; **gerçekçide
   gerileme olmamalı** (önceden yazılacak ölçüt).
5. **Riskler:** (i) ölçü çizgisi duvarla aynı kalemle ve duvara çok yakın çizildiğinde (`yakin`, `kesen`) model
   gerçek ince duvarı ölçü sanabilir: duyarlılık düşebilir; ince kova ve soluk kova ayrıca izlenir. (ii) 512 px
   kesit bağlamı tik ve sayıyı görmeye yetmeyebilir. (iii) Gerçek krokide ölçü çizgisi çizim alışkanlığı sentetikten
   farklı olabilir (mimara sorulacak; görüşme 2'de "ölçü çizgileri ikinci renkle" kuralı zaten var).

**Süre tahmini:**

| İş | Süre |
|---|---|
| Etikete eksik geometri + maske sınıfı 5 + testler (TDD) | 3–4 saat (insan / oturum) |
| Veri üretimi (sentetik_v5_10k ölçülü maske, ~12 400 görüntü, 1024) | ~1 saat (makine) |
| Model 2 kanal + kayıp + eğitim (130 dk, v4 ile aynı ayar) | ~0,5 saat iş + 2,2 saat makine |
| 6 seviye tahmin + ölçüm + eşli karşılaştırma + rapor | ~1,5 saat |
| **Toplam** | **~8 saat (~3,5 saati makine)**; tek iş 3 saati aşmaz |


## 5. Ölçü çizgisi ayrı sınıf (`unet24_v6`; kullanıcı kararı 2026-12-10) — ölçüt SONUÇLARDAN ÖNCE

> Bu bölüm, eğitim ve ölçüm yapılmadan, sonuçlar görülmeden yazıldı ve commit'lendi. Ölçüt sonuca göre değiştirilmez.

### 5.0 Ölçüt ve deney kararları (sonuçlardan önce, 2026-12-10)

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

### 5.1 Ölçü çizgisi çeşitleri: üreticide olanlar ve geliştirme setinde görülüp olmayanlar

Kaynak: `sentetik/__init__.py`, `sentetik/negatif.py` (kod) ve geliştirme seti krokileri i01, i02, i06, i07, i08, i09
(yalnız gözle; test krokileri ve m01 açılmadı).

**Üreticinin çizdiği ölçü çeşitleri (hepsi bu turdan sonra maskede sınıf 5):**

| Çeşit | Ayrıntı |
|---|---|
| Duvar ölçüsü, tikli | Duvara paralel, ofset 0,6–1,6 h (`yakin`: 0,35–0,6 h); ikinci sıra +1,5–2,5 h. Krokide çizgili ölçü oranı %30–95. |
| Tik türleri | Eğik (%45), dik çubuk (%30), nokta (%10), ok başı (%15); bir krokide tek tür. |
| Kısa uzatma çizgisi | Duvar ölçüsünde, tik başına %25: duvardan ölçü çizgisinin biraz ötesine. |
| Tiksiz / çizgisiz ölçü | Yalnız sayı, duvarın yanında (çizgili olmayan ölçüler ve `deger_mi` %15). |
| Duvarı kesen ölçü | %4: sayı duvarın üstünde, çizgi yok. |
| Cephe ölçüsü (zincir) | Plan kenarı boyunca 1–3 sıra (bölümlü zincir + toplam), uçlarda 0–0,8 h taşma, tikli. |
| Uzun uzatma çizgileri | Cephe ölçüsünde, kırılma noktası başına %85; duvardan en dış sıranın ötesine. |
| Oda içi oklu ölçü | Kısa, yalnız yatay, iki ucu ok, ortasında sayı. |
| Kalem | Duvarla aynı kalem %62 (bir kısmı aynı kalınlıkta), kırmızı %28, mavi %5, yeşil %5; ölçü çizgisi kalemi 0,7 kat ince. |

**Geliştirme setinde görülüp üreticide OLMAYAN (ya da çok dar kapsanan) çeşitler:**

1. **Oda içinde duvardan duvara uzun ölçü çizgisi, dikey olanlar dahil** (i07: oda başına yatay ve dikey çift oklu
   çizgiler; i08: kırmızı, ok uçları duvara değiyor, bazıları birkaç odayı geçiyor; i01: "6,05" koridor boyunca uzun
   dikey çizgi, uçlarında çubuk). Üreticideki oda içi ölçü yalnız yatay ve kısa. **En önemli eksik:** bu çizgiler
   duvara paralel ve duvar boyunda; modelin en kolay duvar sanacağı tür.
2. ~~**Kesikli / noktalı ölçü çizgisi** (i02: "300" duvardan duvara kesikli çizgi, uçta nokta).~~ **Düzeltme
   (2026-12-11, kullanıcı):** i02'deki bu çizgiler ölçü değil, **kesikli çizilmiş duvar** (7.4). Üreticide kesikli
   çizgi yalnız teras / saçak için (maskede 0); kesikli duvar eksik (7.8).
3. **Duvarın üstüne çizilmiş zincir bölme tikleri** (i01: zincir ölçünün bölme işaretleri doğrudan duvar çizgisinin
   üstünde, sayılar duvara bitişik). Üreticide tik yalnız ayrı ölçü çizgisinde.
4. **Elemanlar arası açıklık ölçüsü** (i08: duvar ile arsa / çerçeve arası "1 m", "3,6 m", "2,25 m" kısa oklu
   çizgiler, duvara dik). Üreticide ölçü hep bir duvarın boyunu verir.
5. **Dış uzun oklu toplam ölçü, uzatma çizgisi olmadan** (i07: "14,8", "16,8" serbest çift oklu çizgiler planın
   dışında). Üreticide cephe ölçüsü kenara bağlı ve uzatmalı; serbest uzun ok yok.
6. **Sayının altına çizgi / karalama** (i02 "1000", "1100"; i09 sayı altı dalgalı çizgi). Küçük, ama kısa yatay
   çizgi olarak sahte duvar adayı.

Görülüp üreticide **olan**: dik çubuk tikli zincir ve toplam sıraları (i06), eğik / çarpı tikler ve kesişen uzatma
çizgileri (i09), kırmızı ölçü kalemi (i08), ok başlı ölçü (i07, i08).

Not: 1 ve 5 eğitimde hiç görülmediği için ölçü kanalı onları tanımayabilir; geliştirme seti görselleri (bölüm 6)
bunu gözle gösterir. Üreticiye eklenmeleri ayrı iş (bu turda yapılmadı).

### 5.2 Sonuç: ölçüte göre BAŞARISIZ (ANA ve ölçü sahte duvar ölçütü tutmadı)

| Ölçüt (sonuçlardan önce yazıldı) | Gerekli | v6 (ANA: yalnız duvar kanalı) | Tuttu mu |
|---|---|---|---|
| 1. ANA: gerçekçi ana F1 farkı, eşli %95 GA | ≥ +0,03 ve GA > 0 | **+0,016**, GA [+0,007; +0,026] | **Hayır** (GA > 0 ama +0,03'ün altında) |
| 2. Gerçekçi ölçü çizgisi sahte duvar | ≤ 790 (−%40) | **1 120** (1 318'den −%15) | **Hayır** |
| 3. Hiçbir seviyede > 0,01 gerileme | her seviyede ≥ −0,010 | en kötü foto +0,003; hepsi artı | Evet |
| 4. Gerçekçi duyarlılık | ≥ 0,85 | 0,873 | Evet |

Önceden konan kurala göre **"en iyi model" `unet24_v4` kalır** (bölüm 6'daki işler onunla; karşılaştırma için v6 da).

**v4 ve v6, bütün seviyeler** (test, 300 plan, Aşama 2 ayarı; ana F1 görüntü başına ortalama):

| Seviye | Model | Ana F1 | Kesinlik | Duyarlılık | duvar_2h F1 |
|---|---|---|---|---|---|
| yalin | unet24_v4 | 0,890 | 0,873 | 0,899 | 0,915 |
| yalin | unet24_v6 | 0,902 | 0,897 | 0,887 | 0,925 |
| temiz | unet24_v4 | 0,722 | 0,624 | 0,861 | 0,752 |
| temiz | unet24_v6 | 0,733 | 0,628 | 0,864 | 0,765 |
| el | unet24_v4 | 0,728 | 0,595 | 0,899 | 0,764 |
| el | unet24_v6 | 0,747 | 0,621 | 0,892 | 0,781 |
| kagit | unet24_v4 | 0,717 | 0,610 | 0,867 | 0,751 |
| kagit | unet24_v6 | 0,731 | 0,618 | 0,872 | 0,764 |
| foto | unet24_v4 | 0,737 | 0,643 | 0,873 | 0,779 |
| foto | unet24_v6 | 0,740 | 0,648 | 0,861 | 0,777 |
| gercekci | unet24_v4 | 0,740 | 0,637 | 0,871 | 0,778 |
| gercekci | unet24_v6 | 0,756 | 0,664 | 0,873 | 0,795 |

**Eşli fark v6 − v4** (`a4/eslesik.py unet24_v4 unet24_v6` → `sonuclar/a4_v4_v6_eslesik.json`):

| Seviye | Fark | %95 GA |
|---|---|---|
| yalin | +0,012 | [+0,002; +0,021] |
| temiz | +0,011 | [+0,000; +0,022] |
| el | +0,019 | [+0,009; +0,028] |
| kagit | +0,014 | [+0,003; +0,025] |
| foto | +0,003 | [−0,008; +0,015] |
| gercekci | +0,016 | [+0,007; +0,026] |

v6 beş seviyede anlamlı, fotoda anlamsız biçimde v4'ten iyi; hiçbir seviyede gerileme yok. Ama ölçütün istediği
büyüklükte değil. Doğrulama piksel IoU: v6 0,760 (doğrulama görüntüleri v4'ünkinden farklı; doğrudan karşılaştırılamaz).

### 5.3 İkincil son işlem (ÖLÇÜTE GİRMEZ, yalnız bilgi): `p_ölçü > p_duvar` olan pikselde duvar yok

Önceden "ikincil, yalnız raporlanır" diye yazıldı; aşağıdaki sayılar başarı sayılmaz.

| Seviye | Ana F1 | Kesinlik | Duyarlılık | duvar_2h F1 | Ölçü YP | v4'e eşli fark, %95 GA |
|---|---|---|---|---|---|---|
| yalin | 0,900 | 0,893 | 0,885 | 0,923 | 0 | +0,010 [+0,000; +0,019] |
| temiz | 0,759 | 0,684 | 0,851 | 0,792 | 944 | +0,037 [+0,025; +0,049] |
| el | 0,785 | 0,682 | 0,888 | 0,819 | 1 029 | +0,057 [+0,046; +0,069] |
| kagit | 0,762 | 0,676 | 0,860 | 0,795 | 981 | +0,044 [+0,032; +0,057] |
| foto | 0,765 | 0,695 | 0,855 | 0,801 | 749 | +0,028 [+0,016; +0,039] |
| gercekci | 0,775 | 0,703 | 0,866 | 0,813 | 745 | +0,035 [+0,024; +0,046] |

Gerçekçide nokta tahminleri dört ölçütün dördünü de karşılıyor (+0,035; ölçü YP −%43; gerileme yok; duyarlılık 0,866).
**Ama:** (i) bu yol test sonuçları görüldükten sonra seçilemez (ikincil diye yazılmıştı; seçmek test kümesine uyum olur);
(ii) geliştirme seti görsellerinde (bölüm 6.2) ölçü kanalı **gerçek ince tek çizgili duvarları da ölçü sanıyor**
(i02 sağ dış duvar "430", i01 üst ve sağ duvarlar): bastırma bu duvarları siler. Sentetik testte doğru duvar
parçalarının yalnız %0,7'si ölçü sanılıyor; gerçek krokide oran açıkça daha yüksek. Doğrulamak için önceden yazılmış
ölçütle, **hiç ölçülmemiş yeni test planlarında** (ör. sonraki 300 test planı) ve geliştirme seti görselleriyle
denenmeli; ince duvar kaybı ayrıca sayılmalı.

### 5.4 Ölçü kanalının kendi başarısı ve gerçek duvarın "ölçü" sanılması (ölçüte girmez)

`calistir olcu` → `sonuclar/a4_olcu_unet24_v6.json`. Piksel düzeyi, eşik 0,5, seviye başına 300 test görüntüsü
(doğru ölçü maskesi `masks_olcu/`, görüntüler Aşama 1 ile 1 800 / 1 800 aynı).

| Seviye | Ölçü IoU | Ölçü F1 | Kesinlik | Duyarlılık | Duvar pikseli "ölçü" | Doğru duvar parçası "ölçü" |
|---|---|---|---|---|---|---|
| yalin | – (ölçü yok) | – | – | – | %0,8 | 1 / 7 336 (%0,01) |
| temiz | 0,631 | 0,774 | 0,779 | 0,769 | %3,8 | 88 / 7 336 (%1,2) |
| el | 0,610 | 0,758 | 0,744 | 0,772 | %3,4 | 32 / 7 336 (%0,4) |
| kagit | 0,570 | 0,726 | 0,689 | 0,767 | %3,7 | 79 / 7 336 (%1,1) |
| foto | 0,570 | 0,726 | 0,730 | 0,723 | %3,0 | 90 / 7 249 (%1,2) |
| gercekci | 0,542 | 0,703 | 0,702 | 0,705 | %2,6 | 50 / 7 254 (%0,7) |

"Doğru duvar parçası ölçü": parçanın G şeridindeki piksellerin yarısından fazlasında `p_ölçü ≥ 0,5`. Ölçü kanalı
ölçüleri orta düzeyde buluyor (F1 0,70–0,77). Ana sonuç: **duvar kanalı ölçü kanalından bağımsız (iki ayrı sigmoid)**;
ölçü sınıfı duvar kanalına yalnız dolaylı yoldan (ortak öznitelikler) etki ediyor, bu yüzden ölçü sahte duvarı yalnız
%15 azaldı. Bastırma (5.3) bu etkiyi doğrudan kullanıyor.

### 5.5 Sahte duvar türleri ve ince kalem (v4 / v6, ANA çıktı)

| Seviye | Model | Sahte duvar | ölçü çizgisi | çerçeve | yazı | diğer |
|---|---|---|---|---|---|---|
| yalin | unet24_v4 | 958 | 0 (%0) | 4 (%0) | 0 (%0) | 954 (%100) |
| yalin | unet24_v6 | 749 | 0 (%0) | 4 (%1) | 0 (%0) | 745 (%99) |
| temiz | unet24_v4 | 3813 | 1539 (%40) | 382 (%10) | 461 (%12) | 1431 (%38) |
| temiz | unet24_v6 | 3746 | 1601 (%43) | 388 (%10) | 450 (%12) | 1307 (%35) |
| el | unet24_v4 | 4486 | 2028 (%45) | 373 (%8) | 573 (%13) | 1512 (%34) |
| el | unet24_v6 | 3999 | 1729 (%43) | 384 (%10) | 543 (%14) | 1343 (%34) |
| kagit | unet24_v4 | 4060 | 1693 (%42) | 438 (%11) | 495 (%12) | 1434 (%35) |
| kagit | unet24_v6 | 3950 | 1640 (%42) | 402 (%10) | 527 (%13) | 1381 (%35) |
| foto | unet24_v4 | 3513 | 1138 (%32) | 481 (%14) | 483 (%14) | 1411 (%40) |
| foto | unet24_v6 | 3388 | 1166 (%34) | 476 (%14) | 485 (%14) | 1261 (%37) |
| gercekci | unet24_v4 | 3604 | 1318 (%37) | 401 (%11) | 560 (%16) | 1325 (%37) |
| gercekci | unet24_v6 | 3199 | 1120 (%35) | 391 (%12) | 523 (%16) | 1165 (%36) |

| Seviye | Model | <1.5 | 1.5-2.5 | 2.5-4 | >=4 | soluk |
|---|---|---|---|---|---|---|
| yalin | unet24_v4 | – | 0,904 (889) | 0,925 (2338) | 0,884 (4109) | – |
| yalin | unet24_v6 | – | 0,912 (889) | 0,916 (2338) | 0,866 (4109) | – |
| temiz | unet24_v4 | – | 0,866 (889) | 0,894 (2338) | 0,841 (4109) | – |
| temiz | unet24_v6 | – | 0,878 (889) | 0,897 (2338) | 0,841 (4109) | – |
| el | unet24_v4 | – | 0,912 (889) | 0,920 (2338) | 0,883 (4109) | 0,849 (350) |
| el | unet24_v6 | – | 0,901 (889) | 0,908 (2338) | 0,881 (4109) | 0,854 (350) |
| kagit | unet24_v4 | – | 0,861 (889) | 0,896 (2338) | 0,852 (4109) | – |
| kagit | unet24_v6 | – | 0,889 (889) | 0,896 (2338) | 0,854 (4109) | – |
| foto | unet24_v4 | 0,869 (145) | 0,876 (1636) | 0,881 (2970) | 0,861 (2498) | – |
| foto | unet24_v6 | 0,890 (145) | 0,866 (1636) | 0,874 (2970) | 0,840 (2498) | – |
| gercekci | unet24_v4 | 0,901 (101) | 0,871 (1632) | 0,886 (3147) | 0,851 (2374) | 0,826 (344) |
| gercekci | unet24_v6 | 0,960 (101) | 0,871 (1632) | 0,886 (3147) | 0,853 (2374) | 0,811 (344) |

- Ölçü çizgisi sahte duvarları gerçekçide 1 318 → 1 120, elde 2 028 → 1 729; temiz ve fotoda hafif arttı.
- İnce kovalarda belirgin değişiklik yok; gerçekçide soluk kalem duyarlılığı 0,826 → 0,811 (344 duvar, küçük örnek).

## 6. Aşama 3'te kalan iki iş (plan Görev 6 Step 3–4; "en iyi model" = `unet24_v4`, karşılaştırma için v6)

### 6.1 Morfolojinin ölçü çizgisi sahte duvarlarına etkisi

`a4/morf_etki.py` → `sonuclar/a4_morf_etki.json`. Seçilen ayardan (açma 0,1 h, kapama 0,6 h, en küçük alan 0,5 h²,
en kısa duvar 1 h) başlanıp her seferinde **tek** adım değiştirildi; test kümesi, 300 plan. **Ayar seçimi değil,
yalnız tanı:** test sonucu ayara geri beslenmez.

`unet24_v4`, gerçekçi (parantezde seçilen ayara göre fark; "gerçek duvar" = eşleşen doğru duvar sayısı, 7 254'ten):

| Değişiklik | Ana F1 | Ölçü sahte duvar | Gerçek duvar | Kaybedilen gerçek duvar / silinen ölçü YP |
|---|---|---|---|---|
| seçilen ayar | 0,740 | 1 318 | 6 321 | – |
| açma 0 | 0,736 | 1 348 (+30) | 6 338 (+17) | – |
| **açma 0,2 h** | **0,758** | 1 161 (−157) | 6 304 (−17) | **0,11** |
| kapama 0 | 0,741 | 1 323 (+5) | 6 308 (−13) | – |
| kapama 0,3 h | 0,739 | 1 319 (+1) | 6 323 (+2) | – |
| en küçük alan 0 | 0,730 | 1 430 (+112) | 6 325 (+4) | – |
| en küçük alan 2 h² | 0,750 | 1 158 (−160) | 6 235 (−86) | 0,54 |
| en küçük alan 5 h² | 0,729 | 1 052 (−266) | 5 808 (−513) | 1,9 |
| en kısa duvar 0,75 h | 0,708 | 1 657 (+339) | 6 585 (+264) | – |
| en kısa duvar 2 h | 0,718 | 814 (−504) | 5 086 (−1 235) | 2,5 |
| en kısa duvar 3 h | 0,659 | 593 (−725) | 4 170 (−2 151) | 3,0 |

Temizde aynı yön, daha büyük: açma 0,2 h ölçü YP −425 / gerçek duvar −149 (oran 0,35); en kısa duvar 2 h −606 /
−1 313 (2,2). v6'da da aynı tablo (açma 0,2 h: gerçekçi 0,767, ölçü YP −120, gerçek duvar −32; en kısa 2 h: −439 /
−1 231).

- **Beklenen sonuç doğrulandı:** ölçü çizgisi sahte duvarlarını morfoloji ancak gerçek duvar pahasına siler. Uzunluk
  ve alan eşikleri en kötüsü (en kısa duvar 2 h: silinen her ölçü YP için ~2,5 gerçek duvar kaybı); çünkü ölçü
  çizgileri duvarlar kadar uzun ve aynı kalınlıkta.
- **Tek istisna açma:** 0,2 h açma, ince ölçü çizgilerini (ölçü kalemi 0,7 kat ince) silip kalın duvarları
  bırakıyor: gerçekçide 157 ölçü YP'ye 17 gerçek duvar. Yorum (ayrıca ölçülmedi): bu yalnız ölçü kalemi duvar kaleminden inceyse işe yarar;
  aynı kalemle aynı kalınlıkta çizilmiş ölçüde (üreticide %62 aynı kalem, bir kısmı aynı kalınlık) etkisiz, ince
  kalemle çizilmiş gerçek duvarı da (i02 gibi) siler.
- **Not (ayar değiştirilmedi):** açma 0,2 h test F1'ini seçilen ayardan yüksek veriyor (0,758 / 0,740). Aşama 2
  aramasında açma ızgarası {0; 0,1} idi, 0,2 denenmemişti. Bunu kullanmak için arama **doğrulama kümesinde**
  genişletilmeli (açma {0,1; 0,2; 0,3}), testte seçilmemeli. Kullanıcı kararı.

### 6.2 Geliştirme seti görselleri (i01, i02, i06–i09; yalnız gözle)

`a4/gelistirme.py <model>` → `gorseller/a4/gelistirme/<model>/<k>.jpg` (git dışı). Uzun kenar 2048, Aşama 2 ayarı,
h = 0,0138 · 2048 ≈ 28 px (sentetik gerçekçi ortancası; gerçek h bilinmiyor). Bulunan parça sayısı v4 / v6: i01
46 / 51, i02 51 / 52, i06 70 / 57, i07 50 / 49, i08 75 / 78, i09 80 / 95.

- **i07** (çift çizgili kalın duvar, oda içinde yatay ve dikey çift oklu ölçüler): iki model de duvarları büyük
  ölçüde doğru buluyor ve oklu ölçüleri duvar saymıyor. v6'nın ölçü kanalı okların hepsini, üreticide olmayan dikey
  uzun okları da işaretliyor. Defter cilt kenarını da "ölçü" sanıyor (duvar sonucuna etkisi yok).
- **i08** (kırmızı ölçü, oda içinde duvardan duvara oklu çizgiler): v4 birkaç kırmızı ölçüyü duvar sanıyor (salonda
  "7,5 m" dikey, "5 m" yatay, mutfakta "4 m"); v6'nın ölçü kanalı bunların çoğunu ayırıyor, duvar çıktısında da
  daha az ölçü var ("5 m" yatay ikisinde de duvar). Dış çift çizgi (kâğıt / arsa çerçevesi; "belirsiz: bahçe duvarı
  olabilir") iki modelde de duvar; terasın kesikli kenarı da duvar çıkıyor.
- **i01** (tek çizgi, sayılar doğrudan duvarların yanına yazılmış, ayrı ölçü çizgisi az): v6'nın ölçü kanalı
  **gerçek duvarların bir kısmını ölçü sanıyor** (üst "289", sağ "179" ve "404" duvarları); duvar kanalı onları
  yine buluyor, ama bastırma (5.3) silerdi. Koridordaki uzun "6,05" ölçü çizgisi iki modelde de kısmen duvar.
- **i02** (ince kalem, kareli kâğıt, kesikli "300" ölçüleri): v6'nın ölçü kanalı **sağ ince dış duvarı ("430")
  neredeyse baştan sona ölçü sanıyor** (önceden not edilen i02 ince dış duvar sorunu); kesikli ölçü çizgileri iki
  modelde de kısmen duvar. Defterin sol kenar çizgisi duvar çıkıyor.
- Genel: ölçü kanalı, aynı kalemle çizilmiş ince tek çizgili duvarı ölçüden ayıramıyor (kullanıcının önceden
  belirttiği sınır). Gerçek krokide "gerçek duvar ölçü sanıldı" oranı sentetikteki %0,7'den yüksek.

### 6.3 Sonuç ve öneri

- Ölçü sınıfı (v6) her seviyede küçük ama gerçek bir kazanç veriyor (gerçekçi +0,016), ölçütün istediği +0,03 ve
  ölçü YP −%40'a ulaşmıyor; önceden yazılan kurala göre temel model `unet24_v4` kalır.
- Asıl potansiyel bastırmada (5.3; gerçekçi +0,035), ama gerçek krokide ince duvarı silme riski görüldü. Önerilen
  sıradaki adım (kullanıcı kararı): (a) bastırmayı önceden yazılmış ölçütle **yeni test planlarında** ve geliştirme
  setinde ince duvar kaybını sayarak sınamak; (b) üreticiye bölüm 5.1'deki eksik ölçü çeşitlerini (oda içi uzun ve
  dikey ölçü, kesikli ölçü, duvar üstü bölme tikleri) eklemek; (c) açmayı doğrulama kümesinde yeniden aramak (6.1).

## 7. Geliştirme setinde gerçek ölçüm (kullanıcı kararı 2026-12-10) — plan SONUÇLARDAN ÖNCE

> Geliştirme setinde (i01, i02, i06–i09) ayar seçileceği için bu set artık **bağımsız test değil**. Gerçek başarı
> yalnız A5'te (test krokileri) söylenecek. Test krokileri (01–07, i03–i05) ve m01 açılmadı.

### 7.1 Etiket: `gelistirme_etiket_v1` (insan onaylı)

- Taslak: v4 ve v6'nın Aşama 2 ayarıyla bulduğu parçalar aynı çizgide birleşir (`a4/gelistirme_etiket.py`,
  `grupla`). İki model de ≥ %60 bulduysa ve v6 ölçü kanalı o çizgiyi < %50 kaplıyorsa "emin", değilse "emin değil".
- Claude'un gözle incelemesi (`gelistirme_etiket/inceleme/<k>.json`): i01, i02, i07'de taslak düzeltildi; i06, i08,
  i09'da duvarlar baştan yazıldı (çift çizgili duvarda orta çizgi). Kapı ve duvar içine çizilmiş pencere boşluğu
  duvarı böler, duvarın dışına çizilmiş pencere işareti bölmez. Taslakta olup duvar olmayan her çizgi ya **ölçü
  katmanına** (ölçü çizgisi, uzatma, tik, sayı altı çizgisi) ya da silinir (ızgara, kâğıt kenarı, kapı yayı, taralı
  blok kenarı, pencere kenarı). İki modelin bütün çıktıları bu incelemeden geçtiği için 7.2'deki her sahte duvarın
  nedeni etikette vardır.
- Kullanıcı numaralı kontrol görsellerine göre düzeltir (`cevap/<k>.json`) → `sabitle` → `gelistirme_etiket_v1/`.
  Kullanıcının "bilmiyorum" dediği duvarlar etikette **yok sayılan bölge** olur: onlarla eşleşen bulunan parça ne
  doğru ne sahte sayılır (F1'e girmez).
- Birim ve eşleştirme testteki gibi: `dogru.bol` ile bölme, `duvar_eslesmesi` (uç ortalaması ≤ 3 h, açı ≤ 10°),
  h = 0,0138 · 2048 ≈ 28 px (gerçek krokide h bilinmiyor; sentetik gerçekçi seviyenin ortancası). **Sonradan
  (kullanıcı kararı 2026-12-11):** ana sonuç kroki başına h (duvar kalınlığından), sabit 28 px ikincil (7.5).

### 7.2 Ölçülecek sürümler ve sayılar (adım 3)

Sürümler (başka hiçbir ayar değişmez, Aşama 2 ayarı `a4/ayarlar.json`):

| Sürüm | Tanım |
|---|---|
| v4 | `unet24_v4`, ANA çıktı |
| v6 | `unet24_v6`, ANA çıktı (bastırmasız) |
| v6 + bastırma | `p_ölçü > p_duvar` olan pikselde `p_duvar = 0` (5.3 ile aynı) |
| v6 + temkinli bastırma | `p_ölçü > 0,7` **ve** `p_ölçü − p_duvar > 0,2` olan pikselde `p_duvar = 0` |
| v4 + açma 0,2 h | `acma_h` 0,1 → 0,2, gerisi aynı |

Her sürüm için, **kroki kroki ve toplam**: ana duvar F1, kesinlik, duyarlılık; **silinen gerçek duvar** (kendi
temelinin bulduğu ama bu sürümün bulamadığı doğru duvar sayısı; temel: v6'nın iki bastırması için v6, açma için v4;
ayrıca hepsi için v4'e göre); **kalan ölçü kaynaklı sahte duvar** (eşleşmeyen bulunan parçalardan nedeni ölçü
katmanı olanlar: `yp_nedeni` ölçü çizgisi, uzatma, tik, sayı altı çizgisi). Diğer sahte duvar nedenleri de verilir
(çerçeve/kâğıt kenarı, ızgara/diğer).

Tek krokinin çarpıtmaması için:
- Toplam iki türlü: krokilerin F1 ortalaması **ve** bütün sayıların toplamından F1 (büyük kroki ağırlıklı).
- Her sürüm için v4'e göre fark kroki kroki; "6 krokinin kaçında iyileşti / kötüleşti" ve **birini dışarıda bırak**
  (6 kez, her seferinde bir kroki çıkarılarak ortalama fark): en küçük ve en büyük değer. Bir sürüm ancak işaret
  bu altı ortalamanın hepsinde aynıysa "geliştirme setinde tutarlı" sayılır.
- Güven aralığı verilmez (6 kroki); eşli bootstrap anlamlı olmaz.

### 7.3 Ürün önerisi için sayım: "bu çizgi duvar mı, ölçü çizgisi mi?" sorusu (adım 4; koda geçilmez)

- Aday çizgiler: v6'nın (bastırmasız) bulduğu duvar parçaları. Her parçanın şeridinde (genişlik 0,5 h) ortalama
  `p_duvar` ve `p_ölçü` alınır.
- **Soru kuralı (önceden):** `p_ölçü ≥ 0,3` ve `|p_duvar − p_ölçü| ≤ 0,2` olan parça sorulur. Sorulmayan parçada
  karar düz kuraldır (`p_ölçü > p_duvar` ise ölçü, değilse duvar). Duyarlılık için 0,1 ve 0,3 aralıkları da
  verilir; seçim yapılmaz.
- Kroki başına: soru sayısı; soruların doğru sınıfı (etiketten: duvar / ölçü / diğer); **"soru yerinde"** = doğru
  sınıfı duvar ya da ölçü olan ve sorulmasaydı düz kuralın yanlış karar vereceği soru; **"gerçekten belirsiz"** =
  sorulan çizgi, taslak incelemesinde ya da kullanıcı kontrolünde "emin değil" işaretlenmiş bir duvar ya da ölçü
  çizgisi (insanın da durup baktığı çizgi). Ayrıca sorulmayan ama düz kuralın yanlış karar verdiği parça sayısı
  (kaçırılan) verilir.
- Bu sayım ürünün ana ölçütü ("kaç düzeltmede doğru plan") için bir ön tahmindir: soru, düzeltmeden ucuzsa öneri
  anlamlıdır. Ekrana ve ürün koduna (`mimarlik/`) dokunulmaz.

### 7.4 Kullanıcı cevaplarıyla yapılan etiket düzeltmeleri (2026-12-11) → `gelistirme_etiket_v1`

Cevaplar `gelistirme_etiket/cevap/<k>.json` (kontrol görselinin numaralarıyla), sabitleme
`python -m deneyler.asama1_seg.a4.gelistirme_etiket sabitle`. Düzeltilen yerlerin kontrol görselleri yeniden üretildi
(`gorseller/a4/gelistirme_etiket/v1/`, git dışında); kullanıcıya gösterilmedi (kullanıcı isteği), Claude i08'i gözle
kontrol etti.

- **i01**
  - 8 ("280") ve 23 ("6,05") duvardan ölçü katmanına alındı.
  - 28 silindi; yerine iki duvar eklendi: 53'lük parça (245,1187)–(245,1275) ve 93,5'luk parça (247,1467)–(252,1660).
    Aradaki 139'luk parça kullanıcı "bilmiyorum" dedi → yok sayılan bölge.
  - 31, 32 "emin" yapıldı (duvar ucu).
  - "165" duvarının sol ucundaki küçük kutu ("18"/"3") ölçüme girmesin: üç kenarı yok sayılan bölge.
  - Bu krokide eklenen duvarların üstündeki taslak çizgilerinin kendiliğinden düşürülmesi kapatıldı (`dusurme: false`).
- **i02**
  - 18 "emin" yapıldı.
  - Kesikli "300" çizgileri (A–B ve D–E–F) ölçü katmanından çıkarıldı; yerlerine iki **duvar** eklendi, işaret
    `kesikli_cizim` (kullanıcı: kesikli çizilmiş duvar). Sonuçlar bu iki duvar dahil ve hariç verildi (7.5).
  - Bölüm 5.1'deki "i02 kesikli ölçü çizgisi" tespiti bu yüzden **yanlıştı**: o çizgiler duvar (5.1 madde 2'ye not
    düşüldü).
- **i06:** 3 "emin" yapıldı.
- **i07**
  - Cumba köşegenleri (34, 37, 38, 39) silindi: yakından bakınca boylarının tamamı pencere; dolu uçları 1 h'den kısa
    olduğu için duvar parçası kalmadı.
  - V ve W ölçü çizgileri "bilmiyorum" → yok sayılan bölge.
  - 26 silindi; içindeki küçük pencerenin (y 823–860) iki yanı iki duvar olarak eklendi: (972,682)–(979,823) ve
    (981,860)–(1008,1430).
- **i08**
  - 1, 18, 20, 31, 32 (mimara soruldu) ve 11 "bilmiyorum" → yok sayılan bölge.
  - 4, 9 "emin" yapıldı.
  - 21, 27, 30 "hiçbiri": kolonlu teras sınırı; ayrı katman (`cerceve_cizgileri`, tür `teras_siniri`). Bunlara
    oturan bulunan parça sahte duvar sayılır, nedeni "teras sınırı" diye ayrı yazılır. Küçük siyah kareler kolon.
  - 29 silindi; kapının sağındaki pencereden bölünmüş iki duvar eklendi: (860,1573)–(972,1573) ve
    (1059,1574)–(1190,1575).
  - Ölçü çizgileri C, O, T silindi (O ve T ölçü değildi; C yanlış yerden başlıyordu). Yerine beş ölçü çizgisi
    eklendi: 8,75 m (194,236)–(1194,236); SE2 1,5 m (798,311)–(1012,311); SE3 1,2 m (1035,311)–(1175,311); sağ
    13,1 m (1416,410)–(1424,1730); C 3 m, SE1'in sol duvarından başlayarak (216,393)–(507,393).
  - Garaj: orada duvar yok, etiket doğru (değişiklik yok).
- **i09:** 11 silindi; 6'nın ucunun altındaki boşluktan (y 832–969) bölünmüş iki duvar eklendi: (702,407)–(704,832) ve
  (705,969)–(708,1623).

Kod tarafı: cevap biçimine yeni anahtarlar eklendi (`yoksay`, `olcu_yoksay`, `yoksay_ekle`, `cerceveye` +
`cerceve_turu`, `isaret`); ölçüye taşınan çizgi ve her duvar kontrol aşamasındaki durumunu (`ilk_durum`) taşır
(7.7'deki "gerçekten belirsiz" sayımı için). Testler: `test_gelistirme_etiket.py` (10).

| Kroki | Duvar | Ölçü çizgisi | Yok sayılan bölge | Not |
|---|---|---|---|---|
| i01 | 32 | 4 | 4 | |
| i02 | 29 | 1 | 0 | 2 duvar `kesikli_cizim` |
| i06 | 11 | 37 | 0 | |
| i07 | 36 | 23 | 2 | |
| i08 | 24 | 24 | 6 | 3 teras sınırı |
| i09 | 15 | 31 | 0 | |

(Duvar sayısı etiketteki çizgi sayısı; ölçümde `dogru.bol` ile kesişimlerden bölündüğü için doğru duvar sayısı daha
büyüktür, ve h'ye bağlıdır: 7.5.)

### 7.5 Kroki başına h (kullanıcı kararı 2026-12-11) ve sabit h

**Neden:** 7.1'deki h ≈ 28 px sentetik gerçekçi seviyenin ortancasıydı; gerçek krokide ölçek değişiyor. h ölçümde
dört yerde kullanılır: son işlem eşikleri (açma, en kısa parça vb. h ile ölçeklenir), bölme (1 h'den kısa parça
atılır), eşleştirme (uç ortalaması ≤ 3 h) ve yok sayılan bölge şeridi (1,5 h).

**Ruling (Claude):** model çıkarımı h'ye göre değiştirilmedi: görsel uzun kenarı Aşama 2 ayarındaki [1024, 1536]
çok ölçekli girişte kaldı. Kroki başına h yalnız son işlemi ve eşleştirmeyi etkiler. Yanlışsa maliyeti: ölçeği çok
farklı krokilerde (i07, i09) model girdisi de ölçeklenmeliydi; bu ayrı deney.

**Yöntem (`a4/kroki_h.py`):** h üreticide yazı yüksekliğidir, duvar kalınlığı değil; bu yüzden h doğrudan ölçülemez,
duvar kalınlığından (T) geçilir.
1. T: etiketteki her duvarın ortadaki %60'ında dik koyuluk profili (arka plan: 51 px gri kapanış), yarı yükseklik
   genişliği, ±40 px pencere; duvarlar üzerinden ortanca. Çift çizgili krokide (i06, i07, i08) iki dış çizgi arası.
2. r = T / h oranı aynı yöntemle sentetik gerçekçi doğrulama görsellerinde (uzun kenar 2048) ölçüldü; hata sentetik
   test görsellerinde:

| Üslup | r (ortanca, IQR) | Test: tahmin/gerçek ortanca | p10–p90 | 1,5 kat içinde | 2 kat içinde |
|---|---|---|---|---|---|
| Tek çizgi (63 / 64 görsel) | 0,240 (0,196–0,366) | 1,06 | 0,68–1,88 | %67 | %91 |
| Çift çizgi (87 / 86) | 0,958 (0,827–1,121) | 0,96 | 0,72–1,27 | %95 | %100 |

3. h_kroki = T / r.

| Kroki | Üslup | T (px) | Ölçülen duvar | h_kroki (px) | Sabit h |
|---|---|---|---|---|---|
| i01 | tek | 4,9 | 31 | 20,3 | 28,3 |
| i02 | tek | 7,4 | 28 | 30,8 | 28,3 |
| i06 | çift | 23,6 | 10 | 24,6 | 28,3 |
| i07 | çift | 14,2 | 34 | 14,8 | 28,3 |
| i08 | çift | 22,8 | 24 | 23,8 | 28,3 |
| i09 | tek | 11,2 | 15 | 46,5 | 28,3 |

**Uyarı:** tek çizgili krokide yöntem zayıf (üçte birinde 1,5 kattan fazla hata): kalem kalınlığı yazı boyuyla
gevşek ilişkili. i09'un 46,5 px'i bu yüzden şüpheli (kalın kalem de olabilir). Çift çizgide güvenilir.

**İki h'nin sonuçlarını karşılaştırırken:** h değişince bulunan parçalar, doğru duvar bölmesi ve eşleştirme payı
değişir; F1 düzeyi iki h arasında karşılaştırılmaz (ör. i07: kroki_h 0,712, sabit 0,876; çünkü h yarıya iniyor ve
eşleştirme payı daralıyor). Karşılaştırma **aynı h içinde sürümler arasında** yapılır.

### 7.6 Sonuç (adım 3): hiçbir sürüm geliştirme setinde tutarlı biçimde v4'ten iyi değil

**Ana sonuç: kroki başına h, i02'nin kesikli duvarları dahil.**

| Sürüm | F1 ort. | F1 toplam | Kesinlik | Duyarlılık | Silinen gerçek duvar (temele / v4'e göre) | Ölçü kaynaklı sahte | Teras sınırı sahte | Diğer sahte | İyileşen / kötüleşen kroki | Birini dışarıda bırak: fark ort. (en küçük … en büyük) |
|---|---|---|---|---|---|---|---|---|---|---|
| v4 | 0,537 | 0,548 | 0,412 | 0,815 | — | 78 | 10 | 150 | — | — |
| v6 | 0,537 | 0,554 | 0,426 | 0,795 | 19 / 19 | 64 | 3 | 153 | 3 / 3 | −0,009 … +0,015 |
| v6 + bastırma | 0,543 | 0,558 | 0,444 | 0,751 | 14 / 26 | 45 | 5 | 143 | 3 / 3 | −0,012 … +0,042 |
| v6 + temkinli | 0,540 | 0,558 | 0,430 | 0,795 | 3 / 18 | 60 | 5 | 151 | 3 / 3 | −0,011 … +0,019 |
| v4 + açma 0,2 h | 0,572 | 0,559 | 0,437 | 0,776 | 11 / 11 | 65 | 9 | 131 | 2 / 4 | −0,024 … +0,053 |

(Toplam: 205 doğru duvar; "temel" v6'nın iki bastırması için v6, açma ve v6 için v4. "Diğer sahte" = ölçü ya da
teras katmanına oturmayan sahte duvar; v4'te 1'i kâğıt kenarı. Etikette yazı kutuları yok, bu yüzden yazı ayrı
sayılmadı; 7.1'deki "her sahte duvarın nedeni etikette vardır" cümlesi fazla iddialıydı: incelemede silinen çizgiler
(ızgara, kapı yayı, taralı blok kenarı, yazı) nedenleriyle saklanmadı, hepsi "diğer"de.)

Kroki kroki: F1 (kesinlik / duyarlılık); ö = kalan ölçü kaynaklı sahte duvar.

| Kroki (h) | v4 | v6 | v6 + bastırma | v6 + temkinli | v4 + açma 0,2 h |
|---|---|---|---|---|---|
| i01 (20) | 0,698 (0,59 / 0,86); ö 6 | 0,621 (0,53 / 0,74); ö 7 | 0,525 (0,46 / 0,60); ö 6 | 0,621 (0,53 / 0,74); ö 7 | 0,660 (0,58 / 0,77); ö 4 |
| i02 (31) | 0,667 (0,62 / 0,72); ö 0 | 0,708 (0,64 / 0,79); ö 0 | 0,659 (0,64 / 0,67); ö 0 | 0,737 (0,67 / 0,81); ö 0 | 0,635 (0,64 / 0,63); ö 0 |
| i06 (25) | 0,225 (0,14 / 0,63); ö 40 | 0,213 (0,14 / 0,50); ö 30 | 0,312 (0,21 / 0,63); ö 22 | 0,187 (0,12 / 0,44); ö 29 | 0,222 (0,14 / 0,63); ö 39 |
| i07 (15) | 0,712 (0,61 / 0,86); ö 0 | 0,748 (0,65 / 0,88); ö 0 | 0,768 (0,68 / 0,88); ö 0 | 0,761 (0,67 / 0,88); ö 0 | 0,718 (0,62 / 0,86); ö 0 |
| i08 (24) | 0,466 (0,32 / 0,87); ö 13 | 0,446 (0,31 / 0,81); ö 10 | 0,442 (0,31 / 0,81); ö 6 | 0,450 (0,31 / 0,81); ö 8 | 0,413 (0,28 / 0,81); ö 14 |
| i09 (47) | 0,455 (0,31 / 0,87); ö 19 | 0,483 (0,33 / 0,91); ö 17 | 0,553 (0,40 / 0,91); ö 11 | 0,483 (0,33 / 0,91); ö 16 | 0,786 (0,67 / 0,96); ö 8 |

Silinen gerçek duvar, kroki kroki (temele göre / v4'e göre):

| Sürüm | i01 | i02 | i06 | i07 | i08 | i09 |
|---|---|---|---|---|---|---|
| v6 | 8 / 8 | 3 / 3 | 3 / 3 | 2 / 2 | 2 / 2 | 1 / 1 |
| v6 + bastırma | 6 / 13 | 5 / 5 | 1 / 1 | 0 / 2 | 1 / 3 | 1 / 2 |
| v6 + temkinli | 1 / 8 | 1 / 2 | 1 / 3 | 0 / 2 | 0 / 2 | 0 / 1 |
| v4 + açma 0,2 h | 4 / 4 | 4 / 4 | 1 / 1 | 0 / 0 | 2 / 2 | 0 / 0 |

**i02'nin kesikli duvarları hariç** (o iki duvar yok sayılan bölge): yalnız i02 değişir.

| | v4 | v6 | v6 + bastırma | v6 + temkinli | v4 + açma |
|---|---|---|---|---|---|
| i02 F1, kesikli dahil | 0,667 | 0,708 | 0,659 | 0,737 | 0,635 |
| i02 F1, kesikli hariç | 0,705 | 0,674 | 0,683 | 0,705 | 0,667 |
| F1 ort., hariç | 0,543 | 0,531 | 0,547 | 0,535 | 0,578 |
| Birini dışarıda bırak, hariç | — | −0,022 … 0,000 | −0,015 … +0,039 | −0,021 … +0,005 | −0,025 … +0,052 |

v6 kesikli duvarları kısmen buluyor, v4 bulmuyor: dahil edilince v6 i02'de öne geçiyor, hariçte v4 önde.

**Sabit h = 28 px (ikincil):**

| Sürüm | F1 ort. (dahil / hariç) | F1 toplam | Kesinlik | Duyarlılık | Silinen (temele / v4'e) | Ölçü sahte | İyileşen / kötüleşen | Birini dışarıda bırak (dahil) |
|---|---|---|---|---|---|---|---|---|
| v4 | 0,583 / 0,588 | 0,577 | 0,447 | 0,813 | — | 77 | — | — |
| v6 | 0,572 / 0,567 | 0,566 | 0,434 | 0,813 | 15 / 15 | 68 | 4 / 2 | −0,028 … +0,014 |
| v6 + bastırma | 0,567 / 0,574 | 0,569 | 0,457 | 0,753 | 15 / 22 | 41 | 4 / 2 | −0,045 … +0,033 |
| v6 + temkinli | 0,552 / 0,556 | 0,548 | 0,421 | 0,783 | 9 / 17 | 63 | 4 / 2 | −0,043 … −0,004 (**tutarlı kötü**) |
| v4 + açma 0,2 h | 0,590 / 0,595 | 0,596 | 0,483 | 0,778 | 14 / 14 | 58 | 3 / 3 | −0,035 … +0,047 |

Sabit h kroki kroki (F1): i01 v4 0,864 / v6 0,731 / bastırma 0,605 / temkinli 0,702 / açma 0,674; i02 0,638 / 0,716 /
0,674 / 0,667 / 0,628; i06 0,256 / 0,329 / 0,387 / 0,282 / 0,250; i07 0,876 / 0,886 / 0,897 / 0,886 / 0,899; i08
0,536 / 0,436 / 0,451 / 0,440 / 0,545; i09 0,327 / 0,336 / 0,388 / 0,336 / 0,545. (Tam tablolar:
`python -m deneyler.asama1_seg.a4.gelistirme_olc tablo`.)

**Okuma:**
1. **Ana sonuçta (kroki başına h) hiçbir sürüm tutarlı değil.** Hepsinin birini-dışarıda-bırak aralığı sıfırı
   içeriyor; iyileşen / kötüleşen kroki sayıları 3/3 ya da 2/4.
2. **v4 + açma 0,2 h'nin ortalama kazancı (+0,035) tek krokiden:** i09 0,455 → 0,786; i09 çıkınca fark −0,024.
   Diğer 4 krokide kötüleşiyor. i09'un h'si (46,5) şüpheli (7.5); açma h ile ölçeklendiği için i09'da büyük açma
   uygulanmış oluyor. "Tek krokinin çarpıtması" tam bu.
3. **Bastırma ölçü kaynaklı sahte duvarı azaltıyor ama gerçek duvar siliyor:** ölçü sahte 78 → 45 (v4'e göre
   −%42), ama v4'ün bulduğu 26 gerçek duvarı kaybediyor (13'ü i01: ince tek çizgili duvarlar, 5.3'te görülen risk).
   Kazanç i06 ve i09'da (yoğun ölçü), kayıp i01 ve i02'de (ince kalem).
4. **Temkinli bastırma neredeyse hiçbir şey yapmıyor:** v6'ya göre 3 gerçek duvar kaybı, 4 ölçü sahtesi az (64 →
   60). Sabit h'de tutarlı biçimde kötü.
5. **Ölçü kaynaklı sahte duvar en büyük grup değil:** v4'te 78'e karşı "diğer" 150. Geliştirme setinde kesinliği
   asıl düşüren ölçü dışı işaretler (yazı, ızgara, tarama, kapı yayı; ayrılmadı) ve parçalanma.
6. **Krokiler arası fark sürümler arası farktan çok büyük:** i06 0,19–0,31, i07 0,71–0,77. i06 (çift çizgili, yoğun
   zincir ölçülü) her sürümde başarısız.

**Öneri:** v4 temel model olarak kalır (kullanıcı kararıyla zaten öyle). Bu geliştirme setine göre bastırma, temkinli
bastırma ya da açma 0,2 h'ye geçmek için kanıt yok; hiçbiri A5'e (test krokileri) aday olarak taşınmamalı. Sıradaki
kazanç ölçü kanalı ince ayarında değil, (a) üreticiye 5.1'deki eksik çeşitleri eklemekte ve (b) "diğer" sahte
duvarların neden olduğunu ayırmakta (yazı kutusu etiketi) görünüyor. Karar kullanıcıda.

### 7.7 Sonuç (adım 4): "bu çizgi duvar mı, ölçü çizgisi mi?" sorusu

Kural 7.3'teki gibi, v6'nın (bastırmasız) parçaları. Ana sonuç kroki başına h:

| Kroki | Parça | Soru (aralık 0,1 / **0,2** / 0,3) | Soruların doğru sınıfı (0,2): duvar / ölçü / diğer / yok sayılan | Soru yerinde | Gerçekten belirsiz | Kaçırılan | Düz kural yanlış (toplam) |
|---|---|---|---|---|---|---|---|
| i01 | 61 | 6 / **14** / 19 | 3 / 1 / 9 / 1 | 3 | 2 | 7 | 10 |
| i02 | 53 | 2 / **5** / 5 | 2 / 0 / 3 / 0 | 1 | 0 | 0 | 1 |
| i06 | 59 | 2 / **7** / 10 | 0 / 7 / 0 / 0 | 3 | 0 | 20 | 23 |
| i07 | 69 | 2 / **3** / 3 | 0 / 0 / 0 / 3 | 0 | 3 | 0 | 0 |
| i08 | 89 | 4 / **5** / 7 | 0 / 3 / 2 / 0 | 1 | 0 | 5 | 6 |
| i09 | 64 | 4 / **6** / 7 | 0 / 3 / 3 / 0 | 0 | 0 | 12 | 12 |
| **Toplam** | 395 | 20 / **40** / 51 | 5 / 14 / 17 / 4 | **8** | **5** | **44** | 52 |

Sabit h'de toplam: 382 parça, soru 28 / **50** / 57; 0,2'de soru yerinde 10, gerçekten belirsiz 4, kaçırılan 41,
düz kural yanlış 51 (i09'da soru 16'ya çıkıyor).

("Soru yerinde" ve "kaçırılan" yalnız doğru sınıfı duvar ya da ölçü olan parçaları sayar. "Diğer" parçalar da
sayılırsa, yani düz kuralın duvar diye tuttuğu ama ne duvar ne ölçü olan çizgi de hata sayılırsa: 0,2'de 40 sorunun
15'i bir hatayı önlüyor, düz kuralın toplam hatası 195.)

**Okuma:**
1. **Soru kroki başına ortalama ~7** (3–14). Ama 40 sorunun yalnız 15'i bir hatayı önlüyor (8 duvar / ölçü, 7
   "diğer"); 21'inde düz kural zaten doğruydu (soru fazladan bir tıklama), 4'ü yok sayılan bölgede. 17 sorunun doğru
   cevabı "ikisi de değil".
2. **Gerçekten belirsiz çizgi az:** 5 (i01'de 2, i07'de 3; i07'dekiler kullanıcının "bilmiyorum" dediği V, W
   çevresi). İnsanın da duraksadığı çizgi ile modelin duraksadığı çizgi pek örtüşmüyor.
3. **Asıl sorun soru bandının dışında:** düz kuralın 52 hatasının 44'ü sorulmuyor; bunların 42'si modelin duvar
   sandığı ölçü çizgisi ve 40'ında `p_ölçü < 0,3`: model bu ölçü çizgilerini **hiç ölçü olarak tanımıyor** (i06'da
   20, i09'da 12; zincir ölçüler, oda içi uzun ölçüler; 5.1'de üreticide olmayan ya da dar kapsanan türler). Aralığı
   genişletmek bunu çözmez (0,3'te 51 soru, kaçırılan yine ~40).

**Ürün önerisi (kod yok):**
- **Şimdi önerilmez.** Bu haliyle soru, 6 krokide 40 etkileşim ekleyip 8 (diğerlerle 15) düzeltmeyi önlüyor;
  "kaç düzeltmede doğru plan" ölçütünde net kazanç yok, büyük olasılıkla kayıp.
- Sonraya: ölçü kanalı gerçek krokilerdeki ölçü türlerini tanıdıktan sonra (üretici eklemeleri) yeniden sayılmalı.
  O zaman soru tasarımı: **üç cevap** (duvar / ölçü çizgisi / ikisi de değil, çünkü soruların ~%40'ı üçüncü tür),
  çizgi krokide vurgulu, tek tıkla cevap; soruların öncelik sırası boy (uzun çizgi planı daha çok değiştirir).
  Yalnız aralık 0,1–0,2 arası; ekran her cevabı ve süreyi kaydetmeli (ana ölçüt).
- Alternatif (daha ucuz olabilir): soru sormak yerine, bastırılan çizgileri planda soluk göstermek ve kullanıcıya
  "geri al" imkânı vermek; maliyeti yalnız yanlış bastırmalarda bir tıklama. Bunun sayımı bu turda yapılmadı.

### 7.8 Bu turda üreticiye ileride eklenecekler listesine eklenen

- **Kesikli çizilmiş duvar** (i02, kullanıcı cevabı). Üreticide kesikli çizgi var (`plan["kesikli"]`, teras /
  saçak) ama maskede 0, yani "duvar değil" diye öğretiliyor; kesikli çizilmiş duvar hiç yok. Eklenirse kesikli
  teras/saçak ile ayrımı da öğretilmeli (ikisi aynı görünüyor; ayıran bağlam).
- 5.1'deki altı eksik ölçü türü geçerli; 7.7'deki kaçırılan ölçü çizgileri (zincir ve oda içi uzun ölçüler) bunların
  önemini sayıyla gösteriyor.
- Kolonlu teras sınırı (i08: küçük siyah kare kolonlar arasında çizgi): duvar değil; üreticide yok.

### 7.9 Kullanıcı kararı (2026-12-11): soru şimdilik yapılmıyor

"Duvar mı, ölçü mü?" sorusu ürüne alınmadı. Not olarak kalır (ileride, ölçü kanalı gerçek ölçü türlerini tanıdıktan
sonra yeniden sayılacak): **üç cevaplı soru** (duvar / ölçü çizgisi / ikisi de değil; uzun çizgiler önce) ve
**bastırılan çizgileri planda soluk gösterip tek tıkla geri alma**. v4 temel model olarak kalır.

## 8. Deney 1: yazı kutusuyla bastırma (eğitim yok; kullanıcı kararı 2026-12-11) — kural SONUÇLARDAN ÖNCE

**Yazı kutuları:** mevcut okuma hattının Florence-2 karolu okuması (640 px, %30 örtüşen karo × 0/90/180/270°;
`deneyler/internet_krokileri/oku.py`). Kayıt zaten yerelde var (`internet_krokileri/sonuclar/karo.json`, 2026-12-06
yerel GPU'da üretildi; görsel dışarı gitmedi). Yalnız i01, i02, i06–i09 kayıtları okunur; i03–i05 kayıtlarına
dokunulmaz. Bütün tespitler (sayı ve yazı, bütün açılar) kullanılır; koordinatlar 2048 uzun kenara ölçeklenir.
Önceden sabit süzgeç (yalnız kutu boyut dağılımına bakıldı, F1'e bakılmadı): metninde harf ya da rakam olmayan, kısa
kenarı > 120 px ya da uzun kenarı > 600 px (2048 ölçeğinde) olan kutu atılır (çok satırlı ya da uydurma kutu; i09'da 14,
i06'da 2 kutu).

**Kural:** v4'ün (Aşama 2 ayarı) bulduğu bir duvar parçasının uzunluğunun **%70'inden fazlası** yazı kutularının
birleşiminin içindeyse parça silinir (parça boyunca 2 px'te bir örnek nokta). **X = %70 ana değer; %50 ikincil**;
başka değer denenmez, ayar araması yapılmaz. Kutulara pay eklenmez.

**Rapor:** kroki_h (ana) ve sabit h; i02 kesikli duvarlar dahil. v4, v4 + yazı %70, v4 + yazı %50 için kroki kroki
F1 (kesinlik / duyarlılık), silinen sahte duvar sayısı türüne göre, silinen **gerçek** duvar sayısı (v4'ün eşleştiği
ama bu sürümde eşleşmeyen doğru duvar), birini dışarıda bırak.

**"Diğer" sahte duvarın alt türleri (v4'ün sahte duvarları; elle değil, kurallarla; sıra önemli, ilk uyan):**
1. Etiketten (değişmez): ölçü katmanı, teras sınırı, kâğıt kenarı.
2. **Gerçek duvarın artığı** (kullanıcının listesinde yok, Claude ekledi: parçalanma ayrı görülmeli): bir doğru
   duvara paralel (≤ 10°) ve örnek noktalarının > %50'si o duvara ≤ 1,5 h.
3. **Yazı:** uzunluğunun > %50'si yazı kutularında.
4. **Tarama:** eğik (en yakın eksene > 15°), boyu ≤ 6 h, ve 4 h içinde orta noktası olan, açısı ≤ 10° farklı en az 2
   başka bulunan parça var.
5. **Kapı yayı (olası):** eğik (> 15°), boyu ≤ 5 h, ve bir ucu bir doğru duvarın ucuna ≤ 1,5 h (kapı menteşesi /
   açıklık kenarı).
6. **Izgara / soluk çizgi:** eksene paralel (≤ 5°), boyu ≥ 3 h, ve parça boyunca ortalama mürekkep koyuluğu
   (`kroki_h.koyuluk`) aynı krokide eşleşen gerçek duvar parçalarının ortanca koyuluğunun yarısından az.
7. **Diğer:** kalanlar (emin olunmayanlar burada kalır).

### 8.1 Sonuç: yazı kutusuyla bastırma işe yaramıyor, çünkü v4'ün sahte duvarlarının neredeyse hiçbiri yazı değil

Kutu hizası gözle kontrol edildi (i08, i01: kutular yazı ve sayıların üstünde; `gorseller/a4/yazi_bastir/`, git
dışı). Süzgeçten sonra kutu sayısı: i01 439, i02 158, i06 156, i07 244, i08 384, i09 43.

**Ana sonuç: kroki başına h** (`sonuclar/a4_yazi_bastir.json`, `python -m deneyler.asama1_seg.a4.yazi_bastir`):

| Sürüm | F1 ort. | F1 toplam | Kesinlik | Duyarlılık | Silinen sahte duvar (türüne göre) | Silinen gerçek duvar | İyileşen / kötüleşen | Birini dışarıda bırak |
|---|---|---|---|---|---|---|---|---|
| v4 | 0,537 | 0,548 | 0,412 | 0,815 | — | — | — | — |
| v4 + yazı %70 | 0,534 | 0,545 | 0,412 | 0,805 | 3 (ölçü 2, yazı 1) | 2 | 1 / 1 | −0,005 … +0,002 |
| v4 + yazı %50 | 0,532 | 0,542 | 0,412 | 0,795 | 5 (ölçü 3, yazı 1, duvar artığı 1) | 4 | 2 / 1 | −0,008 … +0,002 |

Kroki kroki F1 (v4 / %70 / %50): i01 0,698 / 0,673 / 0,653 (silinen gerçek 2 / 4); i02 0,667 / 0,667 / 0,667;
i06 0,225 / 0,233 / 0,233; i07 0,712 / 0,712 / 0,712; i08 0,466 / 0,466 / 0,470; i09 0,455 / 0,455 / 0,455.

Sabit h: v4 0,583; %70 0,582 (silinen sahte 5, gerçek 2); %50 0,582 (sahte 6, gerçek 3); birini dışarıda bırak
−0,004 … +0,005. i01'de iki h'de de yalnız gerçek duvar siliniyor: i01'de sayılar ve zincir tikleri duvara bitişik
yazılmış (5.1 madde 3), kutu kısa duvarı örtüyor.

**v4'ün sahte duvarları türlerine göre (kroki başına h; ilk iki sütun etiketten, diğerleri §8 kurallarıyla):**

| Kroki | Ölçü | Teras sınırı | Kâğıt kenarı | Duvar artığı | Yazı | Tarama | Kapı yayı | Izgara / soluk | Diğer |
|---|---|---|---|---|---|---|---|---|---|
| i01 | 6 | 0 | 1 | 11 | 0 | 0 | 0 | 0 | 8 |
| i02 | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 0 | 5 |
| i06 | 40 | 0 | 0 | 17 | 1 | 0 | 1 | 0 | 4 |
| i07 | 0 | 0 | 0 | 4 | 0 | 5 | 2 | 0 | 16 |
| i08 | 13 | 10 | 0 | 17 | 0 | 0 | 3 | 1 | 14 |
| i09 | 19 | 0 | 0 | 13 | 0 | 0 | 0 | 5 | 8 |
| **Toplam (238)** | **78** | 10 | 1 | **76** | **1** | 5 | 6 | 6 | 55 |

Sabit h toplamı (199): ölçü 77, teras 5, duvar artığı 69, yazı 1, kapı yayı 5, ızgara 9, diğer 33.

**Okuma:**
1. **Yazı sahte duvar kaynağı değil** (238'in 1'i). Aşama 2'nin morfolojisi (açma, en küçük alan, en kısa parça)
   yazıyı zaten siliyor. Bastırma, silinecek yazı bulamadığı için yalnız duvara yakın yazının altındaki gerçek duvarı
   siliyor. **Öneri: alınmasın.**
2. **"Diğer"in yarısı gerçek duvarın kendisi** ("duvar artığı", 76): bir doğru duvarın üstünde ama eşleşmeyen parça.
   Ayrım (betikte, `artik_ayrim`): **29'u kopya** (o doğru duvar başka bir parçayla zaten eşleşmiş; çift çizginin iki
   yüzü ya da parçalanma), **47'si yarım** (o doğru duvar hiç eşleşmemiş: model duvarı buluyor ama parça duvarın bir
   kısmı olduğu için uç ortalaması ≤ 3 h ölçütünü geçemiyor). Sabit h'de 19 / 50. Boyları ortanca ~3 h, ~%35'i 2 h'den
   kısa (tek seferlik sayım).
   Yani F1 bunları hem sahte hem kayıp sayıyor; kullanıcı için bunlar "yanlış duvar" değil "eksik / bölünmüş duvar"
   (uzatma ya da birleştirme düzeltmesi).
3. Gerçekten modelin uydurduğu çizgiler: ölçü (78) + teras (10) + tarama / kapı yayı / ızgara (17) + diğer (55).
   Ölçü kaynaklı olanlar hâlâ en büyük tek grup.
4. Kural tabanlı alt türler kaba: tarama ve kapı yayı ancak 5–6 parça. "Diğer" 55'in neler olduğuna gözle bakılmadı.

**Sonraya not (ayar araması yapılmadı, yalnız fikir):** "kopya" ve "yarım" parçalar için eğitimsiz bir yol var:
aynı doğrultuda ve 1 h içindeki parçaları birleştirmek (ürünün `grafik` birleştirmesine benzer). Geliştirme setinde
denenirse bu da ayar seçimi sayılır; önce sentetik doğrulamada denenmeli.

## 9. Deney 2: gerçek krokiyle ince ayarın değeri (birini dışarıda bırak; kullanıcı kararı 2026-12-11) — ayarlar SONUÇLARDAN ÖNCE

Amaç yalnız ölçüm; hiçbir ince ayarlı model ürüne ya da temel modele taşınmaz. Ayarlar `a4/ince_ayar.json`'da
(bu bölümle aynı commit'te); turlar arasında değişmez.

**Gerçek kroki maskesi:** `gelistirme_etiket_v1` duvarları, sentetikle aynı işlevle (`sentetik/maske.maske_ciz`),
2048 uzun kenarda, kroki başına h ile (`a4_kroki_h.json`). Tek çizgili krokide (i01, i02, i09) `cizgi="tek"`; çift
çizgilide (i06, i07, i08) `cizgi="cift"`, `kalinlik_px` = ölçülen T. i02'nin kesikli duvarları duvar (kullanıcı
cevabı). **Kayba girmeyen (255):** "bilmiyorum" bölgeleri (yok sayılan çizgi etrafında 1,5 h şerit) ve etiket
konum hatasına karşı her duvar şeridinin dışında 0,25 h halka. Ölçü çizgileri, teras sınırı, yazı: 0 (duvar değil).

**Eğitim (her tur aynı):**
- Başlangıç: `unet24_v4/en_iyi.pt`. AdamW, lr 1e-4 (v4 eğitiminin 1/10'u), ağırlık çürümesi 1e-4; %5 ısınma, sonra
  kosinüsle 0'a. **600 adım**, toplu 4: **her toplunun yarısı (2) gerçek, yarısı (2) sentetik** (`sentetik_v4_10k`
  eğitim kümesi, v4'ün kendi verisi, rastgele). fp32.
- Gerçek kesit çoğaltma: ölçek (uzun kenar U(900, 1700) px; çıkarımdaki 1024 / 1536'yı kapsar), döndürme (90°'nin
  katı + yatay/dikey çevirme + U(−10°, 10°) serbest; serbest döndürmede görüntü dışı 255), parlaklık / kontrast
  (çarpan U(0,75, 1,25), ek U(−30, 30)), 512 × 512 rastgele kırpma (%70 duvar içeren kesit yeğlenir, v4 ile aynı).
  Sentetik kesitler v4 eğitimindeki gibi.
- Kayıp: v4 ile aynı BCE + Dice, yalnız geçerli (≠ 255) piksellerde.
- Son adımdaki model ölçülür (dışarıdaki krokiye bakarak durdurma ya da seçim yok).

**Turlar:**
- **Ana (n = 5):** 6 tur; her turda 5 kroki ile eğit, dışarıdaki 1 krokide ölç.
- **Denetim (n = 0):** aynı ayar, gerçek kroki yok (toplunun tamamı sentetik), 1 eğitim, 6 krokide ölçülür. Gerçek
  veri etkisini "fazladan 600 adım düşük lr" etkisinden ayırmak için (Claude ekledi).
- **Kaç kroki eğrisi (n = 1, 3):** her dışarıdaki kroki için kalan 5'ten sabit tohumla (`random.Random(<kroki>)`)
  seçilen 1 ve 3 kroki; 12 eğitim. Toplam süre 3 saati aşacak görünürse (ilk tur süresinden tahmin) bu eğri atlanır
  ve söylenir.

**Ölçüm:** dışarıdaki krokide çıkarım Aşama 2 ayarıyla (1024 + 1536, max) ve 7.6 ile aynı ölçüm (kroki_h ana,
sabit h ikincil; kesikli dahil). Rapor: tur tur ve ortalama F1 (v4 yan yana), iyileşen / kötüleşen kroki sayısı.
**Sentetik gerileme:** ana 6 model ve denetim modeli için `seviye_gercekci` test (300 plan) ana duvar F1, v4 ile
yan yana (v4: 3.2'deki değer, aynı hat).

**Sınırlar (önceden):** tek tohum (eğitim rastgeleliğinin payı ölçülmüyor; denetim modeli bunun bir ölçüsünü verir);
6 kroki küçük; gerçek maske kroki başına h'ye ve elle etikete bağlı.

### 9.1 Uygulama notları (sonuçlardan önce yazılmayanlar)

- Gerçek maskeler eğitimden önce gözle kontrol edildi (i07, i01: duvar şeridi çizgiyle örtüşüyor, pencere boşlukları
  duvar değil, "bilmiyorum" bölgesi kayba girmiyor; `gorseller/a4/ince_ayar/`, git dışı).
- Bir eğitim ~5,1 dk (600 adım). Toplam süre 16:24–18:29 (~2 saat; eğri dahil, 3 saat sınırının altında).
- Sentetik ölçümün ilk denemesi 8 süreçle RAM'e sığmadı (16 GB); 4 süreçle yeniden çalıştırıldı (ayar değil, yalnız
  süreç sayısı). Tahmin önbelleği aynı.
- Eğri için seçilen krokiler (`random.Random(<kroki>)`): n = 1: i01←i06, i02←i06, i06←i01, i07←i06, i08←i09,
  i09←i07; n = 3: i01←{i02, i06, i09}, i02←{i06, i07, i08}, i06←{i01, i02, i07}, i07←{i01, i06, i08},
  i08←{i01, i02, i09}, i09←{i06, i07, i08}.

### 9.2 Sonuç: 5 gerçek kroki, dışarıdaki krokide F1'i tutarlı biçimde artırıyor (kroki başına h); sentetikte küçük gerileme

Sonuçlar `sonuclar/a4_ince_ayar.json`; tablolar `python -m deneyler.asama1_seg.a4.ince_ayar tablo`.

**Ana sonuç: kroki başına h** (dışarıdaki krokide ana duvar F1):

| Kroki | v4 | Denetim (n = 0) | n = 1 | n = 3 | **n = 5** | n = 5 − v4 | n = 5 − denetim |
|---|---|---|---|---|---|---|---|
| i01 | 0,698 | 0,741 | 0,553 | 0,686 | 0,706 | +0,008 | −0,035 |
| i02 | 0,667 | 0,719 | 0,598 | 0,716 | 0,739 | +0,072 | +0,020 |
| i06 | 0,225 | 0,174 | 0,282 | 0,256 | 0,400 | +0,175 | +0,226 |
| i07 | 0,712 | 0,724 | 0,743 | 0,748 | 0,714 | +0,002 | −0,010 |
| i08 | 0,466 | 0,377 | 0,362 | 0,339 | 0,425 | −0,041 | +0,048 |
| i09 | 0,455 | 0,355 | 0,489 | 0,724 | 0,532 | +0,077 | +0,177 |
| **Ortalama** | **0,537** | 0,515 | 0,505 | 0,578 | **0,586** | **+0,049** | +0,071 |

| v4'e göre | İyileşen / kötüleşen | Ortalama fark | Birini dışarıda bırak |
|---|---|---|---|
| Denetim (n = 0) | 3 / 3 | −0,022 | −0,037 … −0,007 |
| n = 1 | 3 / 3 | −0,033 | −0,051 … −0,010 |
| n = 3 | 4 / 2 | +0,041 | −0,005 … +0,075 |
| **n = 5** | **5 / 1** | **+0,049** | **+0,024 … +0,067 (tutarlı)** |

n = 5'te toplam (6 kroki): kesinlik 0,412 → **0,473**, duyarlılık 0,815 → 0,815, bulunan parça 405 → 353; ölçü
kaynaklı sahte duvar 78 → **54**, diğer 149 → 127, teras 10 → 5. Denetimde kesinlik 0,382 (kötüleşiyor).

**Sabit h (ikincil):**

| Kroki | v4 | Denetim | n = 1 | n = 3 | n = 5 |
|---|---|---|---|---|---|
| i01 | 0,864 | 0,818 | 0,621 | 0,771 | 0,809 |
| i02 | 0,638 | 0,723 | 0,562 | 0,635 | 0,694 |
| i06 | 0,256 | 0,304 | 0,381 | 0,304 | 0,426 |
| i07 | 0,876 | 0,857 | 0,867 | 0,804 | 0,835 |
| i08 | 0,536 | 0,444 | 0,412 | 0,436 | 0,442 |
| i09 | 0,327 | 0,295 | 0,408 | 0,528 | 0,388 |
| **Ortalama** | **0,583** | 0,574 | 0,542 | 0,580 | **0,599** |

n = 5 − v4: 3 / 3, ortalama +0,016, birini dışarıda bırak −0,015 … +0,038 (**tutarlı değil**).

**Sentetik gerçekçi test (300 plan, ana duvar F1 ortalaması, Aşama 2 hattı):**

| Model | F1 ort. | Fark (v4) | Kesinlik | Duyarlılık |
|---|---|---|---|---|
| v4 | 0,740 | — | 0,637 | 0,871 |
| Denetim (n = 0) | 0,743 | +0,004 | 0,641 | 0,870 |
| n = 5, i01 dışarıda | 0,725 | −0,015 | 0,624 | 0,860 |
| n = 5, i02 dışarıda | 0,735 | −0,004 | 0,648 | 0,854 |
| n = 5, i06 dışarıda | 0,737 | −0,003 | 0,636 | 0,867 |
| n = 5, i07 dışarıda | 0,718 | −0,022 | 0,618 | 0,855 |
| n = 5, i08 dışarıda | 0,728 | −0,011 | 0,629 | 0,854 |
| n = 5, i09 dışarıda | 0,724 | −0,016 | 0,621 | 0,856 |

**Okuma:**
1. **Ana sonuçta gerçek veri işe yarıyor:** 5 kroki ile dışarıdaki krokide ortalama +0,049; birini dışarıda bırakmanın
   altı ortalamasının hepsi pozitif (§7.2'nin "tutarlı" tanımı). Aynı süre yalnız sentetikle eğitilen denetim modeli
   −0,022; yani kazanç "fazladan eğitim"den değil gerçek veriden. Kazanç kesinlikten geliyor: daha az sahte duvar
   (özellikle ölçü kaynaklı −%31), duyarlılık aynı.
2. **Gürültü büyük:** denetim modeli tek başına kroki F1'ini −0,10 … +0,09 oynatıyor (iki h'de; tek tohum). Kroki tek tek
   yorumlanmamalı (ör. i09 n = 3 0,724 ama n = 5 0,532). Ortalama ve tutarlılık daha güvenilir; o da 6 krokiye dayanıyor.
3. **Kaç kroki eğrisi:** n = 1 denetimden de kötü (0,505; tek krokiye aşırı uyum); n = 3 0,578; n = 5 0,586. 3'ten
   sonra artış yavaşlıyor görünüyor, ama 0,008'lik fark gürültünün içinde. Eğrinin doymuş olduğu söylenemez.
4. **Sabit h'de kazanç küçük ve tutarsız** (+0,016). Eğitim maskeleri kroki başına h ile çizildi; sabit h ölçümü
   başka morfoloji ve eşleştirme payı kullanıyor. Sonuç, ölçüm ayarına duyarlı; bu, ana sonuca güveni azaltıyor.
5. **Sentetikte küçük gerileme:** 6 ince ayarlı modelin altısı da v4'ün altında (−0,003 … −0,022, ortalama −0,012);
   denetim +0,004. Yarısı sentetik karışım unutmayı küçük tutuyor ama sıfırlamıyor. Büyüklük A3'teki v5'in
   gerçekçi seviyedeki kaybıyla (−0,011) aynı düzeyde.
6. **Geliştirme seti artık iki kez kullanıldı** (§7 ve bu deney); hiçbir ayar seçilmedi ama sonuç yine de A5'te
   (test krokileri) doğrulanmadan gerçek başarı sayılmaz.

## 10. Yorum (Claude): gerçek kroki toplamak mı, üreticiyi geliştirmek mi?

**Kısa cevap: şu anki kanıta göre gerçek kroki toplamak daha verimli görünüyor; ama kanıt ince ve üretici işi
bırakılmamalı.**

Lehine olanlar:
- A3–A4'te üreticiye yapılan her ekleme (v5: yalın / temiz / el / kâğıt karışımı; v6: ölçü sınıfı) gerçek krokide
  ölçülebilir kazanç getirmedi (v6 geliştirme setinde v4 ile aynı: 0,537). Her biri günler süren iş.
- 5 etiketli gerçek kroki ve 5 dakikalık ince ayar, dışarıdaki krokide +0,049 ve tutarlı bir artış verdi. Etiketleme
  maliyeti: taslak modelden geliyor, insan yalnız numaralı kontrol listesini cevaplıyor.
- Gerçek veri, üreticinin bilmediği şeyleri (5.1'deki eksik ölçü türleri, kesikli duvar, teras sınırı) tek tek
  tanımlamadan öğretiyor: ölçü kaynaklı sahte duvar 78 → 54.

Aleyhine ve dikkat edilecekler:
- 6 kroki, tek tohum; kazanç sabit h ölçümünde tutarlı değil. Bir sonraki karar öncesi **aynı deney 3 tohumla**
  tekrarlanmalı (~1,5 saat) ki +0,05'in gürültü olmadığı görülsün.
- Sentetikte küçük ama düzenli bir gerileme var (−0,012). Gerçek veri arttıkça karışım oranı yeniden düşünülmeli.
- Gerçek veri yalnız ölçülen şeyi düzeltiyor: Deney 1'e göre "diğer" sahte duvarların yarısı duvar artığı (kopya /
  yarım). Bu, veriyle değil son işlemle (aynı doğrultudaki parçaları birleştirme) çözülecek bir sorun olabilir; hem
  gerçek veri hem üretici için ortak kazanç.
- Üretici hâlâ ucuz ölçek ve çeşit sağlıyor; gerçek veri az olduğu sürece ince ayar onun üstüne yapılıyor (v4 olmadan
  5 krokiden model eğitilemez).

**Önerim (karar kullanıcıda):**
1. Mimarlık öğrencilerinden kroki toplamaya öncelik ver; her yeni krokiyi taslak + kontrol listesiyle etiketle. Hedef
   20–30 kroki; eğrinin n = 5'ten sonra nereye gittiği ancak böyle görülür.
2. Üreticiye yalnız gerçek krokilerde sayıyla görülen eksikleri ekle (oda içi uzun ölçü, kesikli duvar); genel "daha
   gerçekçi" iyileştirmelerine şimdilik zaman ayırma.
3. Ucuz son işlem denemesi: parça birleştirme (önce sentetik doğrulamada).
4. A5'te (test krokileri) ürün adayı yine v4; ince ayarlı modeller yalnız ölçüm, ürüne taşınmıyor (kullanıcı kararı).

## 11. Deney 3: parça birleştirme (son işlem, eğitim yok; kullanıcı kararı 2026-12-11) — kural ve arama SONUÇLARDAN ÖNCE

Kullanıcı kararı: aynı doğrultudaki, aynı hatta duran ve arası kısa olan parçalar tek duvarda birleşsin, bindiren
kopyalar tek parçaya insin. Eşikler h cinsinden. Ayar yalnız sentetik doğrulamada (gerçekçi + el) aranır;
geliştirme krokilerinde arama yok. Kapı ve pencere boşluğu kapatılmamalı. Ana ölçüt değişmez. Kod:
`a4/birlestirme.py`, testler `test_birlestirme.py`.

**Teşhis (aramadan önce; sentetik yalın + temiz doğrulama, 100'er plan, v4; geliştirme krokileri kullanılmadı).**
Eşleşmeyen ama bir doğru duvarın üstünde duran parçalar (Deney 1'deki "duvar artığı" kuralı) neden mevcut
birleştirmeden (`cizgi._birlestir`: açı ≤ 6°, dik ≤ 0,5 h, boşluk ≤ 1,5 h) geçmiş, en yakın kardeş parçaya göre:

| Neden | yalın (178 artık) | temiz (618 artık) |
|---|---|---|
| Kardeşle açı > 6° | 32 | 133 |
| Kardeşle dik uzaklık > 0,5 h | 28 | 142 |
| `bol` sahte T noktasında bölmüş (temas noktasında başka parçanın ucu) | 25 | 142 |
| Boşluk > 1,5 h (açılırsa kapı riski) | 79 | 165 |
| Kardeşsiz (model duvarın yalnız bir kısmını bulmuş) | 13 | 28 |
| Diğer | 1 | 8 |

("+T" ile işaretli açı / dik vakaları açı / dik satırında; teşhis betiği geçici, commit'lenmedi.)

Açı ve dik eşiği gevşetilerek ~%40, T kuralıyla ~%25 yakalanabilir; büyük boşluklu parçalar ve kardeşsizler
birleştirmeyle çözülmez.

**Kural (sıra):**
1. `cizgi.parcalar` (v4 hattı; mevcut 6° / 0,5 h / 1,5 h birleştirmesi dahil), ama 1 h süzgeci KAPALI: 1 h'den kısa
   kırıntılar da bir duvara katılabilsin.
2. **Birleştirme** (tekrarlı, uzun parça önce): iki parça açı farkı ≤ A, kısa parçanın iki ucunun uzun parçanın
   doğrusuna uzaklığı ≤ D·h ve uzun parçanın doğrultusunda aradaki boşluk ≤ G·h ise (negatif boşluk = bindirme =
   kopya) uzun parçanın hattında, ikisini kapsayan tek parça olur.
3. 1 h süzgeci (v4 ile aynı).
4. **T koruma** (Claude'un eklemesi, teşhisteki sahte T bölmesi için): bölme doğru taraftakiyle aynı `dogru.bol`;
   ama yalnız boyu ≥ T·h olan parçaların uçları / kesişimleri başka bir duvarı böler. Kısa parçanın kendisi yine
   bölünür. T = 0 kapalı. Bu, bulunan tarafın birimini değiştirmez (doğru taraf aynı); yalnız kısa sahte
   parçaların gerçek duvarı parçalamasını önler. Gerçek kısa duvarın oluşturduğu T'yi de görmezden geleceği için
   aramaya bırakıldı.

**Izgara (96 ayar + v4):** A ∈ {6, 10, 15}°, D ∈ {0,5; 0,75; 1; 1,5} h, G ∈ {1,5; 1,75} h, T ∈ {0, 2, 3, 4} h.
G < 2 h: üreticideki en dar açıklık pencere 2,0 h, kapı 2,2–3,8 h (`sentetik/plan.py`).

**Arama kümesi ve seçim:** `seviye_gercekci` + `seviye_el` doğrulama, 300'er plan, v4 olasılıkları (ayarlar.json'daki
Aşama 2 hattı). Skor: iki seviyenin görüntü başına ortalama duvar F1'inin ortalaması (ana ölçüt, `ayar_ara` ile
aynı). Seçim:
- Kapatılan açıklık oranı v4'ünkinden en çok 1 puan fazla olan ayarlar arasından en yüksek skor;
- en yüksek skora 0,001 kadar yakın olanlardan en dar eşikli olan (önce küçük T, sonra D, A, G);
- skor v4'ten en az +0,005 değilse **birleştirme yok**.

**Kapatılan açıklık:** sentetik doğru açıklıklar (kapı, pencere; `dogru_iskelet(e).acikliklar`) üzerinde 2 px adımla
noktalar. Nokta, açısı ≤ 10° bir bulunan duvarın üstüne izdüşüyor ve ona ≤ 1 h uzaktaysa örtülü sayılır. Noktaların
≥ %50'si örtülüyse açıklık kapalıdır. "Yanlışlıkla kapatılan": v4 + birleştirmede kapalı, v4'te açık olan açıklık.
Geliştirme etiketinde açıklık yok. Vekil olarak aynı hatta (açı ≤ 6°, dik ≤ 0,6 h) iki doğru duvar arasındaki
1–15 h boşluklar kullanılır (kapı / pencere / geçit adayı); aynı kuralla sayılır.

**Seçimden sonra (seçilen ayar commit'lendikten sonra):**
- a) Sentetik test, 6 seviye × 300 plan: v4 ve v4 + birleştirme için F1 ort., kesinlik, duyarlılık, YP + YN ve
  kapatılan açıklık.
- b) Geliştirme krokileri (kroki başına h ana, sabit h ikincil; kesikli dahil; `yoksay` süzgeci önceki gibi):
  - kroki başına F1, kesinlik, duyarlılık;
  - duvar artığı (yarım / kopya) sayısının değişimi (Deney 1 kuralı);
  - YP + YN;
  - kapatılan boşluk vekili;
  - birini dışarıda bırakma tutarlılığı.

**"İyi çıktı" tanımı** (Deney 4'te birleştirmeli ölçümü ana yapmak için):
- sentetik testte gerçekçi ve el seviyelerinin ikisinde de F1 ≥ +0,005;
- hiçbir seviyede −0,005'ten fazla düşüş yok;
- geliştirme setinde (kroki başına h) ortalama F1 v4'ten düşük değil.

Tutmazsa Deney 4 birleştirmeli de ölçülür, ama ikincil sayılır.

**"Kaç düzeltmede doğru plan" vekili:** YP + YN, yani her sahte parça 1 silme, her kaçan duvar 1 çizim (geometri
düzeltmesi sayılmaz). Örnek: aynı duvarda iki yarım parça = 2 sahte + 1 kaçan = 3 işlem. Birleşip eşleşirse
0 işlem.

### 11.1 Sonuç: birleştirme her yerde küçük ama tutarlı kazanç; "iyi çıktı" tanımını tutuyor

**Seçim** (`a4/birlestirme.json`, ce09e35; test ve geliştirme ölçümünden önce commit'lendi):
- Ayar: A = 15°, D = 1,5 h, G = 1,5 h, T = 0.
- Doğrulama skoru 0,7227 → 0,7614: gerçekçi 0,724 → 0,772, el 0,722 → 0,751.
- Kapalı açıklık oranı 0,049 → 0,058, sınırın (+1 puan) içinde.

Seçimle ilgili üç not:
- **A ve D ızgaranın üst ucunda.** Daha geniş eşikler belki daha iyi, ama ızgara önceden konduğu için
  genişletilmedi. Sıralama tek yönlü: A = 15 bütün ilk 12'de, D büyüdükçe skor artıyor. G = 1,75 hep biraz kötü.
- **T koruma işe yaramadı.** T = 2 her ayarda ~0,002–0,004 kötü. Teşhisteki "sahte T" bölmelerinin bir kısmı gerçek
  kısa duvar T'si olmalı.
- **Geometri payı:** 15°'ye kadar farklı iki parça, uzun parçanın hattında birleşiyor. Bu, eğik duvarlar için
  geometri payıdır, kesinlik değil. Açılar ürün çiziminde düzeltilmeli (bu deneyin ölçütü yalnız eşleşme).

**a) Sentetik test** (300 plan / seviye, `sonuclar/a4_birlestirme.json`):

| Seviye | F1 v4 | F1 + birl. | Fark | Kesinlik | Duyarlılık | YP + YN | Yanlışlıkla kapatılan açıklık (kapı) / toplam |
|---|---|---|---|---|---|---|---|
| yalın | 0,890 | 0,896 | +0,006 | 0,873 → 0,884 | 0,899 → 0,899 | 1696 → 1602 | 8 (1) / 2668 |
| temiz | 0,722 | 0,750 | +0,029 | 0,624 → 0,670 | 0,861 → 0,864 | 4833 → 4115 | 19 (7) / 2668 |
| kâğıt | 0,717 | 0,744 | +0,027 | 0,610 → 0,657 | 0,867 → 0,865 | 5037 → 4302 | 24 (8) / 2668 |
| el | 0,728 | 0,758 | +0,030 | 0,595 → 0,643 | 0,899 → 0,894 | 5230 → 4417 | 29 (16) / 2668 |
| gerçekçi | 0,740 | 0,777 | +0,038 | 0,637 → 0,705 | 0,871 → 0,869 | 4537 → 3591 | 19 (8) / 2625 |
| foto | 0,737 | 0,781 | +0,044 | 0,643 → 0,711 | 0,873 → 0,875 | 4435 → 3478 | 20 (6) / 2626 |

- Kazanç kesinlikten geliyor, duyarlılık aynı. YP + YN %6 (yalın) ile %22 (foto) arası azalıyor.
- **Yanlışlıkla kapatılan açıklık az:** seviye başına 8–29 (açıklıkların %0,3–1,1'i). Bunların 1–16'sı kapı (kapıların
  en çok %1,2'si), kalanı pencere.
- Pencere daha çok kapanıyor: üreticide en dar pencere 2,0 h; model pencere sembolünü kısmen duvar sanınca boşluk
  1,5 h'nin altına inebiliyor.

**b) Geliştirme krokileri** (kroki başına h ana; kesikli dahil):

| Kroki | F1 v4 → birl. | Kesinlik | Duyarlılık | Kopya | Yarım | YP + YN | Kapalı boşluk vekili |
|---|---|---|---|---|---|---|---|
| i01 | 0,698 → 0,774 | 0,587 → 0,720 | 0,860 → 0,837 | 4 → 0 | 7 → 3 | 32 → 21 | 0 → 0 (6) |
| i02 | 0,667 → 0,681 | 0,620 → 0,646 | 0,721 → 0,721 | 1 → 0 | 13 → 12 | 31 → 29 | 3 → 3 (16) |
| i06 | 0,225 → 0,233 | 0,137 → 0,143 | 0,625 → 0,625 | 4 → 3 | 13 → 12 | 69 → 66 | 0 → 0 (2) |
| i07 | 0,712 → 0,726 | 0,609 → 0,641 | 0,857 → 0,837 | 4 → 5 | 0 → 0 | 34 → 31 | 0 → 0 (14) |
| i08 | 0,466 → 0,519 | 0,318 → 0,370 | 0,871 → 0,871 | 9 → 4 | 8 → 7 | 62 → 50 | 2 → 2 (9) |
| i09 | 0,455 → 0,460 | 0,308 → 0,312 | 0,870 → 0,870 | 7 → 5 | 6 → 6 | 48 → 47 | 0 → 0 (5) |
| **Toplam / ort.** | **0,537 → 0,566** | 0,412 → 0,447 | 0,815 → 0,805 | **29 → 17** | **47 → 40** | **276 → 244** | 5 → 5 (52) |

- 6 krokinin 6'sı iyileşti, ortalama +0,028. Birini dışarıda bırakma +0,019 … +0,033 (tutarlı).
- Yeni kapatılan boşluk (vekil): 0.
- **Sabit h:** 0,583 → 0,614 (+0,031, iyileşen 3 / kötüleşen 2, birini dışarıda bırakma +0,022 … +0,040, tutarlı).
  Kopya 19 → 14, yarım 50 → 31, YP + YN 236 → 206.
- **Duyarlılıktaki küçük düşüş** (i01, i07; 2–3 duvar): büyük olasılıkla iki gerçek duvar tek parçaya birleşmiş.
  Gözle bakılmadı.
- **"İyi çıktı" tanımı tuttu:** gerçekçi +0,038 ve el +0,030 (ikisi de ≥ +0,005), hiçbir seviyede düşüş yok,
  geliştirme ortalaması yükseldi. Deney 4 birleştirmeli de ana ölçülür.

**"Kaç düzeltmede doğru plan" açısından:**
- **Kazanılan işlem:** birleşmiş bir duvar kullanıcıya 1–3 işlem kazandırır.
  - Kopya birleşince: 1 silme.
  - İki yarım parça tek eşleşen duvara dönüşünce: 2 silme + 1 çizim = 3 işlem. Gerçek ekranda büyük olasılıkla 1
    silme + 1 uç sürükleme = 2.
- **Vekil (YP + YN):**
  - Geliştirme setinde 276 → 244: kroki başına ~5 işlem daha az (%12).
  - Sentetik gerçekçide plan başına ~3 (%21).
- **Vekilin sınırları:**
  - Geometri düzeltmesini (açı, uç kayması) saymıyor. 15°'lik birleştirme, eğik çizilmiş bir duvarı düzleştirebilir
    ya da biraz kaydırabilir. O zaman "eşleşen ama düzeltilecek" duvar olur.
  - Yanlışlıkla kapatılan kapı ise kullanıcıya 1 "böl" işlemi ekler, ve kapıyı fark etmesi gerekir.
- **Beklenti:** kapı kapatma sentetikte binde ~6, geliştirmede 0. Bu yüzden net kazanç büyük olasılıkla pozitif;
  ama "kaç düzeltme" ancak düzeltme ekranında gerçek işlemle ölçülebilir.
- **Kalan artıklar** (yarım 40) çoğunlukla > 1,5 h boşluklu ya da kardeşsiz. Birleştirmeyle değil, modelle (gerçek
  veri) ya da kullanıcı düzeltmesiyle çözülür.

## 12. Deney 4: ince ayar tekrarı, 3 tohum (kullanıcı kararı 2026-12-11) — düzen SONUÇLARDAN ÖNCE

- Ayarlar `a4/ince_ayar.json` (9adaab4) aynen; yalnız tohum değişir. Yalnız n = 5 (6 tur, birini dışarıda bırak) ve
  denetim modeli (n = 0); eğri yok, sentetik gerileme ölçümü yok (istenmedi).
- **Tohumlar 1, 2, 3** (yeni koşular, `torch.manual_seed`). Not: Deney 2'de gerçek veri artırması (`GercekKume`,
  `np.random.default_rng()`) ve sentetik kesitler tohumlanmamıştı. Bu tekrarda da aynı kod kullanılıyor; yani her
  koşu bağımsız bir rastgele tekrar, birebir yeniden üretilemez. Deney 2'nin koşusu "tohum 0" diye ayrıca
  gösterilir.
- Modeller `a4ia_t{tohum}_n0`, `a4ia_t{tohum}_n5_{kroki}` (git dışı). Toplam 21 eğitim × ~5 dk ≈ 1,8 saat.
- Ölçüm: kroki başına h ana, sabit h ikincil; birleştirmesiz. Deney 3 "iyi çıktı" ise birleştirmeli de (v4 de
  birleştirmeli).
- Rapor:
  - tohum başına ortalama kazanç (n5 − v4 ve n5 − aynı tohumun n0'ı);
  - 3 tohumun ortalaması;
  - %95 güven aralığı iki yolla: krokiler üzerinden bootstrap (6 kroki yeniden örneklenir, kroki kazancı 3 tohumun
    ortalaması, 10 000 tekrar) ve tohumlar üzerinden t aralığı (n = 3, geniş);
  - **tutarlı iyileşme:** 3 tohumun üçünde de n5 > v4 olan kroki sayısı (ayrıca n5 > n0 olan);
  - tohum 0 dahil 4 tohumlu ortalama ikincil.

### 12.1 Sonuç: kazanç tohumdan bağımsız (+0,07), ama krokiden krokiye çok farklı; i08 hep kötüleşiyor

21 eğitim, her biri 5,0–5,9 dk (toplam 1,9 saat). Tablolar: `python -m deneyler.asama1_seg.a4.tohum_analiz`.
Birleştirmesiz sonuçlar `sonuclar/a4_ince_ayar.json`, birleştirmeli sonuçlar `sonuclar/a4_birlestirme.json`
("ince_ayar"). Deney 3 "iyi çıktı" olduğu için ikisi de ana.

**Kroki başına F1, kroki başına h, birleştirmesiz** (t0 = Deney 2):

| Kroki | v4 | n5 t0 | n5 t1 | n5 t2 | n5 t3 | n0 t1 | n0 t2 | n0 t3 |
|---|---|---|---|---|---|---|---|---|
| i01 | 0,698 | 0,706 | 0,747 | 0,667 | 0,694 | 0,673 | 0,779 | 0,713 |
| i02 | 0,667 | 0,739 | 0,867 | 0,761 | 0,835 | 0,725 | 0,723 | 0,717 |
| i06 | 0,225 | 0,400 | 0,424 | 0,406 | 0,467 | 0,272 | 0,250 | 0,244 |
| i07 | 0,712 | 0,714 | 0,721 | 0,734 | 0,726 | 0,724 | 0,711 | 0,724 |
| i08 | 0,466 | 0,425 | 0,438 | 0,397 | 0,426 | 0,368 | 0,400 | 0,400 |
| i09 | 0,455 | 0,532 | 0,560 | 0,564 | 0,533 | 0,500 | 0,460 | 0,352 |

**Kazanç (n5 − v4), tohum 1–3:**

| Ölçüm | t1 | t2 | t3 | 3 tohum ort. | %95 GA, krokiler (bootstrap) | %95 GA, tohumlar (t) | Tutarlı iyileşen / kötüleşen (6) | 4 tohum ort. (t0 dahil) |
|---|---|---|---|---|---|---|---|---|
| kroki h, birleştirmesiz | +0,089 | +0,051 | +0,076 | **+0,072** | +0,005 … +0,145 | +0,024 … +0,120 | 4 / 1 | +0,066 |
| sabit h, birleştirmesiz | +0,074 | +0,061 | +0,044 | **+0,060** | −0,028 … +0,151 | +0,022 … +0,097 | 3 / 3 | +0,049 |
| kroki h, birleştirmeli | +0,077 | +0,071 | +0,061 | **+0,070** | −0,011 … +0,155 | +0,050 … +0,089 | 3 / 2 | +0,063 |
| sabit h, birleştirmeli | +0,085 | +0,081 | +0,050 | **+0,072** | +0,001 … +0,143 | +0,025 … +0,119 | 3 / 1 | +0,060 |

**Denetime göre (n5 − aynı tohumun n0'ı):**
- Kroki h: birleştirmesiz +0,068, birleştirmeli +0,060.
- Sabit h: birleştirmesiz +0,070, birleştirmeli +0,089.
- Tutarlı iyileşen 3, kötüleşen 0–1.

**Denetim − v4:** −0,017 … +0,009. Fazladan eğitimin kendisi bir şey katmıyor; kazanç gerçek veriden.

**Okuma:**
1. **Tohum gürültüsü küçük, kroki farkı büyük.** Dört ölçümde de üç tohumun üçü pozitif (+0,044 … +0,089).
   Tohumlar üzerinden t aralığı sıfırı dışarıda bırakıyor. Deney 2'nin +0,049'u (t0) dağılımın alt ucundaymış.
2. **Krokiler üzerinden bootstrap aralığı geniş** ve iki ölçümde sıfırı içine alıyor. Kazanç birkaç krokiden geliyor:
   - **i02, i06, i09** her tohumda büyük kazanç (+0,08 … +0,24);
   - **i07** küçük ama tutarlı artı;
   - **i01** karışık;
   - **i08 her tohumda kötüleşiyor** (kroki h, birleştirmesiz −0,03 … −0,07). Dört ölçümün üçünde böyle; yalnız
     sabit h, birleştirmeli karışık.
   
   Yani "5 gerçek kroki her krokiye yardım eder" değil: krokilerin çoğuna yardım ediyor, birine (i08: kırmızı ölçü,
   kolonlu teras, çok renkli) zarar veriyor. 6 krokiyle bunun nedeni ayrılamaz.
3. **Birleştirme ile ince ayar üst üste biniyor:** kroki h ortalaması v4 0,537 → birleştirme 0,566 → ince ayar +
   birleştirme 0,635 (3 tohum ort.; tohum başına 0,642 / 0,637 / 0,627). İkisi farklı hataları düzeltiyor: ince ayar ölçü kaynaklı sahte duvarları,
   birleştirme parçalanmayı.
4. Not: gerçek veri artırması tohumlanmamıştı (§12). Tekrarlar bağımsız rastgele koşu; birebir yeniden üretilemez.

## 13. Yorum (Claude), Deney 3–4'ten sonra

- **Parça birleştirme ucuz ve güvenli bir kazanç.**
  - Sentetikte her seviyede, geliştirme setinde 6 krokinin 6'sında F1 arttı (kroki h +0,028).
  - Kapı kapatma sentetikte binde ~6, geliştirmede 0.
  - A5'te ürün adayı olarak "v4 + birleştirme" ölçülmeli. Ayar şimdiden commit'li (`a4/birlestirme.json`); A5'te
    değiştirilmemeli.
  - Ürüne alınırken 15°'lik birleştirmenin geometriyi nasıl bozduğu ayrıca kontrol edilmeli (açı düzeltmesi).
- **İnce ayarın kazancı 3 tohumla doğrulandı:**
  - +0,06 … +0,07, tohumdan bağımsız.
  - Denetim modeli ~0 (−0,017 … +0,009); yani kazanç gerçek veriden.
  - Ama kazanç 6 krokinin 3–4'ünden geliyor ve i08'de düzenli bir zarar var. Krokiler üzerinden güven aralığı geniş
    (+0,005 … +0,145 ana ölçümde).
  - "Gerçek kroki toplamak daha verimli" yargısı güçlendi. Ama bu gerçek dağılımın çeşitliliğini de gösteriyor: 20–30
    kroki toplanmadan hangi kroki türünün zarar gördüğü anlaşılamaz.
- **Sonraki adım önerisi (karar kullanıcıda):**
  1. Kroki toplama ve etiketleme (öncelik).
  2. i08'in neden kötüleştiğine gözle bakmak (geliştirme seti, izinli).
  3. A5'te "v4 + birleştirme" ana aday; ince ayarlı model ürün adayı değil (kullanıcı kararı), yalnız ölçüm.

## 14. Gerçek krokide sayıyla görülen üretici eksikleri (güncel liste, 2026-12-11)

> Kullanıcı kararı (2026-12-11): üreticiye ekleme yapılmaz; bu liste güncel tutulur. Sayılar geliştirme setinden
> (i01, i02, i06–i09; kroki başına h, v4) ve kaynağı yanında. Test krokileri ve m01 açılmadı.

| # | Eksik | Sayı (kaynak) | Not |
|---|---|---|---|
| 1 | **Oda içi / duvardan duvara uzun ölçü çizgisi** (yatay ve dikey, çift oklu; i07, i08, i01) ve **zincir ölçü** (i06, i09) | Ölçü kaynaklı sahte duvar 78 / 238, en büyük tek grup (§8.1). Düz kuralın kaçırdığı 44 hatanın 42'si model ölçü çizgisini duvar sanmış, 40'ında `p_ölçü < 0,3` (§7.7; i06 20, i09 12). Gerçek veriyle ince ayar 78 → 54 (§9.2). | Üreticideki oda içi ölçü yalnız yatay ve kısa (5.1 madde 1). En önemli eksik. |
| 2 | **Kolonlu teras / arsa sınırı** (i08: küçük siyah kolonlar arası çizgi) | Teras sınırı sahte duvar 10 (§8.1). | Üreticide yok. |
| 3 | **Kesikli çizilmiş duvar** (i02) | Sayı ayrıca çıkarılmadı (§7.4: i02'nin kesikli çizgileri kullanıcı cevabıyla duvar). | Üreticide kesikli çizgi yalnız teras / saçak ve maskede 0. Eklenirse kesikli teras ile ayrımı da öğretilmeli. |
| 4 | **Duvara bitişik zincir tikleri ve sayılar** (i01) | Yazı bastırma i01'de 2–4 gerçek duvarı sildi (§8.1). Sahte duvar kaynağı değil. | Üreticide tik yalnız ayrı ölçü çizgisinde (5.1 madde 3). |
| 5 | Tarama, kapı yayı, ızgara / soluk çizgi | 5 / 6 / 6 (§8.1). | Küçük. Öncelik değil. |
| 6 | Elemanlar arası açıklık ölçüsü (i08), serbest uzun oklu toplam ölçü (i07), sayı altı çizgi (i02, i09) | Ayrı sayılmadı. Madde 1'in "ölçü" sayısının içinde. | 5.1 madde 4–6. |

**Üretici eksiği OLMAYAN, son işlemle çözülen:** duvar artığı 76 (kopya 29, yarım 47; §8.1). Parça birleştirme
bunu kopya 17, yarım 40'a indirdi (§11.1). Kalan yarımlar büyük boşluklu ya da kardeşsiz; modelin duvarı yarım
bulması.

## 15. A5 adayı (kullanıcı kararı 2026-12-11): "v4 + birleştirme" — SABİTLENDİ, A5 ÇALIŞTIRILMADI

A5 (test krokileri 01–07, i03–i05; faz3_prototip donmuş doğru iskeletleriyle) bu adayla, aşağıdaki tanım
değiştirilmeden bir kez çalıştırılacak. Bu turda test krokileri ve m01 açılmadı.

| Parça | Değer |
|---|---|
| Model | `dataset/modeller/unet24_v4/en_iyi.pt` (sha256 ilk 16: `61ed5668c9a74370`; git dışı) |
| Olasılık | `a4/ayarlar.json`: ön işlem yok, uzun kenar [1024, 1536] çok ölçekli, birleştirme `max` |
| Morfoloji ve çizgi | `a4/ayarlar.json`: açma 0,1 h, kapama 0,6 h, en küçük alan 0,5 h², Zhang iskelet, dp 0,2 h, dal 0,5 h, boşluk 1,5 h, en kısa 1 h |
| Parça birleştirme | `a4/birlestirme.json` (ce09e35): açı ≤ 15°, dik ≤ 1,5 h, boşluk ≤ 1,5 h, T koruma yok; kod `a4/birlestirme.birlesik_iskelet` (f5df901) |
| Bölme | `dogru.bol` (doğru tarafla aynı birim; "Ürüne geçerken yapılacaklar" maddesi geçerli) |
| Ölçüt | Ana: bütün parçalarla duvar F1 (`olc.duvar_olc`, ≤ 3 h, ≤ 10°, Macar). İkincil: duvar_2h, kesinlik / duyarlılık, YP + YN, ince duvar kovaları. Karşılaştırma: aynı hatta v4 (birleştirmesiz). |
| h | **Ana: sabit h = 0,0138 × uzun kenar (2048'de 28,3 px)** (kullanıcı onayı 2026-12-11). İkincil 1: **model tahmini h** (§18, `a4/model_h.py`; ürünün yapabileceği yöntem). İkincil 2: kroki başına doğru h (`a4/kroki_h.py`, donmuş doğru iskeletten T). Üçü de aynı ölçüm birimiyle karşılaştırılır (§18'deki düzen). |

**h seçimi Claude'un kararı, kontrol edilmeli.**
- Geliştirme setinde ana sonuç kroki başına h'ydi. Ama o yöntem h'yi doğru duvarlardan ölçüyor: A5'te doğru iskeleti
  çıkarımın içine sokar, ürün bunu yapamaz.
- Sabit h ürünün gerçekten yapabileceği şey. Birleştirmenin kazancı iki h'de de geliştirme setinde tutarlıydı
  (§11.1).
- Yanlışsa maliyeti: A5'in ana sayısı geliştirme setinin ana sayısıyla aynı h tanımında olmaz.

**A5'te yapılmayacaklar:** ayar araması, eşik değişikliği, ince ayarlı modeller (yalnız ölçüm, ürün adayı değil),
m01 (yöntem v2 için saklı; ayrı kullanıcı kararı).

## 16. i08 incelemesi: ince ayarlı modeller neden kötüleşiyor? (yeni deney yok)

Kayıtlı olasılıklar üzerinde sayım (kroki başına h, birleştirmesiz). Görseller
`gorseller/a4/i08_inceleme/` (git dışı); betik geçici, commit'lenmedi.

| Model | F1 | Eşleşen / bulunan / doğru | Kaçan doğru duvar | Sahte: plan içi duvar artığı | Sahte: plan içi diğer | Sahte: plan dışı (teras + ölçü + diğer) | Doğru duvar üstünde ort. olasılık |
|---|---|---|---|---|---|---|---|
| v4 | 0,466 | 27 / 85 / 31 | 4 | 17 | 9 | 19 (teras 9, ölçü 5, diğer 5) | 0,80 |
| n5 t0 | 0,425 | 24 / 82 / 31 | 7 | 27 | 15 | 7 | 0,86 |
| n5 t1 | 0,438 | 23 / 74 / 31 | 8 | 23 | 13 | 7 | 0,86 |
| n5 t2 | 0,397 | 23 / 85 / 31 | 8 | 26 | 13 | 16 | 0,85 |
| n5 t3 | 0,426 | 23 / 77 / 31 | 8 | 26 | 12 | 8 | 0,86 |

("Plan içi" = parçanın orta noktası doğru duvarların kapsayan kutusunda. "Diğer" plan içinde çoğunlukla ölçü
çizgisi ve kapı yayı dışındaki kısa parçalar.)

**Ne arttı:**
- **Kaçan duvar** 4 → 7–8. Yeni kaçanlar d2, d3, d7, d23, d24: üstteki ve soldaki taralı duvar blokları, bir de
  Séjour'un alt duvarında pencerenin iki yanı (kimlikler görselden eşleştirildi).
- **Plan içindeki duvar artığı** 17 → 23–27 ve plan içi "diğer" 9 → 12–15. Bunlar gerçek duvarın üstündeki kısa,
  zikzaklı parçalar ve kopyalar; çoğu taralı bloklarda.
- **Azalanlar:** plan dışı sahte duvarlar (teras sınırı ve dış ölçüler, 19 → 7–16). İnce ayar burada da beklendiği
  gibi çalışıyor.
- Doğru duvarlar üstündeki ortalama olasılık 0,80 → 0,86: model duvarı daha emin buluyor; kayıp tespit değil,
  biçimde.

**Nerede:** neredeyse tamamı **pembe taralı kalın duvar bloklarında**:
- üst ortadaki "2 m" bloğu;
- SE1'in alt duvarı;
- SE2–SE3'ün alt duvarı.

v4 bu blokları dolu tahmin ediyor (olasılık haritasında beyaz dikdörtgen). İskeleti tek orta çizgi verir. n5
modelleri blokların içini boşaltıyor (haritada koyu delikler). Delikli bir bölgenin iskeleti halka ve zikzak dallar
oluşturuyor: tek duvar yerine iki paralel kenar ve kısa parçalar. Yani eşleşmeyen artıklar ve kaçan orta çizgi.

**Tahmini neden (doğrulanmadı):** ince ayarın gerçek maske kuralı.
- `ince_ayar.gercek_maske` çift çizgili krokilerde (i06, i07, i08) her duvarı **kroki başına tek bir kalınlıkla**
  (T ortancası) bant olarak çiziyor. Bandın dışı arka plan (0); yalnız 0,25 h'lik halka kayba girmiyor.
- i08'in taralı blokları T'nin ~2–3 katı kalın. i08 eğitimdeyken bile bu blokların bandı aşan içi "duvar değil"
  diye öğretiliyor. Diğer krokilerden de "T'den kalın koyu bölge duvar değil" deseni geliyor.
- Sentetik maskede taralı duvar dolu çizildiği için v4 dolduruyor; ince ayar bu alışkanlığı bozuyor.
- İkincil: Séjour'un alt duvarında pencere sembolünün yanındaki duvar parçaları da bölünüyor. Pencere sembolü
  gerçek etikette duvar değil.

**Sonuç ve öneri (deney yapılmadı):**
- i08'deki zarar ince ayarın genel bir zayıflığı değil, **gerçek etiket maskesinin kalınlık kuralından**
  kaynaklanıyor olabilir.
- Gelecek etiket düzeninde kalın / taralı duvarlar için duvar başına kalınlık (ya da blok çokgeni) yazılmalı ya da
  taralı blok içi kayba sokulmamalı (255). §17'deki etiketleme betiği bunun için duvar başına kalınlık alanını
  tutar.
- Bu bir varsayım. Doğrulamak için düzeltilmiş maskeyle i08 dışarıda bırakılarak yeniden eğitim gerekir; bu turda
  yapılmadı.

## 17. Saha krokisi etiketleme düzeni (kullanıcı kararı 2026-12-11): `a4/saha_etiket.py`

İç mimar ve mimardan gelecek gerçek (izinli, belgeli) saha krokileri için. i01–i09'daki düzenin
(`gelistirme_etiket`) aynı mantığı; taslak artık **A5 adayıyla (v4 + birleştirme)**. Testler `test_saha_etiket.py`.

**Gizlilik:**
- Her şey `dataset/saha/` altında: git dışı, gizlilik hook'u da `dataset/`ı engelliyor.
- Dosyalar k01, k02, … diye adlandırılıyor; kaynak dosya adı hiçbir yere yazılmıyor. Yalnız içerik özeti tutuluyor,
  aynı fotoğrafın iki kez eklenmesini önlemek için.
- Fotoğraf yeniden kodlanarak kopyalanıyor; EXIF (konum, cihaz, kişi) siliniyor.
- `ornekler/` altındaki dosyalar (test krokileri, m01) reddediliyor.

**Komutlar** (`.venv-deney`; ezdxf 1.4.5 bu ortama kuruldu, ürün ortamındakiyle aynı sürüm):

| Adım | Komut | Ne yapar |
|---|---|---|
| 1 | `python -m deneyler.asama1_seg.a4.saha_etiket ekle <foto> --cizen ic_mimar\|mimar\|diger [--cad <dxf\|dwg>] [--katman DUVAR]` | Kopyalar, kaydeder (çizen, AutoCAD var mı, tarih), v4 olasılığı, v4 + birleştirme taslağı, numaralı kontrol görseli `gorsel/<kod>_kontrol.jpg` (yeşil emin, turuncu emin değil, mavi harf ölçü / CAD'de olmayan) ve kontrol listesi `kontrol/<kod>.md`. |
| 2 (isteğe bağlı) | Claude görsele bakıp `inceleme/<kod>.json` yazar → `... saha_etiket kontrol <kod>` | Görsel ve liste yenilenir (i01–i09'daki inceleme anahtarları: sil, olcuye, ekle, …). |
| 3 | `... saha_etiket cevap <kod> "sil 3 5; ölçü 7; duvar B; belirsiz 9; teras 11; üslup tek"` | Kısa cevap ayrıştırılır, etiket sabitlenir: `etiket/<kod>.json` (`saha_etiket_v1`). |
| — | `... saha_etiket liste` | Kod, çizen, AutoCAD, tarih, durum. |

**Hazırlık denetimi (2026-12-12, uçtan uca dalı):** testler (10) ve geçici klasörde bir geliştirme krokisinin
kopyasıyla baştan sona deneme (ekle → kontrol görseli/listesi → yineleme reddi → cevap → sabitleme → liste) çalışıyor.
Eklenenler: okunamayan biçimde (telefonun HEIC'i) anlaşılır hata ve hiçbir şey kaydetmeme; internet krokisi için
`--kaynak <url>` (yalnız http/https, kayıtta). **Giriş klasörü:** yeni fotoğraflar `dataset/gelen/`'e (git dışı);
`ornekler/` altındakiler test krokilerini korumak için reddedilir (kural daraltılmadı). Not: taslakta i09 kopyası için
71 duvarın 38'i "emin değil" çıktı; ilk krokilerde kontrol listesi uzun olabilir.

**Kısa cevap dili:**
- Sayılar duvar, harfler ölçü çizgisi. Komutlar: `sil`, `ölçü` (duvar → ölçü), `duvar` (ölçü → duvar), `emin`,
  `belirsiz` / `emin değil`, `bilmiyorum` / `yoksay`, `teras` / `çerçeve`, `üslup tek|çift`, `kalan sil|ölçü`,
  `tamam`.
- Türkçe karakter ve büyük-küçük harf fark etmez. Anlaşılmayan komut hata verir; sessizce atlanmaz.

**Etikete yazılanlar:**
- i01–i09 etiketiyle aynı alanlar (duvarlar, ölçü çizgileri, yok sayılan, çerçeve, `ilk_durum`).
- Ek olarak: `cizen` ("farklı elden" ölçümü için), `uslup`, **duvar başına `kalinlik_px`** (§16: taralı / kalın
  duvarların ince ayar maskesinde kroki ortancasıyla çizilmemesi için), `T_px` ve `h_kroki` (üslup verilirse,
  `a4_kroki_h.json` kalibrasyonuyla), cevap metni.
- AutoCAD verildiyse: çizimdeki duvarlar (çizim birimiyle), birim, dönüşüm ve hizalama skoru. Faz 3 için gerçek
  ölçüler buradan alınabilir.

**AutoCAD çizimiyle:**
- Kroki ölçekli olmadığı için çizim fotoğrafa doğrudan konamaz. Önce bütün çizim afin hizalanıyor: 8 yön (4 dönme ×
  ayna) kapsayan kutuyla başlatılıyor, ICP ile iyileştiriliyor, iki yönlü yakınlık skoruyla seçiliyor.
- Sonra her duvar ±3 h içinde paralel kaydırılarak mürekkepteki (v4 taslağındaki) karşılığına oturtuluyor.
  Karşılığı olan (destek ≥ 0,6) "emin", olmayan "emin değil" (turuncu, kontrolde sorulur). CAD'de karşılığı
  olmayan model çizgileri mavi harf (ölçü / başka mı?).
- Katman verilmezse adında DUVAR / WALL geçen katmanlar okunuyor.
- DWG, ODA File Converter ile okunuyor (`mimarlik.dwg` yalnız içe aktarılıyor).

**Deneme** (i02 ile, geçici klasörde; sonra silindi):
- Taslak yolu: 46 duvar, 16'sı emin değil.
- AutoCAD yolu: i02 etiketinden afin bozulmuş (ölçek, ayna, kayma) yapay bir DXF ile denendi.
  - Hizalama skoru 0,71.
  - Uç hatası ortanca 5,5 px, en çok 22,6 px (< 1 h).
  - 29 duvarın 22'si emin. Turuncular i02'nin soluk kesikli duvarları, mavi harfler kâğıt kenarı.
- **Gerçek krokinin çarpıklığı afin değil** (yerel ölçek farkları); orada destek düşer, daha çok "emin değil" çıkar.
  İlk gerçek AutoCAD'li krokide skora ve görsele bakılmalı (skor < 0,5 ise uyarı basılıyor).

**Sınırlar:**
- Taslağın "emin" kuralı yalnız v4 olasılığından: ortalama ≥ 0,85 ve boy ≥ 2 h. i01–i09'da iki modelin uyuşması
  kullanılmıştı; v6 artık aday değil.
- Ölçü çizgisi taslağı yok (v4'te ölçü kanalı yok); ölçü çizgilerini Claude incelemede ya da kullanıcı cevapta
  işaretler.
- "Eksik duvar" eklemek için koordinat gerekiyor. Kullanıcı yerini tarif eder, Claude incelemede ekler.

## 18. Modelin kendi bulduğu duvarlardan h (kullanıcı kararı 2026-12-11) — yöntem SONUÇLARDAN ÖNCE

Amaç: kroki başına h'yi doğru iskelet olmadan, yalnız modelin çıktısından ve fotoğraftan tahmin etmek (ürünün
yapabileceği yöntem). Geliştirme setinde **bir kez** ölçülür; **ayar araması yok**. Eşikler aşağıda, ölçümden önce
Claude'un seçimi; sonuç kötü çıksa da değiştirilmez. Kod: `a4/model_h.py` (testler `test_model_h.py`).

**Yöntem:**
1. Sabit h₀ = 0,0138 × 2048 ile A5 adayının (v4 + birleştirme, §15) iskeleti.
2. **Emin duvarlar:** boy ≥ 3 h₀ ve parça boyunca ortalama olasılık ≥ 0,8.
3. **Kalem genişliği:** koyuluk > 40 olan mürekkep maskesinden, emin duvarların ±40 px koridoru çıkarılarak;
   iskelet üzerindeki uzaklık dönüşümünün ortancası × 2.
4. **Üslup (tek / çift):** her emin duvarın dik profilinde (`kroki_h._profil`, yarı yükseklik bölgeleri) oy:
   - profilin ortası koyu bölgede değil ve iki yanında koyu bölge var → çift (iki yüzlü duvar);
   - ortası koyu bölgede ve o bölge kalem genişliğinin ≥ 3 katı → çift (dolu / taralı); değilse tek.
   Çoğunluk; eşitlikte tek.
5. **T** = emin duvarların `kroki_h.duvar_kalinligi` ortancası (seçilen üslupla); **h = T / oran(üslup)**,
   oranlar `a4_kroki_h.json` kalibrasyonundan (tek 0,2402, çift 0,9583; sentetik doğrulama yarısı).
6. 3'ten az duvar ölçülebilirse sabit h₀ (yedek).

**Ölçüm (bir kez):**
- Geliştirme (i01, i02, i06–i09): kroki başına h_model, üslup (doğrusu `kroki_h.CIFT_KROKI`, elle), h_model /
  h_kroki oranı. Duvar F1 (A5 adayı), çıkarım h ∈ {sabit, model, kroki}; **ölçüm birimi iki h'de ayrı ayrı**
  (kroki başına h ve sabit h). Çıkarım h'si değişince morfoloji, birleştirme ve en kısa parça eşikleri değişir; ölçüm
  birimi sabit tutulduğu için sütunlar karşılaştırılabilir. Bunun için `gelistirme_olc_p`'ye `olcum_h` eklendi
  (verilmezse eski davranış; test `test_olcum_h_cikarim_h_den_ayri`).
- Sentetik gerçekçi test (`kroki_h` kalibrasyonunun test yarısıyla aynı ilk 150 plan, kayıtlı v4 olasılıkları):
  h_model / h_gerçek oranı (ortanca, %10–90, 1,5 ve 2 kat içinde), üslup doğruluğu, yedeğe düşme sayısı.
- Karşılaştırma noktası: `kroki_h`'nin (doğru iskeletten) sentetik testi 1,5 kat içinde %95,3, 2 kat içinde %100.

### 18.1 Sonuç: model tahmini h, çıkarımda sabit h'den iyi değil; asıl bulgu sabit h'nin kroki başına doğru h'den de iyi olması

Bir kez ölçüldü (`sonuclar/a4_model_h.json`, d87ea3e'deki kod ve eşikler; değiştirilmedi).

**Geliştirme, h tahmini:**

| Kroki | Üslup (tahmin / doğru) | Çift oyu | T px | h_model | h_kroki | Oran |
|---|---|---|---|---|---|---|
| i01 | tek / tek | 1/20 | 5,3 | 22,3 | 20,3 | 1,10 |
| i02 | tek / tek | 0/28 | 6,4 | 26,8 | 30,8 | 0,87 |
| i06 | **tek / çift** | 13/32 | 7,5 | 31,3 | 24,6 | 1,27 |
| i07 | **tek / çift** | 3/23 | 13,3 | 55,3 | 14,8 | **3,73** |
| i08 | çift / çift | 29/35 | 21,5 | 22,4 | 23,8 | 0,94 |
| i09 | tek / tek | 0/32 | 9,0 | 37,5 | 46,5 | 0,81 |

- Üslup 4/6 doğru; 1,5 kat içinde 5/6.
- **i07'de T neredeyse doğru (13,3 / 14,2 px) ama üslup yanlış**, bu yüzden h 3,7 kat büyük. i07'nin iki çizgisi
  birbirine çok yakın; profilde tek koyu bölge gibi görünüyor ve genişliği kalemin ~2,2 katı (eşik 3).
- i06'da tek çizginin kalınlığı ölçülüyor (7,5 px, doğru T 23,6).

**Sentetik gerçekçi test (150 plan):** üslup %88 doğru (tek %94, çift %84), yedeğe düşen 0. h_model / h_gerçek
ortanca 1,03, %10–90: 0,69–2,00; **1,5 kat içinde %75** (doğru iskeletten `kroki_h` %95), 2 kat içinde %87.

**Geliştirme, duvar F1 (A5 adayı), satır = ölçüm birimi, sütun = çıkarımda kullanılan h (6 kroki ortalaması):**

| Ölçüm birimi | Çıkarım sabit h | Çıkarım model h | Çıkarım kroki h |
|---|---|---|---|
| kroki başına h | **0,598** | 0,559 | 0,566 |
| sabit h | **0,614** | 0,588 | 0,573 |

Kroki başına (birim kroki h / birim sabit h):

| Kroki | sabit | model | kroki |
|---|---|---|---|
| i01 | 0,851 / 0,851 | 0,796 / 0,796 | 0,774 / 0,774 |
| i02 | 0,697 / 0,697 | 0,697 / 0,697 | 0,681 / 0,681 |
| i06 | 0,272 / 0,321 | 0,231 / 0,333 | 0,233 / 0,256 |
| i07 | 0,825 / 0,876 | 0,674 / 0,775 | 0,726 / 0,762 |
| i08 | 0,511 / 0,533 | 0,468 / 0,486 | 0,519 / 0,558 |
| i09 | 0,433 / 0,408 | 0,489 / 0,440 | 0,460 / 0,409 |

(Tutarlılık: "kroki/kroki" ortalaması 0,566 ve "sabit/sabit" 0,614, §11.1'deki birleştirmeli sayılarla aynı.)

**Yorum (Claude):**
- **Model tahmini h, çıkarımda sabit h'yi geçmiyor:** iki birimde de ortalama 0,03–0,04 düşük. Yalnız i09'da iyi
  (+0,03–0,06; i09'un doğru h'si sabitin 1,6 katı). i07'deki büyük kayıp üslup hatasından.
- **Beklenmeyen ve daha önemli bulgu:** aynı ölçüm biriminde **çıkarımda sabit h, kroki başına doğru h'den de iyi**
  (0,598'e 0,566 ve 0,614'e 0,573). Yani §11.1 ve §12.1'de "kroki başına h" ile "sabit h" arasındaki fark büyük ölçüde
  **ölçüm biriminin** farkıydı, çıkarımın değil. Muhtemel neden: morfoloji ve birleştirme eşikleri sentetikte sabit
  orana yakın h'lerle seçildi; gerçek krokide kalınlıktan türeyen h onları kaydırıyor. Yalnız 6 kroki: bu bir
  gözlem, kanıt değil.
- **A5 için sonuç:** ana sayı sabit h (kullanıcı kararı) bununla da destekleniyor. Model tahmini h ikincil olarak
  raporlanır; ürüne alınması bu haliyle önerilmez. Ürün için h'nin gerçekten gerektiği yer çıkarım değil, **piksel → cm
  dönüşümü ve ölçüm birimi**; orada da h yerine Aşama 2'nin yazılı ölçülerden bulduğu ölçek kullanılabilir.
- Ayar araması yapılmadı. Üslup kuralının iki yakın çizgiyi tek sanması (i07) açık bir zayıflık; iyileştirmek ayrı
  deney olur (yapılmadı).

## 19. Geliştirme etiketlerine duvar başına kalınlık (kullanıcı kararı 2026-12-11)

Altı `gelistirme_etiket_v1/<k>.json` dosyasında her duvara `kalinlik_px` (fotoğraftan, `kroki_h.duvar_kalinligi`,
üslup `CIFT_KROKI`'den; ölçülemeyen duvar `null`) ve dosyaya `kalinlik_uslup` eklendi
(`kroki_h.gelistirme_etiketlerine_ekle`). Başka hiçbir alan değişmedi (eski ve yeni dosya, yeni alanlar çıkarılınca
birebir aynı; denetlendi). Etiketi okuyan kodlar yeni alanı kullanmıyor; **ince ayar yeniden yapılmadı**, kalınlık
yalnız ileriki deneyler için (ör. maske genişliğini duvar başına vermek, §16).

| Kroki | Duvar | Ölçülen | Kalınlık px: %10 / ortanca / %90 |
|---|---|---|---|
| i01 | 32 | 31 | 3,8 / 4,9 / 7,0 |
| i02 | 29 | 28 | 4,6 / 7,4 / 9,5 |
| i06 | 11 | 10 | 7,5 / 23,6 / 32,8 |
| i07 | 36 | 34 | 12,6 / 14,2 / 16,8 |
| i08 | 24 | 24 | 19,7 / 22,8 / **39,2** |
| i09 | 15 | 15 | 8,9 / 11,2 / 15,3 |

- Ortancalar `a4_kroki_h.json`'daki T ile aynı (tutarlılık denetimi).
- **i08'de %90 değeri ortancanın 1,7 katı:** taralı kalın bloklar tek bir T'ye sığmıyor. Bu, §16'daki hipotezi
  ("gerçek maskelerde kroki başına tek T") sayıyla destekliyor. i06'nın geniş yayılımı ise 10 duvarlık küçük
  örnekten ve iki yüz arasındaki taramadan olabilir (gözle bakılmadı).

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
