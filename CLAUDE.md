# Mimarlık Uygulaması — Proje Bağlamı ve Yol Haritası

> Bu dosya, projeyi her yeni sohbette / Claude Code oturumunda baştan anlatmamak için hazırlandı.
> Claude Code için: bu dosyayı repo köküne `CLAUDE.md` olarak koy (ya da `CLAUDE.md` içinden buna referans ver).

---

## 1. Ben ve çalışma şeklim

- **Mehmet Korkut**, İstanbul Gelişim Üniversitesi, Bilgisayar Mühendisliği 4. sınıf.
- Bildiğim diller: C++, Java, Python, C, Unity (C#). İngilizcem B2. **Bana Türkçe cevap ver.**
- Projeyi **tek başıma, sıfırdan** yapıyorum; ileride ekip gerekeceğini biliyorum.
- **Temelden, adım adım** ilerlemek istiyorum: her adımda ne yaptığımızı ve nedenini açıkla, büyük kod bloklarını tek seferde yığma.
- Bir şey önerdiğimde hemen onaylama; önce mantıklı mı diye değerlendir, **artılarını ve eksilerini** söyle.
- Alan danışmanlarım: bir **mimar** ve bir **iç mimar** (ailemden; onlardan "mimar" ve "iç mimar" diye bahset). Mimari kurallar, çizim standartları ve gerçek iş akışı konusunda onlara soruyorum.

## 2. Proje özeti

Mimarların ve iç mimarların çizim işini otomatikleştiren bir uygulama.

**Seçilen ilk ürün:** Mimarın **elle çizdiği planı** (kâğıt, fotoğraf ya da tarama) alıp **AutoCAD'de açılıp düzenlenebilen bir dosyaya** dönüştürmek.

**Uzun vadeli vizyon:** İç mimarın tüm işini kapsamak (konut, diş kliniği, okul, restoran, kafe vb.), modül modül.

### Planlanan sıra
1. **El çizimi → AutoCAD** (çekirdek ürün)
2. **AutoCAD çizimine mobilya/obje ekleme** (6 kişilik masa, yatak, kanepe vb. 2D bloklar). Bu, iç mimarın fikri.
3. **3D modelleme** (en son; bu konuda henüz pek fikrim yok)

## 3. Temel teknik kararlar (taslak, tartışmaya açık)

| Konu | Karar | Neden |
|---|---|---|
| Ana dil | **Python** | Görüntü işleme (OpenCV), ML ve DXF kütüphaneleri en olgun bu dilde |
| Çıktı formatı | **DXF** (`ezdxf` kütüphanesi) | AutoCAD DXF'i doğrudan açar ve düzenler. DWG kapalı bir format; gerekirse ODA File Converter ile DXF→DWG dönüşümü yapılır |
| Görüntü işleme | **OpenCV** | Ön işleme, çizgi/kontur tespiti |
| Yazı/ölçü okuma | Başta EasyOCR / Tesseract, sonra gerekirse özel model | Plandaki ölçüleri ve oda adlarını okumak için |
| Arayüz | Önce **komut satırı → basit web arayüzü** (FastAPI + basit frontend). Mobil/masaüstü uygulama sonra | Ben uygulama tarafına yakınım, ama çekirdek algoritma çalışmadan arayüze yatırım yapmak riskli. Backend aynı kalır, sonradan mobil arayüz eklenir (fotoğraf çekmek için mobil mantıklı) |
| Sürüm kontrolü | Git + GitHub (github.com/mehmet-korkut2) | |

## 4. Yol haritası

> **Ana başarı ölçütü, Faz 2–4 (karar 2026-11-28): "Kaç düzeltmede doğru plan?"**
> Programın taslağından, mimarın kabul ettiği doğru plana ulaşmak için gereken **kullanıcı düzeltmesi sayısı** ve
> **süresi**. Referans: mimar bir krokiyi AutoCAD'e elle **~1 saatte** aktarıyor (mimar, B-14); ürün bunun açıkça
> altında kalmalı. Düzeltme: bir sayıyı değiştirmek, bir sayının duvarını değiştirmek, bir "kapı mı?" /
> "emin değilim" sorusunu cevaplamak, bir duvar eklemek ya da silmek. Yardımcı ölçütler (nerede düzeltme
> gerektiğini açıklamak için): okuma (doğru / toplam sayı), bağlama, öğe bazlı kesinlik / duyarlılık / F1,
> boy RMSE ve konum MAE (`deneyler/literatur/sketch2bim.md`). Faz 4'teki düzeltme ekranı her düzeltmeyi ve süreyi
> kaydetmeli. 01–02 ve `ornekler/internet/` geometri doğruluğu için kullanılmaz (5.1).
>
> **Ölçüm v1 (2026-12-05) bu ölçütü ölçmedi:** katılımcılar tamamlanmış plana ulaşmadı (eksik sayı eklemediler,
> son kontrol yapmadılar), çünkü ekran bu görevi açıkça göstermiyordu. v1'in ölçtüğü şey "programın sorularını
> cevaplama süresi" (`deneyler/duzeltme_olcumu/RAPOR_v1.md`). Bir ölçüm ancak bitişteki liste doğru plansa bu
> ölçütü ölçer: v2'den itibaren süre ve düzeltme sayısı, son listenin **doğruluğuyla** (doğru / eksik /
> fazla-yanlış) birlikte okunur.

### Faz 0 — Hazırlık (1–2 hafta)
- [ ] Mimar ve iç mimarla görüşme: elle çizilmiş **gerçek örnek planlar** topla (en az 10–20 adet, farklı çizim stilleri).
- [ ] Onlardan şunları öğren: duvar kalınlıkları, kapı/pencere sembolleri, ölçek alışkanlıkları (1/50, 1/100), AutoCAD'de katman (layer) düzenleri.
- [ ] Her örnek plan için mümkünse **aynı planın AutoCAD versiyonunu** da iste (doğruluğu ölçmek için referans olur).
- [ ] Python ortamı kur: `venv`, `opencv-python`, `ezdxf`, `numpy`, `pytest`.
- [ ] GitHub reposunu aç, bu dosyayı `CLAUDE.md` olarak ekle.

**Bitti sayılır:** Klasörde örnek planlar var, ortam çalışıyor, repo açık.

### Faz 1 — DXF'i tanımak (1 hafta) — ✅ BİTTİ (2026-11-24)
- [x] `ezdxf` ile koddan basit bir DXF üret: dikdörtgen oda, duvar çizgileri, katmanlar (DUVAR, KAPI, PENCERE, ÖLÇÜ).
- [x] Dosyayı AutoCAD'de (veya ücretsiz bir DWG/DXF görüntüleyicide) açıp düzenlenebildiğini doğrula.
- [x] Birim ve ölçek mantığını öğren (DXF'te birim = mm/cm/m).
- [x] DWG çıktısı (mimar B-12): ODA File Converter ile AutoCAD 2013 biçimi; AutoCAD Web'de düzenlenebilir modda açıldı ve düzenlendi, ölçü yazıları, çizgi kalınlıkları ve Türkçe karakterler görünüyor (**doğrulandı, 2026-11-24**).

**Bitti sayılır:** Koddan ürettiğim bir oda planı AutoCAD'de düzgün açılıyor ve düzenlenebiliyor. → Sağlandı (DXF 2026-11-16, DWG 2026-11-24).

### Faz 2 — Tek oda krokisinden DXF'e (3–5 hafta)
> **Yaklaşım değişikliği (2026-11-16):** Gerçek röleve krokileri ölçekli değil; kâğıtta aynı boyda çizilmiş iki duvarın yanında 180 ve 140 yazabiliyor. Doğru bilgi **duvarların yanına yazılan sayılar**. Bu yüzden "bir ölçü gir, pikselden ölçekle" yaklaşımı bırakıldı: program krokiden duvarların **sırasını ve yönünü** çıkarır, **sayıları okur**, geometriyi sayılardan kurar. Sayı okuma (OCR) bu yüzden Faz 3'ten Faz 2'ye alındı.

Girdi: `ornekler/01_*`, `ornekler/02_*` (tek oda, tek çizgi, dik açılı, çizgili defter).
- [ ] Ön işleme: perspektif düzeltme, defterin çizgi/noktalarını temizleme, mürekkebi ayırma (renk ipucu: bazı krokilerde ölçüler farklı renkte).
- [ ] Duvar dizisini çıkarma: çizgi tespiti + 0°/90° yakalama → kapalı poligonun kenar sırası ve yönleri.
- [ ] Ölçü sayılarını okuma: el yazısı, virgüllü, yan/ters yazılmış. Klasik OCR (EasyOCR/Tesseract) ile görüntü anlayan bir yapay zekâ modelini 01–02 üzerinde karşılaştır; doğruluk, maliyet ve bağımlılık açısından seç.
- [ ] Sayıyı doğru duvarla eşleştirme (en yakın kenar, tick işareti).
- [ ] Geometriyi sayılardan kurma; şekil kapanmıyorsa (toplamlar tutmuyorsa) nerede tutmadığını göster.
- [ ] Kullanıcı onayı: okunan sayıların düzeltilebilir listesi. Hedef "%100 otomatik" değil, "taslak + hızlı düzeltme".
- [ ] Sonucu DXF'e yaz (Faz 1 modülü `mimarlik/dxf_yazici.py`).

**Bitti sayılır:** 01 ve 02 krokilerinin fotoğrafından, mimarın verdiği "doğru ölçülerle" aynı DXF çıkıyor; kullanıcı en fazla birkaç sayıyı düzeltiyor. (01–02 çizim hatalı çıktı: fotoğraftan doğru çıktı "kapanmıyor" uyarısı; kullanıcı mimarın düzelttiği sayıları girince plan kapanmalı.)

### Faz 3 — Çok odalı planlar ve semboller (4–8 hafta, en zor kısım)
Girdi: `ornekler/03_*` – `ornekler/07_*`.
- [ ] Çift çizgili / taralı duvarlar ve duvar kalınlığı.
- [ ] Kapı, pencere, kolon sembolleri (önce kural tabanlı, sonra gerekirse makine öğrenmesi).
- [ ] Eğik duvarlar; köşegen ölçülerle (kutu içindeki sayılar olabilir, mimara sorulacak) üçgenleme.
- [ ] Yükseklik notları (`H=`, `h1`, `h2`), kesikli çizgiler, oda adları.
- [ ] Birden fazla oda ve ortak duvarlar.
- [ ] Her öğeyi doğru katmana yerleştir.
- [ ] Kâğıt türleri (mimar, B-8: kareli, düz ve aydınger hepsi kullanılıyor): ön işleme hepsine dayanıklı olmalı (çizgi ve nokta silme). Şu an yalnız çizgili defter destekleniyor.
- [ ] Doğruluk ölçümü: mimarın verdiği "doğru cevap" ölçüleri / AutoCAD dosyalarıyla karşılaştır.

**Bitti sayılır:** Çıktı DXF'te duvar, kapı ve pencere ayrı katmanlarda; mimar dosyayı açınca "bunu düzeltmek sıfırdan çizmekten hızlı" diyor.

### Faz 4 — Kullanılabilir prototip (2–3 hafta)
> **Karar (2026-11-19):** Mobil uygulama yerine telefonda da çalışan web arayüzü. Telefon tarayıcısından kamerayla fotoğraf yüklenebilmeli; düzeltme ekranı bilgisayar için tasarlanmalı. Mimar gerçek kullanımda mobil uygulama isterse aynı backend'e bağlanan bir uygulama sonra eklenir.

- [ ] FastAPI ile backend: görsel yükle → DXF indir.
- [ ] Basit web arayüzü: yükleme, önizleme, okunan ölçüleri düzeltme, indirme.
- [ ] Düzeltme ekranı her düzeltmeyi ve süreyi kaydeder: ana başarı ölçütü "kaç düzeltmede doğru plan" (bölüm 4).
- [ ] Mimar ve iç mimara gerçek işlerinde denet, geri bildirim topla.

### Faz 5 — Mobilya/obje ekleme modülü
- [ ] 2D mobilya blok kütüphanesi (masa, yatak, kanepe, dolap vb.); iç mimardan standart ölçüler al.
- [ ] Mevcut bir DXF'i oku, odaları tespit et.
- [ ] Komutla ekleme: "salona 6 kişilik masa ekle" → doğru bloğu uygun konuma yerleştir.
- [ ] Sonra: yazılı komutları anlamak için LLM entegrasyonu.

### Faz 6 — 3D (uzun vade)
- [ ] 2D plandan duvarları yükselterek basit 3D model (extrude).
- [ ] Format seçenekleri: DXF 3D, IFC, ya da SketchUp/Blender'a aktarım. Bu fazda ayrıca araştırılacak.

## 5. Riskler ve dürüst değerlendirme

**Artılar**
- Gerçek bir problem: elle çizilen planı AutoCAD'e aktarmak zaman alan, sıkıcı bir iş.
- Alan uzmanlarına (mimar, iç mimar) doğrudan erişimim var; çoğu kişide bu yok.
- Modüler yapı: her faz kendi başına gösterilebilir bir çıktı. CV'ye ve portfolyoya yazılabilir.

**Eksiler / riskler**
- **El çizimi tanıma çok zor.** Çizim stilleri, eğri çizgiler ve kötü fotoğraflar doğruluğu çok düşürür. Çözüm: girdiyi kısıtla (kareli kâğıt, net fotoğraf, ölçek referansı) ve "%100 otomatik" yerine **"kullanıcının hızlıca düzelttiği yarı otomatik"** bir ürün hedefle.
- **Makine öğrenmesi için veri lazım.** Faz 3'te kural tabanlı yöntem yetmezse etiketli veri gerekecek; toplaması zaman alır.
- **Rakip çözümler var** (raster→vektör dönüştürücüler, AutoCAD'in kendi araçları). Farkımız mimari anlamlandırma (duvar/kapı/katman) olmalı. Faz 2'den önce rakipleri kısaca incele.
- **Kapsam şişmesi:** Faz 3 bitmeden 3D'ye veya mobil uygulamaya geçme.
- **Zaman:** Okul, bitirme projesi ve staj başvurularıyla paralel yürüyor; fazların süreleri tahmini.

## 5.1 Örnek çizimler

`ornekler/` klasöründe, zorluk sırasıyla adlandırılmış 7 gerçek röleve krokisi var (fotoğraf). **Klasör `.gitignore`'da: müşteri işi olabilir, GitHub'a gönderilmez.** Hiçbirinin AutoCAD karşılığı yok; doğrulama için mimardan 01 ve 02'nin "doğru ölçüleri" istenecek.

> **01 ve 02 çizim hatalı (mimar doğruladı, 2026-11-24).** Bunlar "çizim hatalı: kapanma kontrolü bunu yakalamalı" test vakasıdır (`tests/test_cizim_hatali.py`). **Okuma ve bağlama ölçümünde geçerli** (krokide yazan sayıyla ölçülür, çizim hatası yazılanı değiştirmez); **geometri, kapanma ve DXF doğruluğunda kullanılmaz.** Mimardan düzeltilmiş ölçüler istendi; gelince 01–02'nin "doğru hali" test verisi olarak eklenecek. 01–02'ye göre konmuş kurallar ve çizim hatasından etkilenip etkilenmedikleri: `deneyler/cizim_hatasi/RAPOR.md`.

| Dosya | Zorluk | Not |
|---|---|---|
| `01_kolay_tek_oda_180x140.jpg` | Kolay | Tek oda, tek çizgi, dik açılı. 15/90/10 doğru okunmuş (mimar). **Çizim hatalı** (mimar doğruladı): toplamlar tutmuyor (yatay 40, dikey 53 cm). **01: şekil yanlış** (mimar, 24.11.2026: programın çıkardığı plan şekli doğru değil) |
| `02_kolay_tek_oda_300x240.jpg` | Kolay | Tek oda, tek çizgi, dik açılı. **Çizim hatalı** (mimar doğruladı): toplamlar tutmuyor (yatay 48, dikey 60 cm). **02: plan şekli mimar tarafından doğru bulundu (24.11.2026), 162→102 okuma hatası hariç** (sol üst girinti, 45/45 basamağı, alt 40'lık girinti, kapı; AutoCAD Web'de DWG üzerinden) |
| `03_orta_egik_duvar.jpg` | Orta | Eğik duvar, kapılar, kesikli çizgi, `h1`/`h2` |
| `04_orta_oda2_wc.jpg` | Orta | Taralı çift çizgili duvarlar, WC, iki oda |
| `05_zor_oda3_balkon.jpg` | Zor | Çok ölçü, köşegenler (kutu içinde), iki renk |
| `06_zor_salon_balkon.jpg` | Zor | Çok oda, köşegenler, kolonlar |
| `07_zor_sauna_yan_cekilmis.jpg` | Zor | Yan çekilmiş, ölçüler kırmızı, duvarlar mavi |

**`ornekler/internet/`** (2026-11-28): internetten bulunan krokiler; her birinin kaynak bağlantısı aynı klasördeki `kaynaklar.txt`'de. Yalnız bağlantıları içeren kopyası depoda: `deneyler/internet_krokileri/kaynaklar.txt` (`python -m araclar.kaynak_baglantilari` ile güncellenir). Klasör `.gitignore`'da (telif başkasının, GitHub'a gönderilmez). **Yalnız okuma (OCR, sayı–duvar bağlama) ve sağlamlık testi için kullanılır; geometri doğruluğu için kullanılmaz** (doğru ölçüleri ve çizenin niyeti bilinmiyor).

## 6. Claude'a notlar

- Şu an hangi fazda olduğumu her oturumun başında söyleyeceğim. Söylemezsem sor.
- Kodu küçük, test edilebilir parçalar halinde yaz; her parça için nasıl test edeceğimi göster.
- Kütüphane veya yaklaşım seçerken alternatifleri kısaca karşılaştır.
- Mimari bir varsayım yapman gerektiğinde (duvar kalınlığı, sembol vb.) bunu belirt; mimara/iç mimara danışmam gereken soruları listele.

### Okuma v3 (karar 2026-12-06): A/B kararının yerine

> Ölçüm v1'deki "okuma A (Florence-2)" kararının yerini alır. Kaynak: `deneyler/okuma_modelleri/RAPOR.md` bölüm 2b ve 5.

- **Florence-2 karolu okuma yeri bulur, GLM-OCR (`zai-org/GLM-OCR`, MIT ağırlık / Apache-2.0 kod) kesiti okur.**
- GLM tek sayı okursa değer onun, değilse Florence'ın 1. adayı; GLM'nin okuduğu diğer sayılar aday.
- **Emin** yalnız Florence'ın 1. adayı ve GLM aynı tek sayıyı okursa.
- GTX 1650'de iki model birlikte sığıyor ama sınırda (3,88/4,0 GB): sırayla çalıştırılır.
- Ölçüm v2'nin okumaları v3 ile hazırlanır (`python deneyler/okuma_modelleri/okuma_v3.py mimar_evi`); ekranın
  davranışı değişmez. Ekran yalnız A/B kaynağı kabul ettiği için v3 okuması `<kod>_A.json` ve `_B.json`'a aynı içerikle
  yazılır (v2'de A = B = v3).
- 03–07'de uçtan uca: doğru 65 → 72/147, fazla 77 → 69, emin kesin yanlış 11 → 5, **soru 86 → 107**. Darboğaz artık
  yer bulma (Florence).
- Ürün koduna (`mimarlik/`) alınması ayrı adım; "Florence ürüne alınırken yapılacaklar" listesi geçerli.

### Florence ürüne alınırken yapılacaklar (2026-12-06, internet krokileri bulguları)

> **Şimdi uygulanmayacak; ölçüm sürümü (`olcum-v1`, `olcum-v2`) değişmez.** Florence (A) okuma katmanı ürüne alınırken
> yapılacaklar; kaynak `deneyler/internet_krokileri/RAPOR.md` bölüm 3.

- [ ] **Akla yatkınlık kontrolü:** birimi m olan değer > 30 ya da cm değeri krokinin geri kalanından ~10 kat büyükse
  "emin değil" (virgül kaybı: "3,5m" → "35m", "529,5" → "5295"; birim çevrimiyle 10 kat yanlış ölçü olur).
- [ ] **Eğik çizgi → virgül:** "0/15", "9/15" gibi okumalar kalemle yazılmış virgül ("0,15"); düzeltilmeli. **0,xx
  değerler ayrıştırılmalı** (03–07 ayrıştırıcısı `puanla_03_07.sayilar` tam kısmı 0 olanı atıyor; metrik zincirde
  duvar kalınlıkları kaybolur). Örnek: `deneyler/internet_krokileri/puanla.ayristir`.
- [ ] **Tek hane süzgeci birime bağlı olmalı** (uçtan uca v1, i09, 2026-12-12): okuma v3'ün yer kümelemesi
  (`puanla_karo_qwen.tespitler`, 03–07 cm krokileri için) tam kısmı tek basamaklı sayıyı atıyor. **Birim metre ise
  süzgeç kapanmalı:** i09'da 9 sayının hepsi tek basamaklı metre (7; 3,5; 2; …), 1 yer kaldı. Şimdi düzeltilmedi
  (`deneyler/uctan_uca/RAPOR.md` 3.1).
- [ ] **~700 px altı fotoğraf:** "fotoğraf çok küçük" uyarısı (i06 344 px: 8/42, "350" uydurması).
- [ ] **Birimsiz değerlerde birim:** sayıya bitişik "m"/"M" iyi okunuyor; birimsiz değerin birimi krokinin genelinden
  (baskın birim, değerin büyüklüğü) çıkarılmalı; karışık krokide (i01, i02) sorulmalı. Mimarın cevabı: görüşme 2, A-10.

## Nerede kaldık (2026-12-06; birkaç gün ara, hocayla görüşmeden sonra devam)

- **Faz 3 yöntem v2** (dal `faz3-prototip`, `deneyler/faz3_v2/RAPOR.md`): kullanıcının duvar çizdiği ekran, kâhinli
  benzetimde 01–04 ve i04 başarılı, sessiz hata yok; tarayıcıda 02 baştan sona doğru DWG. **Ancak kullanıcının duvar
  çizdiği ekran ana akış değil (kullanıcı kararı, 2026-12-06); Görev 7 tekrarı yapılmayacak.** Saklı test
  (`ornekler/mimar_evi/`, m01) çalıştırılmadı; m01 için yalnız okuma v3 verisi var (içeriğine bakılmadı).
- **CubiCasa5K hazır modeli** (dal `cubicasa-deney`, `deneyler/cubicasa/RAPOR.md`): güncel PyTorch'ta çalışıyor;
  duvar F1 el krokilerinde ~0,25 (ortalama 0,247; v1 Aşama 1 0,256; defter krokilerinde 01–03'te 0), temiz çizimde
  (i05) 0,83. **Lisans NC** (kod CC BY-NC 4.0, veri CC BY-NC-SA 4.0): ürüne alınamaz. **Sonuç: otomatik duvar bulma
  için kendi verimizle eğitim gerekli.**
- Açık: 05–06 doğru bağlamaları (mimar görüşmesi 2, D5), i03 zincir ölçü, yanlış öneri duvarları; pilot3 ve
  `olcum-v2` bekliyor; birleştirilmemiş dallar: `faz3-prototip`, `cubicasa-deney` (main'e birleştirme kullanıcı
  onayıyla).
- **Yeni iş başlatılmayacak**; sonraki adım hocayla görüşmeden sonra belirlenecek.

## 7. İlerleme günlüğü

| Tarih | Faz | Ne yapıldı | Sonraki adım |
|---|---|---|---|
| 2026-11-14 | 0 | Yol haritası hazırlandı | Mimar ve iç mimardan örnek el çizimleri toplamak |
| 2026-11-15 | 0 | Claude Code + Superpowers kuruldu, proje klasörü ve CLAUDE.md oluşturuldu | Git reposu, Python ortamı |
| 2026-11-15 | 1 | DXF yazıcı modülü (`mimarlik/dxf_yazici.py`) + örnek oda demosu, 27 test geçiyor | `output/oda_demo.dxf` AutoCAD'de açılıp bir duvar ve bir ölçü düzenlenecek (mimar); açık sorular mimara |
| 2026-11-16 | 1 | Bağımsız inceleme düzeltmeleri (NaN/sonsuz, yay/ölçü doğrulaması, zoom extents) + AutoCAD Web'de bulunan hata: ölçü yazıları görünmüyordu (`dimtxsty` boş, `$DIMSTYLE` yok) → düzeltildi, 43 test geçiyor. Ders: `audit()` temiz ≠ AutoCAD'de doğru | Yeni `oda_demo.dxf`'te 450/350 yazılarını AutoCAD Web'de kontrol et; mimarla elle doğrulama |
| 2026-11-16 | 0→2 | 7 gerçek röleve krokisi alındı (`ornekler/`). Krokiler ölçekli değil → Faz 2 yaklaşımı değişti: geometri yazılı ölçülerden kurulacak, OCR Faz 2'ye alındı | Mimara: 01–02'nin doğru ölçüleri ve yazım alışkanlıkları (kutu içi sayılar, `H=`, kesikli çizgi) |
| 2026-11-16 | 2 | OCR deneyi (`deneyler/ocr_karsilastirma/RAPOR.md`), 01–02 / 24 sayı: EasyOCR 5/24, Gemini 3.6 Flash 24/24, Qwen3-VL 4B (yerel) 22–23/24. Gemini 3.8 Flash ücretsiz katmanda sürekli 503. Fark küçük → yerel yol (Qwen3-VL 4B) öneriliyor | Qwen'den sayıların konumunu da almak (sayı–duvar eşleştirme); duvar toplamı kontrolü; 03–07 ile tekrar (mimarın doğru cevaplarıyla) |
| 2026-11-16 | 1 | AutoCAD testi geçti: `oda_demo.dxf` açılıyor, 4 katman var, birim cm, duvar ve ölçü düzenlenebiliyor. Faz 1 şimdilik açık bırakıldı | — |
| 2026-11-17 | 2 | Konum deneyi (`deneyler/konum_deneyi/RAPOR.md`): Qwen3-VL 4B'den sayı + kutu. Okuma düşmedi (22/24/22, dün 23/22/22) ama fazla sayı 1→3–5, süre ~2 kat. Kutular 01'de %58, 02'de %14 tam doğru; eşleştirme için tek başına güvenilmez. `102→162` hatasında kutu yazının hemen yanında | Kes–büyüt–tekrar okut; konumu ayrı bir yazı bulucuyla (EasyOCR/CRAFT, OpenCV) bulup okumayı Qwen'e bırakmayı dene |
| 2026-11-17 | 2 | Bul–kes–okut (`deneyler/bul_kes_okut/`): gerçek kutulardan kesitle okuma 15/14/14 → bütün fotoğraftan kötü, bulucuya geçilmedi. Çizgi silme (`deneyler/cizgi_silme/`): defter çizgileri renkle silinince 23/23/23 (dün 23/22/22), `102→162` sürdü (çizgi değil, sayıdan geçen ölçü işareti). **OCR iyileştirmesi bırakıldı;** kalan hataları kullanıcı onayı + duvar toplamı kontrolü yakalayacak | Sayı–duvar eşleştirme tasarımı |
| 2026-11-18 | 2 | Sayı–duvar eşleştirme (`deneyler/eslestirme/RAPOR.md`): `mimarlik/` kenar bulma, sayı bölgeleri, değer atama, bağlama (99 test). Gerçek kenarlarla Y2 (Qwen'e numaralı parçaları sormak, karışık numara) 18–19/24 ≈ geometrik yolun (Y1) üst sınırı 19; Y1 gerçekçi 10–14/24. Karar, Y2 bulunan kenarlarla ölçülünce | Y2'yi **bulunan** kenarlarla ölçmek; kenar bulmada kısa parçalar (01 `10/90/15`, kısa tireler) |
| 2026-11-18 | 2 | Y2 bulunan kenarlarla: 13/17/12 /24 (Y1 gerçekçi 13/14/10); tavan kenar bulma (17/24). **Karar:** iki yol birleşir — ölçü tiresi bulunan sayılar geometrik (9/9 doğru), diğerleri Y2; çelişkide ya da Y2 gürültü parçasına değer yazınca kullanıcıya sorulur. Kenar bulma mimar görüşmesine kadar beklemede. Dal `sayi-duvar-eslestirme` main'e birleştirilmedi | Mimara: M1–M5 (`deneyler/eslestirme/RAPOR.md`), özellikle `15/90/10` ve `15/9-0/40`'ın anlamı |
| 2026-11-19 | 4 | **Karar:** mobil uygulama yerine telefonda da çalışan web arayüzü (telefon tarayıcısından kamerayla yükleme; düzeltme ekranı bilgisayar için). Mobil uygulama ancak mimar gerçek kullanımda isterse, aynı backend'e bağlanarak sonra | — |
| 2026-11-19 | 2 | Uçtan uca iskelet: `python -m mimarlik.kroki <fotoğraf>` → DXF + JSON (`okuma`, `birlestirme`, `geometri`, `plan_cizimi`; mimara bağlı kurallar tek dosyada: `mimarlik/varsayimlar.py`; yeni KONTROL katmanı; 148 test). 02: DXF çıkıyor ama kapanmıyor (yatay 57, dikey 85 cm; `102→162` ve kenar bulma hataları), 18 ölçünün 7'si "emin". 01: dış kontur bulunamadı (bilinen), bulunan kenarlar KONTROL'de. Qwen ~3–4 dk/kroki. Çelişki kuralı tiresiz sayılarda da uygulanıyor (Y2 ≠ en yakın parça → emin değil) | Mimarın cevabıyla `varsayimlar.py`; sonra kenar bulma (01 konturu) |
| 2026-11-24 | 2 | Mimarın cevapları (`mimar-cevaplari`, main'e birleştirildi): S3 = B, X iptali, hata analizi (`deneyler/hata_analizi/`), kapı boşluğu kuralı (etiket → okunan sayı → ölçek): 01'in dış konturu ilk kez bulundu, 02'ninki geri geldi; kapı sayısı açıklığa bağlanır (02 bağlama 12/14). Gerçek değerlerle bile 01 (40/53 cm) ve 02 (48/60 cm) kapanmıyor; iç duvar kalınlığıyla açıklanamadı (`deneyler/kapi_kurali/RAPOR.md`). Sonra: katman çizgi kalınlıkları (B-10), DWG çıktısı ODA File Converter ile, AutoCAD 2017 uyumlu R2013 (B-11, B-12) | Mimara: kapanma farkı, dış duvar kalınlığı; ODA File Converter kurulup DWG AutoCAD'de denenecek |
| 2026-11-24 | 2 | **Mimar 01 ve 02'yi hatalı çizdiğini doğruladı:** toplamların tutmaması yorumdan değil çizimden. Kapanma kontrolü gerçek hatayı yakalamış. 01–02 "çizim hatalı" test vakası (`tests/test_cizim_hatali.py`): okuma/bağlama ölçümünde geçerli, geometri/kapanma/DXF doğruluğunda kullanılmıyor. Kapanmadan hesaplanan kenar artık farkı gizlemiyor: o eksen "doğrulanamadı", kenar KONTROL'de işaretli (02'nin yanlış bağlamayla "0/0 kapanan" örneği artık doğrulanamadı). 01–02'ye göre konmuş kurallar değerlendirildi (`deneyler/cizim_hatasi/RAPOR.md`): kapanmadan kenar hesaplama, ölçek, ölçekten kapı ve "120 sol" kuralı etkilenmiş olabilir; görsel eşikler etkilenmez | Mimardan 01–02'nin düzeltilmiş ölçüleri → "doğru hal" test verisi; sonra A grubu kurallar yeniden değerlendirilecek |
| 2026-11-24 | 2 | **DWG AutoCAD Web'de doğrulandı:** düzenlenebilir açılıyor, ölçü yazıları ve çizgi kalınlıkları görünüyor. İki sorun düzeltildi: Türkçe karakterler "?" çıkıyordu (txt.shx; metin DWG'de doğruydu) → bütün yazılar TrueType Arial; KONTROL notları planın üstüne yığılıyordu → planda numaralı daire, tam metin planın sağında liste. ODA File Converter `Program Files/ODA` altındaki en yeni sürümden kendiliğinden bulunuyor | Kullanıcı yeni DWG'leri AutoCAD Web'de tekrar kontrol edecek; sonra main'e birleştirme |
| 2026-11-24 | 1→2 | **Faz 1 bitti:** DWG AutoCAD'de açılıp düzenlendi (doğrulandı). Mimar AutoCAD Web'de baktı: **02: plan şekli mimar tarafından doğru bulundu (24.11.2026), 162→102 okuma hatası hariç. 01: şekil yanlış.** `mimar-cevaplari` main'e birleştirildi | 01'in şeklinin nerede yanlış olduğunu bulmak; mimardan 01–02'nin düzeltilmiş ölçüleri |
| 2026-11-24 | 2 | 01'in şekil analizi (`deneyler/sekil_01/`): sıra/yön doğru, "merdiven" değer atamadaki kaymadan. Ö1: Qwen koordinat dönüşümü doğru (sentetik test), kayma modelin belirsizliği. Ö2: değer atama ≤ 1 h, "emin" ≤ 0,5 h (yanlış atama 67 → 29 / 193; "emin" isabeti 01'de 1/1, 02'de 5/6–8/10). **Ölçekten kapı kaldırıldı** (krokiler ölçeksiz; ölçek kayınca 02'nin girinti ağzı kapı sanıldı); kanıtsız boşluk "kapı mı?" diye soruluyor. Y2'yi zayıf kapı ipucu saymak denendi, geri alındı. 02: onaylı 12 kenarlı şekil birebir korunuyor. 01: kapı kanıtı yok → kontursuz (eski kapı şans eseriymiş) | 01–02'de yeni ayar yok; Ö3, Ö4, Ö5 yeni test krokileriyle |
| 2026-11-28 | 2 | Literatür: Sketch2BIM (arXiv 2510.20838) incelendi (`deneyler/literatur/sketch2bim.md`): GPT-5 çok ajanlı, tabletle çizilmiş 10 plan, ölçü okuma ve sayı–duvar bağlama anlatılmamış/ölçülmemiş, geometri pikselden; veri "talep üzerine", kod yok. Alınabilecekler: öğe bazlı Macar eşleştirme + P/R/F1 + boy RMSE / konum MAE + düzeltme sayısı ölçütü, yazılı JSON şeması ve deterministik doğrulayıcı. `ornekler/internet/` açıldı (yalnız okuma ve sağlamlık testi) | Yeni test krokileriyle ölçüm altyapısı (düzeltme sayısı dahil) |
| 2026-11-28 | 2–4 | **Ana başarı ölçütü belirlendi: "kaç düzeltmede doğru plan"** (düzeltme sayısı + süre; referans mimarın elle ~1 saat, B-14). README'ye "İlgili çalışmalar" (Sketch2BIM). İnternet krokilerinin kaynak bağlantıları için `araclar/kaynak_baglantilari.py` → `deneyler/internet_krokileri/kaynaklar.txt` | İnternet krokileriyle okuma/sağlamlık ölçümü; mimardan yeni test krokileri ve 01–02'nin düzeltilmiş ölçüleri |
| 2026-11-28 | 2 | Değer → bölge deneyi (`deneyler/konum_florence/RAPOR.md`, ürün kodu değişmedi): **Florence-2-large** değerleri Qwen yerine Ö2'ye girince 24 sayının 21'i doğru bölgede, 0 yanlış, 0 fazla (Ö2 + Qwen: çalıştırma başına 16 doğru / 2,7 yanlış); 02'deki 102'yi doğru okuyor (Qwen 162); ~9 s/kroki, deterministik. Set-of-Mark (R etiketli görsel, Qwen) 56/72 doğru ama 14 yanlış, 20 fazla, tutarsız. İki kaynağın uyuştuğu bölgelerde (SoM ∩ Ö2, Florence ∩ Ö2) yanlış 0/72. PaddleOCR yerde iyi, el yazısında zayıf. Deney ortamı `.venv-deney` | Ürün kararı kullanıcıda: A (Florence, Qwen yerine) / B (Florence + Qwen uyuşma = "emin"); önce yeni krokilerle ölçüm |
| 2026-11-28 | 2 | Okuma deneyi 03–07 (`deneyler/konum_florence/RAPOR_03_07.md`, ürün kodu değişmedi): doğru cevap listesi 177 sayı (30 "?", puana girmez). 147 sayıda **Florence-2 18 (%12), Qwen ort. 20 (%14)**; 01–02'deki başarı taşınmıyor. Sayıların %60'ı yan/ters: düz %26–29, yan %3–8, ters %0–5; kutu içi ve sıkışık 0. İki model de tekrar döngüsüne düşüyor; Qwen sınırsız çağrıda 27–28 dk takılıyor (ürün `num_predict` koymuyor). Florence ∩ Qwen uyuşmasında 1–7 hata (bir kısmı liste hatası olabilir: 03 `h2` 212/217, 24/25) | Döndürerek okuma (0/90/180/270°) ve örtüşen karolama denemesi; listeyi mimara göstermek; A/B kararı bunlardan sonra |
| 2026-11-28 | 2 | Döndürerek okuma (Florence-2, 0/90/180/270°; `RAPOR_03_07.md` bölüm 7): birleşik okunan 18 → **43/147 (%29)**, ama fazla 290 → 968 (konum olmadan ürüne girmez). 68 yan sayının 50'si hiçbir açıda okunmuyor: sorun yön değil, çözünürlük/yoğunluk. 04 istisna (270°'de 11/26). Florence'ın tekrar döngüsü (uydurma sayı dizileri) sürüyor | Örtüşen karolama + döndürme; dizi süzme |
| 2026-11-28 | 2 | Karolama + döndürme (Florence-2, 640 px %30 örtüşen karo × 4 açı, konumla kümeleme + oylama + uydurma dizi süzme; `RAPOR_03_07.md` bölüm 8): **54/147 (%37), fazla 151** (tam görsel 18 / 290). Karolama zor krokilerde etkili (05: 3 → 13), döndürme yan yazıyı açıyor (7 → 26); oylama düz sayılarda zararlı (27 → 20). Aday listesinde doğru değer 98/147. Süre 4,7–8,7 dk/kroki. Ürün için hâlâ yetersiz | Yön ağırlıklı oylama, tek hane süzme, adayları düzeltme ekranında seçenek yapmak; yeni krokilerle doğrulama |
| 2026-11-28 | 2 | Yön ağırlıklı oylama + tek hane süzme (`RAPOR_03_07.md` bölüm 9–10, kayıtlar üzerinde): **65/147 (%44), fazla 77**; kazanç katsayıya duyarsız (dik ağırlık ≤ 0,5 → 58–61). Seçmeli düzeltme benzetimi (kaba, konumsuz): en iyi ayarda **147 düzeltme = hepsini elle yazmak** (58 doğru, 15 seçim, 58 sil, 74 yaz). 03–07'de okuma ürün için yetersiz; Qwen karolu denenmedi (~3 saat) | Yanlış yerleri azaltmak (tik/ölçü çizgisi yakınlığıyla güven), "emin değil" ayrımı; yeni krokilerle doğrulama; A/B kararı beklemede |
| 2026-11-28 | 2 | Yanlış yerleri elemek (`RAPOR_03_07.md` bölüm 11, kayıtlar üzerinde): **ölçü çizgisi yakınlığı işe yaramıyor** (AUC 0,51–0,54, 4 çeşit; görsel kontrol: yanlış yerlerin çoğu gerçek sayının yanlış okunuşu, onlar da çizgi yanında). **Oy desteği** (kaç karo/açı aynı değeri okudu) AUC 0,78: destek ≥ 2 ile benzetimde düzeltme 147 → **120**, eşiğe duyarsız | Düzeltme ekranında düşük destekli yerleri silmek yerine adaylı "emin değil" sorusu; yeni krokilerle doğrulama |
| 2026-11-28 | 2 | Qwen3-VL karolu (`RAPOR_03_07.md` bölüm 12, aynı karo × 4 açı, `num_predict` 300, 1 çalıştırma): **95/147 (%65)** (Florence karo 65, Qwen tam görsel 20), yan/ters/çapraz sayılarda belirgin üstün; ama fazla 181, benzetimde eleme yok 224, destek ≥ 2 ile 125 (AUC 0,66). Florence ∩ Qwen aynı yerde aynı değer: 34 doğru / 5 yanlış; yalnız onları göstermek **118** düzeltme. Süre kroki başına ~0,5 saat (240 çağrının 106'sı sınıra vardı; 06 süresi uykudan geçersiz) | Ayrışan yerlerde iki modelin adayını seçenek yapmak (düzeltme ekranında ölçülecek); karo × açı sayısını azaltmak; A/B kararı (B öne çıktı) |
| 2026-11-28 | 2 | Qwen hızlandırma + hafif B (`RAPOR_03_07.md` bölüm 13): Qwen çağrısının ~16 s'si sabit görsel işleme, üretim ~0,13 s/token; kutulu tek sayı ~35 token (30 sınırı sayı döndürmüyor → 40). Kayıttan açı alt kümeleri: düzeltme çağrı sayısına duyarsız (117–125). **Hafif B** (Qwen yalnız Florence destek < 2,5 olan 86 yerin 27 karosunda, 0° + yazı yönüne göre tek açı, 54 çağrı, `repeat_penalty` 1,3, uyku engelli): ~10 dk/kroki, düzeltme **119** (Qwen'siz 121, Florence 120, tam B 118), emin yanlış 13/52; Qwen hedef sayıyı okumuyor (86 yerin 5'i). Aynı fikir tam Qwen kaydıyla **114** (en iyi) | Qwen'e karo yerine düşük destekli yerin çevresini (~3× kutu, yazı yönüne döndürülmüş) vermek |
| 2026-11-28 | 2 | **Kesit B, son okuma denemesi** (`RAPOR_03_07.md` bölüm 14): Qwen'e Florence'ın düşük destekli 86 yerinin kesiti (yazı yönüne döndürülmüş, sınır 40, döngü cezası). 3× (en az 192 px): hedef 56/86 okunuyor (21'i tek hane parça), düzeltme **115**, 13,0 dk/kroki (06 17,5, 07 15,6), emin yanlış 16/63; 6×: hedef 19/86, 120. **Önceden konan kural (ort. ≤ 15 dk ve ≤ 116) → B** (pay 1 düzeltme, tek çalıştırma). Okuma deneyleri durdu | Düzeltme ekranı (Faz 4 çekirdeği): emin yerler düzenlenebilir, düşük destekli yerler kesitli adaylı soru; soru/yazma süresi ölçülecek. B (3× kesit) ayrı adımda ürün koduna |
| 2026-11-28 | 2→4 | **A/B kararı ertelendi (kullanıcı):** kesit B kuralı geçti (115 ≤ 116, 13,0 ≤ 15 dk) ama pay 1 düzeltme, tek çalıştırma ve emin yanlışlar arttı (13 → 16). **B şimdilik ürüne alınmıyor;** karar düzeltme ekranında gerçek düzeltme süreleriyle verilecek (A/B ve sor/gizle). Okuma katmanı değiştirilebilir olacak, geliştirme A (Florence) ile | Düzeltme ekranı brainstorming ve kısa plan |
| 2026-11-29 | 4 | **Düzeltme ekranı ilk sürüm** (dal `duzeltme-ekrani`; tasarım `docs/superpowers/specs/2026-11-28-duzeltme-ekrani-design.md`, plan `docs/superpowers/plans/2026-11-28-duzeltme-ekrani.md`): `python -m mimarlik.ekran` (127.0.0.1). Kişi seçimi, çapraz A/B (`ayarlar/olcum.json`, kaynak ekrana gitmez), 03–07 kayıtlı A/B okumaları (`deneyler/konum_florence/ekran_verisi.py` → `veri/ekran/`), sorular kesitli, emin yer düzeltme, eksik sayı ekleme, yükseklik notu türü, "+" yazımı, her olay süre ve türüyle `kayitlar/` (JSONL), özet + yedek (`~/MimarlikYedek`), kaldığın yerden devam; 02 ısınma canlı akış (kroki.coz düzeltme girişi, plan + DXF/DWG + kapanma; 162→102 bir ekseni 60 cm değiştiriyor). Gizlilik hook'u `.githooks/pre-commit` (fotoğraf/PDF/DWG/DXF/kayıt). Analiz: `deneyler/duzeltme_olcumu/analiz.py` (sor/gizle "tahmin"). Kapı cevabı planı değiştirmiyor | Pilot (kullanıcı) → mimar ve iç mimar ölçümü → A/B ve sor/gizle kararı |
| 2026-12-02 | 4 | Pilot (kullanıcı) tamam: 02 ısınma + 04 (A) 17 düzeltme / 1,7 dk; düzeltilecek bir şey çıkmadı. Önizleme PNG'sinin Türkçe adı ("iç mimar") `cv2.imwrite` ile bozuluyordu → düzeltildi. Deneme kayıtları (iç mimar) silindi. **Ölçüm `olcum-v1` etiketiyle yapılacak; ölçüm bitene kadar ekranda davranış değişikliği yapılmayacak.** Ölçüm talimatı: `docs/olcum_talimati.md` (tek sekme, pencere boyutu değiştirilmeyecek: ertelenmiş işler) | Mimar ve iç mimarla ölçüm → `analiz.py` → A/B ve sor/gizle kararı |
| 2026-12-02 | 2–3 | Deney: sayı–duvar bağlamasını kapanmayla seçmek (`deneyler/baglama_kapanma/RAPOR.md`, dal `baglama-kapanma`, ürün kodu değişmedi). Seçici (en iyi kapatan) ve eleyici (eşik: çevrenin %5'i, en az 50 cm; kalanlarda bugünkü bağlama korunur, çoklu kalırsa sor). 01–02'de (çizim hatalı) 24 sayıdan bugün 14 doğru; seçici 13 (6 belirsiz), **eleyici 19** (0 sor, 1 bozulan). 01'de doğru bağlama 2. sırada, eleyici eşiği (50 < 53 cm) doğruyu eledi. Yapay kapatılmış kopyalarda 01: 160/160; 02: seçici zarar veriyor ("15", "90"ın doğru duvarı aday listesinde yok), eleyici 218/280. Sentetik kapalı odalarda seçici %93 doğru, 0 yanlış; **sentetik sonuçlar iyimser olabilir** (4–8 kenarlı basit odalar, gürültü modeli varsayım). Literatür: `deneyler/literatur/baglama_kapanma.md` (künyeler web'de kontrol edildi). **Karar: eleyici, ölçüm (olcum-v1) bittikten ve mimarın röleve toleransı geldikten sonra ürüne alınacak; "iki kip aynı duvarı gösteriyorsa emin" o zaman gerçek krokilerle test edilecek** | Mimara: röleve toleransı; ölçü çizgisi takibi Faz 3 adayı |
| 2026-12-02 | 3 | **Faz 3 geometri başladı** (dal `faz3-geometri`; main ve olcum-v1 değişmedi; tasarım `docs/superpowers/specs/2026-12-02-faz3-geometri-design.md`). Okuma/bağlama yok: elle hazırlanmış doğru plan dosyasından (iç ölçüler, kenar sırası, açı, kalınlık, odalar arası ilişki, `Bilinmez(soru, varsayılan)`) çok odalı DXF/DWG: `python -m mimarlik.cok_oda <plan.py>`. Oda başına kapanma, iki yüzlü taralı duvar, kapı/pencere/boşluk parçaları, ortak duvar (kalınlık + kayma), varsayımlar KONTROL'de. 04 doğru plan taslağı (`deneyler/faz3_geometri/dogru_planlar/plan_04.py`): WC (2 cm yatay kapanmıyor: 175/173), koridor (iki ucu açık, kapanıyor), Oda 2 (kapanıyor); 18 soru `sorular_04.md` (iki seçenek + etkisi) | Mimara sorular_04.md ve 04'ün AutoCAD çizimi; sonra 03 (eğik duvar) |
| 2026-12-02 | 3 | 03 doğru plan taslağı (`deneyler/faz3_geometri/dogru_planlar/plan_03.py`, tek oda, eğik sol duvar 429, üst/alt girinti, sağda 24 kademe, alt sağda kapı) + 18 soru `sorular_03.md`. **Hiçbir değer kapanmaya göre seçilmedi:** yazılmamış sağ üst parça (196), eğik duvar açısı (9,8°) ve kapı bölümleri ölçeksiz çizimden oranla tahmin, Bilinmez; oda 106/9 cm kapanmıyor (KONTROL'de). 04'te kapanmaya göre seçilmiş değerler (S1, S8, S12, S14) açıkça işaretlendi. sorular_03/04 mimara **ölçümden SONRA** götürülecek | Ölçüm; sonra sorular ve 03–04 AutoCAD çizimleri |
| 2026-12-02 | 3–4 | **Mimar görüşmesi 2 belgesi:** `docs/mimar_gorusmesi_2.md` (ölçümden SONRA, ayrı günde). En önemli 9 soru (röleve toleransı ve farkın dağıtımı, yazılmamış duvar kalınlığı, kutu içi sayılar/köşegen, eğik duvar ölçümü, kapı kuralı, odaların birbirine göre yeri, kesikli çizgi ve h notları, girinti/kolon, çizim kuralları sahada uygulanabilir mi), sonra 03/04 krokiye özel sorular ve 03–07 şüpheli sayılar; rica: 01–02 düzeltilmiş ölçüleri, 04'ün AutoCAD çizimi, kurallara uygun 2–3 yeni kroki. Görüşmeden önce `deneyler/duzeltme_olcumu/belirsiz_sayilar.py` (ölçümden sonra) ile ölçümde çözülmüş şüpheli sayılar B listesinden çıkarılacak. KONTROL'de kalınlık notları oda başına tek | Ölçüm; sonra görüşme 2 |
| 2026-12-05 | 4 | **Ölçüm v1 tamam** (`olcum-v1`, mimar ve iç mimar ayrı ayrı; `deneyler/duzeltme_olcumu/RAPOR_v1.md`). **Tamamlanmış plan ölçmedi:** ekran eksik sayı ekleme ve son kontrol görevini açıkça göstermiyordu, katılımcılar işin yalnız programın sorularını cevaplamak olduğunu sandı (ekran tasarımı sorunu). Ölçülen: **programın sorularını cevaplama süresi**, A 92 düzeltme / 8,4 dk, B 89 / 7,0 dk; son listelerde doğru değer A %64, B %66 (doğru cevap listesi mimar onaylı değil). **Kararlar:** okuma **A (Florence-2)**, B için "fark görülmedi"; şüpheli yerlerde **"sor" varsayılan**, "gizle" ölçülmedi. Görüşme 2'nin 30 şüpheli sayısının 8'i ölçümde çözüldü | Ölçüm v2 ekranı: üç aşama (sorular / eksik sayılar / son kontrol), onaysız "Bitti" yok, 02'de tanıtım, `analiz.py`'ye doğruluk ve aşama süresi; pilot (kullanıcı + projeyi bilmeyen biri, `pilot2`), sonra `olcum-v2` etiketi. v2 mimarın yeni krokileriyle |
| 2026-12-06 | 2 | **İnternet krokileri i01–i09** (dal `internet-krokileri`, `deneyler/internet_krokileri/RAPOR.md`; görseller git'e girmez, ürün kodu ve ayarlar değişmedi): kroki notları (birim karışık i01, i02; dönük i04; düşük çözünürlük i06, i09), toplamı tutan 5 kroki için doğru cevap taslağı (121 sayı, birimli biçim). Florence karolu okuma **55/121 (%45)**; dönük i04 20/23 (4 açı çözüyor), i06 (344 px) 8/42 ("350" uydurması). Hatalar: **virgül kaybı → 10 kat** ("3,5m" → "35m"), kalem virgülü eğik çizgi ("0,15" → "0/15"), 03–07 ayrıştırıcısı "0,xx"i atıyor. i08: renk sayıları ayırmıyor (kırmızının %1'i sayıda), ölçü çizgisini ayırıyor. i05: 10 cm gerçek çizim hatası (kapanma/tolerans testi). Mimarın evi için `ornekler/mimar_evi/` (yerel) | Mimarın krokileri ve listeleri; pilot3 ve `olcum-v2` |
| 2026-12-06 | 2–4 | CLAUDE.md'ye "Florence ürüne alınırken yapılacaklar" (akla yatkınlık, eğik çizgi → virgül ve 0,xx, ~700 px uyarısı, birimsiz değerde birim; uygulanmadı, ölçüm sürümü değişmez). Görüşme 2: renk kuralı "ölçü çizgileri VE sayılar ikinci renkle", A-10 (cm/m karışık mı, zincirde duvar kalınlığı yazılır mı), arka plan: internet krokilerinde de okuma %45. `internet-krokileri` main'e birleştirildi | Mimarın krokileri ve listeleri; pilot3 ve `olcum-v2` |
| 2026-12-06 | 2 | **Okuma modelleri** (dal `okuma-modelleri`, `deneyler/okuma_modelleri/RAPOR.md`; ürün kodu değişmedi, görseller dışarı gitmedi): GLM-OCR ve PaddleOCR-VL-1.6 yerel (GTX 1650, fp16). Tam/karo karşılaştırma Paddle karoda (~4,6 dk/çağrı) durduruldu; tam görselde 03–07 GLM 65/147, Florence 18, Paddle 32. **Kesit tanıma testi** (doğrulanmış 120 yer, 3× kesit, tek açı): GLM **84/120** (insan doğrulamalı 81'de 52; ürünün Florence okuması 25), 1,3 s/kesit; "GLM tek sayıysa GLM, değilse Florence" 75/120 (Florence 64); iki model aynı tek sayıda 25/26 doğru. 69 kutusuz sayı girmedi (iyimser). GLM lisansı MIT (ağırlık) + Apache-2.0 (kod). İnce ayar için ~167 örnek: az. Bulut tavanı planlandı, çalıştırılmadı | Florence yer + GLM okuma düzenini ölçüm v2 sonrası ürüne alma kararı; pilot3 ve `olcum-v2` |
| 2026-12-06 | 2–4 | **Okuma v3 kararı** (A/B yerine): Florence yer bulur, GLM-OCR kesiti okur (CLAUDE.md 6). `okuma-modelleri` main'e birleştirildi. Dal `okuma-v3`: `okuma_v3.py` (mimarın krokileri için ekran verisi, A = B = v3; ekran değişmedi), bellek testi (birlikte 3,88/4,0 GB → sırayla), 03–07 uçtan uca: doğru 65 → 72, fazla 77 → 69, emin yanlış 11 → 5, soru 86 → 107. İpucu deneyi (`ipucu.py`, ekrana eklenmedi): GLM karo destek ≥ 2 eksik sayıların 52/77'sini içeriyor ama 126 fazla; tam görsel 26/77, 28 fazla (süzgeç: tekrar döngüsü, tek hane) | Mimarın krokileri gelince `okuma_v3.py mimar_evi`; pilot3 ve `olcum-v2`; ipucu kararı ölçüm v2'den sonra |
| 2026-12-06 | 3 | **Faz 3 prototip, Görev 1–8** (dal `faz3-prototip`, `deneyler/faz3_prototip/RAPOR.md`; Görev 9 saklı test ÇALIŞTIRILMADI): doğru iskeletler (10 kroki, onaylı, donduruldu) ve doğru ölçüler (onay bekliyor), Aşama 2 çözücü (düğüm konumu en küçük kareler; 01 kapanma 40/53 ✓, 02 48/60 ✓), sayı alternatifleri + bağlama + sorular + kâhin, çizim (DXF/DWG), Aşama 1 kural tabanlı (duvar F1 0,26, oda ~0 → ZAYIF → B planı: ekranda iskelet düzeltme), ayrı ekran (port 8001). **Başarı ölçütü hiçbir krokide tutmadı:** düzeltme + soru 23–121 (alt sınır); yalnız Aşama 2 doğru iskeletle 6–29 soru. İki bağımsız inceleme, bulgular düzeltildi / ertelendi | Raporu birlikte incelemek; Görev 9 kararı (şimdiki yöntemle mi, değişiklikten sonra mı); mimar fotoğrafları |
| 2026-12-06 | 3 | **Yöntem v1 sonucu (kullanıcıyla birlikte): başarı ölçütünü TUTMADI.** Aşama 2 + çizim doğru iskeletle doğru çalışıyor (01–02 kapanma farkını yakalıyor, 03 / i04 / i05 duvarlar ≤ 2 cm); **Aşama 1 (otomatik duvar bulma) başarısız** (duvar F1 0,26, oda ~0). **Görev 9 çalıştırılmadı; saklı test (`ornekler/mimar_evi/`) yöntem v2 için saklı.** m01 kondu; yalnız okuma v3 verisi hazırlandı (çıktıya bakılmadı). Onay bekleyen doğru ölçüler (05–06 bağlamaları) mimar görüşmesine | Yöntem v2 planı: kullanıcı iskeleti çizer (Aşama 1 soluk öneri), duvar çizilince sayı önerisi, Aşama 2 denetim; ölçüt süre + DWG doğruluğu; kalın duvar köşe kusuru |
| 2026-12-06 | 3 | **Faz 3 yöntem v2, Görev 1–6** (dal `faz3-prototip`, `deneyler/faz3_v2/RAPOR.md`; tasarım ve başarı ölçütü kod öncesi `docs/superpowers/specs/2026-12-06-faz3-yontem-v2-design.md`, saklı test düzeni: iç mimar kullanır, doğru plan mimarın AutoCAD'i ve süresi): köşe birleştirme, mürekkebe oturtma, duvar başına sayı önerisi (ölçü çizgisi ayırt etmedi), ekran v2 (kullanıcı çizer, plan genelinde tutarlılık denetimi), DXF karşılaştırıcı, kâhinli benzetim. **Benzetimde 01–04 başarılı** (tahmini 3–7 dk), 05, 06, i03, i04, i05 değil (boylar; 05–06 bağlamaları onay bekliyor; i04/i05 sessiz hata açık). Ekran tarayıcıda tıklamayla denenmedi | Görev 7: kullanıcı 02 (ısınma), 04, 03, i05'i ekranda çizer; sonra Görev 8 (dondurma, saklı test) onayla |
| 2026-12-06 | 3–4 | **Görev 7 ilk deneme başarısız** (kullanıcı, 02: aynı öneri 3–4 kez eklendi, 0 oda, yine de DWG; ekran yol göstermiyordu; kayıt arşivde). Düzeltildi: öneri tek tık + birleşik + alınınca kaybolur, yarım öneri en yakın duvara uzar, uç sürükleme, aynı duvar reddi, oda kapanmadan bitmez (bağlı olmayan köşe kırmızı), 02 rehberli alıştırma (12 adım). **Başsız Edge'de gerçek tıklamayla 02 baştan sona: DXF doğru planla birebir** (13/13 duvar, 13/13 boy, kapı). Öneriler duvarların çoğunu tam vermiyor; yanlış öneriler görünüyor (açık) | Kullanıcı Görev 7'yi tekrar dener (02 alıştırma, 04, 03, i05); sonra i04 sessiz hata düzeltmesi, Görev 8 |
| 2026-12-06 | 3 | **CubiCasa5K deneyi** (dal `cubicasa-deney`, `deneyler/cubicasa/RAPOR.md`): hazır model güncel PyTorch'ta çalışıyor; duvar F1 el krokisinde ~0,25 (v1 0,256), temiz çizimde (i05) 0,83; lisans NC (ürüne alınamaz); sonuç: kendi verimizle eğitim gerekli. **Görev 7 tekrarı iptal** (kullanıcı: duvar çizilen ekran ana akış değil). Birkaç gün ara | Hocayla görüşme; sonra yön kararı |
