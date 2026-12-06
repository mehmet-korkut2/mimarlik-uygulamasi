# Okuma modelleri: GLM-OCR ve PaddleOCR-VL-1.6, Florence ile (2026-12-06)

Dal `okuma-modelleri`; ürün koduna dokunulmadı. **Bütün okuma bu bilgisayarda**; kroki fotoğrafları hiçbir dış
servise gönderilmedi (yalnız model ağırlıkları Hugging Face'ten indirildi). Kod: `modeller.py`, `karsilastir.py`
(çalıştırma), `puanla.py` (puan), `ince_ayar_sayim.py`, `kesit_tanima.py` (bölüm 2b), testler `test_karsilastir.py`, `test_kesit_tanima.py`.

## 1. Kurulum: ekran kartı yetiyor mu?

Ekran kartı **GTX 1650, 4 GB**, Turing (bf16 yok, flash-attention yok). İki model de ~0,9B parametre:

| Model | Kaynak | Bellek (fp16) | Sentetik görselde (640×480, 4 yazı) | Konum |
|---|---|---|---|---|
| GLM-OCR | `zai-org/GLM-OCR`, transformers 5.24 (`AutoModelForMultimodalLM`), "Text Recognition:" | 2,1 GB | 7,4 s, 4/4 ("0,15", "3,5m" dahil; "H=275"i LaTeX `$H=275$`) | **vermez** |
| PaddleOCR-VL-1.6 | `PaddlePaddle/PaddleOCR-VL-1.6`, transformers (`AutoModelForImageTextToText`), "Spotting:" | 1,7 GB | "OCR:" 23,5 s, "Spotting:" 39,1 s, 4/4 | **verir**: her yazıya 0–1000 ölçekli dört köşe (`<\|LOC_n\|>`) |

- İkisi de fp16'da çalışıyor (kartlarda bf16 öneriliyor; bu kartta yok). İkisi birlikte belleğe sığmıyor: sırayla.
- PaddleOCR'nin kendi boru hattı (`paddleocr` + `paddlepaddle-gpu`) kurulmadı: ortamdaki paddle CPU sürümü; model
  transformers ile çalıştırıldı (kartın "yalnız öğe düzeyi tanıma ve spotting" dediği yol).
- Disk: iki model ~4 GB; C:'de 28 GB boştu.

## 2. Karşılaştırma

**Yarıda durduruldu (2026-12-06 11:45):** Paddle karolu okuma bu kartta çağrı başına ~4,6 dk sürdü (03: 60 çağrı,
276 dk); 14 krokinin tamamı ~1 gün sürecekti. Paddle karo yalnız 03 için var. Bütün modeller ekran kartında (fp16).

| Model | Düzen | 03–07 doğru /147 | fazla | İnternet doğru /121 | fazla | Süre (03–07 / internet, kroki başına) |
|---|---|---|---|---|---|---|
| Florence | tam | 18 (%12) | 289 | 61 (%50) | 62 | 34 s / 18 s |
| GLM-OCR | tam | **65 (%44)** | 252 | 53 (%44) | 44 | 64 s / 16 s |
| Paddle | tam | 32 (%22) | 514 | 47 (%39) | 69 | **39 dk** / 9,6 dk (03–07'nin 4'ü 1024 sınırında kesik, tekrar döngüsü) |
| Florence | karo, kümeli | 61 (%41) | 118 | 55 (%45) | 100 | 6,8 dk / 1,4 dk |
| Florence | karo, konumsuz | 98 (%67) | 1138 | 82 (%68) | 353 | aynı |
| GLM-OCR | karo, konumsuz | **127 (%86)** | 939 | 85 (%70) | 633 | 7,0 dk / 2,9 dk |
| Paddle | karo | yalnız 03 | | | | 276 dk (tek kroki) |

- **Konumsuz birleşim cömert:** her karo × açı okumasının en çoğu alınıyor; yüzlerce fazla sayıyla gelir. Ürün ölçüsü
  değil, "model bu sayıyı bir yerde okuyabiliyor mu" ölçüsü. Kümeli (ürüne yakın) puan yalnız kutu veren modellerde.
- **GLM-OCR tam görselde Florence'ın ~3,6 katı** (03–07: 65 / 18), fazla daha az; internette Florence biraz önde.
  Konum vermediği için ürüne doğrudan girmez; yeri bilinen bir kesitte tanıyıcı olarak aday.
- Virgül kaybı: Paddle tam internette 18, Florence karo 14–17, GLM 0–6. Eğik çizgi ("0/15") yalnız Florence'ta sık
  (03–07 karo 331 okuma, 2'si kurtarılabilir).
- Paddle bu kartta pratik değil: tam görselde kroki başına 39 dk, karoda çağrı başına ~4,6 dk.

## 2b. Kesit tanıma testi: "Florence yeri bulsun, GLM-OCR kesiti okusun"

Karşılaştırma bir günü aşacağı için durduruldu; yerine küçültülmüş test (`kesit_tanima.py`, kurallar betiğin başında,
çalıştırmadan önce yazıldı). **Yer:** 02–07'de yeri (düzeltme ekranı kayıtlarındaki kutu) ve değeri (doğru cevap
listesi) doğrulanmış **120 sayı**: güçlü 52, orta 29 (ikisi "insan doğruladı" = 81), zayıf 39 (programın emin okuması,
kimse dokunmadı, değer listede). **Kesit:** kutu merkezli 3 × kutu, en az 192 px. **Tek açı:** ekran verisindeki yön
(103 yer), yoksa Florence karo okumasının açısı (11), yoksa kutu biçimi (6). Yer başına 1 çağrı, sınır 40 belirteç,
tekrar cezası 1,3. Hepsi ekran kartında. **Paddle kuralı** (ilk 5 kesit > 15 s/çağrı → ele) tetiklenmedi: kısa sınır ve
tekrar cezasıyla kesit başına 3,5 s.

"Florence tek başına" = **ürünün bugünkü okuması**: ekrandaki A (Florence karolu) okumasının o yerdeki değeri (02: canlı
akış). "Doğru" = kesitten okunan sayılardan biri doğru değer (kesitte komşu sayılar da görünebilir); "tek" = okunan tek
sayı ve doğru.

| | Florence tek başına (ürün) | Florence kesit | **GLM-OCR kesit** | Paddle kesit |
|---|---|---|---|---|
| **120 yer: doğru** | 64 (%53) | 34 (%28) | **84 (%70)** | 52 (%43) |
| — tek sayı ve doğru | | 16 | 39 | 38 |
| — boş (sayı yok) | | 12 | 5 | 25 |
| **İnsan doğruladı (81): doğru** | 25 (%31) | 20 (%25) | **52 (%64)** | 33 (%41) |
| Zayıf (39): doğru | 39 (tanım gereği) | 14 | 32 | 19 |
| Florence yanlış/yok → model doğru | | 11 | **31** | 22 |
| Florence doğru → model yanlış | | 41 | 11 | 34 |
| Kesit başına süre | | 5,3 s | **1,3 s** | 3,5 s |

> **Sonuç iyimser:** listede olup hiçbir kayıtta kutusu olmayan **69 sayı** (02–07'deki 189 sayının %37'si) teste
> girmedi. Bunlar programın hiç bulamadığı ve kimsenin eklemediği sayılar; büyük olasılıkla en zorları. Bu test yalnız
> "yer bilinirse okunuyor mu" sorusunu cevaplar; yeri bulmak (Florence karo) ayrı ve hâlâ zayıf halka. Zayıf 39 yer
> Florence lehine seçilmiş (Florence'ın emin ve doğru okuduğu yerler); insan 81 yer daha adil karşılaştırma.

**Asıl soru: "Florence yeri bulsun, GLM-OCR kesiti okusun" Florence'ın tek başına okumasından ne kadar iyi?**
- İnsanın doğruladığı 81 yerde GLM kesitte doğru değeri **52**'sinde görüyor, Florence (ürün) **25**'inde: **~2 kat**.
  Florence'ın kaçırdığı 31 yeri GLM okuyor, Florence'ın bildiği 4 yeri kaçırıyor.
- Ama GLM konum vermediği için kesitte birden çok sayı okuyabiliyor (84 doğrunun yalnız 39'unda tek sayı). Ürüne
  girecek basit kural: **GLM tek sayı okursa onun değeri, yoksa Florence'ın değeri** → 120 yerde **75** (Florence 64),
  insan 81'de **37** (Florence 25). GLM'nin aday listesi düzeltme ekranında seçenek olursa üst sınır 84 / 52.
- **İki model aynı tek sayıyı okursa:** 26 yerin 25'i doğru (%96): "emin" için güçlü ölçüt.
- Florence kendi kesitinde kötü (34): Florence'ın gücü yeri bulmakta, okumakta değil.
- GLM hataları: komşu sayılar ("69 115"), tik/çizgi "17-3", "7-3"; virgül 1 kez ("1645"), "h=1.217", birkaç
  harf uydurması ("FOR N", "allion"), LaTeX (`$ H=2630 $`).

**Ürüne girerse süre (kroki başına):** ekran krokilerinde ortalama ~27 yer × 1,3 s ≈ **35 s** (GLM; model yükleme
kroki başına değil, bir kez). Yer bulma (Florence karo) 03–07'de ortalama 6,8 dk kalıyor; toplam ~7,4 dk/kroki. Paddle ile ~1,6 dk ek.
Bellek: Florence ve GLM sırayla yüklenmeli (4 GB kartta birlikte sığmayabilir; denenmedi).

**Lisans (2026-12-06'da bakıldı):** GLM-OCR model ağırlıkları **MIT** (Hugging Face model kartı: "released under the
MIT License"; depodaki LICENSE dosyası açılamadı), kodu **Apache-2.0** (github.com/zai-org/GLM-OCR). İkisi de ticari
kullanımı kısıtlamıyor; koşul: telif ve lisans notunu korumak (Apache: değiştirilen dosyada not, patent davası açana
patent lisansı biter, marka kullanımı yok). Tam boru hattındaki PP-DocLayoutV3 da Apache-2.0 (biz kullanmıyoruz).
Florence-2 MIT. Ürüne alınırken lisans notları üçüncü taraf listesine yazılmalı.

## 3. Bulut modeli: tavan ölçümü planı (ÇALIŞTIRILMADI, onay bekliyor)

**Amaç:** yerel modellerin ne kadar geride olduğunu bilmek için büyük bir bulut görsel modelinin aynı görevdeki
başarısı (tavan). **Yalnız internet krokileri** (i01–i09; zaten internette yayımlanmış, başkasının görselleri):
03–07, 01–02 ve mimarın krokileri **gönderilmez**.

- **Model:** daha önce denenen Gemini Flash (anahtar var, kodda değil; ücretsiz katmanda 503 sorunu yaşanmıştı) ve
  karşılaştırma için bir Claude modeli. Hangisi/hangileri senin kararın.
- **Görev:** tam görsel (karo yok), "krokideki bütün ölçü sayılarını yazıldığı gibi, birimiyle ve yaklaşık konumuyla
  JSON olarak ver"; aynı `puanla.py` (i03, i04, i05, i06, i09: 121 sayı) + i01, i02, i07, i08 için gözle.
- **Maliyet:** 9 görsel × 1 çağrı (× 3 tekrar, tutarlılık için) ≈ 27 çağrı; görsel başına ~1–2 bin girdi, ~1 bin çıktı
  belirteci: model fiyatına göre birkaç sent ile birkaç dolar arası.
- **Riskler:** (1) görsellerin telif sahibi başkası; bulut sağlayıcısının veri politikasına (eğitimde kullanım) bakılmalı;
  (2) `kaynaklar.txt`'teki bağlantılar hâlâ "?"; (3) tavan yüksek çıksa bile ürün yerel kalacak (karar: gizlilik), sonuç
  yalnız "ince ayarla nereye kadar gidilebilir" sorusuna yön verir.
- **Gerekenler (senden):** hangi model(ler), anahtarın nereden okunacağı (ortam değişkeni), ve "i01–i09'u gönder" onayı.

## 4. İnce ayar hazırlığı: kaç "kesit + doğru sayı" örneği var?

`ince_ayar_sayim.py` (görsel kesmez, yalnız sayar). Örnek = fotoğrafta bir kutu + o kutunun doğru değeri. Kutular
düzeltme ekranı kayıtlarından ("Bitti"deki son liste; bütün kişiler ve arşivler, yalnız bitmiş krokiler), değerin
doğruluğu doğru cevap listesinden (konumsuz). Aynı yerin farklı kişilerdeki kutuları birleştirildi (IoU ≥ 0,5):
384 kişi × yer etiketi → **163 fiziksel yer**.

| Kroki | Doğru listede | Güçlü | Orta | Zayıf | Çelişkili | Kutusuz |
|---|---|---|---|---|---|---|
| 02 | 14 | 5 | 0 | 7 | 1 | 2 |
| 03 | 16 | 2 | 0 | 4 | 6 | 10 |
| 04 | 26 | 14 | 3 | 4 | 7 | 5 |
| 05 | 35 | 12 | 5 | 8 | 7 | 10 |
| 06 | 54 | 9 | 17 | 4 | 14 | 24 |
| 07 | 44 | 10 | 4 | 12 | 8 | 18 |
| **02–07** | **189** | **52** | **29** | **39** | **43** | **69** |

- **güçlü:** ≥ 2 kişi aynı değeri verdi / onayladı ve değer listede; **orta:** 1 kişi; **zayıf:** programın emin okuması,
  kimse dokunmadı, değer listede (o5 örneği: emin okuma yanlış olabilir; değer kotası aynı değeri iki kez saymıyor);
  **çelişkili:** kişiler ayrışıyor ya da değer listede yok; **kutusuz:** listede var, hiçbir kayıtta kutusu yok
  (programın hiç okumadığı ve kimsenin eklemediği sayılar).
- İnternet krokileri (kayıt yok): Florence karolu okumanın seçtiği değer listede olan kümeler **47** (zayıf; i03 6,
  i04 20, i05 11, i06 4, i09 6), kutusuz **74**.

**Toplam:** doğrulanmış 120 örnek (güçlü + orta + zayıf, 02–07) + 47 zayıf (internet) ≈ **167**. Kutusuz 143 sayıya
elle kutu çizilirse ~**310**; döndürme (0/90/180/270°) bunu sayıca 4 katına çıkarır ama yeni bilgi eklemez.

Değerlendirme:
- 167–310 örnek, 0,9B'lik bir modelin LoRA ile ince ayarı için **çok az**; asıl risk aşırı uyum (aynı 6 kroki, aynı
  iki kişinin el yazısı). Ayrı bir sınama kümesi şart (ör. mimarın yeni krokileri hiç eğitime girmeden).
- Ölçüm v2 (mimarın kurallara uygun krokileri + doğru listeler) her krokiyle güçlü örnek ekler: ince ayar kararı
  ölçüm v2'den sonra, örnek sayısı en az ~1000'e yaklaşınca anlamlı.
- 4 GB ekran kartında 0,9B modelin LoRA eğitimi sınırda (fp16, küçük grup); gerekirse bulutta eğitim — ama o zaman
  kesitler dışarı gider: gizlilik kararı gerekir.

## 5. Okuma v3 (karar 2026-12-06): Florence yeri bulur, GLM-OCR kesiti okur

**Karar (kullanıcı):** A/B kararının yerine okuma v3. Kural: Florence karolu okuma yerleri bulur; her yerde GLM-OCR
kesiti okur (3 × kutu, en az 192 px, yazı yönüne döndürülmüş); **GLM tek sayı okursa değer onun, değilse Florence'ın
1. adayı; GLM'nin okuduğu diğer sayılar aday** (ekranda en çok 3); **Florence'ın 1. adayı ve GLM aynı tek sayıyı
okursa "emin"**, başka hiçbir durumda emin değil. Kod: `okuma_v3.py` (testler `test_okuma_v3.py`); ürün kodu ve
ekranın davranışı değişmedi.

**Bellek (GTX 1650, 4 GB):** iki model birlikte yükleniyor (Florence 1,45 GB, + GLM 3,55 GB) ve çalışıyor; tepe
**3,88 GB / 4,0 GB**, hız düşmüyor (Florence karo 5,8 s, GLM kesit 1,5 s). Pay ~0,1 GB: daha büyük bir görselde ya da
ekranı kullanan başka bir programla taşabilir. **Sırayla çalıştırılıyor** (önce bütün Florence okumaları, model
bırakılır, sonra GLM); ek maliyet yalnız bir kez model yükleme (~7 s).

**Ekrana veri:** ekran yalnız A/B kaynağı ve çapraz düzeni (her krokide A ve B eşit kişi) kabul ediyor. Ekranı
değiştirmemek için mimarın krokilerinin v3 okuması `veri/ekran/<kod>_A.json` ve `_B.json`'a **aynı içerikle** yazılır:
ölçüm v2'de **A = B = okuma v3** (ayarlar dosyasındaki A/B ayrımının anlamı kalmaz; analizde A/B karşılaştırması
yapılmaz). Komut: `okuma_v3.py mimar_evi` (`ornekler/mimar_evi/m01_*.jpg` …). Ham okumalar `veri/okuma_v3/`
(.gitignore ve gizlilik kontrolünde).

**Uçtan uca doğrulama, 03–07** (`okuma_v3.py dogrula`; kayıtlı Florence karo okuması, yeni GLM kesitleri; aynı 136 yer):

| | Doğru /147 | Fazla | Emin | Emin doğru | "?" sayıda | Emin yanlış | Soru |
|---|---|---|---|---|---|---|---|
| Ekran A (v1'de kullanılan) | 65 | 77 | 50 | 34 | 5 | 11 | 86 |
| **Okuma v3** | **72** | **69** | 29 | 20 | 4 | **5** | **107** |

- Kazanç kesit testinden (bölüm 2b) **çok daha küçük**: +7 doğru, −8 fazla. Sebep: kesit testinde yerler doğru
  sayıların yeriydi; burada yerler Florence kümeleri (bir kısmı sayı değil, bir kısmı iki sayıyı tek yer sayıyor) ve
  147 sayının 77'si ekranda hiçbir yerin değeri olarak görünmüyor (bölüm 6). Okuma iyileşti, **yer bulma** asıl darboğaz.
- "Emin" daha seyrek ama daha az yanlış (kesin yanlış 11 → 5); **soru 86 → 107** (+21): düzeltme ekranında daha çok
  soru, ölçüm v2'de süreye yansır.
- Adaylarda doğru değer: v3'te 104/147 (03 10/13, 04 19/26, 05 24/30, 06 28/44, 07 23/34).
- GLM süresi kroki başına 22–62 s (1,3–1,7 s/yer).

## 6. Deney: "program şu sayıları da gördü, yerini bulamadı" ipucu listesi (2. aşama)

`ipucu.py` (model çağırmaz; ekrana eklenmedi). **Eksik** = doğru listesindeki ama ekranda hiçbir yerin değerinde
görünmeyen sayılar (kullanıcının 2. aşamada eklemesi gerekenler; çoklu küme). **İpucu** = GLM'nin okuduğu değerler −
ekranda gösterilen değerler. 03–07'de ekran = okuma v3, 02'de canlı akış. 02 için GLM tam ve karo okuması bu deneyde
yapıldı (58 s ve 7,5 dk).

**Süzgeç** (gürültü görüldükten SONRA eklendi): GLM tekrar döngüsüne giriyor (05'te bir karo "3, 6, 3, 6…" × 490;
06 tam görselde aynı 10 sayılık dizi defalarca). Bir okumada bir değer ≥ 3 kez geçiyorsa o okumada her değer 1
sayılır; 10'dan küçük tam sayılar atılır (02–07 listelerinde yok). Süzgeçsiz gürültü tam görselde 249, karoda 932.

| GLM okuması (süzgeçli) | Eksikten kapsanan | İpucu listesinde fazla | Liste uzunluğu | Süre/kroki |
|---|---|---|---|---|
| tam görsel | 26 / 77 (%34) | 28 | 54 | ~1 dk |
| karo (konumsuz) | 58 / 77 (%75) | 360 | 418 | ~7 dk |
| **karo, destek ≥ 2** | **52 / 77 (%68)** | 126 | 178 | ~7 dk |
| tam ∪ karo ≥ 2 | 54 / 77 (%70) | 139 | 193 | ~8 dk |

Kroki başına (karo ≥ 2): 02 2/2 (+2), 03 6/7 (+14), 04 10/13 (+14), 05 9/12 (+17), **06 16/27 (+49)**, 07 9/16 (+30).

- **Kapsam iyi, liste gürültülü.** Karo ≥ 2 eksiklerin üçte ikisini içeriyor ama listedeki her ~3,4 sayıdan yalnız
  biri gerçekten eksik; 06'da 65 sayılık liste. Tam görsel kısa ve yarı yarıya isabetli (54 sayıda 26), ama eksiklerin
  yalnız üçte birini içeriyor.
- İpucu sayının **yerini** vermiyor: kullanıcı yine fotoğrafta bulup bir duvara bağlamalı. Kazanç yazma süresi değil,
  "neyi unuttum" hatırlatması; ölçüm v1'de eksik ekleme yapılmamıştı (RAPOR_v1), asıl sorun bu olabilir.
- Öneri (ekrana eklemeden önce karar): ilk sürümde **tam görsel listesi** (kısa, ~1 dk) ya da karo ≥ 2'nin değer
  bazında en çok desteklenen ilk ~15'i; ölçüm v2'den sonra, eksik ekleme davranışı görüldükten sonra.
