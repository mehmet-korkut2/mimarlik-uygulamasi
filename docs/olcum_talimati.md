# Düzeltme ekranı ölçüm talimatı (sürüm `olcum-v1`)

Ölçümü yürüten kişi için. Amaç: mimar ve iç mimarın 03–07'yi düzeltirken yaptığı her düzeltmenin türünü ve süresini
kaydetmek; A/B (okuma kaynağı) ve sor/gizle kararı bu kayıtlarla verilecek
(tasarım: `docs/superpowers/specs/2026-11-28-duzeltme-ekrani-design.md`).

**Ölçüm `olcum-v1` etiketindeki kodla yapılır. Ölçüm bitene kadar ekranda davranış değişikliği yapılmaz**
(değişirse iki kişinin verisi karşılaştırılamaz).

## Ölçümden önce (bir kez)

1. Kodun ölçüm sürümünde olduğunu doğrula: `git describe --tags` → `olcum-v1` (sonrasında commit varsa
   davranış değişmediğinden emin ol).
2. Açık kalmış eski sunucu varsa kapat (terminalinde Ctrl+C). Aynı anda iki sunucu çalışmamalı.
3. `kayitlar/` içinde `mimar/` ve `iç mimar/` klasörü olmamalı (deneme kayıtları ölçüme karışır). `pilot/` kalabilir.
4. Bilgisayar şarjda; kapak kapatılmayacak; uyku: Ayarlar → Sistem → Güç → takılıyken uyku "Hiçbir zaman"
   (ya da oturum boyunca açık bırak).

## Her oturumda

1. Sunucuyu başlat: `.venv/Scripts/python -m mimarlik.ekran` → konsolda uyarı olmamalı.
2. Tarayıcıyı **tam ekran (pencere büyütülmüş)** aç, **http://127.0.0.1:8000**'i **tek sekmede** aç.
   - **Tek sekme:** aynı anda ikinci sekme ya da pencere açılmayacak (özet dosyası yazımı kilitsiz; iki sekme
     birbirinin kaydını ezebilir).
   - **Pencere boyutu değiştirilmeyecek:** boyut değişince fotoğrafın yakınlığı sıfırlanıyor (ertelenmiş küçük
     iş); oturum başında pencereyi büyüt, sonra dokunma.
3. Katılımcı kendi adını seçer ("mimar" ya da "iç mimar"). Önce ısınma krokisi 02 (ölçüme girmez), sonra sırayla
   beş kroki. Kişi başına tahminen 30–60 dk.
4. Katılımcıya söylenecek:
   - "Turuncu yerlerde hangi sayının yazdığını seçin ya da yazın; sayı yoksa 'Burada sayı yok'."
   - "Yeşil sayılar yanlışsa üzerine tıklayıp düzeltin."
   - "**Okunmamış (çerçevesiz) sayıları fotoğrafta yerine tıklayıp ekleyin.**" (Gizle tahmini ekleme süresine
     dayanıyor; pilotta hiç ekleme yoktu.)
   - "Ara gerekirse sağ üstteki 'Ara ver'e basın. Krokiyi bitirince 'Bitti'."
   - **Söylenmeyecek:** iki okuma kaynağı (A/B) olduğu (kullanıcı kararı). Katılımcılar birbirinin ekranını
     görmesin.
5. Oturum bitince sunucuyu Ctrl+C ile kapat. Kayıtlar `kayitlar/<kişi>/` ve yedeği `~/MimarlikYedek/<kişi>/`.

## Bir şey ters giderse

- Tarayıcı kapandı / bilgisayar yeniden başladı: sunucuyu yeniden başlat, aynı adla gir; kaldığı yerden devam eder
  (aradaki süre "boşta" diye işaretlenir, analiz ayırır).
- "Sunucuya ulaşılamadı": sunucu kapanmış; yeniden başlat, son cevabı tekrar ver.
- Yanlış kişi seçildi ve işlem yapıldı: o kişinin `kayitlar/<kişi>/<kroki>*` dosyalarını not et, ölçümü yürütenle
  birlikte değerlendir (silmeden önce yedeği al).

## Ölçümden sonra

`PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/duzeltme_olcumu/analiz.py kayitlar` → kroki × kaynak × kişi
düzeltme sayısı ve süreleri, A/B toplamları, sor/gizle (gizle = TAHMİN). Sonuç CLAUDE.md'ye yazılır; A/B ve sor/gizle
kararı bununla verilir.
