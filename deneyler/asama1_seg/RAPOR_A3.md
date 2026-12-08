# A3: hafif U-Net ile duvar segmentasyonu (2026-12-08)

Dal `asama1-segmentasyon`. Ürün kodu, OCR, Aşama 2 ve DXF/DWG değişmedi. **Gerçek test krokilerinde (01–07, i03–i05)
ve m01'de ÇALIŞTIRILMADI** (A5, hocayla görüşüp model kesinleştikten sonra tek seferde). Görseller ve checkpoint'ler
git dışı (`deneyler/asama1_seg/gorseller/a3/`, `dataset/modeller/`).

## Veri (A2 v3)

`dataset/sentetik_v3_10k`: 10 000 plan × 1 görünüm, uzun kenar 1024, 1,9 GB, üretim 2 saat (10 süreç). Küme (plan
düzeyinde): eğitim 7 997, doğrulama 1 059, test 944. v2'ye göre kullanıcı isteğiyle iki düzeltme (geliştirme setine
bakılarak): soluk mürekkep ~%9 (kurşun %6 + açık tükenmez %3; v2'de ~%24, gözle soluk olanlar kurşun ve ince açık
siyahtı), düzensiz geometri (koridor şeridi %35, L biçimi %35, girinti %45 + ikinci girinti). Duvar piksel payı %3,7.

## Model ve eğitim

- `HafifUNet(taban=24)`: 4 iniş, 4,4 M parametre, sıfırdan; hedef yalnız duvar (maske = 1), kayıp BCE + Dice.
- 512 × 512 rastgele kesit (çevirme, 90° döndürme, parlaklık), toplu 4, AdamW lr 1e-3, 130 dk (15 424 adım ≈ 7,7 kez
  eğitim kümesi kesit başına), her 1 000 adımda 300 doğrulama örneğinde ölçüm; en iyi checkpoint (tur 13) kullanıldı.
- **Karışık hassasiyet kullanılmadı:** GTX 1650'de fp16 daha YAVAŞ (unet16 toplu 8: fp16 1,67 s/adım, fp32 0,69;
  kartta tensör çekirdeği yok). `--amp` seçeneği duruyor. channels_last da yavaş. cuDNN benchmark Windows'ta CPU
  yükünde takıldı → kapalı. Bellek: unet24 toplu 8 fp32 5 GB (sığmıyor), toplu 4 2,5 GB.
- **Hata (düzeltildi):** öğrenme oranı takvimi ilk 50 adımın hızından adım sayısı tahmin etti; lr ~110. dakikada
  sıfıra indi, son ~20 dk kazanç yok. Artık süreye bağlı (`lr_sure`, ısınma + kosinüs).

Doğrulama (300 örnek) seyri: IoU 0,57 (8 dk) → 0,65 (25) → 0,72 (42) → 0,77 (102), sonra düz.

## Sentetik sonuçlar (eşik 0,5, piksel, küme toplamı)

| Küme | Örnek | IoU | Dice | Kesinlik | Duyarlılık | Görüntü başına IoU ort. |
|---|---|---|---|---|---|---|
| Doğrulama | 1 059 | 0,786 | 0,880 | 0,863 | 0,898 | 0,737 |
| Test | 944 | 0,778 | 0,875 | 0,858 | 0,893 | 0,737 |

Not: maske ideal geometriden (G = max(3 px, 0,3 h) şerit); çizgi titrediği için IoU'nun tavanı 1'in altında.
Ana ölçüt (duvar F1, uç noktası) maskeden iskelet çıkarıldıktan sonra (A4) ölçülecek.

## Geliştirme seti (i01, i02, i06–i09; doğru cevap yok, gözle)

Görseller `gorseller/a3/unet24/<kroki>_{1024,1536}_yan.jpg` (sol fotoğraf, sağ tahmin: kırmızı ≥ 0,5, sarı 0,3–0,5).

| Kroki | Buldu | Kaçırdı / yanlış |
|---|---|---|
| i01 (kareli, ince tükenmez) | 1536'da duvarların çoğu, ölçü sayıları ve tikler arka plan | **1024'te ince duvarların çoğu kaçıyor** (ölçek hassasiyeti); sağ kenar boşluğu çizgisinde küçük lekeler |
| i02 (kareli, mavi) | dış ve iç duvarlar, kareli ızgara ve ölçüler arka plan | kapı yanındaki kısa duvar parçalarının bir kısmı; sayfa kenarı / fotoğraf kenarında yanlış şerit |
| i06 (kurşun, çift duvar) | **çift duvarlar gövdesiyle dolu**, pencere açıklıkları ayrılmış | **ölçü çizgilerinin bir kısmı duvar sanıldı** (üstte 750, sağda dikey ölçüler, altta zincir parçası) |
| i07 (kareli, çift duvar, eğik köşe) | en iyisi: bütün dik duvarlar, pencereler açıklık olarak ayrılmış, ölçü okları ve ızgara arka plan | eğik cumba (sekizgen) duvarlarının alt kısmı eksik |
| i08 (renkli, kırmızı ölçü) | duvarlar, kırmızı ölçüler arka plan | **kâğıt / arsa çerçevesi çift çizgisi duvar sanıldı**; taralı duvarda dolgu kısmen; kesikli teras sınırı kısmen duvar |
| i09 (kareli, mavi) | bütün duvarlar, ızgara arka plan | **ölçü çizgileri ve uzatma çizgileri duvar sanıldı** (üst 7 m, alt 3,5 m); görüntünün sağ kenarında yanlış şerit |

Özet: **kâğıt çizgisi (kareli, çizgili) sorun değil**; **çift duvar iyi** (i06, i07); **ölçü çizgisi** düz, uzun ve
duvara paralel olduğunda (özellikle siyah/kurşun, aynı kalemle) karışıyor; renkli ölçüler (i08 kırmızı) ayrılıyor.
**Girdi ölçeği önemli:** ince kalemli krokide 1024 yetmiyor (A4'te çizgi kalınlığına göre ölçek ya da çok ölçekli
birleştirme). Fotoğraf / sayfa kenarında yanlış şerit (dolgu ve kenar gölgesi; sentetikte kenar örnekleri az).

## Hocaya gösterilecek görseller (`gorseller/a3/hoca/`)

1. `1_i07_iyi_pencere_ayrimi.jpg`: en iyi durum.
2. `2_i01_kareli_ince_cizgi_1536.jpg`: kareli defter, ince kalem, ölçüler arka plan.
3. `3_i06_cift_duvar_ve_olcu_cizgisi_hatasi.jpg`: çift duvar iyi, ölçü çizgisi hatası.
4. `4_i09_olcu_cizgisi_hatasi.jpg`: ölçü / uzatma çizgisi hatası.
5. `5_sentetik_test_goruntu_dogru_tahmin.jpg`: sentetik test kümesinden 4 örnek (görüntü, doğru maske, tahmin).

## Açık / sonraki

- ResNet18 (ImageNet) karşılaştırması: yapılmadı (ikinci 130 dk eğitim toplamı 3 saatin üstüne çıkarır; kullanıcıya
  soruldu). Yalnız karşılaştırma içindir, ürüne girmez.
- Sentetiğe: duvara paralel, tikli, aynı kalemli ölçü çizgisi (i06, i09 gibi) ve kâğıt/fotoğraf kenarı örnekleri.
- A4: maske → iskelet (duvar orta çizgileri) ve duvar F1; çok ölçekli tahmin.
