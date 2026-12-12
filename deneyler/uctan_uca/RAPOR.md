# Uçtan uca v1 (geliştirme krokileri): fotoğraf → Aşama 1 → okuma v3 → Aşama 2 → DWG

Dal `uctan-uca-v1` (`asama1-a4`'ten; **main'e birleştirilmez**). Plan: `docs/superpowers/plans/2026-12-11-uctan-uca-v1.md`.
Yalnız geliştirme krokileri (i01, i02, i06–i09; `krokiler.kroki_yolu` izin listesi). Test krokileri ve m01 açılmaz,
ürün kodu (`mimarlik/`) ve A5 adayının ayarları değişmez, görseller ve okuma çıktıları git'e girmez.

**Aşamalı (kullanıcı kararı 2026-12-11):** 1. oturum yalnız i09; kullanıcı i09'un doğru planını onaylayınca i02 ve
i06; i01, i07, i08 en sona. **2. oturum (kullanıcı kararı 2026-12-12):** i02 ve i06'ya geçildi; i09 kontrol listesinin
cevabı mesajda boş kaldı (yer tutucu). **3. oturum (2026-12-12):** i09 doğru planı onaylandı (dosyalar değişmedi);
i02 ve i06 onaysız (kullanıcı basit kontrol listesiyle bakacak); dört düzeltme (a–d), bölüm 5.

## 1. Ölçüm kuralları — SONUÇLARDAN ÖNCE (2026-12-12)

### 1.1 Hat

| Parça | Ne | Kaynak |
|---|---|---|
| Aşama 1 | A5 adayı: v4 + birleştirme (§15), **sabit h** (0,0138 × uzun kenar); duvarlar fotoğraf pikseline çevrilir | `asama1_seg/a4` |
| Oda | `mimarlik.faz3.asama1.iskelet_bul.odalar` (aynı h) | ürün (içe aktarma) |
| Açıklık adayı | aynı hatta iki bulunan duvar arası 1–15 h boşluk → tek duvar + "kapı mı?" adayı | `uctan_uca/asama1.py` |
| Okuma | okuma v3 (Florence karo yer + GLM kesit) | `okuma_modelleri/okuma_v3` |
| Bağlama, sorular, çözücü | `mimarlik.faz3.asama2.akis.Aşama2` (h = karakter yüksekliği, faz3 ile aynı) | ürün (içe aktarma) |
| Cevaplar | kâhin (doğru plan) | `uctan_uca/kahin.py` |
| Çizim | `mimarlik.faz3.cizim.ciz` → DXF, `mimarlik.dwg` → DWG | ürün (içe aktarma) |
| Karşılaştırma | `faz3_v2.karsilastir` (DXF ↔ doğru plan DXF'i) | deney |

**Koordinat çerçevesi (Claude'un kararı):** bütün hat fotoğrafın **uzun kenarı 2048 px'e büyütülmüş** halinde
çalışır (A4'ün çerçevesi). Neden: ürünün piksel cinsinden sabit eşikleri var (ör. `cozucu.TOL_PX` = 12 px); i09'un
özgün boyutunda (350×498) 12 px ≈ 35 cm olur ve kapı kenarındaki kısa duvar parçaları yok olur. Okuma kutuları
(özgün pikselde) aynı katsayıyla büyütülür; karakter yüksekliği büyütülmüş görüntüde ölçülür. Yanlışsa maliyeti:
geliştirme fotoğraflarının hepsi 2048'den küçük (uzun kenar 498–1308 px), hepsi büyütülür; hat bu yüzden ürünün
özgün çözünürlükteki davranışından farklı olabilir (ürün küçük fotoğrafı büyütmüyor; "~700 px altı uyarı" maddesi).
Ürüne geçerken piksel eşikleri ya çözünürlüğe bağlanmalı ya da girdi aynı çerçeveye getirilmeli.

### 1.2 Kâhin merdiveni (hata atfı)

| Basamak | Aşama 1 | Okuma | Bağlama | Sorular |
|---|---|---|---|---|
| K0 | v4 + birleştirme | okuma v3 | program | kâhin |
| K1 | **doğru iskelet** | okuma v3 | program | kâhin |
| K2 | doğru iskelet | **doğru değer** (yalnız okumanın bulduğu yerlerde; bulunmayan sayı eksik kalır) | program | kâhin |
| K3a (ek) | doğru iskelet | doğru değer + **eksik sayılar eklenmiş** | program | kâhin |
| K3 | doğru iskelet | doğru değer + **eksik sayılar eklenmiş** | **doğru bağlama** | kâhin |

- K2'de "doğru değer": okuma yeri doğru plandaki bir sayının kutusuyla örtüşüyorsa (kutular kesişiyor ya da merkezler
  ≤ 3 karakter yüksekliği) o sayının değeri (kâğıttaki yazılışıyla, ör. "3,5 m"), emin; örtüşmüyorsa yer "ölçü değil"
  sayılır ve çıkarılır.
- K3a (2026-12-12 eklendi, sonuçlardan önce): doğru planın bütün sayıları kendi kutularında, kâğıttaki yazılışıyla,
  emin okuma olarak Aşama 2'ye girer; bağlamayı program yapar. K2 → K3 farkını "eksik sayı" (K2 → K3a) ve "bağlama"
  (K3a → K3) diye ayırır. Plandaki K0–K3 tanımı değişmedi.
- K3: doğru planın bütün yazılı sayıları doğru hedefleriyle kısıt (`faz3_prototip.asama2_dogru` düzeni, çözücü
  doğrudan). Sorular: açı (sapma soru bandında olan duvarlar) + boy (hiçbir sayının belirlemediği çizgili duvar,
  `Cozum.belirsiz`); kâhin cevaplar gibi sayılır.

### 1.3 Sayılar (kroki × basamak)

**Soru ve düzeltme:**
- **Aşama 2 soruları** türüne göre: açı, bağlama, okuma, boy (`Aşama2.akis`, kâhin cevaplar).
- **İskelet düzeltmesi** (yalnız K0): sahte duvar silme (doğruyla eşleşmeyen bulunan çizgili duvar) + eksik duvar
  ekleme (eşleşmeyen doğru çizgili duvar). Eşleme Macar, iki uç ortalama uzaklığı ≤ 3 h ve açı ≤ 10° (h: A5'in sabit
  h'si, fotoğraf pikselinde). "Duvar mı?" sorusu sorulmaz (A4 §7.9).
- Doğru planda olmayan (eşleşmeyen) bir duvar hakkındaki Aşama 2 sorusu soru olarak sayılır ve ayrıca "sahte duvar
  sorusu" olarak gösterilir (kullanıcı önce duvarı silerse bu soru sorulmazdı; toplam bu yüzden üst sınır).
- **Toplam = Aşama 2 soruları + iskelet düzeltmesi.**
- **Kapı ayrı sayılır, toplama karışmaz (kullanıcı kararı):** "kapı mı?" soruları (K0'da her açıklık adayı bir soru) +
  kapı düzeltmesi (doğru plandaki kapı / boşluk adaylarda yoksa ekleme). v4 kapı bulmuyor; K1–K3'te kapılar doğru
  iskeletten gelir (0).

**Plan doğruluğu:**
- **Duvar boyu:** doğru planda değeri yazılı ya da türetilmiş (B'siz) her duvar için çözülmüş iç boy ile fark
  (`faz3_prototip.olc.geometri_olc`; K0'da eşleşen bulunan duvar üzerinden). ≤ 2 cm "doğru". Eşi yok ya da boyu
  sayıyla belirlenmemiş duvar "eksik".
- **Sessiz hata:** soru sorulmadan ve "belirsiz" işaretlenmeden 2 cm'den fazla yanlış çıkan duvar boyu.
- **DXF karşılaştırma:** duvar yüzü P / R / F1 (≤ 10 cm, ≤ 2°), eşleşen yüzlerde boy ≤ 2 cm oranı.
- **Oda kapanması:** `Cozum.kapanma` (cm).

**Hata atfı, "en çok hata üreten aşama" (sayıyla):**
- E(K) = doğru planda boyu bilinen duvarlardan "doğru" olmayanların sayısı (yanlış + eksik).
- Aşama 1 payı = E(K0) − E(K1); okuma (değer) payı = E(K1) − E(K2); eksik sayı + bağlama payı = E(K2) − E(K3);
  çözücü / kroki kalan = E(K3).
- Aynı farklar soru sayısı için de verilir.
- K0'daki her yanlış duvar ayrıca tek tek nedene ayrılır: Aşama 1 (duvar yok / fazla), okuma (sayı yok / yanlış),
  bağlama (yanlış duvar), çözücü (kapanma / dağıtım).

**Başarı ölçütü (önceden; faz3 prototipiyle aynı):** kroki başına toplam ≤ 20 VE değeri bilinen her duvar ≤ 2 cm VE
sessiz hata 0. Beklenti dürüstçe düşük (Aşama 1 F1 ~0,6).

### 1.4 Doğru plan

- Claude fotoğraftan hazırlar (`dogru/<kod>.json` iskelet, `dogru/o<kod>.py` ölçü; `faz3_prototip` biçimi), kullanıcı
  kısa kontrol listesiyle onaylar; **yöntem çalıştırılmadan önce dondurulur** (`dogru/dondurma.json`, sha256).
  Kullanıcı bir şeyi değiştirirse dosya değişir, `degisiklikler`'e tarih + sebep yazılır ve sonuçlar yeniden üretilir.
- Bu krokiler internet krokileri: çizenin niyeti bilinmiyor. "Doğru plan" **bizim okumamızın** doğruluğu; bu ölçüm
  hattın çalıştığını ve hata kaynaklarını gösterir, ürün doğruluğunun kanıtı değildir (CLAUDE.md 5.1).

### 1.5 2. oturum eki (i02, i06) — SONUÇLARDAN ÖNCE (2026-12-12)

Kullanıcı kararı (2026-12-12): i02 ve i06 aynı K0–K3 (+K3a) düzeniyle; ek olarak K0 işlemlerinin türlere göre dağılımı,
"Aşama 1'de neyi düzeltirsek en çok işlem kazanırız" sorusuna sayı, ve K0 bir de ince ayarlı modelle. Aşağıdakiler
i02 ve i06 sonuçları hesaplanmadan önce yazıldı; i09 için de aynı kurallarla yeniden hesaplanır (i09'un K0 sonucu
biliniyor: bu i09 için önceden kayıt değil).

**A. K0 işlemlerinin türleri** (`turler.py`; geometri 2048 çerçevesinde, h = A5'in sabit h'si):
- Örtüşme: bulunan duvar f'nin boyunca 21 eşit aralıklı noktadan bir doğru parçasına ≤ 1 h uzaklıkta olanların oranı
  (açı farkı ≤ 10° şartıyla). "Kapı sembolü"nde uzaklık 1,5 h ve açı şartı yok (kapı yayları eğik).
- **Sahte duvar nedeni** (eşleşmeyen bulunan çizgili duvar; ilk tutan sırayla):
  1. *gerçek duvar parçası*: bir doğru çizgili duvarla örtüşme ≥ 0,5 (bölünme artığı, kopya, kısa parça);
  2. *çizgisiz sınır*: doğru plandaki "yok" (kesikli) bir sınırla örtüşme ≥ 0,5;
  3. *ölçü çizgisi*: A4 geliştirme etiketinin `olcu_cizgileri` (ölçü + uzatma) çizgilerinden biriyle örtüşme ≥ 0,5;
  4. *kapı sembolü*: noktalarının ≥ 0,5'i bir doğru açıklığa ≤ 1,5 h;
  5. *yazı*: noktalarının ≥ 0,5'i bir doğru sayı kutusunun (0,5 h büyütülmüş) içinde;
  6. *diğer* (ızgara, pencere sembolü, çerçeve, karalama).
- **Eksik duvar nedeni** (eşleşmeyen doğru çizgili duvar w): *örten* = tek başına w'nin noktalarının ≥ %20'sini
  (≤ 1 h, açı ≤ 10°) örten bulunan duvar (eşleşmiş ya da sahte; uca değen komşu sayılmaz — bu eşik testlerde, sonuçlardan
  önce eklendi). Örtenlerin birleşimi w'nin ≥ 0,5'ini örtüyorsa: örtenlerden biri başka bir doğru duvarla eşleşmişse
  *birleşik* (bulunan duvar birden çok doğru duvarı kapsıyor), değilse *bölünmüş* (parçalar eşleşmiyor); değilse *kaçan*.
- **Aşama 2 soruları**: açı ve boy soruları sorulan duvarın nedenine yazılır (sahte duvar → o sahtenin nedeni; gerçek
  duvar → "gerçek duvar"); bağlama ve okuma soruları "sayı" diye ayrı.
- Dağılım tablosu: neden × (silme / ekleme / soru), toplamı K0 toplamına eşit.

**B. Karşı-olgusal kazanç** (aynı hat, yalnız K0 iskeleti değişir; kapı adayları ve kâhin aynı; odalar yeniden bulunur):
- *sil[c]*: c nedenli sahte duvarlar silinmiş (c = yukarıdaki 6 neden; açıklık dolgusu silinirse açıklığı da).
- *böl/birleş düzeltilmiş*: nedeni "bölünmüş" ya da "birleşik" olan doğru duvarları örten bulunan duvarlar silinip
  yerine o doğru duvarlar (ve silinen bir eşleşmiş bulunanın doğru eşi) konmuş.
- *kaçan eklenmiş*: nedeni "kaçan" olan doğru duvarlar doğru plandan eklenmiş.
- Her biri için K0 toplamı ve kazanç (K0 − karşı-olgusal). Kazançlar toplanmaz (etkileşir); "en çok kazandıran"
  tek tek karşılaştırılır. Okuma ve bağlama değişmez; kazanç yalnız Aşama 1 düzeltmesinin payıdır.

**C. İnce ayarlı model, yalnız K0** (kullanıcı kararı): v4 yerine `a4ia_t1_n5_<kod>` (A4 §12 Deney 4, tohum 1, n = 5,
**o kroki dışarıda bırakılarak** eğitilmiş: kendi etiketi eğitimde yok), birleştirme ve h aynı (A5 ayarları). Olasılıklar
A4'te hesaplanmıştı (`dataset/a4_ince_ayar/`, yeniden eğitim yok). **İyimser:** ince ayarın bütün ayarları (öğrenme
oranı, adım, eşikler) aynı 6 geliştirme krokisi üstünde seçildi; dışarıda bırakılan kroki modelin ağırlıklarına girmedi
ama ayar seçimine girdi. Ürün için kazancın üst sınırı gibi okunmalı.

**D. Doğru plan biçimi ekleri (2. oturum):**
- *Sayı başına birim* (i02, karışık cm/m): sayının 6. alanı birimi verir (`dogru.sayi_degeri`); yoksa krokinin birimi.
- *Kalınlıklı krokide duvarlar kavşakta bölünmez* (i06; i09 ve i02 kalınlıksız, kavşakta bölündü). Neden: çözücü
  T düğümünde parçalara ayırıp her parçadan komşunun yarım kalınlığını düşüyor; aynı doğrultudaki duvarı bölmek sahte
  bir kalınlık düşümü yaratır ve T düğümünden geçen yazılı ölçü (i06 "410") ifade edilemez. Yanlışsa maliyeti: i06'da
  duvar sayısı az (13), duvar başına boy ölçütü uzun duvarları tek sayar; eşleştirme bulunan kısa parçalara karşı daha
  zor (K0'da eksik / sahte artabilir).
- *Kalınlık sayıları* ("t", duvar) kısıt sayılmaz; doğru planda yazılı kalınlık olarak çözücüye girer (K3).

## 2. Doğru planlar

### 2.1 i09 (Claude hazırladı 2026-12-12, fotoğraftan; yöntemden önce donduruldu; **KULLANICI ONAYLADI 2026-12-12**: madde 1, 2, 4, 5 doğru, Hol ayrı oda; teras kenarları için bir düzeltme isteği, aşağıda)

**Teras kenarları (kullanıcı notu, 2026-12-12):** kullanıcı `i09_dogru_kontrol.jpg`'de R3 ve B2'yi düz duvar
gördü. Sebep: kontrol görseli 00:08'de, R3 ve B2'yi "yok" yapan düzeltmeden (00:13, commit d451ad0, K sonuçlarından
önce) **önce** çizilmiş, yenilenmemişti. Fotoğrafa yeniden bakıldı (`gorseller/i09_teras.jpg`, 4× büyütme):
- R2 (sağ kenar, salon–teras kavşağına kadar): kalın düz çizgi → duvar;
- R3 (sağ kenar, kavşaktan köşedeki ⊠ kolona): baştan sona ince kesikli → duvar değil ("yok");
- B2 (alt kenar, orta duvardan kolona): ince kesikli → duvar değil ("yok"); B1 (alt kenar sol yarısı) düz → duvar.

Doğru plan zaten böyle; **dosyalar değişmedi**, K sonuçları bu düzenle hesaplanmıştı, yeniden hesap gerekmedi.
Kontrol görselleri (i09, i02, i06) yeniden çizildi.


Dosyalar: `dogru/i09.json` (22 duvar, 6 açıklık, 7 oda, 1 kolon), `dogru/oi09.py` (ölçü), `dogru/dondurma.json`.
Kontrol görseli: `gorseller/i09_dogru_kontrol.jpg` (git dışı). Doğru plan DXF/DWG: `output/uctan_uca/i09_dogru.*`.
Doğru plan kendi içinde kapanıyor (7 oda ≤ 2 cm; `test_dogru.py`).

**Kontrol listesi (kullanıcı):**
1. **Dış ölçü 7 × 8,5 m**, sayılar duvar eksenine (tek çizgi, kalınlık 0): üst 7 = alt 3,5 + 3,5; sol 3 + 1,5 + 4;
   sağ 2 + 5.
2. **Orta duvar** tam ortada (sol 3,5 / sağ 3,5), üstten alta tek hat.
3. **Teras (sağ alt, 3,5 × 1,5 m):** sağ kenar (R3) ve alt kenar (B2) **kesikli çizgi**: duvar değil, çizgisiz sınır
   ("yok"), köşedeki ⊠ kolon; teras çizgisiz sınırlı ayrı alan. Alternatif: teras plana hiç girmez (yalnız kolon).
4. **Hol:** banyo ile orta duvar arasındaki küçük alan ayrı oda ("Hol"); salona orta duvardaki **boşlukla** (A6, kapısız)
   açılıyor. Alternatif: hol salonun parçası.
5. **Kapılar (5):** mutfak–salon (A1), yatak odası–hol (A2), banyo–hol (A3), yatak odası 2–hol (A4), salon–teras (A5).
6. **Yazılmamış ölçüler bilinmez (B):** banyo genişliği (~2,03 m), kapı genişlikleri ve yerleri; varsayılanlar çizim
   ölçeğinden. Bunlar boy doğruluğuna girmez (yalnız yazılı ve türetilmiş duvarlar ölçülür: 14 duvar, 2si çizgisiz).
7. **Pencereler doğru plana girmedi** (7 dikdörtgen sembol): ölçüsüz, v4 pencere bulmuyor ve duvar boyunu değiştirmiyor.
   Açıklık sayısında ayrıca not edilir.

### 2.2 i02 (Claude hazırladı 2026-12-12, fotoğraftan; yöntemden önce donduruldu; **KULLANICI ONAYLADI 2026-12-12**)

Kullanıcının basit kontrol listesi (6 madde) cevabı: 6/6 doğru; "1,8" kalır (350 + 180 + 350 + 4 × 30 = 1000
tutuyor). Dosyalar değişmedi (`dondurma.json` onay alanı).

Dosyalar: `dogru/i02.json` (34 duvar, 1'i çizgisiz; 9 açıklık; 10 oda), `dogru/oi02.py` (19 sayı). Kontrol görseli:
`gorseller/i02_dogru_kontrol.jpg` (git dışı). Doğru plan kendi içinde kapanıyor (10 oda 0 cm; 20 duvarın boyu ölçülür).

**Kontrol listesi (kullanıcı):**
1. **Sayılar oda iç ölçüsü**, tek çizgi (kalınlık 0): üst 300 + 230 + 350 = 880 = alt 3,5 + 1,8 + 3,5 m; sol 280 + 300
   + 400 = 980 = sağ 430 + 150 + 400.
2. **1100 ve 1000 dış toplam, hedefsiz:** iç ölçülerle iki yönde de 120 cm tutmuyor (büyük olasılıkla yazılmamış
   4 × 30 cm duvar). Kalınlık uydurulmadı.
3. **"1,8"** (alt orta) "1,7" de okunabilir; 1,8 iki yöndeki toplamı tutturuyor.
4. **Birim karışık:** "280cm", "300cm", "400cm" cm; alt sıradaki "3,5", "1,8", "3,5" m; diğerleri birimsiz cm.
5. **Odalar (10):** üstte oda 1 (300 × 280), oda 2 (230 × 280), oda 3 (350 × 430); ortada oda 4 (L biçimli, 300 × 300,
   sağ üst köşesi girintili), banyo (150 × 150), dolap (200 × 150, oda 5'ten kapılı); altta salon (350 × 400), oda 5
   (350 × 400); hol + koridor tek oda; girişte küçük alan (180 × ~80), alt kenarı **çizgisiz** (A2, giriş açıklığı).
6. **Açıklıklar (9):** 8 kapı (yaprağı çizili) + salon–koridor arasında yaprağı çizilmemiş, uçları tikli bir açıklık
   (**kapısız boşluk** sayıldı). Pencereler (köşeli parantez sembolleri) doğru plana girmedi (i09 kuralı).
7. **Banyo–dolap duvarı** üstte oda 3'e taşıyor (çizim payı sayıldı, duvar banyo üst duvarında bitiyor).
8. Yazılmamışlar B: oda 4'ün girintisi, koridor ve giriş derinliği, kapı yerleri ve genişlikleri (çizimin yerel
   ölçeğinden; kroki ölçekli değil).

### 2.3 i06 (Claude hazırladı 2026-12-12, fotoğraftan; yöntemden önce donduruldu; **KULLANICI ONAYLADI 2026-12-12**, ST ölçüm dışı)

Kullanıcının basit kontrol listesi (6 madde) cevabı: 1, 2, 3, 4, 6 doğru ("20" doğru: 230 + 20 = 250). 5. madde
(Ch1 içindeki kısa çizgi ST): kullanıcı bilmiyor → **ölçümde sayılmaz** (5.10). Dosyalar değişmedi.

Dosyalar: `dogru/i06.json` (13 duvar, kavşakta bölünmeden; 5 açıklık; 6 oda; 1 kolon), `dogru/oi06.py` (42 sayı).
Kontrol görseli: `gorseller/i06_dogru_kontrol.jpg`. Doğru plan kendi içinde en çok 1,9 cm ile kapanıyor (Ch2; madde 6).

**Kontrol listesi (kullanıcı):**
1. **Çift çizgi, kalınlıklar yazılı:** dış ve orta duvar 15, banyo üst/alt 10, teras alt kenarı 20 ("30" da olabilir).
   Yazılmamış banyo sol duvarı 10 sayıldı.
2. **İç ölçüler:** salon 385 × 630, Ch1 320 × 355 (türetilmiş: 910 − 15 − 10 − 150 − 10 − 355 − 15), banyo 220 × 150
   (türetilmiş: 320 − 90 − 10), Ch2 320 × 355, teras 385 × 230.
3. **Orta duvar:** salon tarafında 410 + 100 (noktalı aralık, kapısız boşluk) + 120 = 630; aralığın altı Ch2 eşiğinden
   10 cm yukarıda (bu 10 cm yazılı değil, sağdaki banyo zincirinden çıkıyor).
4. **Koridor** (orta duvar ile banyo arası, 90 genişlik): Ch1 ve Ch2 kapıları (90) koridorun bütün eşiği; eşikler
   kalınlıksız çizgi. Banyo kapısı 80. Teras kapısı (salon–teras) yazılmamış (B). Ch1 içindeki kısa çıkıntı (banyo sol
   duvarının yukarı uzantısı) duvar sayıldı, boyu B.
5. **Dış zincir ölçüleri hedefsiz (21 sayı):** pencere yerleri ve dış toplamlar (750, 400, 350, 660, 250, 415, 80,
   415, 910); pencereler doğru plana girmedi. Ürün bu sayıları bir duvara bağlarsa kâhin "ölçü değil" der.
6. **Bilinen çözücü farkı (uydurulmadı):** teras alt kenarı (20) ile Ch2 alt duvarının (15) dış yüzleri hizalı, eksenleri
   2,5 cm farklı; çözücü düz eksen ve "düğümdeki en kalın komşunun yarısını düş" kuralı kullanıyor. Doğru plan bu yüzden
   en çok 1,9 cm kapanıyor; A2'nin boyu doğru geometride 1,9 cm sapıyor.

## 3. Sonuç: i09 (1. oturum, 2026-12-12) — doğru plan kullanıcı onayı bekliyor

`python -m deneyler.uctan_uca.calistir i09` → `sonuclar/i09.json`; çizimler `output/uctan_uca/i09_K*.dxf|dwg|png`
(git dışı). Doğru plan onaylanmadan önceki sonuçlar; kullanıcı bir şeyi değiştirirse yeniden üretilir.

### 3.1 Okuma v3: 9 sayıdan 1 yer

- Florence'ın ham karo okumasında sayıların çoğu var ("7 m", "2 m", "4m", "5 m", "1.5", "3,5 m").
- Ama okuma v3'ün yer kümelemesi (`puanla_karo_qwen.tespitler`, 03–07 için konmuş **tek hane süzgeci**: tam kısmı tek
  basamaklı sayıyı atar) i09'un bütün sayılarını siliyor, çünkü hepsi tek basamaklı metre (7; 3,5; 8,5; 3; 1,5; 4; 2;
  5). Geriye 1 yer kalıyor ("3,5", alt sol, emin değil).
- **Metre krokilerinde okuma v3 bu haliyle çalışmıyor.** "Florence ürüne alınırken yapılacaklar" listesine eklenmeli
  (tek hane süzgeci birime bağlı olmalı; birim metre ise kapanmalı). Yöntem değiştirilmedi; CLAUDE.md listesine yazıldı.

### 3.2 Kâhin merdiveni

| Basamak | Aşama 2 sorusu (tür) | İskelet düzeltmesi | **Toplam** | Boy doğru (14) | Eksik | Sessiz hata | Başarı |
|---|---|---|---|---|---|---|---|
| K0 | 77 (boy 75, açı 1, okuma 1); 64'ü sahte duvar hakkında | 71 (64 sil + 7 ekle) | **148** (sahte duvar soruları olmadan 84) | 8 | 6 | 0 | hayır |
| K1 | 8 (boy 7, bağlama 1) | 0 | **8** | 14 | 0 | 0 | evet |
| K2 | 8 (boy 7, bağlama 1) | 0 | **8** | 14 | 0 | 0 | evet |
| K3a | 9 (bağlama 7, boy 2) | 0 | **9** | 14 | 0 | 0 | evet |
| K3 | 4 (boy 4) | 0 | **4** | 14 | 0 | 0 | evet |

**Kapı (ayrı, toplama karışmadı):** K0'da 6 açıklık adayı → 6 "kapı mı?" sorusu (kâhin: 3 kapı, 3 yok); doğru plandaki 6
açıklıktan 3'ü adaylarda yok → 3 kapı düzeltmesi. **Kapı toplamı 9.** K1–K3'te kapılar doğru iskeletten (0).

**Aşama 1 (K0):** 77 çizgili duvar bulundu, 13'ü doğruyla eşleşti, 64 sahte (ölçü çizgileri, ok uçları, ızgara
tikleri, yazı altı karalamalar), 7 doğru duvar eşsiz. 3 oda bulundu (doğru 7).

**DXF karşılaştırma (duvar yüzleri, ≤ 10 cm, ≤ 2°):**
- K1–K3: 16 doğru yüzün 14'ü eşleşiyor, eşleşenlerin hepsi ≤ 2 cm (ortalama 0,6–0,7 cm), açıklık 5/5.
- Kalan 2 yüz: B (bilinmez) kapı yerleri doğru planda ölçek varsayılanıyla, programda pikselden konuyor.
- **K0'da hizalama başarısız** (kayma 9 m; 35 program yüzünün 2'si eşleşti). K0 planı iskelet düzeltilmeden
  kullanılamaz: orta duvarın üst kısmı kaymış, sahte duvarlar sarkıyor (`output/uctan_uca/i09_K0.png`).
- "Boy" ölçütü bunu göremiyor: K0'da eşleşen 8 duvarın boyu doğru, sessiz hata 0. **Boy ölçütü konum hatasını
  ölçmüyor;** K0 için DXF karşılaştırması ve gözle bakış gerekli.

### 3.3 En çok hata üreten aşama (sayıyla): Aşama 1

| Pay | Yanlış/eksik duvar boyu (E) | Toplam soru + düzeltme |
|---|---|---|
| Aşama 1 (K0 → K1) | **6 → 0 (6/6)** | **148 → 8 (−140; sahte duvar soruları olmadan −76)** |
| Okuma değeri (K1 → K2) | 0 | 0 (bulunan tek yer zaten doğruydu) |
| Eksik sayılar (K2 → K3a) | 0 | +1 (7 boy sorusu 7 bağlama sorusuna dönüştü) |
| Bağlama (K3a → K3) | 0 | −5 |
| Kalan (K3: çözücü / kroki) | 0 | 4 (yazılmamış duvarlar: boy soruları) |

K0'daki 6 yanlış duvarın nedeni tek tek (hepsi Aşama 1):
- **Sahte kavşakla bölünme (4):** R2 (sağ, 5 m) ölçü çizgisi tikleriyle 5 parçaya; L1 ve L3 (sol) ikişer parçaya;
  O4 (orta) sahte bir yatay çizgiyle. Doğru duvarın tek bir eşi kalmıyor.
- **Kesikli sınır duvar sanıldı (2):** R3 ve B2 (teras): v4 kesikli çizgiyi duvar buldu; doğru planda çizgisiz sınır.

**Yorum (Claude):**
- i09'da hatanın tamamı Aşama 1'den. Doğru iskeletle hat, okuma neredeyse hiç çalışmasa da (9 sayıdan 1) başarı
  ölçütünü tutuyor: 8 soruyla bütün boylar doğru.
- Bu kâhinin iyimserliği: "boy" sorusunda kullanıcı sayıyı krokiden okuyup yazıyor (kâhin hep doğru yazıyor).
  Okuma kötüyken soru az görünse de kullanıcı işi el ile yazmaya kayıyor (K1'de 7 boy sorusu).
- Aşama 1'in asıl zararı sahte duvarların sayısından çok **sahte kavşaklar**: ölçü çizgileri duvarı kesince gerçek
  duvar parçalanıyor ve eşleşmiyor. Geliştirmede ölçülen F1 (~0,6) bu etkiyi kısmen gösteriyordu; uçtan uca bedeli
  çok daha büyük (148'e 8).
- Bağlama: bütün sayılar doğru okunsa bile 9 sayının 7'si için bağlama sorusu çıkıyor (K3a). i09'da sayılar dış
  ölçü çizgilerinde, duvardan uzakta; program hangi duvar olduğuna emin olamıyor.
- Tek kroki, internet krokisi, doğru planı bizim okumamız: genelleme yok. i02 ve i06 kullanıcı onayından sonra.

## 4. Sonuç: 2. oturum (i02, i06; i09 yeni çözümlemelerle yeniden) — doğru planlar kullanıcı onayı bekliyor

`python -m deneyler.uctan_uca.calistir i02 i06` ve `... i09` → `sonuclar/<kod>.json`. i09'un yeniden koşusu ilk koşuyla
aynı sayıları verdi (K0 148, K1 8, K2 8, K3a 9, K3 4). Okuma v3: i02 17 yer (19 sayının 17'si bulundu), i06 30 yer
(42 sayının 26'sı; 0 emin).

### 4.1 Kâhin merdiveni (toplam = Aşama 2 sorusu + iskelet düzeltmesi; boy: değeri bilinen duvarlar)

| Kroki | K0 (v4) | K0 (n5, iyimser) | K1 | K2 | K3a | K3 |
|---|---|---|---|---|---|---|
| i09 toplam | 148 | 111 | 8 | 8 | 9 | 4 |
| i09 boy doğru / sessiz | 8/14 / 0 | 10/14 / 0 | 14/14 / 0 | 14/14 / 0 | 14/14 / 0 | 14/14 / 0 |
| i02 toplam | 103 | 74 | 8 | 4 | 7 | 9 |
| i02 boy doğru / sessiz | 8/20 / 2 | 14/20 / 2 | 15/20 / 5 | 13/20 / 7 | 16/20 / 4 | **20/20 / 0** |
| i06 toplam | 151 | 102 | 25 | 24 | 31 | 1 |
| i06 boy doğru / sessiz | 1/8 / 1 | 1/8 / 2 | 1/8 / 7 | 2/8 / 6 | 0/8 / 8 | 6/8 / 2 |

**Kapı (ayrı):** "kapı mı?" sorusu + kapı düzeltmesi: i09 6 + 3, i02 12 + 3, i06 10 + 5 (n5: 6 + 2, 7 + 3, 4 + 4).

**Başarı ölçütü** (toplam ≤ 20, bilinen her duvar ≤ 2 cm, sessiz 0): i09 K1–K3; i02 yalnız K3; i06 hiçbir basamakta.

### 4.2 K0 işlemlerinin türleri (v4; neden × sil / ekle / soru; RAPOR 1.5 A)

| Neden | i09 | i02 | i06 | Toplam (402) |
|---|---|---|---|---|
| Sahte: gerçek duvar parçası (kopya, kısa parça, çift çizginin ikinci yüzü) — sil + soru | 22 + 22 | 34 + 26 | 22 + 17 | **143 (%36)** |
| Sahte: ölçü çizgisi — sil + soru | 20 + 19 | 0 | 40 + 30 | **109 (%27)** |
| Sahte: diğer (ızgara, pencere sembolü, karalama) | 18 + 18 | 5 + 5 | 1 + 2 | 49 (%12) |
| Sahte: kapı sembolü | 2 + 3 | 0 | 1 + 0 | 6 |
| Sahte: çizgisiz sınır (kesikli) | 2 + 2 | 0 | 0 | 4 |
| Sahte: yazı | 0 | 0 | 0 | 0 |
| Eksik: bölünmüş (ekle) | 6 | 10 | 7 | 23 (%6) |
| Eksik: birleşik | 0 | 0 | 0 | 0 |
| Eksik: kaçan (ekle) | 1 | 6 | 3 | 10 (%2) |
| Soru: gerçek duvar (açı, boy) | 12 | 10 | 2 | 24 |
| Soru: sayı (bağlama, okuma) | 1 | 7 | 26 | 34 |
| **K0 toplamı** | **148** | **103** | **151** | **402** |

i02'de ölçü çizgisi 0: A4 etiketinde i02 için tek ölçü çizgisi var (krokide ölçüler çizgisiz yazılmış).

### 4.3 Aşama 1'de neyi düzeltirsek ne kazanırız (karşı-olgusal K0 toplamı; kazanç = K0 − karşı-olgusal)

| Düzeltme | i09 | i02 | i06 | Toplam kazanç |
|---|---|---|---|---|
| Gerçek duvar boyunca sahte parçalar silinmiş | −43 | −58 | −49 | **−150** |
| Ölçü çizgisi sahteleri silinmiş | −40 | — | **−80** | **−120** |
| Bölünmüş / birleşik duvarlar doğru duvarla değiştirilmiş | −30 | −43 | −37 | −110 |
| "Diğer" sahteler silinmiş | −36 | −10 | −4 | −50 |
| Kapı sembolü sahteleri silinmiş | −5 | — | −2 | −7 |
| Kesikli sınır sahteleri silinmiş | −4 | — | — | −4 |
| Kaçan duvarlar eklenmiş | 0 | +2 | 0 | +2 |

Kazançlar toplanmaz (etkileşir). Okuma ve bağlama değişmedi.

### 4.4 Yorum (Claude)

- **Aşama 1'in sorunu duvarı bulamamak değil, fazladan ve parçalı çizgi.** Kaçan duvarı eklemek hiç kazandırmıyor
  (+2, 0, 0). İşlemlerin %63'ü iki kalemden geliyor:
  - gerçek duvar boyunca fazladan parçalar (kopya, kısa parça; i06'da çift çizgili duvarın ikinci yüzü);
  - duvar sanılan ölçü çizgileri.
- Bölünme düzeltmesi (−110) bunların bir kısmıyla örtüşüyor: aynı sorunun "gerçek duvar tek parça olsun" yüzü.
- **Ölçü çizgileri:** i06'da tek başına en büyük kalem (−80). i09'da ikinci (−40). i02'de yok (ölçüler çizgisiz).
- **En büyük kazanç için Aşama 1'de yapılacak iş (öneri):**
  1. çakışan / paralel yakın parçaları tek duvara indirmek (çift çizgide iki yüz → bir duvar + kalınlık);
  2. ölçü çizgisini duvardan ayırmak (tik / ok ucu, ince çizgi, sayıya yakınlık).
- **Gerçek veriyle ince ayar (n5, tohum 1, kroki dışarıda):** K0 toplamı 402 → 287 (−%29; i09 −37, i02 −29, i06 −49).
  - Boyu doğru duvar: i09 8 → 10, i02 8 → 14, i06 1 → 1.
  - Başarı ölçütünden hâlâ çok uzak (74–111 işlem).
  - Bu sayı iyimser (RAPOR 1.5 C): ince ayarın ayarları bu 6 kroki üstünde seçildi.
- **Doğru iskeletle de (K1–K3a) yeni sorunlar çıktı. Aşama 1 dışındaki üç hata, hepsi sessiz:**
  - **Birim (i02):** program krokinin birimini "cm" seçiyor. Alt sıradaki "3,5" ve "1,8" (metre) 3,5 ve 1,8 cm oluyor
    (A1, A2, Z2, U1: 178–525 cm sessiz hata). Bu, CLAUDE.md'deki "birimsiz değerlerde birim" maddesi.
  - **Dış toplam bağlama (i02, i06):** "1100" bir iç duvara (L2) soru sorulmadan bağlanıyor, 800 cm zincirleme sessiz
    hata (i02 K1, K2, n5). i06'da dış zincir ölçüleri (21 sayı) 20–31 bağlama sorusu üretiyor; yanlış bağlananlar 200–560 cm.
    Ürünün kısıt modelinde "dış ölçü" yok.
  - **Kalınlık (i06):** ürün yazılı kalınlıkları ("15", "10", "20") kullanmıyor, varsayımı (dış 25 / iç 10) uyguluyor.
    Doğru değer ve doğru iskeletle bile her duvar 5–15 cm kayıyor (K2), hepsi sessiz.
- **i06 K3'teki 2 hata (R, A2: 2,5 cm)** önceden yazılan çözücü kuralının sonucu (madde 2.3/6; teras alt kenarı 20 ile
  Ch2 alt duvarı 15 aynı düğümde). Doğru plana uydurulmadı.
- **"En çok hata üreten aşama" (sayıyla):**
  - İşlem sayısında üç krokide de Aşama 1: K0 → K1 farkı 140, 95, 126.
  - Yanlış boyda ise kroki kroki değişiyor:
    - i09: Aşama 1 (6/6);
    - i02: Aşama 1 7, bağlama + eksik sayı 7 (doğru değer okuma payı −2: değerler doğrulaşınca yanlış bağlama
      büyüdü);
    - i06: Aşama 1 0, okuma 1, bağlama + eksik sayı 4, çözücü 2. Doğru iskeletle de 7/8 yanlış; kalınlık ve dış ölçü
      bağlaması.
- Sınırlar:
  - 3 internet krokisi; doğru planlar bizim okumamız (onay bekliyor).
  - Kâhin iyimser: boy sorusunda hep doğru sayıyı yazıyor.
  - Toplam sahte duvar sorularını da sayıyor (üst sınır).

## 5. Dört düzeltme (a–d), 3. oturum — KURALLAR SONUÇLARDAN ÖNCE (2026-12-12)

Kullanıcı kararı (2026-12-12): i01, i07, i08'e geçilmez. Dört düzeltme bu dalda (main değişmez), her biri ayrı commit;
her birinin etkisi i09, i02, i06'da **K0 ve K1'de** ayrı ölçülür: toplam işlem, boyu doğru duvar, sessiz hata.
**Öncelik sessiz hatayı sıfıra indirmek; soru sayısı artsa bile sessiz hata yerine soru.** Düzeltmeler birikir
(a; a+b; a+b+c; a+b+c+d). K0 = v4 modeli, karşı-olgusal yok, n5 yok. Kâhin kuralları RAPOR 1.3 gibi; yeni soru
türleri aşağıda.

**Ürün kodu kuralı (karar, Claude):** `mimarlik/` değişmez (dalın kuralı). Düzeltmeler `deneyler/uctan_uca/`'da:
Aşama 1 son işlemi `paralel.py`; Aşama 2'nin alt sınıfı `asama2_ek.Aşama2E` (ürünün `Aşama2`'si içe aktarılır,
`cozu`'nun var olan "mesafe" kısıtı kullanılır). Ürüne alınması ayrı adım.

### 5.1 (a) Aşama 1 son işlemi: paralel ve çakışan parçalar → tek duvar + kalınlık

Ön bakış (ayar değil, sorunun boyutu; geliştirme krokilerinde): K0'daki "gerçek duvar parçası" sahtelerinin çoğu
doğru duvarın hattında (dik uzaklık ≤ 0,2 h) ve birbirini **ardışık** izliyor (kavşakta bölünme); aynı doğru duvar
boyunca **çakışan** (≥ 0,5 h bindiren) parça çifti 3 krokide 0; i06'da 0,4–0,56 h uzakta 5 parça (çift çizginin
ikinci yüzü olabilir). Sentetik doğrulamada (gercekci, 15 görüntü) çift çizgili 294 duvarın 262'si tek iskelet
çizgisi (v4 maskesi iki yüzü tek banda kapatıyor). Bu yüzden (a)'nın iki parçası var:

1. **Paralel birleştirme:** ham parçalarda (`cizgi.parcalar`, birleştirmeden ÖNCE), boyu ≥ 1 h iki parça: açı farkı
   ≤ A, kısa parçanın iki ucunun uzun parçanın doğrusuna uzaklığı 0,2 h ile D·h arasında, kısa parçanın ≥ %50'si
   uzun parçanın izdüşümüyle çakışıyor → iki yüzün **orta çizgisinde** tek parça (birleşik boy), kalınlık_px = dik
   uzaklık. Tekrarlı, en yakın çift önce. Sonra A5'in birleştirmesi (`parca_birlestir`) ve `iskelet_kur` değişmeden.
2. **Kalınlık etiketi:** her bulunan duvar için temizlenmiş maskenin genişliği (uzaklık dönüşümü × 2, duvarın orta
   %60'ında medyan). Genişlik ≥ W·h ya da duvar (1)'deki bir orta çizginin üstündeyse (≥ %50'si ≤ 0,3 h) → "cift"
   (kalınlık_px kaydedilir), değilse "tek". Aşama 2'de "cift" duvar ürün varsayımını alır (dış 25 / iç 10 cm; (d)
   yazılı kalınlığı okur).

**Ayar araması YALNIZ sentetik doğrulamada** (seviye_gercekci + seviye_el, `dogrulama` kümesi, 300 + 300; v4 olasılık
önbelleği). Geliştirme krokilerinde arama yok.
- Izgara: A ∈ {6, 10}°, D ∈ {0,75; 1; 1,5; 2; 3} → 10 ayar + "yok". W ∈ {0,15; 0,2; 0,25; 0,3; 0,35; 0,4; 0,5}.
- (1) seçimi: iki seviyenin duvar F1 ortalaması (`_f1`, A4 ölçümü) en yüksek ayar; "yok"tan en az 0,005 iyi
  değilse **paralel birleştirme yok**. 0,001 içindeki eşitlerden en dar (küçük D, sonra küçük A).
- (2) seçimi, seçilen (1) ile: eşleşen duvarlarda "kalınlıklı" (doğruda cift ya da tarali) / "tek" ayrımının dengeli
  doğruluğu en yüksek W; eşitlikte (0,005 içinde) büyük W (daha az "cift"). En iyi dengeli doğruluk < 0,75 ise
  **kalınlık etiketi yok** (her duvar "tek", bugünkü gibi).
- Seçim `paralel.json`'a yazılır ve geliştirme ölçümünden önce commit'lenir.

### 5.2 (b) Birim: sayı başına birim tahmini, emin değilse tek soru

Okunan her sayı (tek sayılı ölçü okuması) için, Aşama 2'ye girmeden önce:
1. Sayıya bitişik "m"/"M"/"cm" → o birim (kesin).
2. Birimsiz, değer ≥ 30 → cm (kesin; 30 m üstü oda/bina ölçüsü akla yatkın değil).
3. Birimsiz, değer < 5 (ondalık virgüllü "3,5", "1,8", "0,15" dahil) → m (kesin; 5 cm'den kısa duvar/parça yazılmaz).
4. Birimsiz, 5 ≤ değer < 30 → **oran sınaması**: krokinin ölçeği R = kesin birimli sayıların (en az 2) cm / piksel
   oranlarının medyanı (piksel: sayının ilk bağlama adayının iskeletteki piksel boyu). Sayının ilk adayına göre
   cm ya da m yorumundan biri R'nin 3 katı içindeyse o birim; değilse (ya da R yoksa) **emin değil**.
5. Emin olmayan sayı varsa **tek soru** (Aşama 2'nin ilk sorusu): "Bu krokide ölçüler metre mi, cm mi?" seçenekler
   m / cm / karışık. m ya da cm → emin olmayan bütün sayılar o birim. "karışık" → emin olmayan her sayı için ayrı soru
   ("'X' metre mi, cm mi?").
6. Sayının metni birimiyle Aşama 2'ye gider ("3,5" → "3,5m", "280" → "280cm"; adaylar aynı birimle); ürünün değer
   alternatifleri (virgül kaybı, m↔cm tek dönüşüm, ceza 1) değişmez.
- Kâhin: krokinin doğru sayılarının birimleri tekse o birim, birden çoksa "karışık"; sayı başına soru: kutusu en
  yakın doğru sayının birimi (yoksa krokinin ana birimi).

### 5.3 (c) Dış/toplam ölçü kısıtı; tutmayan sayı sessizce bağlanmaz

1. **Akla yatkınlık (iç duvar):** R (5.2'deki gibi, bütün sayıların ilk adayından medyan; en az 3 sayı) varsa, bir
   sayının bir iç hedefe bağlanma seçeneği yalnız değer / (hedefin piksel boyu × R) oranı [1/3, 3] içindeyse kalır.
2. **Dış ölçü adayı:** sayının yazı yönündeki eksene dik iki duvar (açı ≤ 10°) (W1, W2): sayı iki duvarın da ucunun
   ötesinde aynı tarafta (iki duvarın yayıldığı aralığın dışında) ve sayının yazı eksenindeki izdüşümü iki duvar
   arasında (± 1 h); oran D / (eksenler arası piksel × R) [1/1,5; 1,5] içinde. Orana en yakın 3 çift. Kısıt:
   ürünün "mesafe" kısıtı, **değer = D − t1 − t2** (dış yüzden dış yüze = eksenler arası + (t1 + t2)/2; zincirdeki
   parçalar ve aradaki kalınlıklar çözücüde kendiliğinden toplanır). Dış seçeneğin maliyeti iç seçeneğinkine +1
   ceza birimi (iç bağlama tutuyorsa o yeğlenir).
3. **Dış bağlama sorusuz kabul edilmez**, ancak diğer kısıtlarla doğrulanırsa (o sayı olmadan iki duvar arası
   belirli — değeri 100 cm kaydırınca artık > 10 cm — ve |artık| ≤ σ): değilse bağlama sorusu.
4. **Okuma sorusundan sonra bağlama:** ürün, okuması sorulan sayının bağlamasını bir daha sormuyor (i02'de "1100"ün
   iç duvara sessizce bağlanması). Okuma cevabından sonra bağlama doğrulanmıyorsa (ürünün `_dogrulaniyor`'u; dışta
   madde 3) bağlama sorusu.
5. **Hiçbir akla yatkın hedefi kalmayan sayı:** ürün sessizce kullanmıyordu. Özgün adayları varsa bağlama sorusu
   (özgün ilk 3 aday + dış adaylar + "hiçbiri"); cevap "hiçbiri" → kullanılmaz.
- Kâhin: dış seçenek için doğru planın geometrisinde (doğru çözüm) iki eşleşen doğru duvarın dış yüzden dış yüze
  uzaklığı yazılı değere ≤ max(2 cm, %1) yakınsa o seçenek; değilse ürünün kâhin kuralı (doğru hedef ya da "hiçbiri").

### 5.4 (d) Yazılı duvar kalınlığı

1. **Kalınlık sayısı:** tek sayılı okuma, cm değeri 5–50, yazı yönüne **dik** (açı farkı ≥ 60°) bir "cift" duvarın
   orta çizgisine kutu merkezinden ≤ 1 h (izdüşüm duvarın içinde); en yakın böyle duvarın kalınlığı. Bu sayı boy
   kısıtlarından çıkar.
2. Emin okuma → doğrudan kullanılır. Emin değil → soru "Bu duvarın kalınlığı kaç cm? (okunan: X)" (birim sorusundan
   sonra, diğer sorulardan önce). Kâhin: doğru planda eşleşen duvarın kalınlığı (doğru planın yazılı kalınlıkları,
   yoksa ürün varsayımı); duvar sahteyse "bilmiyorum" → okuma bırakılır, varsayım kalır.
3. Kalınlığı yazılı olmayan "cift" duvarlar ürün varsayımını (dış 25 / iç 10) alır ve sonuç dosyasında
   `kalinlik_varsayilan` listesinde raporlanır.

### 5.5 Ölçüm

`python -m deneyler.uctan_uca.calistir --duzeltme <a|ab|abc|abcd> i09 i02 i06` → `sonuclar/<kod>_<etiket>.json`
(K0 ve K1). Tablo: toplam (Aşama 2 soruları + sahte silme + eksik ekleme; yeni soru türleri dahil), boy doğru /
değeri bilinen duvar, sessiz hata (> 2 cm, sorusuz, belirsiz değil). Önce düzeltmesiz K0/K1 bu koşucuyla yeniden
(taban; 2. oturumun sayılarıyla aynı olmalı).

### 5.6 Sonuç (a–d), 2026-12-12

`python -m deneyler.uctan_uca.calistir --duzeltme <yok|a|ab|abc|abcd> i09 i02 i06`. Düzeltmesiz taban 2. oturumun
sayılarıyla aynı çıktı (bölüm 4). Toplam / boy doğru / sessiz:

| Etiket | i09 K0 | i09 K1 | i02 K0 | i02 K1 | i06 K0 | i06 K1 |
|---|---|---|---|---|---|---|
| yok (taban) | 148 / 8/14 / 0 | 8 / 14/14 / 0 | 103 / 8/20 / 2 | 8 / 15/20 / 5 | 151 / 1/8 / 1 | 25 / 1/8 / 7 |
| a | aynı | aynı | aynı | aynı | aynı | aynı |
| a+b | aynı | aynı | aynı | aynı | aynı | aynı |
| a+b+c | 149 / 8/14 / 0 | 8 / 14/14 / 0 | **118 / 10/20 / 0** | **14 / 20/20 / 0** | **180 / 2/8 / 0** | 28 / 1/8 / **7** |
| a+b+c+d | = a+b+c | = a+b+c | = a+b+c | = a+b+c | = a+b+c | = a+b+c |

Kapı ("kapı mı?" + kapı düzeltmesi) her satırda aynı: i09 6 + 3, i02 12 + 3, i06 10 + 5.

- **(a)** Sentetik seçim: paralel birleştirme yok (F1 kazancı 0,0042 < 0,005); kalınlık etiketi W = 0,5 h (dengeli
  doğruluk 0,906; ızgaranın üst ucu, ızgara genişletilmedi). "cift" etiketi: i09 4 (eşleşenlerden O1, doğruda
  tek), i02 2, i06 17 (eşleşen W4, W8, SL; üçü de doğruda cift). Sayılara etkisi yok: K0'da etiketin değdiği
  duvarların boyu başka nedenlerle (sahte / eksik parça) zaten yanlış ya da sorulu.
- **(b)** Hiçbir krokide birim sorusu gerekmedi (birim_belirsiz 0). i02 "3,5" artık m; ürünün değer alternatifleri
  350'yi zaten buluyordu, sonuç değişmedi.
- **(c)** i02'nin bütün sessiz hataları (K0 2, K1 5) soruya döndü; K1'de 20/20 duvar doğru (6 bağlama, 4 okuma,
  4 boy sorusu: 8 → 14 işlem). i06 K0 sessiz 1 → 0 (+29 işlem). **i06 K1'de 7 sessiz hata sürüyor** (5.7).
- **(d)** Hiçbir krokide yazılı kalınlık okunmadı (kalinlik_okunan boş): okuma v3 i06'da "15", "10", "20"yi
  ayrı sayı olarak vermiyor (çok sayılı okumalar "120 145", "240,100 10", "140 150 10"; ürün yalnız tek sayılı
  okumayı kullanıyor) ve i06'nın 30 okumasının 17'si "350" uydurması. Varsayım (dış 25 / iç 10) alan "cift"
  duvarlar (`kalinlik_varsayilan`): i09 K0 4 (b2_4, b2_5, b8_0, b25_0), i02 K0 2 (b16_0, b33_0), i06 K0 17,
  i06 K1 11 (U, L, R, A1, A2, M, W9, W4, W8, SL, ST; doğru planda bütün duvarlar). i09 ve i02 K1'de cift duvar yok.

### 5.7 (e) Değer denetimi bağlamadan sonra da; bağımsız doğrulama — KURAL SONUÇTAN ÖNCE (2026-12-12)

**Nereden çıktı (açıkça):** 5.6'dan sonra i06 K1'in 7 sessiz hatasının tanısı (geliştirme krokisinde; eşik yok,
ayar yok). İki genel boşluk bulundu; (c)'nin "sayı sessizce kullanılmaz" amacının eksik kalan iki yolu:
1. Ürün, **bağlaması sorulmuş** bir sayının değerini bir daha hiç denetlemiyor (`sorular`: `baglama:` sorulduysa
   atla). i06: y28 (okunan "350", uydurma) kâhinin cevabıyla L'nin 2. parçasına bağlandı, değeri sorulmadı;
   L 990 (doğru 875), kapanmayla M ve R de bozuldu (115, 110 cm). (c) madde 4'ün ters yönü.
2. **Aynı hedefe bağlı, emin olmayan iki okuma birbirini doğruluyor** (`_dogrulaniyor`: "bu sayı olmadan aynı boy
   çıkıyor mu" — diğer uydurma "350" çıkarıyor). i06: y17 + y20 (W9), y25 + y26 (U).

Kurallar (Aşama2E, bayrak "e"; ölçümden önce):
1. Bağlama sorusu cevaplanmış (hedef ≠ "hiçbiri"), değeri cevaplanmamış, emin olmayan sayı ürünün okuma kuralından
   geçer: çelişkili (|artık| > 3σ) ya da doğrulanmıyorsa **okuma sorusu** ("Bu sayı kaç?"). Kâhin: ürünün okuma
   kuralı (sayının değer alternatiflerinden krokide yazılı olan, RAPOR 1.3; konuma bakmaz). *Düzeltme, ölçümden önce:
   ilk yazımda yanlışlıkla "kutusuna en yakın doğru sayı" yazılmıştı.*
2. Bir sayının doğrulanmasında, o sayıyla birlikte **aynı hedefe (duvar / parça / dış çift) bağlı, emin olmayan
   ve değeri cevaplanmamış** diğer sayılar da çıkarılır (doğrulama yalnız bağımsız kaynakla: emin okuma, cevaplanmış
   değer, başka hedeflerin kısıtları, kapanma).
- Ölçüm: a+b+c+d+e (`abcde`), i09, i02, i06, K0 ve K1; 5.6'daki tabloyla karşılaştırılır. Beklenen yön: sessiz
  hata ↓, soru ↑. Temizlik ölçümü (bölüm 6) önceden yazıldığı gibi a–d üstünde kalır.

### 5.8 Sonuç (e), 2026-12-12

`--duzeltme abcde`. Toplam / boy doğru / sessiz (karşılaştırma: a+b+c+d, 5.6):

| | i09 K0 | i09 K1 | i02 K0 | i02 K1 | i06 K0 | i06 K1 |
|---|---|---|---|---|---|---|
| a+b+c+d | 149 / 8/14 / 0 | 8 / 14/14 / 0 | 118 / 10/20 / 0 | 14 / 20/20 / 0 | 180 / 2/8 / 0 | 28 / 1/8 / 7 |
| a+b+c+d+e | 149 / 8/14 / 0 | 9 / 14/14 / 0 | 118 / 10/20 / 0 | 14 / 20/20 / 0 | 180 / 2/8 / 0 | **38 / 2/8 / 6** |

- i06 K1: 10 soru daha (bağlama 20 → 24, okuma 5 → 10). Sessiz hata 7 → 6, ama **büyüklüğü 115 cm'den en çok
  10 cm'ye** indi: U 25 → 0, L 115 → 5, M 115 → 5, R 110 → 10, A2 22,5 → 2,5, A1 7,5, W8 7,5.
- **Kalan 6 sessiz hatanın hepsi kalınlık varsayımından** (doğru plan 15 / 10 / 20 cm, varsayım dış 25 / iç 10):
  yazılı kalınlıklar okunmadığı için (5.6 d) ürün varsayımı kullanıyor. Bu duvarlar `kalinlik_varsayilan`
  listesinde raporlanıyor (kullanıcıya görünür varsayım), ama soru sorulmadığı için ölçütte "sessiz" sayılıyor.
  Bunu sıfırlamak okumayla (çok sayılı okumadan kalınlık sayısını ayırmak) ya da "kalınlık varsayımı" sorusuyla
  olur; ikisi de yeni kural, uygulanmadı.
- i09 K1: 1 okuma sorusu eklendi ("3,5", bağlaması sorulmuş, tek kaynak).
- **i06 a+b+c / a+b+c+d K0 düzeltmesi:** 5.6'da 181 yazılmıştı. Aynı kodla tekrar koşu 180 verdi (okuma sorusu
  14 → 13); ilk koşu kod düzenlenirken başlamış olmalı. Sonuç dosyaları tekrar koşuyla değiştirildi, tablo
  düzeltildi.

### 5.9 (f) Kroki başına tek kalınlık sorusu — KURAL SONUÇTAN ÖNCE (kullanıcı kararı 4, 2026-12-12)

Kullanıcı kararı: yazılı kalınlık okunamıyorsa kroki başına **tek soru**: "Dış duvar kaç cm, iç duvar kaç cm?"
(varsayılan öneri 25 / 10). Çok sayılı okumadan kalınlık ayırmak şimdilik yapılmaz (bölüm 7).
1. Soru, Aşama 2'de "cift" olup kalınlığı yazılı/okunmuş olmayan en az bir duvar varsa sorulur (birim ve (d)'nin
   duvar başına kalınlık sorusundan sonra, diğer sorulardan önce); bir kez.
2. **Dış / iç ayrımı (yeni, ürününkinden farklı):** ürün "iki odaya değen = iç" sayıyor; kavşakta bölünmemiş
   duvarlarda (i06) dış duvar iki odaya değdiği için iç sayılıyor (U, L, R iç 10, A1, A2 dış 25). (f)'de: duvar
   boyunca %25, %50, %75 noktalarından iki yana 1 h kayan noktalardan biri hiçbir odanın çokgeninde değilse **dış**,
   değilse iç. Cevap yalnız varsayım alan duvarlara uygulanır.
3. Kâhin: doğru planın kalınlıkları (yazılı ya da plan dosyasında), aynı dış/iç ayrımı doğru iskelete uygulanır;
   dış ve iç için ayrı ayrı **en sık değer** (eşitlikte toplam piksel boyu büyük olan). Kullanıcının tek sayı
   vereceği varsayımı: i06'da dış 15 (teras alt kenarı 20 tek istisna), iç 10 (orta duvar ve W9 15 istisna).
4. Ölçüm: a+b+c+d+e+f (`abcdef`), i09, i02, i06, K0 ve K1. Asıl soru: i06 K1'de sessiz hata 0'a iniyor mu.

### 5.10 i06 ST ölçüm dışı (kullanıcı kararı 3, 2026-12-12)

`dondurma.json` onay alanında `olcum_disi: ["ST"]`. Ölçüm dışı duvar: K0'da eksikse "ekle" sayılmaz; K0 ve K1'de
hedefi bu duvar olan boy sorusu toplama girmez (boyu zaten bilinmez, boy doğruluğuna girmiyordu). Bulunan bir duvar
ona eşleşirse sahte sayılmaz (bugünkü gibi). Etkisi i06 toplamlarında ayrıca verilir; i06 için karşılaştırma satırı
(abcde) bu kuralla yeniden koşulur.

### 5.11 (g) Aynı değerli emin olmayan okumalar birbirini doğrulamaz — KURAL SONUÇTAN ÖNCE (2026-12-12)

**Nereden çıktı (açıkça):** (f)'nin i06 K1 ölçümü (5.12): sessiz hata sayısı 6'da kaldı ama U 25,8 ve A2 28,3 cm'e
çıktı. Tanı: y25 + y26 ("350", U'nun 2. parçası) ve y29 ("350", A2) uydurma "350"ler; farklı hedeflerde, ama aynı
odanın karşılıklı duvarları olduğu için **kapanma üzerinden birbirini doğruluyor**. (e) madde 2 yalnız aynı hedefi
kapsıyordu. (f)'den önce kalınlık varsayımı (dış 25 / iç 10) iki yanı 7,5 cm uyuşmaz yapıyordu → soru soruluyordu;
kalınlıklar 15'e eşitlenince uydurmalar tutarlı göründü, soru kalktı.
Kural (Aşama2E, bayrak "g"; eşik yok): bir sayının doğrulanmasında, **aynı değerle** (seçilen değer, ± 0,5 cm)
kullanılan, emin olmayan ve değeri cevaplanmamış bütün diğer sayılar da çıkarılır (hedef ne olursa olsun). Bedel:
gerçekten aynı ölçüyü taşıyan duvarlarda (iki eşit oda) soru artar.
Ölçüm: `abcdefg`, i09, i02, i06, K0 ve K1.

### 5.12 Sonuç (f) ve (g), i06 ST ölçüm dışı (2026-12-12)

Toplam / boy doğru / sessiz (i06 satırları 5.10 kuralıyla: ST eksikse eklenmez, ST boy sorusu sayılmaz):

| | i09 K0 | i09 K1 | i02 K0 | i02 K1 | i06 K0 | i06 K1 |
|---|---|---|---|---|---|---|
| a–e (5.8) | 149 / 8/14 / 0 | 9 / 14/14 / 0 | 118 / 10/20 / 0 | 14 / 20/20 / 0 | 180 / 2/8 / 0 | 38 / 2/8 / 6 |
| a–e, ST ölçüm dışı | = | = | = | = | **179** / 2/8 / 0 | **37** / 2/8 / 6 |
| a–f (kalınlık sorusu) | 150 / 8/14 / 0 | 9 / 14/14 / 0 | 119 / 10/20 / 0 | 14 / 20/20 / 0 | 180 / 2/8 / 0 | 32 / 2/8 / 6 |
| **a–g** | 150 / 8/14 / 0 | 9 / 14/14 / 0 | 123 / 10/20 / 0 | 14 / 20/20 / 0 | 180 / 2/8 / 0 | **38 / 3/8 / 5** |

En büyük sessiz hata (i06 K1): a–e 10 cm; a–f **28,3 cm** (U 25,8, A2 28,3); a–g **10 cm** (U 0, A2 2,5, A1 2,5,
L 5, M 5, R 10). Ortalama mutlak hata 4,7 → 9,6 → 3,1 cm.

- **(f) i06 K1'de sessiz hatayı sıfıra indirmedi.** Kâhinin tek cevabı dış 15 / iç 10. Soru sayısı 37 → 32, ama
  kalınlıklar eşitlenince farklı duvarlardaki uydurma "350"ler kapanma üzerinden birbirini doğruladı ve iki büyük
  sessiz hata çıktı (5.11'in tanısı). K0'da her krokiye +1 soru (i09 ve i02 tek çizgili, ama (a) K0'da birkaç
  duvarı "cift" etiketliyor; kâhin doğru planda cift duvar olmadığı için varsayımı onaylıyor: 25 / 10).
- **(g)** bu yolu kapattı: i06 K1 boy doğru 2 → 3/8, en büyük sessiz hata 10 cm. Bedel: i02 K0 +4 soru (119 → 123),
  i06 K1 +6 soru (32 → 38).
- **Kalan 5 sessiz hatanın kaynağı (tanı):** aynı koşu duvar başına doğru kalınlıkla yapılınca yalnız R 2,5 ve
  A2 2,5 cm kalıyor (çözücünün bilinen farkı, 2.3 madde 6). Yani L 5, M 5, R 10, A1 2,5 cm **tek cevabın kapsamadığı
  istisnalardan**: iç duvarlardan M ve W9 15 cm (cevap 10), dış duvarlardan A1 20 cm (cevap 15). Kroki başına tek
  soru bu krokide sessiz hatayı sıfıra indiremiyor; indirmenin yolu yazılı kalınlıkları okumak (bölüm 7) ya da
  istisnalar için ek soru (yeni kural, uygulanmadı).
- ST ölçüm dışı: i06 K0'da 1 eksik ekleme (ST bulunmamıştı), K1'de 1 boy sorusu sayılmadı.

## 6. Kural tabanlı temizlik (kullanıcı kararı 5, 3. oturum) — KURALLAR SONUÇLARDAN ÖNCE (2026-12-12)

Aşama 1 son işlemi, veri gerekmez (`temizlik.py`). Her kural ayrı commit; etkisi i09, i02, i06'da **yalnız K0'da**
(a–d açık) ayrı ayrı ve birikerek ölçülür: toplam işlem, **silinen gerçek duvar** (silinen ve temizlikten önce
doğru bir duvarla eşleşen), kural sorusu sayısı. Kurallar genel; **eşikler YALNIZ sentetik doğrulamada**
(`temizlik_ara.py`; gercekci + el, dogrulama 300 + 300; sayı kutuları sentetik etiketten, ideal okuyucu: iyimser).
Geliştirme krokisinde sayı kutuları okuma v3'ün bütün yerleri. Mürekkep: gri görüntüde uyarlamalı eşik (blok 2 h,
C = 15). h = Aşama 1'in h'si.

- **5a ölçü çizgisi** (üç ipucu birlikte): (i) sayı kutusunun merkezi çizginin doğrusuna ≤ S·h ve izdüşümü çizgi
  üstünde; (ii) boyu ≥ 2 h başka bir bulunan duvara paralel (≤ 10°), ondan 0,5 h – D·h uzakta, ≥ %50 örtüşen;
  (iii) bir ucunda tik (45°) ya da ok VEYA hiçbir ucu boyu ≥ K·h bir duvara (≤ 0,8 h) bağlanmıyor. Üçü birden →
  silinir. **Yalnız sayı var diye silinmez** (mimar: sayılar duvarın üstüne de yazılıyor). Izgara S ∈ {1,5; 3},
  D ∈ {4; 8}, K ∈ {2; 4}.
- **5b dış zarf:** maskenin (1 h kapama) en büyük dış konturu = zarf. Noktalarının ≥ %90'ı zarfın M·h genişletilmiş
  halinin dışında kalan ve en yakın zarf kenarına paralel (≤ 10°) çizgi → ölçü, silinir. Zarf dışında içi delikli
  (kapalı, alanı ≥ 4 h²) bir şeklin sınırındaki çizgiler (cumba, balkon, bahçe duvarı) **silinmez, sorulur**.
  Izgara M ∈ {0,5; 1; 2}.
- 5a ve 5b seçimi: sentetik duvar F1 ortalaması tabandan en çok 0,001 düşük ve silinen gerçek duvar ≤ eşleşen
  duvarların %1'i olan ayarlar içinde F1'i en yüksek; eşitlikte en az silen. Hiçbiri uymazsa kural kapalı.
  (Sentetikte ölçü çizgisi v4'te az duvar sanılıyor; bu yüzden ölçüt "zarar vermiyor" + en iyi F1.)
- **5c kesikli:** boyu ≥ 3 h çizginin orta kısmında (uçlardan 0,5 h içeride) mürekkep profili (± 0,25 h); boyu
  ≥ G·h en az N boşluk → **otomatik karar yok, "duvar mı?" sorusu**. Izgara N ∈ {2, 3, 4}, G ∈ {0,25; 0,4}. Seçim:
  pozitif = kesikli arsa çizgisiyle (`arsa_kesikli`) örtüşen eşleşmemiş çizgiler, negatif = doğru duvarla eşleşen
  çizgiler; TPR − FPR en yüksek, eşitlikte en az soru. Kroki başına soru sayısı raporlanır.
- **5d kapı / pencere / X** (mimar B-3, B-4, A-5):
  - Açıklık adayında (serbest uçlar arası boşluk) menteşe her iki uçta, yarıçap = boşluk boyu, iki yöne 10–80°
    yay; mürekkep kapsaması ≥ C → kapı. Kapı genişliği 80–120 (B-3): boşluğun ≤ 2 h yakınında bir sayı varsa ve
    80–120 değilse soru. Izgara C ∈ {0,4; 0,5; 0,6; 0,7}; seçim: sentetikte (aday doğru açıklıkla eşleşen) kapı
    kesinliği ≥ 0,95 olan ayarlardan en çok doğru kapı; yoksa yay kuralı kapalı.
  - Yay yoksa boşlukta (orta %70) duvara paralel ≥ 2 ince çizgi (kapsama ≥ 0,7, ± 0,6 h) → pencere (sabit eşik);
    sentetik pencere kesinliği < 0,90 ise pencere kuralı kapalı.
  - Kapı / pencere değilse bugünkü gibi "kapı mı?" sorusu. Kapı/pencere sorusu sayısı önceki sonuçla karşılaştırılır.
  - **X:** duvar gövdesinde (uçlardan ≥ 1 h) iki çapraz kol (±45°, 0,15–0,9 h) ikisi de kapsama ≥ 0,8 → duvar değil,
    silinir; ≥ 0,6 → sorulur. Sentetikte duvar üstü X yok (X yalnız oda içi harf): **eşik doğrulanmadı, sabit**.
- **Sorular ve kâhin:** "duvar mı?" (5b kapalı şekil, 5c, X): bulunan çizginin ortası bir doğru duvarın gövdesinde
  (≤ 1 h, ≤ 10°) ve o duvar çizgili → "duvar" (kalır); çizgisiz sınır ("yok") → "sınır" (çizgisiz kalır); değilse
  "hayır" (silinir). Her soru K0 toplamına 1 işlem. Yay/pencere ile emin sayılan açıklık sorulmaz; doğru planda
  orada açıklık yoksa "yanlış emin" ayrıca sayılır.
- Sıra: (a) etiketi → 5a → 5b → 5c → X → açıklık adayları → 5d kapı/pencere → odalar → Aşama 2 (b–d).

### 6.1 Sentetik seçim, 1. koşu ve 5b düzeltmesi (geliştirme ölçümünden ÖNCE, 2026-12-12)

Sentetik doğrulama (600 görüntü, taban F1 0,7614, eşleşen 13 120 duvar), önceden yazılan kurallarla:
- **5a kapalı:** her ayar F1'i düşürüyor ve %1 sınırını (131) aşan gerçek duvar siliyor (en dar ayar S 1,5 / D 4 /
  K 2: F1 0,7589, 653 silinen, 281'i gerçek). Sentetik krokilerde "sayı + paralel + bağlanmayan" ipuçları gerçek
  duvarlarda da sık (paralel duvarlar, oda içi sayılar).
- **5b kapalı (v1):** F1 0,665, 3 275 gerçek duvar siliniyor. Teşhis (ayar değil): duvar maskesi dış duvardaki
  kapı / pencere boşluklarında kopuk; "en büyük kapalı kontur" planın küçük bir parçası (örnekte görüntünün %2–4'ü).
  **Uygulama eksiği, düzeltildi (5b v2):** zarf çizilirken maskeye açıklık adaylarının dolguları (aynı hatta
  karşılıklı serbest uçlar arası 1–15 h; var olan kural, yeni eşik yok) eklenir. Seçim aynı ölçütle yeniden.
- **5c açık:** N = 2, G = 0,25 h (TPR 20/109 = 0,18, FPR 888/13 120 = 0,068; 600 görüntüde 1 117 soru). Zayıf ayırıcı.
- **5d yay kuralı kapalı:** hiçbir C'de kapı kesinliği 0,95'e ulaşmıyor (C 0,7: 612/675 = 0,907). **Pencere
  kuralı açık** (C 0,7 ile: 1 707/1 824 = 0,936 ≥ 0,90). Not: geliştirmede yay kuralı kapalı olduğu için pencere
  kuralı yaysız uygulanır (sentetikte yay önce bakılıyordu; küçük fark).
- **X (sabit eşik):** sentetikte 310 silme, **296'sı gerçek duvar** (büyük olasılıkla taralı duvarın çapraz
  tarama çizgileri X sanılıyor); 678 soru, 620'si gerçek duvar. Kurala göre sabit eşikle ölçülür; sentetik kanıt
  bu kuralın zararlı olduğunu gösteriyor (raporlanır).
- **Ek tanı (karar değil, yalnız bilgi):** seçimde kapanan 5a ve yay kuralı için geliştirme krokilerinde ayrıca
  "zorla açık" ölçüm (5a en dar ayar S 1,5 / D 4 / K 2; yay C 0,7), çünkü kullanıcı her kuralın etkisini görmek
  istiyor. Seçilen yapılandırma bu değildir.
- **5b v2 (açıklık dolgulu zarf), 2. koşu:** yine **kapalı**. F1 tabandan yüksek (M 0,5 ve 1: 0,7692; M 2: 0,7655;
  taban 0,7614) ama silinen gerçek duvar %1 sınırını (131) aşıyor (M 1: 1 311 silinen, 380'i gerçek; M 2: 1 138 /
  363). Zarf artık planın büyük kısmını kapsıyor ama zarf dışındaki gerçek duvarlar (dış duvarın ikinci yüzü,
  balkon/çıkıntı) da "zarfa paralel" sayılıyor. 5a, 5c, 5d seçimleri 1. koşuyla aynı.
- **Ek tanıya 5b de eklenir** (karar değil, yalnız bilgi; 5b v2 kapalı çıktığı için, geliştirme ölçümünden önce):
  zorla açık ayar M = 1 (F1'i en yüksek, eşitlikte az silen).
- Geliştirme ölçümü (yalnız K0, a–d açık, birikerek): `--duzeltme abcd_5a`, `abcd_5ab`, `abcd_5abc`, `abcd_5abcd`
  (seçilen yapılandırma: kapalı kurallar etkisiz, 5c ve pencere kuralı ve X açık) ve ek tanı `abcd_5abcdz`.

### 6.2 Geliştirme ölçümü (yalnız K0, a–d açık, birikerek), 2026-12-12

`--duzeltme abcd_5a … abcd_5abcd` (seçilen yapılandırma) ve `abcd_5abcdz` (ek tanı). Toplam işlem; silinen gerçek
duvar; kural sorusu; kapı ("kapı mı?" + düzeltme), yanlış emin:

| | i09 | i02 | i06 |
|---|---|---|---|
| a–d (temizliksiz) | 149; kapı 6 + 3 | 118; kapı 12 + 3 | 180; kapı 10 + 5 |
| + 5a (kapalı) | 149 | 118 | 180 |
| + 5b (kapalı) | 149 | 118 | 180 |
| + 5c | **146** (4 soru: 1 duvar, 3 hayır) | **122** (4 soru: 4 duvar) | **182** (4 soru: 3 duvar, 1 hayır) |
| + 5d (seçilen: pencere + X) | 146; kapı 6 + 3 | 122; kapı 12 + 3 | 182; kapı **8** + 5 |
| ek tanı (5a, 5b, yay zorla açık) | 146; kapı 6 + 3 | **115**; kapı 10 + 3 | **156**; kapı 4 + 5 |

- **Silinen gerçek duvar: her satırda, her krokide 0.** Yanlış emin kapı/pencere: 0. Sessiz hata: her satırda 0
  (Aşama 2 değişmedi).
- **5a** (seçimde kapalı; ek tanıda en dar ayar): üç krokide 0 silme. Üç ipucu birden geliştirme krokilerinde
  hiçbir çizgide birleşmedi.
- **5b** (seçimde kapalı): ek tanıda (M 1) i02 2, i06 12 çizgi silindi, hiçbiri gerçek duvar değil; i06 −26, i02 −7
  işlem. Sentetikte (v2) %1 sınırını aşan gerçek duvar sildiği için **kapalı kalır** (önceden yazılan ölçüt;
  geliştirme sonucuna göre açılmadı).
- **5c:** kroki başına 4 "duvar mı?" sorusu (i09 4, i02 4, i06 4). i09'da 3 sahte kesikli parça silindi (sahte
  silme −3, Aşama 2 sorusu −4, kural sorusu +4 = −3 net); i02'de 4 soru da gerçek duvar (+4 net); i06 +2 net. Sentetikteki gibi zayıf
  ayırıcı.
- **5d:** X 0 silme, 0 soru (sentetikteki zarar geliştirmede görünmedi). Pencere kuralı i06'da 2 açıklığı emin
  pencere yaptı (kapı sorusu 10 → 8, yanlış emin 0). Yay kuralı (ek tanı) i06 kapı sorusu 8 → 4, i02 12 → 10,
  yanlış emin 0; sentetikte kesinlik 0,907 < 0,95 olduğu için **kapalı kalır**.
- Önceki sonuçla kapı/pencere soru sayısı (önceki: i09 6 + 3, i02 12 + 3, i06 10 + 5): seçilen yapılandırmada
  i06 8 + 5, diğerleri aynı.

### 6.3 İki tanı ölçümü (kullanıcı kararı 5; karar değil, yalnız bilgi) — ÖLÇÜMDEN ÖNCE (2026-12-12)

Önceden yazılan ölçütler değişmez.

**a) Kapı yayı kuralı, sentetik doğrulamada ayrı:** yalnız yay kuralı (pencere kuralı ve X yok; aynı açıklık adayı ve
doğru açıklık eşleşmesi, aynı 80–120 sayı denetimi). Aynı ölçüt: kapı kesinliği ≥ 0,95 olan ayarlardan en çok doğru
kapı. Izgara C ∈ {0,4; 0,5; 0,6; 0,7} (6.1'deki) **ve uzatma C ∈ {0,8; 0,9}** (0,7 ızgaranın ucundaydı, kesinlik C
ile artıyordu). Ayrıca seviye başına (gercekci / el) ve yanlış emin kapıların dökümü (doğrusu pencere / açıklık
değil). **Karar kuralı (kullanıcı: "kendi ölçütünü geçerse aç"):** ölçütü geçen C varsa yay kuralı o C ile açılır
(`temizlik.json` "5d"); yalnız uzatmada geçerse de açılır ama raporda "ızgara uzatmasıyla" diye işaretlenir.
Açılırsa geliştirme krokilerinde K0 (seçilen yapılandırma) yeniden ölçülür.

**a-ek) Pencere kuralı yeni C ile yeniden (6.3 a'nın sonucundan sonra, geliştirme ölçümünden ÖNCE):** yay kuralı
C 0,9 ile açıldı (sonuç 6.4). Pencere denetimi yalnız yay sınamasını geçemeyen boşluklara uygulandığı için pencere
kesinliği C'ye bağlı; 6.1'de C 0,7 ile ölçülmüştü (0,936). Önceden yazılan kural (sentetik pencere kesinliği < 0,90
ise pencere kuralı kapalı) seçilen C 0,9 ile yeniden uygulanır (`yay_ara.py`, aynı adaylar).

**b) Paralel birleştirme (a) zorla açık, geliştirme krokileri K0:** sentetik F1'i en yüksek ayar (A 6°, D 2 h;
A 10° ile eşit, dar olan). Son yapılandırma (abcdef) ile aynı koşu, yalnız paralel birleştirme açık (`abcdefp`).
Raporlanan: toplam, sahte silme, eksik ekleme, fazladan parça türleri (`turler`: kopya / kısa / ikinci yüz …),
eşleşen doğru duvar ve **birleştirmeyle kaybolan gerçek duvar** (açıkken eşleşmeyen, kapalıyken eşleşen doğru duvar).

## 7. Sonra yapılacaklar

- **Çok sayılı okumadan kalınlık ayırmak** (kullanıcı kararı 4, şimdilik yapılmıyor): okuma v3 "140 150 10",
  "240,100 10" gibi birden çok sayıyı tek yer olarak veriyor; ürün yalnız tek sayılı okumayı kullanıyor, böylece
  yazılı kalınlıklar (i06: 15, 10, 20) hiç okunmuyor. Yerin içinde her sayıya kutu bölmek ya da kalınlık aralığındaki
  (5–50) sayıyı ayrı yer yapmak.
- Ürüne alınırken: dış/iç kalınlık ayrımı (5.9 madde 2) ürünün "iki odaya değen = iç" kuralının yerine.

### 6.4 Tanı sonuçları (2026-12-12)

**a) Kapı yayı kuralı, sentetik doğrulamada ayrı** (`sonuclar/yay_arama.json`; 600 görüntü, 4 100 açıklık adayı,
1 542 doğru kapı):

| C | emin kapı | doğru | kesinlik | yanlış: pencere / açıklık değil |
|---|---|---|---|---|
| 0,4 | 1 608 | 935 | 0,582 | 529 / 144 |
| 0,5 | 1 130 | 789 | 0,698 | 266 / 75 |
| 0,6 | 937 | 731 | 0,780 | 155 / 51 |
| 0,7 | 675 | 612 | 0,907 | 41 / 22 |
| 0,8 (uzatma) | 595 | 565 | 0,950 (0,9496) | 15 / 15 |
| **0,9 (uzatma)** | 513 | 504 | **0,983** | 2 / 7 |

- 0,4–0,7 satırları 6.1 ile birebir aynı (yay kuralı ayrı ölçülünce de). Seviye başına C 0,9: gercekci 244/248
  (0,984), el 260/265 (0,981). Yanlışların çoğu düşük C'de pencere (pencerenin ince çizgileri yay sanılıyor).
- **Ölçütü yalnız uzatmada C 0,9 geçti → yay kuralı açıldı, "ızgara uzatmasıyla"** (kullanıcı kararı 5a, önceden
  yazılan kural). Doğru kapıların 504/1 542'si (%33) emin; geri kalanı soru olarak kalır.
- **Pencere kuralı C 0,9 ile yeniden** (6.3 a-ek): 1 783/1 916 = 0,931 ≥ 0,90 → açık kalır.
- Geliştirme krokilerinde (son yapılandırma a–f + seçilen temizlik, `abcdef_5abc` → `abcdef_5abcd`): yay kuralı
  **hiçbir açıklığı emin kapı yapmadı** (i09 6 + 3, i02 12 + 3 aynı; i06 kapı sorusu 10 → 8 yine yalnız pencere
  kuralından, yanlış emin 0). Geliştirme krokilerinde kapı yayları C 0,9 kapsamasına ulaşmıyor (el çizimi yaylar
  eksik/kırık; sentetikte yay tam çember yayı).

| | i09 | i02 | i06 |
|---|---|---|---|
| a–f (temizliksiz) | 150; kapı 6 + 3 | 119; kapı 12 + 3 | 180; kapı 10 + 5 |
| + 5a, 5b (kapalı), 5c | 148 (4 soru) | 123 (4 soru) | 181 (4 soru) |
| + 5d (pencere + X + yay C 0,9) | 148; kapı 6 + 3 | 123; kapı 12 + 3 | 181; kapı 8 + 5 |

Silinen gerçek duvar her satırda 0; yanlış emin 0; sessiz hata 0. (a–g ile temizlik koşulmadı; (g) K0'da yalnız i02'yi
+4 değiştiriyor.)

**b) Paralel birleştirme zorla açık (A 6°, D 2 h), geliştirme K0** (`abcdef` → `abcdefp`): **üç krokide sonuç birebir
aynı** (toplam 150 / 119 / 180; eşleşen doğru duvar 13 / 17 / 3; sahte 64 / 39 / 64; eksik 7 / 16 / 9; işlem türleri
tablosu aynı). Ham parçalarda birleşen çift: i09 0, i02 0, i06 1 (72 parçadan; 0,63 h arayla) → fazladan parça
işlemleri ("gerçek duvar parçası" sil: 22 / 34 / 22) **hiç düşmedi**, **gerçek duvar silinmedi** (kaybolan eşleşme 0).
- **Sentetik ile gerçek arasındaki fark (yorum):** sentetikte de kazanç küçüktü (+0,004 F1); çünkü v4 maskesi çift
  çizginin iki yüzünü çoğunlukla tek banda kapatıyor (gercekci 294 çift duvarın 262'si tek iskelet çizgisi), birleşecek
  paralel çift az. Gerçek krokilerde fazladan parçalar başka bir türden: doğru duvarın **hattı üstünde**
  (≤ 0,2 h) ardışık parçalar (kavşakta bölünme) ve kısa kopyalar (5.1 ön bakış). Kural iki parçanın 0,2–2 h arayla
  **yan yana** ve ≥ %50 örtüşmesini istiyor; bu, gerçek krokilerdeki hataya uymuyor. i06'da ham parçalarda koşulu
  sağlayan tek çift var (0,63 h); 5.1'deki 0,4–0,56 h'lik 5 çift birleştirme sonrası duvarlar arasındaydı, ham
  parçalarda neden birleşmediklerine (boy / örtüşme) ayrıca bakılmadı. Sonuç: (a)'nın paralel birleştirme parçası doğru
  soruna yönelmiyor; kapalı kalması (seçim) maliyetsiz.
