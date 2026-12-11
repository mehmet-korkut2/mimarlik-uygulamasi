# Uçtan uca v1 (geliştirme krokileri): fotoğraf → Aşama 1 → okuma v3 → Aşama 2 → DWG

Dal `uctan-uca-v1` (`asama1-a4`'ten; **main'e birleştirilmez**). Plan: `docs/superpowers/plans/2026-12-11-uctan-uca-v1.md`.
Yalnız geliştirme krokileri (i01, i02, i06–i09; `krokiler.kroki_yolu` izin listesi). Test krokileri ve m01 açılmaz,
ürün kodu (`mimarlik/`) ve A5 adayının ayarları değişmez, görseller ve okuma çıktıları git'e girmez.

**Aşamalı (kullanıcı kararı 2026-12-11):** 1. oturum yalnız i09; kullanıcı i09'un doğru planını onaylayınca i02 ve
i06; i01, i07, i08 en sona.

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

## 2. Doğru planlar

### 2.1 i09 (Claude hazırladı 2026-12-12, fotoğraftan; KULLANICI ONAYI BEKLİYOR; yöntemden önce donduruldu)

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
