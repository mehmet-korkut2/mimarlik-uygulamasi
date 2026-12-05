# İnternet krokileri (i01–i09): notlar, doğru cevap taslağı, Florence karolu okuma, renk (2026-12-06)

Görseller `ornekler/internet/` (git'e girmez; kaynak bağlantıları `kaynaklar.txt`'de henüz "?"). **Yalnız okuma ve
sağlamlık testi** (CLAUDE.md 5.1): ayarlar ve ürün kodu bunlara göre değiştirilmedi; asıl kullanıcı Türk mimar.
Kod: `oku.py` (Florence, `.venv-deney`), `puanla.py` (model çağırmaz), `dogru_cevaplar.py`, `test_puanla.py`.

**Özet.** Toplamı tutan 5 krokide (121 sayı) Florence karolu okuma **%45** (03–07'de %44): dönük fotoğrafı (i04, 20/23)
4 açılı okuma çözüyor; düşük çözünürlük (i06, 344 px) uydurmaya yol açıyor (8/42). En tehlikeli hata **virgül kaybı**
("3,5m" → "35m", "529,5" → "5295"): birim çevrimiyle 10 kat yanlış ölçü olur, akla yatkınlık süzgeci gerekli.
Kalemle virgül eğik çizgi gibi okunuyor ("0,15" → "0/15") ve 03–07'nin ayrıştırıcısı "0,xx"i hiç almıyor: metrik
zincirdeki duvar kalınlıkları kayboluyor. i08'de **renk sayıları ayırmıyor** (kırmızının %1'i sayıda; sayılar oda
adlarıyla aynı mavi), ölçü çizgilerini ayırıyor. i05'teki 10 cm'lik gerçek çizim hatası kapanma / tolerans testi
için işaretlendi.

## 1. Kroki notları

| Kod | Oda | Birim | Ölçü stili | Çözünürlük | Toplamlar |
|---|---|---|---|---|---|
| i01 Ukrayna saha rölövesi | ~5 + koridor | **karışık**: çoğu cm (289, 529,5, 67,5), bir kısmı m (4,13; 3,86; 2,15; 6,05; 2,75); "висота 2,62" tavan | duvar boyunca sayı, tik yok; kareli kâğıt; birçok sayı **ters** (kâğıt döndürülerek yazılmış: "3,86", "113", "2,16") ve yan | 736×981, sayılar küçük ama okunur | denetlenemedi: zincir yok, parça ölçüleri ve köşegen yok; aynı çizginin iki yanında farklı birimli sayılar (4,13 / 529,5) |
| i02 kareli, karışık birim | ~6 | **karışık**: cm (280, 300, 400, 1100, 1000) ve m (3,5; "1,7"?); bazılarında "cm" yazılı ("300cm", "400cm") | dağınık, tek sayı duvar yanında; pencere sembolü üstünde sayı (350, 3,5); kareli | 736×945, soluk mavi kalem | **tutmuyor**: sol 280+300+400 = 980 ≠ 1100; alt 3,5+1,7?+3,5 ≠ 1000 |
| i03 duvar kalınlıklı 7×9 | 3 + banyo | m, virgüllü | **zincir + çift tik**, duvar kalınlıkları zincirde (0,15) | 736×981, iyi | üst/alt 7,00 ✓, sağ 9,00 ✓, **sol 8,80** (en alttaki 0,30 büyük olasılıkla 0,50 → 9,00) |
| i04 Portekizce, yan dönmüş | 5 + banyo | m, "3M" ("M" bitişik), "TOTAL" | ok uçlu çizgi + çift tik, iç ölçüler oklu; **fotoğraf 90° dönük** | 736×981, kurşun kalem, gölgeli | hepsi ✓ (7,5 / 7,5 / 9 / 7; iç 2+2 = 4) |
| i05 Fransızca 1310/1300 | 7 + koridor | cm | zincir + tik, kurşun kalem | 736×981, iyi | sol/sağ 1100 ✓; **üst 1310, alt 1300: 10 cm gerçek çizim hatası** (bölüm 5) |
| i06 Fransızca 750×910 | 3 + teras | cm | **iki sıra zincir + tik**, iç ölçülerde duvar kalınlığı (15, 10), kutu içinde "80" | **344×459, düşük**: insan 2,6× büyütünce okuyor, "90"/"30", "20"/"30" karışıyor | hepsi ✓ (750, 750, 910, 910; iç 750, 660, 250) |
| i07 Rusça, eğik köşeli | 8 | m, birimsiz (5; 3,5; 4,5) | **oda içinde çift oklu** (↔) iç ölçüler; köşeler pahlı (Faz 3); toplamlar dış ölçü (14,8; 16,8) | 736×1308, ekran görüntüsü, iyi | denetlenemedi: iç ölçü + duvar kalınlığı (5+3,5+5 = 13,5 ≠ 14,8; fark duvarlar olabilir) |
| i08 renkli, kırmızı ölçü | 6 + teras, garaj | m, "8,75m" (birim bitişik) | **ölçü çizgileri ve okları kırmızı, sayılar mavi**, duvarlar siyah; kırmızı taralı duvar parçaları; ölçüler oda içinde | 736×944, iyi | denetlenemedi: iç ölçüler, eksik (üst 8,75 parçaları 3+2+1,5+1,2 = 7,7) |
| i09 Fransızca kareli 7 m | 4 + banyo | m ("7 m", "1,5" birimsiz) | ok uçlu çizgi + çapraz tik, altlarında karalanmış yazı; kareli | **350×498, düşük**, ekran görüntüsü | ✓ (7 = 3,5+3,5; 8,5 = 3+1,5+4; sağ 2+5 yalnız salonun altına kadar) |

Gözlemler:
- **Birim karışıklığı tek krokide (i01, i02) gerçek:** aynı krokide cm ve m; "300cm" gibi birimi yazılı olanlar da var.
  Birimi olmayan "3,86" ile "529,5" yan yana: değerin büyüklüğü (≤ 10 → m) tek ipucu. Türk mimarın krokilerinde
  (01–07) hep cm vardı; bu bir **mimara sorulacak soru** (bölüm 6).
- **Zincir ölçüde duvar kalınlığı** (i03 "0,15", i06 "15") geometri için en zengin bilgi: kalınlık ayrıca sorulmaz.
- Toplam kontrolü yalnız zincir ölçüde (i03, i04, i05, i06, i09) mümkün; iç ölçülü krokilerde (i07, i08) duvar
  kalınlığı bilinmeden yapılamaz.

## 2. Doğru cevap taslağı

`dogru_cevaplar.py`: toplamları tutarlı ya da tek hatası bilinen 5 kroki, **121 sayı** (i03 32, i04 23, i05 15, i06 42,
i09 9). Emin olunmayan 4 sayı `emin=False` ("X de olabilir"): i03 sol en alt 0,30/0,50; i06 iç sıra sağ "15" (yarısı
çizgide) ve teras "20"/"30"; i09 "8,5" (kenarda kesik). Her sayının birimi, türü (ölçü / toplam / kalınlık / alan) ve
yazı yönü var. Çizenin onayı yok; liste fotoğraftan.

Biçim mimarın kendi krokileri için de kullanılacak: `ornekler/mimar_evi/dogru_cevaplar.py` (yerel, git'e girmez;
`BENIOKU.txt`), ölçüm v2'deki `analiz.py` için yalnız değerlerden oluşan `DOGRU` de aynı dosyada türetiliyor.

## 3. Florence karolu okuma

Ayar 03–07'nin aynısı (`RAPOR_03_07.md` bölüm 8–9): 640 px, %30 örtüşen karo × 0/90/180/270°, konumla kümeleme, yön
ağırlıklı oylama, uydurma dizi süzgeci; katsayılar değiştirilmedi. Ayrıştırıcı yeni (`puanla.ayristir`): "0,15"i
atmaz, sayıya bitişik birimi alır. Puan değerle (7,00 = 7), konumsuz. Süre: 9 kroki 27 dk (kroki başına 40–280 s).

| Kroki | Doğru | Aday (üst sınır) | Fazla | Not |
|---|---|---|---|---|
| i03 (m, zincir + kalınlık) | **10/32** | 19 | 39 | 14 kalınlığın ("0,15") 13'ü kaçtı; ölçü 5/13, toplam 3/4 |
| i04 (m, **90° dönük**) | **20/23** | 23 | 10 | en iyisi; birimli okuma 28 ("3m", "7,5m") |
| i05 (cm) | **11/15** | 13 | 16 | düz 6/7, yan 5/8 (sağdaki üç "400" ve üstteki "410" yok) |
| i06 (cm, **344×459**) | **8/42** | 18 | 29 | "350" uydurması (aşağıda) |
| i09 (m, **350×498**) | **6/9** | 8 | 6 | "3,5 m" → "35m" |
| **Toplam** | **55/121 (%45)** | 81 (%67) | 100 | 03–07'de aynı ayar %44 (65/147) |

Listesiz krokiler (seçilen değerlerden): **i02** iyi okunuyor (230, 350, 280, 280, 300, 150, 200, 1100, 430, 400, 1000,
3,5; "300cm"deki "cm" alınmıyor). **i07** çoğu doğru (14,8; 5; 3,5; 4,5; 5; 9) ama "4,5" → "45" de var. **i08** 40 seçimin
39'u birimli ("8,75m", "9,05m", "13,6", "2,7"). **i01** zayıf: "529,5" → "5295", "289" → "2289", ondalıklı metreler kısmen
(4,13; 3,86; 2,15; "6,05" → "6,03").

**Hata türleri:**

1. **Virgül kaybı → 10 kat hata (en tehlikeli):** "3,5m" → "35m" (i09), "529,5" → "5295" (i01), "4,5" → "45" (i07).
   Birim çevrilince "35m" = 3500 cm. Akla yatkınlık süzgeci şart: birimi "m" olan değer > 30 ya da cm değeri
   krokinin geri kalanından 10 kat büyükse "emin değil".
2. **Virgül eğik çizgi gibi okunuyor:** i03'te kalemle "0,15"in virgülü uzun; ham okumalar "0/15", "9/15", "3/15",
   "1/15", "5/15" (yalnız 5 tanesi "0,15"). Ayrıştırıcı "0/15"i 0 ve 15 diye böler; 14 kalınlığın 13'ü kaçtı.
   **03–07'nin ayrıştırıcısı** "0,15", "0,3", "0,8"i zaten hiç almıyor (tam kısmı 0 olan değer atılıyor): metrik
   zincir ölçüde duvar kalınlıklarının hepsi kaybolur.
3. **Birim:** sayıya bitişik "m"/"M" iyi okunuyor (i04 28, i08 39, i09 8 okuma). Birimsiz yazılan metreler
   ("1,5", "2", "5") krokinin baskın biriminden çıkarılmalı. "cm" yazısı (i02 "300cm") okunmadı. "8,75m" → 875 cm
   çevrimi okunan değer doğruysa sorunsuz; sorun 1. maddedeki virgül.
4. **Dönük fotoğraf (i04):** 4 açılı okuma sorunu çözüyor: kazanan okumaların açıları 270° 53, 180° 39, 0° 36,
   90° 28; doğru değerin hepsi aday listesinde (23/23). Kayıp 3 değer ("1,5", "2", "4,5") fazla okunan "3" ve "4"lerin
   arasında: aynı sayı farklı karolarda birleşmeyen kümelere bölünmüş (fazla 10'un 9'u "3"/"4" tekrarı).
5. **Düşük çözünürlükte uydurma (i06):** 158 ham okumanın **100'ünde "350"** geçiyor (180° 51, 270° 44); model aynı
   sayıyı tekrar ediyor ve süzgeç (tek okumada ≥ 3 tekrar) bunu yakalamıyor, çünkü tekrar okumalar arasında. Sonuç
   8/42. i09 (350×498) daha az etkilendi (6/9). En az ~700 px genişlik gerekli görünüyor; daha küçük fotoğrafta
   kullanıcıya "fotoğraf çok küçük" demek mantıklı.
6. **Yan yazı** cm krokide yine zayıf (i05 yan 5/8, i03 yan 4/17); 03–07'deki bulgunun aynısı.

## 4. i08: renkle ayırma

`renk_i08.py`: mürekkep pikselleri (yerel zeminden koyu) renk tonuna göre ayrıldı; Florence'ın sayı kutuları ve oda
adı kutuları içinde paylar:

| Bölge | Kırmızı | Mavi | Koyu / tonu belirsiz |
|---|---|---|---|
| Bütün mürekkep | %10,8 | %6,2 | %83,0 |
| Sayı kutuları (39) | **%0,8** | %15,6 | %83,5 |
| Oda adı kutuları (22) | %0 | %13,8 | %86,2 |

- **Kırmızı ölçü değil, ölçü çizgisi:** kırmızı mürekkebin yalnız **%1'i** sayı kutularında. Kırmızı = ölçü çizgileri,
  oklar, **kırmızı taralı duvar parçaları** ve kapı sembolleri. Sayılar mavi, **oda adlarıyla aynı renk**
  (sayı %15,6 mavi, oda adı %13,8): renk sayıyı oda adından ayırmıyor.
- **Ton çoğu pikselde belirsiz:** ince kalem çizgisi + JPEG sıkıştırması → mürekkebin %83'ünün doygunluğu düşük, rengi
  güvenle söylenemiyor. Renk kuralı ancak kalın/doygun kalemle (keçeli) işe yarar.
- **Yine de işe yarar bir şey var:** kırmızı maske ölçü **çizgilerini** ve **oklarını** veriyor; sayı–duvar bağlama
  için ölçü çizgisinin yönü ve uçları bu maskeden alınabilir (ayrı deney).
- Türk krokisi 07'de durum farklı: **sayılar kırmızı**, duvarlar mavi. Renk kuralının işe yaraması için mimara
  "sayıyı da ölçü rengiyle yazın" denmeli (görüşme 2, A-9 çizim kuralları).

**Sonuç:** i08'de renkle ayırma sayıları ayırmakta işe yaramıyor (%1); ölçü çizgisini bulmakta işe yarayabilir.

## 5. i05: gerçek çizim hatası (kapanma / tolerans testi)

Üst zincir 250+500+150+410 = **1310**, alt 350+650+300 = **1300**: aynı dış duvarın iki yüzü 10 cm farklı. Sol ve sağ
1100'de tutuyor. Okuma doğru olsa bile plan yatayda **10 cm kapanmaz**: `dogru_cevaplar.py`'de
`"cizim_hatasi": {"eksen": "yatay", "fark_cm": 10}`. Kullanım:
- Kapanma kontrolü bunu "kapanmıyor, yatay 10 cm" diye göstermeli (01–02'deki gibi, `tests/test_cizim_hatali.py`).
- Tolerans sorusu (görüşme 2, A-1): 10 cm 13 m'de %0,8; mimarın röleve toleransı bunu "yuvarlama" mı "hata" mı
  sayıyor? Eleme eşiği (bağlama-kapanma deneyi: çevrenin %5'i, en az 50 cm) bunu tolere eder; kapanma toleransı
  (`KAPANMA_TOLERANSI_CM = 1.0`) etmez. İki eşiğin anlamı farklı; i05 ikisini ayırmak için iyi bir test vakası.
- Geometri doğruluğu için kullanılmaz (çizenin niyeti bilinmiyor: 1310 mu doğru, 1300 mü).

## 6. Mimara sorulacaklar

- Aynı krokide cm ve m karışık yazılır mı (i01, i02)? Birim yazılmamışsa büyüklükten mi anlaşılır (≤ 10 → m)?
- Zincirde duvar kalınlığı yazılır mı (i03 "0,15", i06 "15")? Yazılırsa iç ölçü mü, aks mı?
