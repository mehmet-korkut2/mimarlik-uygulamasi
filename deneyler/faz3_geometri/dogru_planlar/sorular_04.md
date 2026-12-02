# 04 krokisi: mimara sorular (WC, koridor, Oda 2)

> **ZAMANLAMA:** Bu listeyi mimara **ölçüm (olcum-v1) bittikten SONRA** götür. 04 ölçüm krokilerinden biri; mimar ya da
> iç mimar bu soruları ölçümden önce görürse 04'teki düzeltmeleri etkilenir.

> **Kapanmaya göre seçilen değerler okuma değildir.** Aşağıdakiler krokide okunamadı ya da yazmıyor; odanın kapanması
> ya da kapı hizası tutsun diye seçildi. Doğru cevap sayılmaz, mimarın cevabıyla değiştirilecek:
> - **S1:** WC sağ alt 67,5 (karalanmış sayı; sol duvarla aynı toplam versin diye).
> - **S8:** Oda 2 sol alt 8 (yazılmamış; sağ duvarla aynı toplam versin diye).
> - **S12, S14:** kaymalar 82 ve 1,5 (kapı hizasından çıkarıldı).

Kroki: `04_orta_oda2_wc` (WC, koridor, Oda 2). Programın çizdiği taslak plan: `output/04_cok_oda.dwg`.

> **Mimardan ricamız:** 04'ün kendi AutoCAD çizimi (DWG) varsa, programın çıktısını doğru cevapla karşılaştırmak için
> paylaşabilir misiniz?

**Şu anki durum (sorular cevaplanmadan, varsayımlarla):**
- **WC:** yatayda 2 cm kapanmıyor (üst 175, alt 173). Dikeyde kapanıyor (sol 74 + 88 + 74 = sağ 82 + 86,5 + 67,5 =
  236).
- **Oda 2:** kapanıyor (üst = alt 425; sağ 51 + 144 + 70 = 265, sol 163 + 94 + 8 = 265 varsayımla).
- **Koridor:** kapanıyor; 1 cm fark tolerans içinde (üstte 106, altta 107; sağ 164,5 + 94 + 24 + 100 = sol 296 +
  86,5 = 382,5).
- **Yerleşim:** WC solda, koridor ortada, Oda 2 sağda. Odalar arası duvarlar ve kaymalar varsayım (S12–S15).

Bir oda kapanmıyorsa ya bir sayı yanlış okundu ya da çizimde küçük bir hata var. Her soruda iki olası cevap ve
cevabın plana etkisi yazıyor. "Şu an kullanılan", cevap gelene kadar planda kullandığımız değer.

### S1: WC sağ duvarının alt parçası
- **Fotoğrafta yer:** WC'nin sağ duvarı (koridor tarafı), en altta, 296'nın hemen üstünde karalanmış bir sayı.
- **Not:** Sayı karalanmış, okunamadı. 67,5 krokiden okunmadı; sol duvarla aynı toplamı versin diye seçildi
  (kapanmaya göre). Doğru cevap sayılmaz.
- **Seçenek A:** 67,5 cm. **Etkisi:** sağ duvar 82 + 86,5 + 67,5 = 236 cm, sol duvarla aynı; WC dikeyde kapanır.
- **Seçenek B:** başka bir sayı (ör. 675 değil, iptal edilmiş). **Etkisi:** sağ duvarın boyu sol duvardan farklı
  olur; WC dikeyde kapanmaz, fark KONTROL'de görünür.
- **Şu an kullanılan:** 67,5 (A).

### S2: WC derinliği 238 mi, 236 mı?
- **Fotoğrafta yer:** WC'nin ortasında yukarıdan aşağı ölçü çizgisi üstünde 238. Kenar parçalarının toplamı ise
  236 (sol: 74 + 88 + 74).
- **Seçenek A:** 238 doğru. **Etkisi:** sol duvar parçalarından biri (ör. bir 74) 2 cm fazla olmalı; WC 2 cm
  daha derin çizilir.
- **Seçenek B:** 236 doğru (orta ölçüde yazım farkı). **Etkisi:** plan değişmez.
- **Şu an kullanılan:** 236 (B; orta ölçü plana girmiyor, kenar parçaları kullanılıyor).

### S3: WC genişliği: üstte 175, altta 173
- **Fotoğrafta yer:** WC'nin üstünde 175, altında 173.
- **Seçenek A:** İkisi de doğru: oda tam dikdörtgen değil (bir duvar 2 cm eğik). **Etkisi:** WC'nin bir duvarı
  hafif eğik çizilir; kapanır.
- **Seçenek B:** Biri yazım hatası (hangisi doğru?). **Etkisi:** doğru olan iki kenarda da kullanılır; WC
  kapanır.
- **Şu an kullanılan:** iki değer olduğu gibi; WC 2 cm kapanmıyor (KONTROL'de işaretli).

### S4: WC sol duvarındaki 88: pencere mi?
- **Fotoğrafta yer:** WC'nin sol duvarı, ortada, "WC" yazısının yanında 88; duvar o aralıkta kalın çizilmiş.
- **Seçenek A:** Pencere. **Etkisi:** sol duvarda 88 cm'lik pencere çizilir.
- **Seçenek B:** Kapı ya da başka bir açıklık. **Etkisi:** pencere yerine kapı boşluğu ve kanat çizilir.
- **Şu an kullanılan:** pencere (A).

### S5: WC sağ duvarındaki 86,5: koridora kapı mı, ölçü kasa dahil mi?
- **Fotoğrafta yer:** WC'nin sağ duvarı (koridor tarafı), 82'nin altında yan yazılmış 86,5.
- **Seçenek A:** Kapı, 86,5 net geçiş. **Etkisi:** 86,5 cm boşluk + kapı kanadı (WC içine açılır).
- **Seçenek B:** Kapı, 86,5 kasa dahil. **Etkisi:** boşluk aynı, kasa ayrıca çizilmez (bu sürümde fark çizime
  yansımaz).
- **Şu an kullanılan:** kapı (A); kanat WC içine açılıyor (mimarın yön kuralı: içeri açılır).

### S6: Oda 2 sağ duvarındaki 144: pencere mi?
- **Fotoğrafta yer:** Oda 2'nin sağ duvarı, 51 ile 70 arasında 144; yanında "V" işareti.
- **Seçenek A:** Pencere ("V" açılış yönü). **Etkisi:** 144 cm'lik pencere.
- **Seçenek B:** Balkon kapısı. **Etkisi:** kapı boşluğu ve kanat çizilir.
- **Şu an kullanılan:** pencere (A).

### S7: Oda 2'nin kapısı 94 cm mi?
- **Fotoğrafta yer:** Oda 2'nin sol duvarının altında kapı yayı; 94 koridor tarafında (duvarın solunda) yazılı.
- **Seçenek A:** 94 bu kapının genişliği. **Etkisi:** Oda 2 sol duvarında 94 cm kapı.
- **Seçenek B:** 94 koridorun bir ölçüsü; kapının genişliği başka (ör. 90). **Etkisi:** kapı ve altındaki duvar
  parçası değişir; Oda 2 sol duvarının toplamı değişir.
- **Şu an kullanılan:** 94 (A).

### S8: Oda 2 sol duvarında, kapının altındaki parça
- **Fotoğrafta yer:** Oda 2 sol alt köşesi, kapının altı; sayı yazılmamış.
- **Not:** 8 krokide yazmıyor; sağ duvarla aynı toplamı versin diye seçildi (kapanmaya göre). Doğru cevap sayılmaz.
- **Seçenek A:** Yaklaşık 8 cm duvar var. **Etkisi:** sol duvar 163 + 94 + 8 = 265, sağ duvarla aynı; oda kapanır.
- **Seçenek B:** Kapı köşeye bitişik (0 cm). **Etkisi:** sol duvar 257; oda dikeyde 8 cm kapanmaz (ya da 163
  ya da 94 farklı).
- **Şu an kullanılan:** 8 (A).

### S9: Oda 2'deki kutu içindeki 267
- **Fotoğrafta yer:** Oda 2'nin ortasında, yukarıdan aşağı ölçü çizgisinin üstünde, kutu içinde 267.
- **Seçenek A:** Oda derinliği. **Etkisi:** sağ duvar toplamı 265 ile 2 cm çelişir; bir parça (51, 144 ya da 70)
  2 cm farklı olmalı.
- **Seçenek B:** Tavan yüksekliği (H gibi). **Etkisi:** plana girmez, not olarak kalır.
- **Şu an kullanılan:** not (B'ye yakın); planda kullanılmıyor.

### S10: Oda 2 sol üstteki 15
- **Fotoğrafta yer:** Oda 2'nin sol üst köşesi, K.H=243 yazısının altında, 425'in hemen solunda 15; köşede küçük
  bir kare.
- **Seçenek A:** 15 cm'lik kolon ya da çıkıntı. **Etkisi:** sol üst köşede 15 cm'lik girinti çizilir, üst duvarın
  bir kısmı içeri kayar.
- **Seçenek B:** Başka bir şey (ölçü çizgisinin başlangıç payı vb.). **Etkisi:** plan değişmez.
- **Şu an kullanılan:** yok sayıldı (B).

### S11: Dış duvar kalınlıkları
- **Fotoğrafta yer:** WC ve Oda 2'nin taralı (çift çizgili) duvarları; kalınlık yazılmamış.
- **Seçenek A:** 25 cm (şu anki varsayılan). **Etkisi:** dış yüzler 25 cm dışarıda.
- **Seçenek B:** Başka bir değer (hangi duvar kaç cm?). **Etkisi:** dış yüzler ve odalar arası mesafeler
  değişir (Görev 6'da koridorla ilişki).
- **Şu an kullanılan:** 25 (varsayımlar.DIS_DUVAR_KALINLIGI).

## Koridor ve odalar arası ilişkiler

### S12: Koridorun üst ucu nerede (WC'ye göre)?
- **Fotoğrafta yer:** Koridorun üstündeki 106 ölçüsü; WC'nin sağ duvarında 82'nin altındaki kapı (86,5).
- **Seçenek A:** Koridorun üst ucu WC kapısının üst hizasında (WC'nin sağ üst köşesinden 82 cm aşağıda).
  **Etkisi:** koridor ve Oda 2, WC'ye göre 82 cm aşağıda başlar.
- **Seçenek B:** Başka bir yerde (ör. WC'nin üst duvarı hizasında). **Etkisi:** koridor ve ona bağlı Oda 2 o kadar
  yukarı kayar; WC'nin 82'lik duvarı koridora bakar.
- **Şu an kullanılan:** 82 (A).

### S13: WC ile koridor arasındaki duvarın kalınlığı
- **Fotoğrafta yer:** WC'nin sağ duvarı ile koridorun sol duvarı arasındaki taralı duvar; kalınlık yazılmamış.
- **Seçenek A:** 10 cm (iç duvar varsayılanı). **Etkisi:** koridor WC'nin 10 cm sağında.
- **Seçenek B:** Başka bir değer (ör. 15, 20). **Etkisi:** koridor ve Oda 2 o kadar sağa kayar.
- **Şu an kullanılan:** 10 (A).

### S14: Oda 2 koridora göre nerede (kapılar hizalı mı)?
- **Fotoğrafta yer:** Koridorun sağ duvarı: 164,5, sonra 94 (Oda 2 kapısı). Oda 2 içinde: 163, sonra kapı.
- **Seçenek A:** Kapı iki taraftan aynı yerde; Oda 2'nin üst duvarı koridorun üst ucundan 1,5 cm aşağıda.
  **Etkisi:** Oda 2, 1,5 cm aşağıda başlar.
- **Seçenek B:** Oda 2'nin üst duvarı koridorun üst ucuyla aynı hizada (fark ölçü farkı). **Etkisi:** Oda 2
  1,5 cm yukarı kayar; kapı iki tarafta 1,5 cm kayık görünür.
- **Şu an kullanılan:** 1,5 (A).

### S15: Koridor ile Oda 2 arasındaki duvarın kalınlığı
- **Fotoğrafta yer:** Koridorun sağ duvarı ile Oda 2'nin sol duvarı arasındaki taralı duvar; kalınlık yazılmamış.
- **Seçenek A:** 10 cm (iç duvar varsayılanı). **Etkisi:** Oda 2 koridorun 10 cm sağında.
- **Seçenek B:** Başka bir değer. **Etkisi:** Oda 2 o kadar sağa kayar.
- **Şu an kullanılan:** 10 (A).

### S16: Koridorun sağ duvarındaki 24 ne?
- **Fotoğrafta yer:** Koridorun sağ duvarı, Oda 2 kapısının (94) altında, Oda 2'nin sol alt köşesinin yanında 24.
- **Seçenek A:** Oda 2'nin kapı altındaki duvar parçası + Oda 2'nin alt duvarı (ör. 8 + 16). **Etkisi:** plan
  değişmez; S8'deki 8 doğrulanır, Oda 2'nin alt duvarı ~16 cm.
- **Seçenek B:** Oda 2'nin kapı altındaki duvar parçasının kendisi (24). **Etkisi:** S8 = 24 olur; Oda 2'nin sol
  duvarı 281 cm, sağ duvarla (265) 16 cm çelişir: bir ölçü yeniden okunmalı.
- **Şu an kullanılan:** A'ya yakın (koridor duvarında 24 ayrı parça; Oda 2'de 8).

### S17: Koridorun iki ucu açık mı?
- **Fotoğrafta yer:** Koridorun üstü ("Oda 3" yazısına doğru) ve altı ("Koridor" oku).
- **Seçenek A:** İki uç da açık; koridor devam ediyor. **Etkisi:** uçlarda duvar çizilmez.
- **Seçenek B:** Bir uç (ya da ikisi) kapalı ya da kapılı. **Etkisi:** o uçta duvar ya da kapı çizilir.
- **Şu an kullanılan:** iki uç açık (A).

### S18: Koridor genişliği 106 mı, 107 mi?
- **Fotoğrafta yer:** Üstte 106, aşağıda (296'nın ortasında) ters yazılmış 107.
- **Seçenek A:** İkisi de doğru: koridor 1 cm daralıyor. **Etkisi:** yok denecek kadar az (tolerans içinde).
- **Seçenek B:** Biri yazım farkı. **Etkisi:** koridor tam dikdörtgen çizilir.
- **Şu an kullanılan:** iki değer olduğu gibi (1 cm fark tolerans içinde).
