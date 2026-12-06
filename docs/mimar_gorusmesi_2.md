# Mimar görüşmesi 2: soru listesi

> **ZAMANLAMA:** Bu belge **ölçüm (olcum-v1) bittikten SONRA, ayrı bir günde** kullanılacak. İçinde 03–07 ölçüm
> krokilerinin ayrıntıları var. Mimar ya da iç mimar ölçümden önce görürse düzeltmeleri etkilenir.

Görüşmeyi yürüten için: Belgede görsel yok. Krokide hangi yer olduğu metinle tarif edildi; görüşmede krokinin kâğıdı ya
da fotoğrafı yanınızda olsun. Her soruda iki olası cevap ve cevabın plana etkisi var. Cevabı sorunun altına yazın.

Ayrıntılı soru listeleri: `deneyler/faz3_geometri/dogru_planlar/sorular_03.md` ve `sorular_04.md`. Bu belge onları ve
önceki görüşmeden açık kalanları tek yerde topluyor.

**Arka plan (2026-12-06):** İnternetten bulunan, başka ülkelerden ve başka kişilerin elinden çıkmış 5 krokide de
program sayıların ancak **%45**'ini okuyabildi (bizim 03–07'de %44; `deneyler/internet_krokileri/RAPOR.md`). Yani sorun
bizim krokilerin el yazısına özgü değil; elle yazılmış ölçüyü okumak genel olarak zor. Bu yüzden A-9'daki çizim
kuralları (ölçü çizgisi, ikinci renk, sayı duvarın yanında) programı iyileştirmenin en ucuz yolu.

---

## A. En önemli 10 soru (bütün planları etkiler)

### 1. Röleve toleransı ve kapanmayan fark
- **Neden önemli:** Karşılıklı duvar toplamları tutmadığında program bunu "kapanmıyor" diye işaretliyor. Şu an 1 cm'yi
  aşan her fark işaretleniyor. Sayı–duvar eşleştirmesinde de 50 cm'lik bir eşik var (01'de doğru eşleştirmeyi eledi).
- **Soru A:** Röleve alırken kabul ettiğiniz fark kaç cm? (ör. oda başına 2–3 cm; çevreye göre yüzde)
- **Soru B:** Fark tolerans içindeyse AutoCAD'de nereye dağıtırsınız? Seçenekler: en uzun duvara; ölçüsü yazılmamış
  duvara; eşit dağıtarak; olduğu gibi bırakıp işaretleyerek.
- **Plana etkisi:** Kapanma denetimi ve eşleştirme eşiği bu değere göre ayarlanır. Fark dağıtma kuralı DXF'teki
  köşeleri belirler.

### 2. Duvar kalınlığı yazılmamışsa
- **Neden önemli:** 03 ve 04'te hiçbir kalınlık yazmıyor. Şu an dış duvar 25 cm, iç duvar ve iki oda arası 10 cm
  çiziliyor. Daha önce "dış duvar değişiyor" demiştiniz.
- **Soru A:** Yazılmamışsa dış duvarı kaç cm çizelim? İç duvarı?
- **Soru B:** 04'teki taralı (çift çizgili) duvarlar, WC–koridor ve koridor–Oda 2 arasındakiler kaç cm? (04 S11,
  S13, S15; 03 S17)
- **Plana etkisi:** Bütün dış yüzler ve odaların birbirine göre yeri değişir.

### 3. Kutu içine yazılmış sayılar
- **Neden önemli:** 05'te 610, 674, 543; 06'da 244, 567, 543,5, 99, 267; 04'te 267 kutu içinde. Köşegense eğik ve
  çok odalı planlar ancak bunlarla kurulabilir.
- **Soru:** Kutu içindeki sayı nedir? Seçenekler: köşegen (iki köşe arası); tavan yüksekliği; başka bir şey.
- **Plana etkisi:** Köşegense program odayı üçgenlerle kurar. Yükseklikse yalnız not olur.

### 4. Eğik duvar nasıl ölçülüyor? (03)
- **Krokide yer:** 03, sol duvar (429) eğik. Açısı ve sağ duvarın üst parçası (sağ üst köşeden 24'lük kademeye
  kadar) yazılmamış. Üstte kesikli çizgi boyunca 225 var.
- **Soru A:** Eğik duvarın açısını ya da bir köşegeni ölçtünüz mü? Sağ duvarın üst parçası kaç cm?
- **Soru B:** 225, o hizada odanın iç genişliği mi? Öyleyse program açıyı 225'ten hesaplayabilir.
- **Plana etkisi:** Şu an açı (9,8°) ve sağ üst parça (196) çizimden kaba tahmin; 03 bu yüzden 106 cm kapanmıyor.
  (03 S5, S7, S8)

### 5. Kapı kuralı
- **Soru A:** Kapının yanına yazılan sayı net geçiş mi, kasa dahil mi?
- **Soru B:** Kapı genişliği yazılmamışsa standart (80 / 90) mı alalım? (03'teki alt sağ kapı: S10)
- **Soru C:** Kapının hangi yandan menteşelendiği ve nereye açıldığı krokide nasıl belli oluyor? Şu an program
  "içeri açılır, menteşe açıklığın başında" diyor.
- **Plana etkisi:** Kapı boşluğu, kanat ve yay.

### 6. Odaların birbirine göre yeri (04)
- **Krokide yer:** 04'te WC, koridor ve Oda 2 ayrı ölçülmüş; aralarındaki kayma yazılmamış. Program koridorun üst
  ucunu WC kapısı hizasına (82 cm aşağı) ve kapıları hizalı (Oda 2, 1,5 cm aşağı) kabul etti.
- **Soru:** Odaların birbirine göre yerini rölevede nasıl ölçersiniz (ortak bir köşeden, kapı hizasından, toplam
  ölçüden)? 04'te doğru mu kabul ettik? (04 S12, S14)
- **Plana etkisi:** Çok odalı planda odalar bu kurala göre yerleşir.

### 7. Kesikli çizgi ve h1 / h2 / H notları
- **Krokide yer:** 03'te kesikli çizgi, h1:263, h2:217. 04'te H=232 (WC), K.H=243 (Oda 2), H=248 (koridor).
- **Soru:** Kesikli çizgi tavan yüksekliğinin değiştiği yer mi, kiriş mi? h1/h2 ve K.H neyi gösteriyor?
- **Plana etkisi:** Kesikli çizgi plana çizilir ya da çizilmez; yükseklikler 3D için saklanır. (03 S8, S15)

### 8. Girintiler ve kolonlar
- **Krokide yer:** 03'te üst duvarda odanın içine doğru küçük dikdörtgen (17 / 39, yanında 56) ve alt duvarda (5? /
  36). 04'te Oda 2'nin sol üst köşesinde küçük kare ve "15".
- **Soru:** Bunlar kolon mu, baca/şaft mı, niş mi? Kolonsa dış duvar düz mü kalıyor?
- **Plana etkisi:** Şu an duvar girintiyi izliyor (dış duvar da kırılıyor). Kolonsa dış duvar düz kalır, kolon ayrı
  çizilir. (03 S2, S3, S6; 04 S10)

### 9. Çizim kuralları sahada uygulanabilir mi?
- **Neden önemli:** Programın en çok zorlandığı yerler bunlar: sayının hangi duvara ait olduğu ve sayının okunması.
- **Soru A:** Her ölçüde ölçü çizgisi ve iki ucunda işaret (tik ya da ok) çizilebilir mi?
- **Soru B:** Ölçü çizgileri **ve sayılar** duvarlardan farklı bir renkle yazılabilir mi (ör. duvar mavi; ölçü
  çizgisi, uç işaretleri ve sayı kırmızı)? Yalnız çizgiyi renkli yapmak yetmiyor: internet krokisi i08'de ölçü
  çizgileri kırmızı ama sayılar oda adlarıyla aynı renkteydi, renk sayıyı ayıramadı. İnce tükenmez yerine keçeli gibi
  koyu renkli kalem rengi daha iyi gösterir (ince çizgide renk fotoğrafta soluyor).
- **Soru C:** Sayıyı duvarın hemen yanına yazmak, uzağa yazıp eğri çizgiyle bağlamamak mümkün mü?
- **Soru D:** Bunlar sahada zor gelir mi, işi yavaşlatır mı? Hangisi kolay, hangisi zor?
- **Plana etkisi:** Kurallar uygulanırsa eşleştirme hatalarının büyük kısmı ortadan kalkar (hata analizinde
  ~%80). Ölçü çizgisini takip etmek Faz 3'ün aday yöntemi.

### 10. Birim ve duvar kalınlığının yazılışı
- **Neden önemli:** İnternet krokilerinde (i01, i02) aynı krokide hem cm hem metre vardı ("529,5" ile "3,86" yan
  yana); program birimi yanlış anlarsa ölçü 100 kat yanlış olur. Bazı krokilerde zincir ölçünün içinde duvar
  kalınlıkları da yazılıydı (i03 "0,15", i06 "15").
- **Soru A:** Aynı krokide cm ve m karışık yazılır mı? Birim yazılmamışsa sayının büyüklüğünden mi anlaşılır
  (ör. 10'dan küçük ve virgüllüyse metre)?
  - Hep cm → program birimsiz her sayıyı cm sayar; virgüllü küçük sayıyı "emin değil" diye sorar.
  - Karışık olabilir → program birimi krokinin genelinden ve büyüklükten çıkarır, karışık krokide sorar.
- **Soru B:** Zincir ölçüde duvar kalınlığı da yazılır mı? Yazılırsa iç ölçü mü (duvar yüzünden duvar yüzüne), aks
  mı?
  - Yazılır → kalınlık ayrıca sorulmaz (A-2'nin cevabı krokinin kendisinde olur).
  - Yazılmaz → A-2'deki varsayılan kalınlık kullanılır.

---

## B. Vakit kalırsa: krokiye özel sorular

Her satır: soru kodu (ayrıntı `sorular_03.md` / `sorular_04.md`'de), krokideki yer, iki seçenek. Cevabı satırın
sonuna yazın.

> **Görüşmeden önce yapılacak:** Ölçüm kayıtlarına bakılıp mimarın (ve iç mimarın) ölçümde zaten düzelttiği şüpheli
> sayılar bu listeden çıkarılacak. Betik: `deneyler/duzeltme_olcumu/belirsiz_sayilar.py`, yalnız ölçüm bittikten sonra
> çalıştırılır. Betik "çözüldü" diye önerdiklerini listeler; çıkarmadan önce gözle kontrol edin. Eşleme değer
> üzerinden, konumsuz yapılıyor; aynı sayı krokide başka yerde de geçiyorsa betik "çözüldü?" der.

### 03 (eğik duvarlı oda)
- **03-S1:** Üst sol sayı (sol köşeden girintiye). 57 mi, 52 mi? (Modeller okurken 52 diyor.)
- **03-S3:** Üst girintinin sağındaki 56. Başka bir ölçü mü, girintinin sağ derinliği mi?
- **03-S4:** Üst sağ sayı. 97 mi, 98 mi?
- **03-S6:** Alt girintinin solundaki "5". 5 mi, 55 mi?
- **03-S9, S11:** Alt sağ köşedeki kapının sağındaki ve solundaki duvar parçaları (yazılmamış). Kaç cm?
- **03-S12:** Alt duvardaki 65 ve 115. A: 65 girintiden işarete, 115 işaretten köşeye. B: başka bir bölüm.
- **03-S13:** Alt sağ kapı. A: alt duvarda, içeri açılır. B: sağ duvarda ya da dışa açılır.
- **03-S14:** Sağ duvardaki 24. A: dışa kademe. B: başka bir şey.
- **03-S16:** "Sıcak su ?" ve "havalandırma ?". A: tesisat sembolü olsun. B: yalnız not.
- **03-S18:** Sağdaki üstü çizili 28. A: iptal. B: geçerli bir ölçü.

### 04 (WC, koridor, Oda 2)
- **04-S1:** WC sağ alttaki karalanmış sayı (296'nın üstü). Okunamadı. Şu an 67,5 kullanılıyor; sol duvarla aynı
  toplam versin diye seçildi, okuma değil. Doğrusu kaç?
- **04-S2:** WC derinliği. Ortadaki 238 mi, kenar toplamı 236 mı?
- **04-S3:** WC genişliği üstte 175, altta 173. A: oda 2 cm çarpık. B: biri yazım hatası (hangisi?).
- **04-S4:** WC solundaki 88. A: pencere. B: kapı.
- **04-S5:** WC sağındaki 86,5 (koridora kapı). Net geçiş mi, kasa dahil mi?
- **04-S6:** Oda 2 sağındaki 144 ("V" işaretli). A: pencere. B: balkon kapısı.
- **04-S7:** Oda 2 kapısı 94 mü (koridor tarafında yazılı)?
- **04-S8:** Oda 2 sol alt, kapının altındaki parça (yazılmamış). Şu an 8, kapanmaya göre seçildi, okuma değil. Kaç cm?
- **04-S9:** Oda 2 ortasında kutu içindeki 267. A: oda derinliği. B: tavan yüksekliği.
- **04-S16:** Koridorun sağ duvarındaki 24. A: kapı altı parça + Oda 2 alt duvarı. B: kapı altı parçanın kendisi.
- **04-S17:** Koridorun iki ucu açık mı?
- **04-S18:** Koridor genişliği üstte 106, aşağıda 107. A: 1 cm daralıyor. B: yazım farkı.

### 03–07: şüpheli sayılar (okuma)
Krokide nasıl yazdığından emin olamadığımız sayılar. Her biri için doğru değeri yazın.
- **03:** "57" (52?) · "97" (98?) · "5" (55?, kapının solunda kıvrık işaretli) · h2 "217" (iki okuma modeli 212
  okuyor) · "24" (modeller 25 okuyor)
- **04:** WC sağ alttaki karalanmış sayı (675 / 67,5?)
- **05:** "94,5" (95,5 / 96,5?) · WC köşesindeki küçük "98" (90?) · önünde çizgi olan "60" (160?) · "73" (23?) ·
  H=269 (279?) · kapı yayı yanındaki karalanmış sayı (88?)
- **06:** "26,6" (26,10 / 26,5?) · üstü kısmen çizili "15" · "518" (ilk hane?) · "868" (898?) · üstünden geçilmiş
  "195" · H=259 (250 / 253?) · köşedeki "88" (48?) · "45" üstünde ayrı bir "2" ("45+2" mi, ne anlama geliyor?) ·
  duvar ucundaki küçük "24" ve altındaki "38"
- **07:** 112'nin yanındaki küçük "27" · "137" (133?) · "104" (107?) · "15" · "22,5" (12,5?) · mavi küçük
  "50,5" (not mu?) · "23" (25?) · sol kapıdaki "67" (63?) · "157" · sol alttaki kesikli çizgi yanındaki "107"

---

## C. Rica

1. **01 ve 02'nin düzeltilmiş ölçüleri:** 01–02'yi çizim hatalı bulmuştunuz (01: yatayda 40, dikeyde 53 cm; 02:
   yatayda 48, dikeyde 60 cm fark). Her duvarın doğru ölçüsünü (ya da hangi sayının yanlış olduğunu) sonradan yazıp
   gönderebilir misiniz? Programın doğru planı üretip üretmediğini ölçmek için "doğru hal" olarak kullanılacak;
   kapanma ve eşleştirme kuralları buna göre yeniden değerlendirilecek.
2. **04'ün AutoCAD çizimi (DWG):** Varsa paylaşır mısınız? Programın 04 çıktısını doğru cevapla karşılaştırmak için
   kullanacağız. (03 için de varsa çok yardımcı olur.)
3. **Kurallara uygun 2–3 yeni kroki:** A-9'daki çizim kurallarıyla (ölçü çizgisi + uç işaretleri, **ölçü
   çizgileri ve sayılar ikinci renkle**, sayı duvarın yanında). Mümkünse en az birinde birden fazla oda olsun.
   Programın yeni kurallarla ne kadar iyileştiğini bunlarla ölçeceğiz.
4. **Yeni krokilerin her biri için sayı listesi ya da AutoCAD karşılığı:** Krokide yazan bütün sayıların listesi
   (hangi duvarın yanında olduğu kısaca, ör. "salon üst duvar 420") ya da krokinin AutoCAD çizimi. Bu yeni
   krokiler düzeltme ekranındaki ikinci ölçümde (v2) kullanılacak. Ekranda düzeltilen listenin ne kadar doğru
   olduğunu ancak bununla ölçebiliriz; bu olmadan ölçüm yalnız süreyi ölçer. İlk ölçümde bu eksik kaldı: kimin
   ne kadar sürede bitirdiğini bildik ama bitirdiği listenin doğru olup olmadığını kesin bilemedik.

---

## D. Faz 3: krokilerdeki duvar, oda ve kapı soruları (önem sırasıyla)

Programın yeni yöntemi önce krokiden **sayılara bakmadan** duvarları, kapıları ve odaları buluyor. Bunu ölçmek
için her krokinin "doğru iskeleti" elle işaretlendi (`deneyler/faz3_prototip/dogru_iskelet/`, kontrol görselleri
`gorseller/`, depoya girmez). Aşağıdakiler işaretlerken emin olamadığımız yerler; kodlar görseldeki etiketler.
**Sıra: plana en çok etki edenler başta** (1: oda sayısı ve sınırları değişir; 2: duvar var mı / şekil; 3: kapı ve
pencerenin yeri ya da türü). i03–i05 internetten bulunan krokiler: sizin çiziminiz değil, yalnız "bu çizim
alışkanlığı ne anlama gelir" diye yorumunuzu soruyoruz. Cevap iskeleti değiştirirse sebebi rapora yazılır.

### D1. Oda sayısı ve sınırları (en önemli)
1. **07, bütün kroki:** Sauna ve WC dışında kaç oda var, sınırları nerede? Soldaki büyük alan, ortadaki kesikli
   çizgili alan (h2: 224) ve sağ üstteki büyük alan (h1: 260) ayrı odalar mı? (07 bu cevap gelene kadar başarı
   ölçütüne girmiyor; aşağıdaki D2 ve D3'teki 07 soruları da bu cevapla birlikte.)
2. **05, "6. Dolap":** Üstteki kapalı alan bir oda mı, gömme dolap mı?
3. **05, X1:** WC'nin sağı ile büyük odanın solu arasındaki iki paralel çizgi tek bir kalın duvar mı, iki ayrı duvar mı?
4. **06, Hol / Koridor:** Ortadaki "Koridor" ile sağdaki hol (149, kutu içi 99) aynı alan mı?
5. **06, P1:** Salonun içindeki uzun taralı dikey eleman (433 ile 518 arasında) ara duvar mı, tezgâh mı?
6. **06, küçük oda (sağ alt):** Adı ne (Banyo?), kapısı nerede (A4: üst duvarda mı, sağ alttaki yayın yanında mı)?
7. **04, K_UST:** Koridorun üst ucu nerede bitiyor: WC kapısının hizasında mı, Oda 2'nin üst duvarı hizasında mı?
   (Şu an WC kapısı hizası varsayılıyor.)
8. **04, W8:** Koridorun sağ alt duvarında (24 + 100) 1,00'lik kısımda duvar var mı? Çizgi çok soluk.
9. **06, Y1 ve Y2:** Salon ile koridor arası tamamen açık mı? Koridorun alt ucu açık mı, nerede bitiyor?
10. **i03, sağ taraf:** Sağ dış duvar 1,70 / 3,10 / 3,75 diye bölünmüş. Sağ üstteki lavabolu 1,70'lik kısım ayrı bir
    bölüm (mutfak?) mü, salonun parçası mı?
11. **i03, alt şerit:** Alt odanın altındaki 0,80'lik şerit ayrı bir alan mı (balkon, servis), alt odanın parçası mı?

### D2. Duvar var mı, şekil ne?
12. **05, F5 / F2 / H3:** Dolabın sağ altındaki basamak (40? 60 mı 160 mı?); dolabın sol üstündeki eğik köşe gerçek
    mi; sağdaki eğik kenar (balkon tarafı, 175?) duvar mı?
13. **06, K2 / K3:** Salonun ve Oda 1'in sol duvarındaki taralı bloklar kolon mu, pencere mi?
14. **06, S6 ve N4 / N5:** Salonun sağ altındaki kısa taralı duvar (11?) ve küçük odanın sağ altındaki kademe gerçek mi?
15. **i03, I4 / I5:** Banyonun sağında duvar çizgisi yok, yalnız kapı yayı var: kapı mı, açıklık mı? Alt odanın sağ
    duvarının alt kısmı çizilmemiş: açık mı?
16. **i05, TB ve Y_SAM:** Terasın alt kenarındaki üç ince çizgi basamak mı? Yemek odası koridora açık mı?
17. **07 (D1-1 ile birlikte):** Üst dış duvardaki basamaklar (T2–T10) pencere girintisi mi, duvar kalınlığı mı? Soldaki
    duvar çıkıntısı (S1–S3, 106), alttaki kalın blok (Bk, 45), ortadaki dikdörtgen bloklar (K1, K2: kolon mu, şaft
    mı?), WC'nin girişi (Wt, Wl2, Wlt) ve sol alanla orta alan arasındaki dikey çizgi (P1, 265) duvar mı?

### D3. Kapı ve pencerenin yeri ya da türü
18. **03, A1:** Alt sağdaki kapı yalnız yayla çizilmiş; kapının iki ucu nerede (yayın ayakları mı)?
19. **05, A1 / A2 / A3:** Dolap ile büyük oda arasındaki taralı iki parçanın arası kapı mı, açıklık mı (105,5?); WC kapısı
    84,5 mi; büyük odanın giriş kapısının genişliği (karalanmış, 88?)?
20. **06, A1 / A2:** Salonun üstündeki yay balkon kapısı mı (15)? Sol duvardaki V işareti (145) pencere mi?
21. **i04, D1–D3 ve P3:** İç duvarlardaki çift tik işaretleri kapı mı? Sağ duvardaki küçük dikdörtgen pencere mi?
22. **i03, A1 / A2 / A4–A6:** Üst odanın kapısı nerede (sağ duvarda mı, alt sağ köşede mi)? Alt oda ile alt şerit
    arasındaki pencere, alt dış duvardaki ve üst odanın solundaki pencereler doğru mu?
23. **i05, kapılar (K2, K4, K5, K8, K9, K10, CH3T):** Douche 1–3 ve Chambre 3 kapılarının yeri, salondan terasa çıkış
    (kıvrık çizgi), ön terastan mutfağa geçiş.
24. **07, A1 / A2 (D1-1 ile birlikte):** Saunanın ve WC'nin kapısı yayların gösterdiği yerde mi?

### D4. Varsayılan duvar kalınlıkları (Faz 3)
25. **Kalınlık yazılmamışsa:** Program şu an dış duvarı **25 cm**, iç duvarı (odalar arası dahil) **10 cm** varsayıyor
    ve planda "varsayım" diye işaretliyor (A-2 ile aynı konu, Faz 3 çizimi için). Bu değerler sizin rölevelerinizde
    uygun mu? Taralı / çift çizgili çizilen duvar ile tek çizgili duvar arasında kalınlık farkı varsaymalı mıyız?

### D5. 05 ve 06: hangi sayı hangi duvarın? (Faz 3 doğru ölçü taslağı)
26. **05 ve 06'nın ölçü bağlamaları:** Programın sonucunu ölçmek için her sayının hangi duvara ait olduğunu yorumla
    yazdık (`deneyler/faz3_prototip/dogru_olcu/sorular_olcu.md`: yazılmamış ya da şüpheli değerler ve notlu
    bağlamalar). Görüşmede 05 ve 06'nın fotoğrafı üzerinde birlikte bakmak: özellikle 05'te 216 / 200 / 226,5 /
    303 / 363 (iki duvar arası mesafe mi?) ve 235 ≠ 41,5 + 105,5 + 83; 06'da 435 ile 422 (aynı duvarın iki yüzü
    mü?), 483 ve 167.

