# Faz 3 prototip: fotoğraftan çok odalı DWG, iki aşama (Görev 1–8 raporu)

Tarih: 2026-12-06 · Dal `faz3-prototip` · Tasarım `docs/superpowers/specs/2026-12-06-faz3-prototip-design.md` · Plan ve
ilerleme kaydı (bütün kararlar, "Ruling" satırları) `docs/superpowers/plans/2026-12-06-faz3-prototip.md`.
**Görev 9 (saklı test) ÇALIŞTIRILMADI** (kullanıcı: raporu birlikte inceledikten sonra).

## Özet

- **Başarı ölçütü (önceden) hiçbir krokide tutmadı.** Kroki başına toplam düzeltme + soru 19–92 (07: 125); ≤ 20 yalnız
  01'de (19), ama 01'de boylar tutmuyor (çizim hatalı kroki, beklenen).
- **Aşama 1 zayıf:** başarı kümesinde duvar F1 ortalaması **0.252** (eşik 0,80), oda duyarlılığı **0.037**
  (eşik 0,70), 9 krokide < 0,5 → önceden yazılan kurala göre **B planı** (iskelet ekranda düzeltilir).
  Kural tabanlı yöntem defter çizgilerini, ölçü çizgilerini ve el çizgisinin kopukluklarını ayıramıyor.
- **Aşama 2 çözücü doğru:** doğru iskelet + doğru sayılarla 01'in kapanma farkı 66,3 cm (mimarın doğruladığı 40 / 53 ✓),
  02'nin 76,8 cm (48 / 60 ✓), 03 7/7, i04 14/14, i05 25/26 duvar ≤ 2 cm.
- **Ana risk (≤ 20 soru) gerçekleşti:** yalnız Aşama 2, doğru iskeletle bile kroki başına 6–29 soru soruyor (07: 49); en
  büyük pay **bağlama** soruları ("bu sayı hangi duvarın?") ve sayısı olmayan duvarların **boy** soruları.
- Ekranlı prototip çalışıyor (iskelet düzeltme → sorular → DWG); 03, 04, 01, i05 DWG'leri `output/faz3/`.

## 1. Aşama 1 (doğru iskelete göre; eşikler tasarım 7, önceden)

| Kroki | Duvar kesinlik / duyarlılık / F1 | Açıklık duyarlılığı | Oda kesinlik / duyarlılık | Ortak duvar |
|---|---|---|---|---|
| 01 | 0.50 / 0.25 / 0.33 | 0.00 | 0.00 / 0.00 | 0/0 |
| 02 | 0.25 / 0.17 / 0.20 | 0.00 | 0.00 / 0.00 | 0/0 |
| 03 | 0.27 / 0.50 / 0.35 | 0.00 | 0.00 / 0.00 | 0/0 |
| 04 | 0.22 / 0.20 / 0.21 | 0.00 | 0.00 / 0.00 | 0/2 |
| 05 | 0.30 / 0.35 / 0.32 | 0.00 | 0.00 / 0.00 | 0/3 |
| 06 | 0.22 / 0.23 / 0.23 | 0.00 | 0.00 / 0.00 | 0/5 |
| i03 | 0.00 / 0.00 / 0.00 | 0.00 | 0.00 / 0.00 | 0/8 |
| i04 | 0.24 / 0.61 / 0.35 | 0.00 | 0.50 / 0.33 | 4/10 |
| i05 | 0.28 / 0.27 / 0.27 | 0.00 | 0.00 / 0.00 | 0/21 |
| 07 | 0.24 / 0.37 / 0.29 | 0.00 | 1.00 / 0.33 | 0/8 |

- Duvar eşleşmesi: iki uç ortalama uzaklığı ≤ 3h ve açı ≤ 10°; oda: IoU ≥ 0,5. 07 başarı ölçütü dışı.
- **Sonuca bakılarak yapılan değişiklik:** 1 (soluk kâğıt çizgisi ayırma, 03'teki defter çizgileri için). Sonucu
  kötüleştirdi (duvar F1 0,28 → 0,14), geri alındı. Başka eşik değişmedi.
- Neden zayıf: (1) çizgili / noktalı defterde kâğıt çizgileri maskeye giriyor (renkten bağımsız maske); (2) el çizimi
  duvarlar kopuk ve eğri, Hough parçaları birleşmiyor; (3) düğümler birleşmeyince yüz (oda) oluşmuyor: oda neredeyse
  hiç bulunmuyor; (4) taralı duvarlarda tarama ve ölçü çizgisi kalın / ince ayrımını bozuyor.

## 2. Aşama 2, doğru iskelet + doğru bağlanmış yazılı sayılar (çözücü testi)

| Kroki | Kısıt / yazılı sayı | Ölçülen duvar | ≤ 2 cm | Ort. hata (cm) | Belirsiz | Açı sorusu | Oda kapanma (cm) |
|---|---|---|---|---|---|---|---|
| 01 | 10/10 | 8 | 0 | 11.6 | 0 | 1 | Oda 66.3 |
| 02 | 14/14 | 12 | 0 | 9.0 | 0 | 0 | Oda 76.8 |
| 03 | 11/16 | 7 | 7 | 0.0 | 2 | 1 | Oda 0.0 |
| 04 | 16/27 | 9 | 2 | 4.6 | 1 | 0 | WC 2.8, Oda 2 5.9, Koridor 5.9 |
| 05 | 24/36 | 10 | 2 | 8.3 | 0 | 1 | Dolap 9.2, WC 39.5, Oda 3 28.6 |
| 06 | 12/54 | 12 | 4 | 63.1 | 7 | 0 | Salon 24.3, Oda 1 35.6, Hol / Koridor 6.8, Küçük oda (Banyo?) 6.8 |
| i03 | 2/32 | 8 | 3 | 89.9 | 7 | 0 | Üst oda 0.0, Banyo 0.0, Alt oda 0.0, Alt şerit 0.0, Salon 0.0 |
| i04 | 16/23 | 14 | 14 | 0.0 | 0 | 0 | Quarto suite 0.0, Cozinha 0.0, Quarto (sol) 0.0, Quarto de banho 0.0, Quarto (sag) 0.0, Sala 0.0 |
| i05 | 15/15 | 26 | 25 | 0.4 | 7 | 0 | Terrasse avant 0.0, Chambre 1 0.0, Douche 1 0.0, Chambre 2 0.0, Douche 2 0.0, Cuisine 0.0, Couloir 0.0, Salle a manger 0.0, Salon 0.0, Chambre 3 0.0, Douche 3 0.0, Terrasse 0.0 |
| 07 | 8/10 | 9 | 7 | 64.5 | 26 | 2 | Sauna 0.0, WC 0.0, Diğer alan 503.9 |

- Çok odalı krokide "kapanma" = oda kısıtlarının en büyük artığı; tek odada röleve kapanma farkı (vektör).
- i03'te 32 sayının yalnız 2'si kısıt olabildi: zincir ölçüler (0,15 + 3,55 + 0,15 …) iskelet düğümleriyle hizalanmıyor
  (bilinen sınır). 06'da bağlamaların çoğu yorum (doğru ölçü taslağı, güven düşük).

## 3. Aşama 2, doğru iskelet + okuma v3'ün gerçek okumaları + kâhin

| Kroki | Okuma yeri | Soru (açı / bağlama / okuma / boy) | ≤ 2 cm önce → sonra | Ort. hata sonra (cm) | Kapanma denetlenemeyen oda | Süre (s) |
|---|---|---|---|---|---|---|
| 01 | 9 | 8 (1 / 3 / 2 / 2) | 3/8 → 4/8 | 31.4 | 1 | 5.7 |
| 02 | 12 | 6 (0 / 2 / 2 / 2) | 6/12 → 9/12 | 34.8 | 1 | 6.8 |
| 03 | 10 | 13 (1 / 3 / 1 / 8) | 2/7 → 7/7 | 0.0 | 1 | 2.6 |
| 04 | 19 | 19 (0 / 8 / 9 / 2) | 2/9 → 3/7 | 45.6 | 3 | 34.6 |
| 05 | 24 | 20 (1 / 11 / 6 / 2) | 4/10 → 7/10 | 45.4 | 3 | 67.2 |
| 06 | 30 | 29 (0 / 16 / 8 / 5) | 2/12 → 6/12 | 121.7 | 3 | 119.1 |
| i03 | 31 | 28 (0 / 23 / 0 / 5) | 1/8 → 5/7 | 97.9 | 5 | 51.3 |
| i04 | 4 | 9 (0 / 3 / 0 / 6) | 0/14 → 11/14 | 21.4 | 6 | 1.6 |
| i05 | 14 | 16 (0 / 4 / 5 / 7) | 14/26 → 21/26 | 15.0 | 12 | 18.1 |
| 07 | 30 | 49 (2 / 12 / 10 / 25) | 2/9 → 7/9 | 100.0 | 1 | 206.6 |

- Kâhin (inceleme düzeltmesinden sonra): okuma sorusuna krokide **yazılı** değeri, bağlama sorusuna doğru ölçüdeki hedefi
  verir; okuma yerinin değeri yazılı hiçbir sayıya uymuyorsa "ölçü değil" der (o sayı atılır).
- "Boy" soruları: hiçbir sayının belirlemediği çizgili duvar (yazılmamış ölçü ya da okunamamış sayı).

## 4. Uçtan uca (B planı) ve başarı ölçütü

| Kroki | İskelet düzeltmesi (B planı) | Aşama 2 sorusu | **Toplam** | ≤ 20? | Boy ≤ 2 cm | Başarı |
|---|---|---|---|---|---|---|
| 01 | 11 | 8 | **19** | evet | 4/8 | hayır |
| 02 | 18 | 6 | **24** | hayır | 9/12 | hayır |
| 03 | 28 | 13 | **41** | hayır | 7/7 | hayır |
| 04 | 26 | 19 | **45** | hayır | 3/7 | hayır |
| 05 | 31 | 20 | **51** | hayır | 7/10 | hayır |
| 06 | 35 | 29 | **64** | hayır | 6/12 | hayır |
| i03 | 20 | 28 | **48** | hayır | 5/7 | hayır |
| i04 | 47 | 9 | **56** | hayır | 11/14 | hayır |
| i05 | 76 | 16 | **92** | hayır | 21/26 | hayır |
| 07 | 76 | 49 | **125** | hayır | 7/9 | (ölçüt dışı) |

- İskelet düzeltmesi = Aşama 1'in fazla + eksik duvarları + fazla + eksik açıklıkları + her doğru oda için bir onay.
- 01 ve 02 çizim hatalı (mimar doğruladı): boyların hepsinin tutması zaten beklenmiyordu; kapanma farkı doğru gösteriliyor.

## 5. Bağımsız incelemeler

- **Görev 4 sonrası** (taze alt ajan): 5 hata + 6 ölçüm geçerliliği bulgusu; düzeltilenler ve ertelenenler plan
  dosyasının ilerleme kaydında. En önemlisi: kâhin okuma sorusunda yazılı değeri değil programın bağladığı duvarın doğru
  boyunu veriyordu (sonuçlar iyimserdi) → düzeltildi; tablolar düzeltmeden sonraki çalıştırma.
- **Görev 8 sonrası:** bölüm 7.

## 6. Kararlar ve onay bekleyenler

Onay bekleyen (kullanıcı onayı bekliyor diye işaretli, donduruldu): doğru ölçüler (`dogru_olcu/`, özellikle 05, 06
bağlamaları), eğik duvar listesi (`dogru_olcu/egik.py`), görüşme 2 D4 (kalınlık) ve D5 (05–06 bağlamaları).
Claude'un kararları (ayrıntı plan dosyasında "Ruling"): çözücü değişkeni düğüm konumu; parça sınırı = açıklık ucu +
çizgili duvar birleşimi; kalınlık kuralı (yazılı / çift → varsayım / tek → 0); 8–20° açı sorusu; B değerleri boy hatasına
girmez; Aşama 1 tek modül; B planı seçildi (eşiğe göre).
