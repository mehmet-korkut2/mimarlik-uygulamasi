# 04 krokisi: mimara sorular (WC ve Oda 2)

Kroki: `04_orta_oda2_wc` (WC, koridor, Oda 2). Programın çizdiği taslak plan: `output/04_cok_oda.dwg`.

> **Mimardan ricamız:** 04'ün kendi AutoCAD çizimi (DWG) varsa, programın çıktısını doğru cevapla karşılaştırmak için
> paylaşabilir misiniz?

**Şu anki durum (sorular cevaplanmadan, varsayımlarla):**
- **WC:** yatayda 2 cm kapanmıyor (üst 175, alt 173). Dikeyde kapanıyor (sol 74 + 88 + 74 = sağ 82 + 86,5 + 67,5 =
  236).
- **Oda 2:** kapanıyor (üst = alt 425; sağ 51 + 144 + 70 = 265, sol 163 + 94 + 8 = 265 varsayımla).

Bir oda kapanmıyorsa ya bir sayı yanlış okundu ya da çizimde küçük bir hata var. Her soruda iki olası cevap ve
cevabın plana etkisi yazıyor. "Şu an kullanılan", cevap gelene kadar planda kullandığımız değer.

### S1: WC sağ duvarının alt parçası
- **Fotoğrafta yer:** WC'nin sağ duvarı (koridor tarafı), en altta, 296'nın hemen üstünde karalanmış bir sayı.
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
