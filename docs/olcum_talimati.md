# Düzeltme ekranı ölçüm talimatı (sürüm `olcum-v2`)

Ölçümü yürüten kişi için. **Amaç (v2):** mimar ve iç mimarın bir krokiyi **AutoCAD'e aktarılmaya hazır, tamamlanmış
bir sayı listesine** getirmesi için gereken düzeltme sayısını ve süreyi ölçmek; bitişteki listenin doğruluğunu da
(doğru / eksik / fazla) ölçmek. Ana başarı ölçütü: "kaç düzeltmede doğru plan" (CLAUDE.md bölüm 4).

v1 (`olcum-v1`, 2026-12-05) tamamlanmış plan ölçmedi; ekran eksik sayı ekleme ve son kontrol görevini açıkça
göstermiyordu (sözlü talimatta eklemek söylense de). v1'in ölçtüğü "programın sorularını cevaplama süresi"ydi:
`deneyler/duzeltme_olcumu/RAPOR_v1.md`. v2'de görev ekranın kendisinde üç aşama olarak görünür.

**Ölçüm `olcum-v2` etiketindeki kodla yapılır** (etiket pilottan sonra konur). **Ölçüm bitene kadar ekranda
davranış değişikliği yapılmaz** (değişirse kişilerin verisi karşılaştırılamaz).

## Ekranda iş: üç aşama

Ekranın üstündeki çubuk hangi aşamada olunduğunu gösterir.

1. **Programın soruları:** program emin olmadığı sayıları tek tek sorar (seç, yaz ya da "Burada sayı yok").
   Bütün sorular cevaplanmadan 2. aşamaya geçilemez; "Devam" düğmesi ancak o zaman görünür.
2. **Eksik sayılar:** okunan yerler soluk gösterilir (düğmeyle kapatılır); "Eksik sayı ekle" → fotoğrafta sayının
   yazdığı yere tıkla → yaz. Eksik kalmayana kadar.
3. **Son kontrol:** programın okuduğu değerler fotoğrafta işaretlerin yanında yazar (düğmeyle kapatılır); yeşiller
   dahil fotoğrafla karşılaştır, yanlışın üzerine tıklayıp düzelt; onay kutusu
   ("Eksik sayıları ekledim, yanlışları düzelttim, bu liste AutoCAD'e aktarılmaya hazır.") işaretlenmeden "Bitti"
   açılmaz. 03–07'de kapanma şartı yok.

Okunan bir sayı her aşamada üzerine tıklanıp düzeltilebilir. Isınma krokisinin (02) ilk açılışında üç aşamayı
anlatan kısa bir tanıtım çıkar (süreye girmez).

## Pilot (ölçümden önce, iki kişi)

1. **Pilot 1 — kullanıcı** (`pilot`: 02 ısınma + 04). Ekranın her aşaması, tanıtım, "Eksik sayı ekle", onaylı
   "Bitti", telefonda iki parmakla yakınlaştırma denenir. Sorun çıkarsa düzeltilir.
2. **Pilot 2 — projeyi bilmeyen biri** (`pilot2`: yalnız 02). **Hiç açıklama yapılmaz;** yalnız "Bu krokiyi
   gerçekten AutoCAD'e aktaracakmış gibi eksiksiz tamamlayın; acele yok." denir. Gözlenecek: tanıtımı okuyor mu,
   2. aşamada eksik sayı ekliyor mu, nerede takılıyor. Sonra:
   `PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/duzeltme_olcumu/analiz.py kayitlar --isinma`
   → pilot2 satırında doğruluk (02'nin 14 sayısından kaçı doğru, eksik, fazla) ve aşama süreleri.
3. **Pilot 3 — projeyi bilmeyen yeni biri** (`pilot3`: yalnız 02, açıklamasız; pilot2 gibi). Pilot 2'de ② ve
   ③ çalışmadı (kimse 15'i eklemedi, o5'teki "emin" 90'ı düzeltmedi; `deneyler/duzeltme_olcumu/PILOT_v2.md`);
   ekrana soldurma, değer etiketleri ve ipucu eklendi. Başarı: 02'de ②'de 15 eklenir **ve** ③'te o5 düzeltilir
   (14/14). Tarayıcıda önce bir kez Ctrl+Shift+R (eski önbellek).
4. Sorunsuzsa kod `olcum-v2` olarak etiketlenir. Pilot kayıtları ölçüme girmez (`olcume_girmez`).

## Ölçümden önce (bir kez)

1. Kodun ölçüm sürümünde olduğunu doğrula: `git describe --tags` → `olcum-v2`.
2. Açık kalmış eski sunucu varsa kapat (terminalinde Ctrl+C). Aynı anda iki sunucu çalışmamalı.
3. **v1 kayıtlarını arşivle:** `kayitlar/mimar/` ve `kayitlar/iç mimar/` → `kayitlar/_arsiv_v1/` (ve
   `~/MimarlikYedek/` içindekiler → `~/MimarlikYedek/_arsiv_v1/`). Arşivlenmezse ısınma 02 "bitti" sayılıp atlanır ve
   yedekler üzerine yazılır. v1 analizi arşivden: `analiz.py kayitlar/_arsiv_v1`.
4. Yeni krokiler (mimarın kurallara uygun krokileri) için okuma verisi `veri/ekran/` altında, kişi sırası
   `ayarlar/olcum.json`'da; okuma kaynağı yalnız A (karar 2026-12-05). **Her krokinin doğru cevap listesi**
   `deneyler/duzeltme_olcumu/dogru_cevaplar_v2.py` içinde (`DOGRU = {kod: [değerler]}`; mimardan, görüşme 2 C-4);
   yoksa doğruluk ölçülemez.
5. Bilgisayar şarjda; kapak kapatılmayacak; uyku: Ayarlar → Sistem → Güç → takılıyken uyku "Hiçbir zaman".

## Her oturumda

1. Sunucuyu başlat: `.venv/Scripts/python -m mimarlik.ekran` → konsolda uyarı olmamalı.
2. Tarayıcıyı **tam ekran (pencere büyütülmüş)** aç, **http://127.0.0.1:8000**'i **tek sekmede** aç.
   - **Tek sekme:** aynı anda ikinci sekme ya da pencere açılmayacak (özet dosyası yazımı kilitsiz).
   - **Pencere boyutu değiştirilmeyecek:** boyut değişince fotoğrafın yakınlığı sıfırlanıyor (ertelenmiş küçük iş).
3. Katılımcı kendi adını seçer. Önce ısınma krokisi 02 (ölçüme girmez; tanıtım burada çıkar), sonra sırayla ölçüm
   krokileri.
4. Katılımcıya söylenecek **tek şey:** "**Bu krokiyi gerçekten AutoCAD'e aktaracakmış gibi eksiksiz tamamlayın;
   acele yok.** Ara gerekirse sağ üstteki 'Ara ver'e basın." Gerisini ekran (tanıtım ve aşama çubuğu) anlatır;
   ölçülen şey ekranın kendi başına anlaşılması. Katılımcılar birbirinin ekranını görmesin.
5. Oturum bitince sunucuyu Ctrl+C ile kapat. Kayıtlar `kayitlar/<kişi>/` ve yedeği `~/MimarlikYedek/<kişi>/`.

## Bir şey ters giderse

- Tarayıcı kapandı / bilgisayar yeniden başladı: sunucuyu yeniden başlat, aynı adla gir; kaldığı aşamadan devam
  eder (aradaki süre "boşta" diye işaretlenir, analiz ayırır).
- "Sunucuya ulaşılamadı": sunucu kapanmış; yeniden başlat, son işlemi tekrar yap.
- Yanlış kişi seçildi ve işlem yapıldı: o kişinin `kayitlar/<kişi>/<kroki>*` dosyalarını not et, ölçümü yürütenle
  birlikte değerlendir (silmeden önce yedeği al).

## Ölçümden sonra

`PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/duzeltme_olcumu/analiz.py kayitlar` → kroki × kişi: düzeltme
sayısı, süre, **doğruluk** (doğru / eksik / fazla) ve **aşama başına süre** (① ② ③), onay. Süre ve düzeltme sayısı
yalnız doğrulukla birlikte okunur: doğruluğu düşük bir kroki "hızlı" sayılmaz. Sonuç CLAUDE.md'ye yazılır.
