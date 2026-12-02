# 03 krokisi: mimara sorular (eğik duvarlı oda)

> **ZAMANLAMA:** Bu listeyi mimara **ölçüm (olcum-v1) bittikten SONRA** götür. 03 ölçüm krokilerinden biri; mimar ya da
> iç mimar bu soruları ölçümden önce görürse 03'teki düzeltmeleri etkilenir.

> **Mimardan ricamız:** 03'ün kendi AutoCAD çizimi (DWG) varsa, programın çıktısını doğru cevapla karşılaştırmak için
> paylaşabilir misiniz?

Kroki: `03_orta_egik_duvar` (tek oda, sol duvar eğik). Programın çizdiği taslak plan: `output/03_cok_oda.dwg`.

> **Hiçbir değer kapanmaya göre seçilmedi.** Yazılmamış değerler, ölçeksiz krokinin çiziminden oranla kaba tahmin.
> Bunlar okuma değil, doğru cevap sayılmaz:
> - **S5:** sağ duvarın üst parçası 196.
> - **S7:** eğik duvarın açısı 9,8°.
> - **S9–S11:** alt sağdaki 115'in bölümü (23 / 61 kapı / 31).
>
> Bu yüzden oda şu an kapanmıyor; fark KONTROL'de görünüyor. Sorular cevaplanınca düzelir.

Her soruda iki olası cevap ve cevabın plana etkisi yazıyor. "Şu an kullanılan", cevap gelene kadar planda kullandığımız
değer.

### S1: Üstteki ilk sayı 57 mi, 52 mi?
- **Fotoğrafta yer:** Üst duvar, sol köşeden girintiye kadar; sayının ikinci rakamı kıvrık.
- **Seçenek A:** 57. **Etkisi:** üst duvarın sol parçası 57 cm.
- **Seçenek B:** 52. **Etkisi:** 5 cm kısa; girinti ve sağ köşe 5 cm sola kayar.
- **Şu an kullanılan:** 57 (A).

### S2: Üst duvardaki girinti ne?
- **Fotoğrafta yer:** Üst duvarın ortası; duvar odanın içine doğru küçük bir dikdörtgen çiziyor (17, 39, 56 yazıları).
- **Seçenek A:** Odanın içine çıkıntı (kolon, baca, tesisat şaftı): 17 derinlik, 39 genişlik. **Etkisi:** şu anki
  çizim.
- **Seçenek B:** Dışa doğru niş ya da pencere boşluğu. **Etkisi:** girinti ters yönde çizilir ya da pencere olur.
- **Şu an kullanılan:** A (odanın içine çıkıntı).

### S3: 56 neyi ölçüyor?
- **Fotoğrafta yer:** Üst girintinin sağ yanında, girintiye bir çizgiyle bağlı 56.
- **Seçenek A:** Başka bir ölçü (girintinin sağ derinliği 17, sol yanla aynı). **Etkisi:** şu anki çizim.
- **Seçenek B:** Girintinin sağ yanının derinliği 56. **Etkisi:** girintinin sağ yanı 39 cm daha uzun; üst duvarın sağ
  parçası (97) 39 cm aşağıda başlar.
- **Şu an kullanılan:** 17 (A; 56 kullanılmıyor).

### S4: Üst sağdaki sayı 97 mi, 98 mi?
- **Fotoğrafta yer:** Üst duvar, girintiden sağ köşeye.
- **Seçenek A:** 97. **Etkisi:** şu anki çizim.
- **Seçenek B:** 98. **Etkisi:** sağ duvar 1 cm sağa kayar.
- **Şu an kullanılan:** 97 (A).

### S5: Sağ duvarın üst parçası (yazılmamış)
- **Fotoğrafta yer:** Sağ duvar, sağ üst köşeden 24'lük kademeye kadar; sayı yazılmamış.
- **Not:** 196, 236'nın çizimdeki boyuna oranla kaba tahmin (kroki ölçeksiz). Okuma değil.
- **Seçenek A:** Mimar ölçüyü verir. **Etkisi:** sağ duvar ve eğik duvarın üst köşesi buna göre kurulur.
- **Seçenek B:** Ölçü alınmadı; başka bir yoldan (225 genişliği, köşegen) hesaplanır. **Etkisi:** S7 ve S8'e bağlı.
- **Şu an kullanılan:** 196 (çizimden tahmin).

### S6: Alt girintinin derinliği 5 mi, 55 mi? Girinti ne?
- **Fotoğrafta yer:** Alt duvar, 180'in sağında odanın içine doğru küçük dikdörtgen (36 genişlik); sol yanında "5"
  (kıvrık işaretli).
- **Seçenek A:** 5 cm derinlik (kolon ya da tesisat çıkıntısı). **Etkisi:** şu anki çizim.
- **Seçenek B:** 55 cm derinlik. **Etkisi:** girinti 50 cm daha derin; alt duvar aynı.
- **Şu an kullanılan:** 5 (A).

### S7: Eğik duvarın açısı (yazılmamış)
- **Fotoğrafta yer:** Sol duvar (429), eğik.
- **Not:** 9,8° fotoğraftaki çizginin eğiminden (kroki ölçeksiz). Okuma değil.
- **Seçenek A:** Mimar açıyı ya da bir köşegeni ölçtü. **Etkisi:** eğik duvar o açıda çizilir.
- **Seçenek B:** Açı 225 (S8) ve sağ duvar boylarından hesaplansın. **Etkisi:** program açıyı ölçülerden çıkarır.
- **Şu an kullanılan:** 9,8° (çizimden tahmin).

### S8: Üstteki kesikli çizgi ve 225
- **Fotoğrafta yer:** Odanın üst kısmında, soldan sağa kesikli çizgi; üstünde 225. Sol ucunda h2:217.
- **Seçenek A:** Tavan yüksekliğinin değiştiği sınır (h2 bölgesi) ve o hizada odanın iç genişliği 225. **Etkisi:**
  225 eğik duvarın açısını denetlemek için kullanılabilir; kesikli çizgi plana tavan çizgisi olarak eklenir.
- **Seçenek B:** Kiriş ya da başka bir yukarıdaki eleman. **Etkisi:** plana kesikli çizgi olarak çizilir, 225 kirişin
  boyu.
- **Şu an kullanılan:** not (planda çizilmiyor).

### S9: Alt sağda, kapının sağındaki duvar parçası
- **Fotoğrafta yer:** Sağ alt köşe; kapı kanadı ile sağ duvar arası, sayı yazılmamış.
- **Not:** 23, 115 içinde çizimdeki orana göre tahmin. Okuma değil.
- **Seçenek A:** Mimar ölçüyü verir. **Etkisi:** kapının yeri buna göre kayar.
- **Seçenek B:** Kapı köşeye bitişik (0). **Etkisi:** kapı sağ duvara dayanır.
- **Şu an kullanılan:** 23 (tahmin).

### S10: Alt sağdaki kapının genişliği
- **Fotoğrafta yer:** Sağ alt köşede yay ve kanat; genişlik yazılmamış.
- **Not:** 61, 115 içinde çizimdeki orana göre tahmin. Okuma değil.
- **Seçenek A:** Standart bir genişlik (80 / 90). **Etkisi:** kapı ve iki yanındaki parçalar değişir.
- **Seçenek B:** Mimar başka bir ölçü verir. **Etkisi:** aynı.
- **Şu an kullanılan:** 61 (tahmin).

### S11: Alt sağda, kapının solundaki duvar parçası
- **Fotoğrafta yer:** Kapı ile 115'in başındaki işaret arası; sayı yazılmamış.
- **Not:** 31 tahmin. Okuma değil.
- **Seçenek A:** Mimar ölçüyü verir. **Etkisi:** kapının yeri kayar.
- **Seçenek B:** 115 = kapı + iki yanı değil, başka bir aralık. **Etkisi:** S12 ile birlikte alt duvarın bölümü değişir.
- **Şu an kullanılan:** 31 (tahmin).

### S12: 65 ve 115 alt duvarda neyi ölçüyor?
- **Fotoğrafta yer:** Alt duvar, alt girintinin sağı: önce 65 (girintiye bağlı çizgi), sonra bir işaret ve 115.
- **Seçenek A:** 65 = girintiden işarete, 115 = işaretten sağ köşeye. **Etkisi:** şu anki çizim (alt duvarın sağı
  180).
- **Seçenek B:** Başka bir bölüm (ör. 115 yalnız kapının solu). **Etkisi:** alt duvarın boyu ve kapının yeri değişir.
- **Şu an kullanılan:** A.

### S13: Alt sağdaki kapı nereye açılıyor?
- **Fotoğrafta yer:** Sağ alt köşedeki yay ve kanat.
- **Seçenek A:** Alt duvarda, odanın içine açılan kapı. **Etkisi:** şu anki çizim.
- **Seçenek B:** Sağ duvarda ya da dışa açılan. **Etkisi:** kapı başka duvara taşınır ya da kanat ters çizilir.
- **Şu an kullanılan:** A.

### S14: Sağ duvardaki 24
- **Fotoğrafta yer:** Sağ duvarın ortası; duvar dışa doğru kademe yapıyor, yanında 24.
- **Seçenek A:** Kademe 24 cm (sağ alt kısım 24 cm daha geniş). **Etkisi:** şu anki çizim.
- **Seçenek B:** Başka bir şey (ör. duvar kalınlığı). **Etkisi:** kademe kalkar, sağ duvar düz olur.
- **Şu an kullanılan:** A.

### S15: h1:263 ve h2:217
- **Fotoğrafta yer:** Oda ortasında h1:263; sol üstte, kesikli çizginin ucunda h2:217.
- **Seçenek A:** Tavan yükseklikleri (kesikli çizginin üstü 217, geri kalanı 263). **Etkisi:** plana not; 3D'de
  kullanılır.
- **Seçenek B:** Başka yükseklikler (pencere, kiriş altı). **Etkisi:** not değişir.
- **Şu an kullanılan:** not (A).

### S16: "Sıcak su ?" ve "havalandırma ?" notları
- **Fotoğrafta yer:** Eğik duvarın solunda, soru işaretli iki yazı.
- **Seçenek A:** Bu duvarda tesisat var (sıcak su, havalandırma); plana sembol eklenmeli. **Etkisi:** tesisat
  sembolleri (sonraki faz).
- **Seçenek B:** Yalnız not; plana girmez. **Etkisi:** yok.
- **Şu an kullanılan:** not (B).

### S17: Duvar kalınlıkları
- **Fotoğrafta yer:** Bütün duvarlar tek çizgi; kalınlık yazılmamış.
- **Seçenek A:** 25 cm (şu anki varsayılan). **Etkisi:** dış yüzler 25 cm dışarıda.
- **Seçenek B:** Başka bir değer (hangi duvar kaç cm?). **Etkisi:** dış yüzler değişir.
- **Şu an kullanılan:** 25 (varsayimlar.DIS_DUVAR_KALINLIGI).

### S18: Üstü çizili 28
- **Fotoğrafta yer:** Sağda, 236'nın solunda, üstü karalanmış 28.
- **Seçenek A:** İptal edilmiş, yok sayılır. **Etkisi:** yok.
- **Seçenek B:** Geçerli bir ölçü (neyin?). **Etkisi:** ilgili duvar değişir.
- **Şu an kullanılan:** yok sayıldı (A).
