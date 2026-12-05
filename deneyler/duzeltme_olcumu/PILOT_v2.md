# Ekran v2 pilotu (2026-12-06)

Dal `olcum-v2`. Pilot 1: kullanıcı (`pilot`: 02 + 04). Pilot 2: projeyi bilmeyen biri (`pilot2`: yalnız 02,
açıklamasız). Kayıtlar `kayitlar/` içinde (git'e girmez); bu dosya yalnız sayıları içerir.
Komut: `deneyler/duzeltme_olcumu/analiz.py kayitlar --isinma`.

## 1. Pilot 1 (kullanıcı)

Tanıtım anlaşılır, akış sorunsuz. Tek sorun: ilk açılışta tarayıcı önbellekteki eski CSS/JS'i kullandı, ekran bozuk
açıldı (fotoğraf ve aşama çubuğu yok; Ctrl+Shift+R ile düzeldi). Önlem: sayfa ve `/static/` yanıtlarına
`Cache-Control: no-cache` (değişmediyse 304; fotoğraflar hariç), testli (`9a0e5d6`).

## 2. 02'de herkes aynı listeye ulaştı: 12/14 doğru, 2 eksik, 1 fazla

v1 (mimar, iç mimar), pilot ve pilot2'nin 02 cevapları birebir aynı (9 cevap; sorular aynı sırayla). Fark
doğru cevap listesinden değil (fotoğrafla birebir uyuşuyor), ekranın iki aşamasından:

| Fark | Ne | Hangi aşamanın işi |
|---|---|---|
| eksik **15** | Fotoğrafta açıkça var (sol üst, 300'ün solunda, işaret çizgisiyle); program hiç okumamış, **kimse eklemedi** | ② eksik sayılar |
| eksik **40** + fazla **90** | Program o4 ile o5'i karıştırmış: o4'teki 90'ı 40 (soru), o5'teki 40'ı **90 ve "emin"** okumuş. Herkes o4'ü doğru düzeltti (40 → 90); **kimse o5'teki yeşil "90"un altında 40 yazdığını fark etmedi** | ③ son kontrol |
| 162 → 102 | Herkes doğru düzeltti | — |

pilot2: sayfa iki kez açıldı (`acilislar: 2`); ilk açılışla ilk cevap arasında 6,5 dk "boşta" (ne olduğu kullanıcıdan
bekleniyor). Asıl iş 36 s: 9 soru 19 s'de, **② 2,4 s, ③ 1,8 s**; hiç ekleme yok, onay kutusu iki saniyede.
Pilot 1'de de ② 0,0–0,1 dk, ekleme yok.

## 3. Bulgu: kullanıcılar onayı hızlı veriyor ve "emin" etikete güveniyor

- Aşamaların görünür olması yetmedi: ② ve ③'e girildi ama iş yapılmadı; onay kutusu ("eksik sayıları ekledim,
  yanlışları düzelttim") okunup karar verilecek kadar bekletilmeden işaretlendi.
- Programın "emin" (yeşil, ✓) gösterdiği değer kontrol edilmiyor. **o5'te "emin" gösterilen 90 aslında 40**; dört
  kişiden hiçbiri düzeltmedi. v1'de de iki koşulda "emin yer düzeltmesi" 0'dı, oysa simülasyonda B'de 13–16 emin
  yanlış bekleniyordu (`deneyler/konum_florence/RAPOR_03_07.md` bölüm 13–14).
- **Ekran düzeltmesi tek başına yetmeyebilir; "emin" etiketin güvenilirliği ayrıca ele alınmalı.** Yeşil ✓
  kullanıcıya "kontrol etme" diyor; program yanılıyorsa hata doğrudan AutoCAD'e gider. Yapılabilecekler (karar
  kullanıcıda, ayrı iş): (1) 03–07 doğru cevap listesiyle "emin" kesinliğini ölçmek (emin denen değerlerin kaçı
  doğru); (2) kesinlik düşükse emin eşiğini yükseltmek ya da yeşili "okundu, kontrol edin" diye yumuşatmak;
  (3) ③'te emin değerleri tek tek onaylatmak (d seçeneği; şimdilik yok, kroki başına 15–50 tıklama ekler).

## 4. Pilot sonrası ekran düzeltmeleri (pilot3'ten önce)

- **(a) Okunanları soldur:** 2. aşamada programın okuduğu yerler yarı saydam beyazla örtülür (kapı soruları hariç);
  okunmayan yazı öne çıkar (02'de "15"). Şeritteki "Okunanları soldur" düğmesiyle kapatılır, orijinal fotoğraf
  görülür. 2. aşamada varsayılan açık.
- **(b) İpucu:** tanıtıma genel cümle "Program çoğu krokide bazı sayıları okuyamaz; 2. aşamada bunları bulup
  ekleyin." (ipucu olmayan krokide "eksik yok" sanılmasın); 02'ye özel alıştırma: "Bu krokide program en az bir
  sayıyı okumadı. Bulup ekleyin." (yalnız ısınmada; doğru cevabı bildiğimiz için doğru).
- **(c) Değer etiketleri:** programın okuduğu değer işaretin yanında, kutunun dışında; etiketler birbirinin ve
  işaretlerin üstüne binmez, yer yoksa gizlenir, yakınlaştırınca görünür. "Değerleri göster" düğmesiyle açılıp
  kapanır; 3. aşamada varsayılan açık. 02'de o5'in yanında "90" yazar, altında "40" görünür.
- (d) son kontrolde emin değerleri tek tek sormak: şimdilik yok.

## 5. Pilot3 (projeyi bilmeyen yeni biri, yalnız 02, açıklamasız)

pilot2 15'in yerini artık biliyor; tekrar kullanılamaz. Başarı ölçütü (önceden konmuş): ②'de en az bir ekleme
(15) **ve** ③'te o5 düzeltmesi (90 → 40), yani 02'de 14/14. Biri olmazsa o aşama için ek önlem tartışılır
(ör. d). Olursa `olcum-v2` etiketi ve main birleştirmesi.
