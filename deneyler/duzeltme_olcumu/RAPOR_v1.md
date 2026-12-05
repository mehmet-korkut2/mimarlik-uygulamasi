# Ölçüm v1 — sonuçlar (2026-12-05)

Ekran sürümü: `olcum-v1` etiketi. Katılımcılar: mimar ve iç mimar, **ayrı ayrı** çalıştı. Isınma 02 (canlı),
ölçüm 03–07, çapraz düzen (`ayarlar/olcum.json`: mimar 03, 05, 07 = A, 04, 06 = B; iç mimar tersi).
Komutlar: `deneyler/duzeltme_olcumu/analiz.py kayitlar`, `belirsiz_sayilar.py` (dal `faz3-geometri`).
Kayıtlar `kayitlar/` içinde (git'e girmez); bu rapor yalnız sayıları içerir.

## 1. Bu ölçüm neyi ölçtü

**Ölçüm v1 tamamlanmış planı ölçmedi.** Ölçtüğü şey **"programın sorularını cevaplama süresi"**.

Katılımcılar eksik sayı eklemedi ve okunan sayıları son kez kontrol etmedi, çünkü ekranda böyle bir görev
olduğu açıkça görünmüyordu: sorular bitince küçük bir notta tek cümle vardı, "Bitti" düğmesi baştan beri
başlıktaydı. İşin yalnız programın sorularını cevaplamak olduğunu sandılar. **Bu bir ekran tasarımı sorunu,
katılımcı hatası değil.** Ana başarı ölçütü "kaç düzeltmede doğru plan" (CLAUDE.md bölüm 4) bu yüzden bu
ölçümle ölçülemedi; ölçüm v2 bunun için (bölüm 5).

## 2. Programın sorularını cevaplama süresi

| Kroki | Kaynak | Kişi | Düzeltme | Etkin süre |
|---|---|---|---|---|
| 03 | A | mimar | 2 | 0,2 dk |
| 03 | B | iç mimar | 2 | 0,3 dk |
| 04 | A | iç mimar | 17 | 1,0 dk |
| 04 | B | mimar | 16 | 0,9 dk |
| 05 | A | mimar | 23 | 2,5 dk |
| 05 | B | iç mimar | 16 | 1,3 dk |
| 06 | A | iç mimar | 28 | 2,9 dk |
| 06 | B | mimar | 38 | 3,4 dk |
| 07 | A | mimar | 22 | 1,9 dk |
| 07 | B | iç mimar | 17 | 1,2 dk |
| **Toplam** | **A** | | **92** | **8,4 dk** |
| **Toplam** | **B** | | **89** | **7,0 dk** |

Programın "emin" dediği yerlerde düzeltme: iki koşulda da 0 (kimse emin yerleri kontrol etmedi).
Tür başına ortalama süre: onay 2,8 s, aday seçimi 3,0 s, sayı yok 3,9 s, yazma 4,7 s, ekleme 8,1 s.
Referans: mimar bir krokiyi AutoCAD'e elle ~1 saatte aktarıyor (B-14); bu süreler onunla karşılaştırılamaz,
çünkü ortada tamamlanmış plan yok.

## 3. Bitişteki listeler doğru plan değil

"Bitti"de kaydedilen son sayı listeleri doğru cevap listesiyle (`deneyler/konum_florence/dogru_cevaplar_03_07.py`,
"?" olanlar hariç) değer bazında karşılaştırıldı:

| Kişi | Kroki | Kaynak | Doğru listede | Son listede | Doğru | Eksik | Fazla / yanlış |
|---|---|---|---|---|---|---|---|
| mimar | 03 | A | 16 | 14 | 8 | 8 | 6 |
| mimar | 04 | B | 26 | 24 | 19 | 7 | 5 |
| mimar | 05 | A | 35 | 34 | 28 | 7 | 6 |
| mimar | 06 | B | 54 | 53 | 36 | 18 | 17 |
| mimar | 07 | A | 44 | 36 | 28 | 16 | 8 |
| iç mimar | 03 | B | 16 | 14 | 8 | 8 | 6 |
| iç mimar | 04 | A | 26 | 25 | 21 | 5 | 4 |
| iç mimar | 05 | B | 35 | 31 | 25 | 10 | 6 |
| iç mimar | 06 | A | 54 | 40 | 27 | 27 | 13 |
| iç mimar | 07 | B | 44 | 35 | 27 | 17 | 8 |
| **A toplam** | | | **175** | | **112 (%64)** | **63** | **37** |
| **B toplam** | | | **175** | | **115 (%66)** | **60** | **42** |

Sınırlar: doğru cevap listesi fotoğraftan çıkarıldı, **mimar onaylı değil** (bir kısmı listenin kendi hatası
olabilir); eşleme konumsuz, yalnız değere göre (aynı değer başka yerde doğru sayılabilir). Örnek açık hatalar:
03'te "39 56" birleşik okunuş ve "1126" son listede kaldı.

## 4. Kararlar (kullanıcı, 2026-12-05)

1. **Okuma: A (Florence-2) seçildi.** B (Florence + Qwen kesit) için: **fark görülmedi** (düzeltme 92 / 89,
   süre 8,4 / 7,0 dk, doğruluk %64 / %66; 5 kroki × 2 kişi, tamamlanmış plan yok). B kroki başına ~13 dk ek
   hesap istiyor; ölçülebilir kazanç göstermedi. Bu "B işe yaramıyor" değil, "bu ölçümde fark görülmedi".
2. **Şüpheli yerler: "sor" varsayılan.** "Gizle" ölçülmedi (`analiz.py`'deki gizle süreleri tahmin).
3. **Şüpheli sayılar** (`belirsiz_sayilar.py`): görüşme 2 listesindeki 30 sayının 8'i "çözüldü" (iki kişi
   aynı seçeneği yazdı; listeden gözle kontrol edilerek çıkarılabilir), 1'i "çözüldü?" (07'de 67 → 63; 63
   krokide başka yerde de var, gözle bakılacak), 21'i belirsiz (kimse ya da yalnız bir kişi yazdı, ya da
   farklı değerler); belirsizler görüşmede kalıyor.

## 5. Ölçüm v2 (planlandı)

Ekran işi üç açık aşamaya bölünecek: (1) programın soruları, (2) eksik sayılar, (3) son kontrol; aşama
ekranın üstünde görünür. "Bitti" yalnız "Eksik sayıları ekledim, yanlışları düzelttim, bu liste AutoCAD'e
aktarılmaya hazır." onayıyla. 02 ısınmada kısa tanıtım. `analiz.py`'ye doğruluk sütunu ve aşama başına süre.
Ölçüm v2 mimarın yeni, kurallara uygun krokileriyle; doğruluğu ölçmek için her krokinin sayı listesi ya da
AutoCAD karşılığı istenecek. Etiket `olcum-v2`, pilottan sonra.
