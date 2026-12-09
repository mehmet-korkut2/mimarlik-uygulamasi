# A3b: negatiflerle güçlendirilmiş sentetik veri ve yeniden eğitim (adım a, 2026-12-09)

Dal `asama1-segmentasyon`. Ürün kodu, OCR, Aşama 2 ve DXF/DWG değişmedi. **Gerçek test krokilerinde (01–07, i03–i05)
ve m01'de ÇALIŞTIRILMADI.** Negatifler geliştirme seti (i01, i02, i06–i09) bulgularına bakılarak tasarlandı; test
setine bakılmadı. Görseller ve checkpoint'ler git dışı.

## 1. Üretici sürüm 3 (`sentetik/negatif.py`, `sentetik/sahne.py`)

A3'te geliştirme setinde görülen hatalara karşılık gelen, duvara benzeyen ama duvar OLMAYAN çizgiler. Hepsi maskede
arka plan; çizgi geometrisi etikette (`olcu_cizgileri`, `cerceve_cizgileri`) saklanıyor.

| Negatif | Ne | Geliştirme setinde karşılığı |
|---|---|---|
| Cephe ölçüleri | planın 1–4 kenarı boyunca cephe boyu ölçü sıraları: 1. sıra zincir (duvar uçlarının izdüşümleri), dış sıralar toplam; tikli | i06 (750, zincir 110/100/305/…), i09 (7 m, 3,5 m) |
| Aynı kalem | cephe ölçüsü %65 duvar kalemiyle ve aynı kalınlıkta; duvar başına ölçü çizgisi ("aynı" kalemde) %50 aynı kalınlıkta (önceden hep 0,7 kat ince) | i06 (kurşun), i09 (mavi tükenmez) |
| Duvara çok yakın | ilk ölçü sırası duvar dış yüzünden 0,35–0,6 h | i09 |
| Uzatma çizgileri | duvardan ölçü sıralarına; köşede duvarın doğrusal devamı | i09 |
| Kâğıt çerçevesi | kâğıt kenarından %1–5 içeride, tek / çift (yer yoksa çizilmez) | i08 |
| Arsa sınırı | planın çevresinde 1–5 h uzakta, tek / çift / kesikli (yer yoksa çizilmez) | i08 |
| Sayfa kenarı | kâğıt dışında 1–4 paralel çizgi (alttaki sayfalar, kenar gölgesi) | i02, i09 kenar şeridi |
| Kırpık kâğıt | kâğıdın bir kenarı kadrajın dışına taşar | i02, i09 |
| Dokulu / desenli zemin | kabartmalı örtü; çizgili / ekose / kıvrımlı kumaş | ResNet18'in i01 kumaş lekeleri |

**Pay (`dataset/sentetik_v4_10k`, 10 000 plan, aynı plan tohumları ve aynı küme ayrımı):**

| Durum | Pay |
|---|---|
| Cephe ölçüsü (en az bir kenar) | %55,1 |
| … duvarla aynı kalem ve kalınlıkta | %36,0 (cephe ölçülülerin %65'i) |
| … zincir + toplam (≥ 2 sıra) | %38,6 |
| Duvara çok yakın ölçü | %29,5 |
| Uzatma çizgisi | %35,4 |
| Duvar başına ölçü çizgisi duvarla aynı kalınlıkta | %30,8 |
| Kâğıt çerçevesi (çift: %5,9) | %18,0 |
| Arsa sınırı | %7,9 |
| Sayfa kenarı çizgileri | %31,0 |
| Kırpık kâğıt | %14,7 |
| Dokulu / desenli zemin (örtü, kumaş, dokulu, desenli) | %48,3 |
| Herhangi bir ölçü / çerçeve negatifi | %65,7 |

Duvar piksel payı %3,7 (v3 ile aynı). Üretim 2 saat (10 süreç). Testler: 31 (üretici, maske, ölçekleme, ölçüt).

**Bulunan ve düzeltilen hatalar:** (1) plan kâğıt kenarına yakınken çerçeve / arsa duvarın üstünden geçiyordu → yer
yoksa çizilmiyor (test yakaladı); (2) `olcekle` yeni çizgi alanlarını ölçeklemiyordu → düzeltildi
(`cizgiler_olcekli`); `sentetik_v4_10k` düzeltmeden önce üretildi, maskeyi etkilemiyor, ölçümde `boyut_asil` ile
hesaba katılıyor.

## 2. Eğitim

`unet24_v4`: A3'teki unet24 ile aynı mimari (4,4 M), sıfırdan, düzeltilmiş süreye bağlı lr takvimi, 130 dk, toplu 4,
fp32, 15 329 adım; en iyi checkpoint tur 15. İlk deneme 69. dakikada oturum yeniden başlarken kesildi (hata değil);
sıfırdan yeniden başlatıldı (yarım model `dataset/modeller/unet24_v4_kesik_1/`, kullanılmadı).

Not: eski unet24'te lr takvimi hatası vardı (son ~20 dk kazanç yok); yeni model düzeltilmiş takvimle eğitildi. Bu,
yeni modelin lehine küçük bir fark olabilir.

## 3. Sentetik sonuçlar (test kümeleri, eşik 0,5, piksel, küme toplamı)

| Model | Test kümesi | IoU | Dice | Kesinlik | Duyarlılık | Görüntü başına IoU |
|---|---|---|---|---|---|---|
| unet24 (eski) | v3 (944) | **0,778** | 0,875 | 0,858 | 0,893 | 0,737 |
| unet24_v4 (yeni) | v3 (944) | 0,769 | 0,869 | 0,859 | 0,880 | 0,729 |
| unet24 (eski) | v4 (944, negatifli) | 0,621 | 0,766 | 0,682 | 0,875 | 0,609 |
| unet24_v4 (yeni) | v4 (944, negatifli) | **0,735** | 0,847 | 0,818 | 0,878 | 0,697 |

**Negatif çizgilerde yanlış pozitif** (`negatif_olcum.py`, v4 test; çizgi boyunca noktaların duvar denen payı, duvara
3 px'ten yakın noktalar sayılmadı; düşük daha iyi):

| Çizgi türü | Örnek | unet24 (eski) | unet24_v4 (yeni) |
|---|---|---|---|
| Cephe ölçüsü | 544 | %27,4 | **%4,4** |
| Duvar başına ölçü | 899 | %12,1 | **%5,9** |
| Uzatma | 331 | %41,8 | **%7,0** |
| Kâğıt çerçevesi | 194 | %65,0 | **%10,6** |
| Arsa sınırı | 77 | %57,1 | **%23,1** |
| Hepsi | — | %33,3 | **%7,7** |

Yorum: eski model yeni negatiflerde çok yanlış pozitif veriyor (v4 kesinlik 0,68). Yeni model bunları büyük ölçüde
arka plan sayıyor; eski veride kaybı küçük (IoU −0,009, duyarlılık −0,013). Arsa sınırı en zor (az örnek, %7,9).
Bu sayılar **sentetik**: gerçek krokide aynı kazancın olup olmadığını yalnız geliştirme seti gözle gösteriyor (4).

## 4. Geliştirme seti, yan yana (gözle; doğru cevap yok)

Görseller `gorseller/a3/karsilastirma/unet24_unet24_v4/<kroki>_{1024,1536}.jpg` (sol fotoğraf, orta eski, sağ yeni;
kırmızı ≥ 0,5, sarı 0,3–0,5). (ResNet18 karşılaştırması artık `karsilastirma/unet24_resnet18/`.)

| Kroki | Yeni model, eskiye göre |
|---|---|
| **i09** (ölçü çizgisi) | **iyileşti:** üstteki 7 m ve alttaki 3,5 m ölçü çizgileri büyük ölçüde artık duvar değil; soldaki uzatma çizgileri azaldı; görüntünün sağ kenarındaki yanlış şerit yok. Alt duvarın sağa uzantısı (X simgesine kadar) iki modelde de duvar |
| **i06** (ölçü çizgisi) | **karışık:** sağdaki dikey ölçüler (415 / 180 / 910) büyük ölçüde temizlendi; ama üstteki 750 ve üst zincir tikleri hâlâ duvar, **alt zincir ölçü çizgisi eskisinden daha çok duvar**; Ch1 içindeki oda içi ölçü çizgisi (320) yeni bir yanlış pozitif |
| **i08** (çerçeve) | **değişmedi:** dış çift çizgi hâlâ duvar; **belirsiz (bahçe duvarı olabilir)**. Not: alt kenarında iki kanatlı bir kapı (bahçe kapısı) var; bu çizgi **gerçek bir çevre (bahçe) duvarı** olabilir: hata mı, değil mi mimara sorulmalı. Taralı duvarların dolgusu biraz daha iyi |
| i01 (kareli, ince kalem) | **iyileşti:** 1024 px'te ince duvarların daha fazlası bulunuyor; kumaş zeminde yanlış leke yok |
| i02 (kareli, mavi) | **karışık:** sağ kenardaki yanlış şerit yok; ama ince dış duvarlar (sol, sağ) daha çok kaçıyor |
| i07 (çift duvar, eğik cumba) | **iyileşti:** eğik cumba duvarları daha eksiksiz; cumbadaki pencereler kısmen duvar sanılıyor |

**Özet:** negatifler sentetikte hedefledikleri hatayı büyük ölçüde gideriyor (yanlış pozitif %33 → %8) ve gerçek
krokilerde i09'da açıkça, i06'da kısmen işe yarıyor. Kalan sorunlar: (1) i06'nın alt zincir ölçüsü gibi **plana çok
yakın, tikleri duvar ucuna denk gelen** ölçü çizgileri; (2) **oda içi ölçü çizgileri** (sentetikte oda içi ölçü oklu ve
kısa; i06'daki gibi duvardan duvara uzun ince çizgi yok); (3) **ince dış duvarların** kaçması (i02); (4) i08'in dış
çizgisinin ne olduğu (çevre duvarı mı, çerçeve mi) belirsiz.

## 5. Seçenek (uygulanmadı): ölçü çizgilerini maskede ayrı sınıf yapmak

**Fikir:** maskeye 5. sınıf "ölçü" (ölçü + uzatma çizgisi şeridi); model iki çıkış: duvar ve ölçü (iki ayrı sigmoid;
duvar kaybı aynı kalır, ölçü kaybı yardımcı, ağırlık ~0,3–0,5).

**Artıları**
- Zor negatife ayrı bir hedef: şu an ölçü pikselleri "arka plan" olarak zaten cezalandırılıyor, ama arka plan çok
  çeşitli (kâğıt, yazı, desen). Ayrı sınıf, modeli ölçü çizgisini ayırt eden ipuçlarını (tikler, ok uçları, yanındaki
  sayı, plan dışında olma, uzatma çizgisiyle bağlantı) açıkça öğrenmeye zorlar. Yardımcı görev genelde az veride
  özellik öğrenmeyi iyileştirir; kazanç küçük ve garanti değil.
- **Aşama 2'ye yan ürün:** ölçü çizgisinin yeri sayı–duvar bağlamada kullanılabilir (sayı → ölçü çizgisi → uzatma
  çizgisi → duvar). 2026-11-28'de "ölçü çizgisi yakınlığı işe yaramıyor" bulgusu, Florence'ın yanlış okumalarının
  konumu içindi; ölçü çizgisini *takip etmek* hâlâ Faz 3 adayı (`deneyler/baglama_kapanma/RAPOR.md`).
- Maliyeti düşük: geometri etikette hazır (`olcu_cizgileri`); maske yeniden çizilebilir, yeni üretim gerekmez
  (yalnız `sentetik_v4_10k`'nin çizgileri asıl boyutta, ölçeklemesi bilinen bir dönüşüm). Model bir kanal fazla, eğitim
  süresi aynı.

**Eksileri / riskleri**
- Etiket tanımı kararları: tik, ok ucu ve sayı sınıfa girer mi; duvara değen uzatma ucunda öncelik (duvar mı);
  kesikli çizgi, oda içi ölçü. Yanlış tanım modele çelişkili hedef verir.
- Duvar duyarlılığı düşebilir (model belirsiz uzun çizgiyi "ölçü" diye ayırmaya yönelir; i02'deki ince dış duvarlar
  gibi). Ayrı sigmoid ve düşük ağırlık bu riski azaltır ama ölçmek gerekir.
- Gerçek veride doğrulanamaz: geliştirme setinde doğru cevap yok; kazanç ancak A4'te duvar F1 ile (ve A5'te test
  setinde) görülür. Ölçü sınıfının kendisi için gerçek veride ölçüt yok.
- Bu turda negatifler zaten yanlış pozitifi %33 → %8 indirdi; ayrı sınıfın ek kazancı muhtemelen küçük. Kalan gerçek
  hatalar (i06 alt zincir, oda içi ölçü) daha çok **veri kapsamı** sorunu gibi görünüyor.

**Öneri:** şimdi uygulama. Önce A4'te (maskeden duvar çizgisi) duvar F1 ölçülebilir hale gelsin; o zaman "yardımcı
ölçü kanalı" tek değişkenli bir deney olarak (aynı veri, aynı süre, eski / yeni / yardımcı kanal) denenebilir. Asıl
güçlü gerekçe Aşama 2 bağlaması için ölçü çizgisi bulmak; bu karar onunla birlikte verilmeli.

## 6. Açık / sonraki

- Sentetiğe (gerekirse): oda içinde duvardan duvara uzun ince ölçü çizgisi (i06 "320"), plana çok yakın ve tikleri
  duvar uçlarına denk gelen zincir ölçü (i06 alt), ince dış duvar ağırlığı (i02). Gerçek krokiler (mimarlık
  öğrencilerinden) gelince bunlar onlarla kontrol edilmeli.
- Mimara: kâğıttaki dış çift çizgi ve kapılı çevre duvarı (i08 gibi) duvar katmanına mı çizilir?
- A4: maske → duvar orta çizgileri, duvar F1, çok ölçekli tahmin (hocanın görüşünden sonra karar).
- Hangi modelin A4/A5'e gideceği: sentetikte ve geliştirme setinde genel olarak `unet24_v4` (öneri), ama i02'deki ince
  dış duvar kaybı A4'te F1 ile kontrol edilmeli.

## 7. Kararlar (kullanıcı, 2026-12-09)

- **`unet24_v4` bundan sonra temel model.**
- Ölçü çizgisi ayrı sınıf: A4'ten sonra ayrı deney.
- i02'deki ince dış duvar kaybı takip edilecek; ince duvar duyarlılığı ayrıca raporlanacak (mimarın bazı krokileri
  ince kalemle).
- i08 dış çizgisi: **belirsiz (bahçe duvarı olabilir)**; hata sayılmaz, mimara sorulacak.
