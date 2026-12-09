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
