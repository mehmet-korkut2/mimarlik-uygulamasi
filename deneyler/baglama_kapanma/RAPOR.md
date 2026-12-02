# Sayı–duvar bağlamasını kapanmayla seçmek: seçici ve eleyici

Tarih: 2026-12-02 · **Ürün koduna ve ekrana dokunulmadı** (ölçüm `olcum-v1` sürüyor) · Yalnız `deneyler/baglama_kapanma/`

## Soru

Bir sayının hangi duvara ait olduğunu (bağlama) odanın kapanmasıyla seçebilir miyiz? Dik açılı bir odada karşılıklı
kenarların toplamı eşit olmalı: yatayda Σ(→) = Σ(←), dikeyde Σ(↓) = Σ(↑). Her sayıya 2–4 aday duvar verilir, bütün
kombinasyonlar denenir.

**Önceden bilinen sorun:** 01–02 çizim hatalı (mimar doğruladı). Doğru bağlamayla bile 01'de 40/53 cm, 02'de 48/60 cm
fark kalıyor. Bu yüzden "en az farkı vereni seç" kuralı 01–02'de doğruyu değil, çizim hatasını rastlantıyla örten
yanlış bağlamayı seçme eğiliminde. Bu nedenle iki ölçüm var:

1. **01–02 tanısı:** Kapanma hatalı çizimde ne kadar yanıltıyor?
2. **Kapalı krokiler:** Çizim doğruysa kapanma doğru bağlamayı buluyor mu? Bunun için 01–02'nin yapay olarak
   kapatılmış kopyaları ve sentetik kapalı odalar kullanıldı.

## Yöntem (`kapanma.py`, `veri.py`, `olcum.py`; testler `test_kapanma.py`)

- **Atama:** Her sayı adaylarından birine gider; iki sayı aynı parçaya gidemez. Atama "tam" sayılır, dış hattın her
  kenarında en az bir sayı varsa. Bir sayı bütün bir kenarı ölçebilir: 02'nin "300"ü iki parçalı kenarda.
- **Artık ve skor:** Artık (rx, ry) = Σ yön × kenar boyu; kenar boyu, parçalarına atanan değerlerin toplamı.
  Skor = |rx| + |ry| cm.
- **Seçici:** En küçük skorlu tam atama seçilir. Eşitlikte (≤ 1 cm) farklı duvara giden sayılar **belirsiz** kalır,
  seçilmez. En küçük skor 1 cm'yi aşıyorsa "tam kapanmadı" diye işaretlenir.
- **Eleyici:**
  - **Eşik:** max(|rx|, |ry|) eşiği aşan atamalar elenir. Eşik önceden sabit: çevrenin %5'i, en az 50 cm
    (kullanıcı kararı, 01–02'ye bakılmadan; mimarın röleve toleransı gelince güncellenecek).
  - **Kalanlar arasında:** Bugünkü bağlamayla en çok sayıda uyuşan atamalar alınır. Hepsinde aynı olan sayı o
    duvara gider; farklı olan **sorulur**.
  - **Hiç kalan yoksa:** Bugünkü bağlama korunur.
- **01–02 verisi:**
  - **Bugünkü bağlama:** Ürün akışından geliyor, kayıtlı Qwen okumasıyla ve kendi bulduğu kenarlarla. Bulunan
    parçalar gerçek parçalara eşlenir; uçlar ≤ 25 px.
  - **Kapanma:** Gerçek dış hatta (`GERCEK_DIS_HAT`) ve **gerçek değerlerle** hesaplanır, böylece okuma hataları
    (162 → 102 gibi) bağlama sorusuna karışmaz.
  - **Adaylar:** Bugünkü bağlama, tik (ürünün ölçü çizgisiyle bağladığı duvar) ve sayıya en yakın iki gerçek
    parça.
- **Yapay kapatılmış kopya:** Doğru atamanın artığı, bir yatay ve bir dikey dış hat kenarındaki en büyük sayıya
  yüklenir. Her kenar çifti bir kopya: 01'de 16, 02'de 20 geçerli kopya. Adaylar ve bugünkü bağlama gerçek
  01–02'ninki.
- **Sentetik kapalı oda:** Kodla üretiliyor, görüntü yok. Bugünkü bağlamanın yanlış olma olasılığı p; yanlışsa sayıya
  en yakın ikinci parça. p = 0,25 ve 0,40 (01–02'de bugünkü hata oranı ~%40), 300'er oda. Gürültü modeli bir
  varsayımdır (aşağıda sınırlar).

## 1. 01–02 tanısı (gerçek, çizim hatalı)

| | 01 | 02 |
|---|---|---|
| Kombinasyon (tam, bire bir) | 4 | 36 |
| Doğru atamanın artığı (cm) | (−40, −53), skor 93 | (48, −60), skor 108 |
| Doğru parça aday listesinde | 10/10 | **12/14** ("15" ve "90" yok) |
| Doğru atamanın sırası | **2.** | — (aday listesinde değil) |
| Doğrudan daha iyi kapatan yanlış atama | **1** | 0 (8'i eşit) |

**24 sayıda bağlama** (doğru / yanlış / belirsiz-sor / bağlanmamış):

| | 01 (10) | 02 (14) | Toplam (24) | Düzeltilen bugünkü hata | Bozulan bugünkü doğru | Soruya giden doğru |
|---|---|---|---|---|---|---|
| Bugünkü (ürün) | 5 / 1 / – / 4 | 9 / 3 / – / 2 | **14 doğru, 10 hatalı** | – | – | – |
| Seçici | 8 / 2 / 0 | 5 / 3 / 6 | 13 doğru, 5 yanlış, 6 belirsiz | 5 | 1 | 5 |
| **Eleyici** | 8 / 2 / 0 | 11 / 3 / 0 | **19 doğru, 5 yanlış, 0 sor** | 6 | 1 | 0 |

- **01:** Beklenen yanılma gerçekleşti. Doğru atama ikinci sırada; daha iyi kapatan yanlış atama 01'in iki sayısını
  karıştırıyor.
  - Seçici o yanlış atamayı seçiyor; bugünküne göre yine de 4 hata düzeltiyor, 1 doğruyu bozuyor.
  - Eleyicide eşik 50 cm, doğru atamanın dikey artığı 53 cm, yani **doğru atama elendi.** Kalan tek atama seçicininkiyle
    aynı.
- **02:** Seçici 6 sayıyı belirsiz bırakıyor; bunların 5'i bugün doğruydu. Eleyicide eşik 72 cm ve doğru atama (48/60)
  eşiği geçiyor; 2 hata düzeltiyor, hiçbir doğruyu bozmuyor, hiç soru sormuyor. Kalan 3 yanlışın 2'si doğru parçası
  aday listesinde olmayan sayılar ("15", "90").

## 2. Kapalı krokiler: yöntemin gerçek sorusu

**Yapay kapatılmış 01–02:**

| | 01 (16 kopya, 160 sayı) | 02 (20 kopya, 280 sayı) |
|---|---|---|
| Bugünkü doğru | 80 | 180 |
| Seçici doğru / yanlış / belirsiz | **160 / 0 / 0** | 144 / 94 / 42 |
| Seçici: düzeltilen / bozulan / soruya giden doğru | 80 / 0 / 0 | 20 / 18 / 38 |
| Eleyici doğru / yanlış / sor | **160 / 0 / 0** | **218 / 62 / 0** |
| Eleyici: düzeltilen / bozulan / soruya giden doğru | 80 / 0 / 0 | 39 / 1 / 0 |

- **01 kapatılınca iki kip de kusursuz:** her kopyada doğru atama birinci, bugünkü 80 hata da düzeliyor.
- **02'de "15" ile "90"ın doğru parçası aday listesinde yok.** Doğru atama taranamıyor, seçici de tam kapanan ama
  yanlış atamalar buluyor (94 yanlış, 18 bozulan). Eleyici bugünkü bağlamaya bağlı kaldığı için zarar vermiyor:
  1 bozulan, 39 düzeltilen.

**Sentetik kapalı odalar (300 oda, 2374 sayı; doğru parça her zaman aday listesinde):**

| | p = 0,25 | p = 0,40 |
|---|---|---|
| Bugünkü doğru | 1774 (%75) | 1427 (%60) |
| Seçici doğru / yanlış / belirsiz | **2214 (%93)** / 0 / 160 | **2214 (%93)** / 0 / 160 |
| Seçici: soruya giden doğru | 123 | 97 |
| Eleyici doğru / yanlış / sor | 2060 (%87) / 40 / 274 | 1918 (%81) / 106 / 350 |
| Eleyici: bozulan | 1 | 2 |

- **Seçici, doğru aday listedeyse hiç yanlış yapmıyor.** Bütün kayıp "belirsiz"de: aynı yönlü iki kenarın sayıları yer
  değiştirince kapanma değişmiyor (yöntemin kör noktası, önceden söylenmişti). Seçici bugünkü bağlamaya bakmadığı
  için iki p'de sonuç aynı.
- **Eleyici daha temkinli.** Bugünküne bağlı kaldığı için bazı hatalar kalıyor (40 / 106) ve daha çok soru soruyor.
  Ama 01–02 gibi doğru adayın eksik olduğu durumda bozmuyor.

## 3. Süre

- **Kombinasyon tarama:** 01'de 0,2 ms, 02'de 1,2 ms, sentetik odada ortalama 0,08 ms. Sayı başına 2–4 aday ve
  bire bir kısıtla kombinasyon sayısı küçük kalıyor (01'de 4, 02'de 36).
- **Ürünün bugünkü bağlaması:** 01'de 1,4 s, 02'de 1,7 s. Kayıtlı okumayla ölçüldü, Qwen çağrılmadı.

## Sonuç

1. **Kapanma, çizim doğruysa güçlü bir bağlama denetimi.** Kapalı krokilerde, doğru aday listedeyse seçici hiç yanlış
   seçmiyor; kör noktası yalnız aynı yöndeki kenarlar arası takas, onlar da belirsiz kalıyor.
2. **Hatalı çizimde iki kip de yanılabilir.** Seçici en az farkı arıyor, eleyici eşikle doğruyu eleyebiliyor
   (01: 53 > 50 cm). Gerçek krokilerin ne kadarı hatalı çiziliyor? Mimarın röleve toleransı ve bu oran bilinmeden
   kip ve eşik seçilemez.
3. **Ürün için önerim: eleyici.** Bugünkü bağlamayı koruduğu için doğru aday eksik olsa bile bozmuyor (toplam 3 bozulan,
   hepsi testlerde 1–2). 01–02'de 24 sayının 19'unu doğru bağlıyor, bugün 14. "Sor" çıkan sayılar düzeltme ekranında
   adaylı soru olabilir. Seçici "emin" denetimi olarak kullanılabilir: seçici ile eleyici aynı sonuca varıyorsa
   sayı "emin".
4. **Darboğaz aday üretimi.** 02'de "15" ve "90"ın doğru duvarı aday listesinde değil; sayı uzakta ve eğri bir
   kılavuz çizgiyle bağlı (hata analizinde S9). Ölçü/kılavuz çizgisini takip etmek (Faz 3 adayı, literatür notu)
   doğrudan bunu çözer.

## Sınırlar

- **01–02 yalnız 24 sayı.** Gerçek kapalı kroki yok; mimarın düzeltilmiş ölçüleri gelince "doğru hal" ile
  tekrarlanmalı.
- **Kapatılmış kopyalarda yalnız değerler değişiyor.** Çizimin kendisi (sayıların yerleri) aynı kalıyor.
- **Sentetik oda kolay olabilir:** 4–8 kenar, sayı parçanın ortasından 25 cm dışarıda, gürültü modeli varsayım.
  Ayrıca yanlış bugünkü bağlama hep "en yakın ikinci parça" seçildiği için aday kümeleri p'den bağımsız.
  Gerçek krokilerde sayılar köşelere, birbirine ve iç duvarlara daha yakın.
- **Kapanma gerçek dış hatta ve gerçek değerlerle hesaplandı.** Üründe kenar bulma ve okuma hataları da var; ürüne
  alınırsa kapanma bulunan kenarlarla ve okunan değerlerle hesaplanacak, ikisi de ek gürültü.
- **Yalnız dış hat sayıları kapanmaya girer.** 01–02'de 24 sayının hepsi dış hatta; 03–07'de iç ölçüler var.

## Dosyalar

- `kapanma.py`: saf mantık (artık, kombinasyonlar, seçici, eleyici, tanı); `test_kapanma.py`: 10 test.
- `veri.py`: 01–02 problemi (ürün akışı → gerçek parçalar → adaylar); ürün çalıştırması `sonuclar/bugunku.json`'da
  önbellekli.
- `olcum.py`: üç ölçüm → `sonuclar/olcum.json`.
- Literatür notu: `../literatur/baglama_kapanma.md`.
