# Düzeltme ekranı, ilk sürüm: tasarım

Tarih: 2026-11-28 · Faz 4 çekirdeği · Durum: **onaylandı (2026-11-28, değişikliklerle)**

## 1. Amaç ve neden

Programın taslağından mimarın kabul ettiği doğru plana **kaç düzeltmede ve ne kadar sürede** ulaşıldığını gerçek
kullanıcıyla ölçmek (CLAUDE.md bölüm 4, ana başarı ölçütü). Bu ölçümle iki karar verilecek:

1. **A/B:** okuma kaynağı A (Florence-2 karolama) mı, B (A + düşük destekli yerlerde hedefli Qwen, 3× kesit) mi?
   (Deneylerde kural B dedi ama pay 1 düzeltme; karar gerçek süreyle, `RAPOR_03_07.md` bölüm 14.)
2. **Sor/gizle:** düşük destekli yerler soru olarak mı sorulsun, gizlenip gerekirse elle mi eklensin?

Ayrıca 03–07'nin düzeltilmiş sayıları Faz 3 için doğru cevap olarak saklanır.

## 2. Kapsam

**İçinde**
- Yerel web ekranı (FastAPI + sade HTML/JS), bilgisayar tarayıcısı, `127.0.0.1`.
- **03–07:** kayıtlı okumalar (A ya da B), sayı düzeltme, eksik sayı ekleme. Plan bölümünde: "Bu kroki için plan
  henüz kurulamıyor (çok oda / eğik duvar, Faz 3)". Düzeltilen sayılar kaydedilir.
- **01–02:** bugünkü ürün akışı (Qwen + Y2) → sayı düzeltme + "kapı mı?" soruları → planı yeniden kur → DXF/DWG
  indir, kapanma sonucunu göster.
- Kullanıcı seçimi (isim; şifre yok), kişi başına kroki sırası ve A/B eşlemesi (ayar dosyası), ısınma, pilot.
- Olay kaydı ve bir analiz betiği (A/B karşılaştırması, sor/gizle tahmini).

**Dışında (sonraki adımlar)**
- Florence'ı ürünün okuma koduna almak; B'yi ürüne almak.
- Telefondan yükleme ve ağdan erişim (ilk sürüm yalnız `127.0.0.1`).
- Çok oda, eğik duvar, 03–07 için plan (Faz 3).
- 01–02'de duvar ekleme/silme, sayının duvarını değiştirme (bu sürümde yalnız değer ve kapı).

**Başarısızlık sayılır (çalışsa bile)**
- Ekranın A/B'yi belli etmesi (renk, sıra, aday sayısı farkı dışında bir işaret).
- Sürelerin ara verme ya da uyku yüzünden şişip fark edilmemesi.
- Fotoğrafın ya da kaydın makineden çıkması.
- Mimarın yardım almadan bitiremeyeceği kadar karışık olması.

## 3. Yaklaşımlar

| | Artı | Eksi |
|---|---|---|
| **FastAPI + sade HTML/JS (seçilen)** | CLAUDE.md'deki karar; derleme adımı yok; tıklama/yazma süresini tarayıcıda milisaniyeyle ölçmek kolay; aynı backend sonra telefona açılır | Arayüz kodu elle, çerçevesiz |
| Streamlit / Gradio | Çok hızlı başlangıç | Her tıklamada sayfa yeniden çalışır: süre ölçümü ve "tek soru, büyük düğme" düzeni zor; Faz 4'ün FastAPI kararıyla ayrışır |
| FastAPI + React (Vite) | Zengin arayüz | Node, derleme zinciri; bu boyutta gereksiz |

## 4. Tasarım

### 4.1 Okuma katmanı (değiştirilebilir)

Ekran yalnız **ortak biçimi** okur; kaynağı bilmez:

```
{"kroki": "04", "kaynak": "A", "fotograf": "ornekler/04_...jpg", "plan_kurulabilir": false,
 "yerler": [{"id": "y07", "kutu": [x0, y0, x1, y1], "yon": 0|90|180|270, "deger": "85",
             "adaylar": ["85", "65", "86"], "emin": true}],
 "kapi_sorulari": []}
```

Üç üretici:
- **A / B (03–07, kayıttan):** deneyler altında bir dışa aktarma betiği. Bölüm 13–14'ün birleştirmesini kullanarak
  (`f_yerler`, eşik 2,5, kesit B uyuşması) `veri/ekran/<kod>_<A|B>.json` yazar. Ürün kodu deney koduna bağlanmaz.
  - A'da emin = destek ≥ 2,5; adaylar = Florence'ın ilk 3'ü.
  - B'de emin = destek ≥ 2,5 ya da Qwen uyuşan; adaylar = Qwen'in hedef değeri + Florence (en çok 3).
  - Eşik ikisinde de 2,5: tek fark Qwen.
- **Canlı (01–02):** ürünün `coz()` çıktısını aynı biçime çeviren küçük bir uyarlayıcı. Emin ölçüler emin yer;
  "emin değil" ölçüler adaylı soru (aday = okunan değer); boşluklar "kapı mı?" sorusu. Ürünün okuma kodu
  değişmez.
- Florence ürüne alınınca dördüncü üretici olarak takılır.

### 4.2 Ekran (sade, Türkçe, büyük düğmeler)

```
┌─ Mimarlık Uygulaması ──────────────── Kroki 2/5 ─ [Ara ver] ─┐
│  ┌──────────── fotoğraf ────────────┐  ┌──── Soru 3/11 ────┐ │
│  │   (yakınlaştır / kaydır)         │  │  [kesit, yazı düz] │ │
│  │   ● yeşil = okunan (emin)        │  │                    │ │
│  │   ● turuncu = soru               │  │  [ 85 ] [ 65 ] [86]│ │
│  │   ＋ = eklediğin sayı             │  │  Başka: [____] [✓] │ │
│  └──────────────────────────────────┘  │  [Burada sayı yok] │ │
│  Eksik sayı mı var? Fotoğrafta yerine   └────────────────────┘ │
│  tıkla, yaz.                                                    │
│  Okunan sayılar: 120 · 85 · 45 · …  (tıkla → düzelt)            │
│  Plan: Bu kroki için plan henüz kurulamıyor (çok oda / eğik     │
│  duvar, Faz 3)                                   [Bitti ✓]      │
└─────────────────────────────────────────────────────────────────┘
```

- **Başlangıç:** "Kimsiniz?" (mimar / iç mimar / pilot) → ısınma krokisi → ölçüm krokileri ayardaki sırayla.
- **Emin yerler:** kilitli değil. Listede ya da fotoğrafta tıklayınca düzenleme kutusu açılır (değer değiştir ya da
  "sayı yok"). Üzerine gelince fotoğraftaki yeri parlar.
- **Sorular:** sağ panelde sırayla, fotoğraftan kesitiyle (yazı yönüne döndürülmüş, tarayıcıda kırpılır).
  Seçenekler: en çok 3 aday düğmesi, "Başka" yazma kutusu, "Burada sayı yok".
- **Eksik sayı ekleme:** fotoğrafta tıklanan yere küçük bir yazma kutusu açılır.
- **Sayının duvarı (01–02):** düzeltilen, eklenen ya da seçili sayının bağlandığı duvar plan önizlemesinde ve
  fotoğrafta vurgulanır. "Yanlış duvar" düğmesi bu sürümde düzeltme yapmaz, yalnız `baglama_yanlis` olayı yazar.
- **Bitti:**
  - 01–02: planı düzeltmelerle yeniden kurar. Plan önizlemesi, kapanma sonucu ("kapanıyor" ya da "yatayda 48 cm
    fark") ve DXF/DWG indirme düğmesi görünür.
  - 03–07: düzeltilmiş sayılar kaydedilir, sonraki kroki açılır.
- A/B ekranda hiçbir yerde yazmaz. Aday sayısı B'de farklı olabilir; bu kaçınılmaz bir fark (not edilir).
  Katılımcılara iki koşul olduğu söylenmez (kullanıcı kararı).

### 4.3 Ayar dosyası (`ayarlar/olcum.json`)

```json
{"kisiler": {
  "mimar":     {"isinma": "02", "sira": ["03", "04", "05", "06", "07"],
                "kaynak": {"03": "A", "05": "A", "07": "A", "04": "B", "06": "B"}},
  "iç mimar":  {"isinma": "02", "sira": ["07", "06", "05", "04", "03"],
                "kaynak": {"03": "B", "05": "B", "07": "B", "04": "A", "06": "A"}},
  "pilot":     {"isinma": "02", "sira": ["04"], "kaynak": {"04": "A"}, "olcume_girmez": true}}}
```

- Isınma ikisinde de 02 (01'in dış çizgisi yok, plan kurulmayabilir). Isınma ölçüme sayılmaz, kaydedilir.
- Sıralar ters: yorgunluk iki kişiye eşit dağılır.
- `yedek_klasoru`: kayıtların ikinci kopyası (varsayılan repo dışında, `%USERPROFILE%/MimarlikYedek/`).
- Başlangıçta doğrulanır: her ölçüm krokisinde iki kişi zıt kaynakta mı, eksik dosya var mı.

### 4.4 Kayıt

`kayitlar/<kişi>/<kroki>.jsonl` (`.gitignore`'da). Her satır bir olay:

```json
{"zaman": "2026-12-..T..", "kisi": "mimar", "kroki": "04", "kaynak": "B", "rol": "olcum|isinma|pilot",
 "yer": "y07", "tur": "onay|aday_secimi|yazma|sayi_yok|emin_duzeltme|ekleme|kapi_cevabi|baglama_yanlis",
 "sure_ms": 4210, "eski": "65", "yeni": "85"}
```

- Ayrıca kroki başına: ilk açılış zamanı, bitiş, toplam süre, ara verme süreleri ve son sayı listesi. 03–07 için
  bu liste Faz 3 doğru cevabı.
- **Süre:** sorunun ekranda görünmesinden (ya da önceki olaydan) cevaba kadar.
- **Ara ver:** düğmeyle verilen ara toplamdan düşülür. 2 dakikayı aşan sessizlik "boşta" olarak işaretlenir,
  analizde ayrı gösterilir.
- "Onay" türü: soruda 1. adayı seçmek. Emin yerlere dokunmamak olay değildir.

### 4.5 Analiz (`deneyler/duzeltme_olcumu/`)

Kayıtlardan:
- kroki × kaynak düzeltme sayısı ve süresi;
- tür başına ortalama süre;
- A ile B'nin aynı krokide iki kişiyle karşılaştırması;
- emin yerlerde yanlış.

**Sor/gizle tahmini:** sorulan her yer gizlenseydi, cevabı sayıysa o kişinin ölçülen ortalama "ekleme" süresi
eklenir, cevabı "sayı yok" ise 0. Raporda **"tahmin"** diye işaretlenir.

## 5. Kısıtlar

- **Gizlilik:**
  - Kayıtlar (`kayitlar/`), dışa aktarılmış okumalar (`veri/ekran/`) ve yüklenen fotoğraflar (`yuklenen/`)
    `.gitignore`'da.
  - Kesitler tarayıcıda kırpılır, dosya olarak yazılmaz. Sunucu bir görsel yazarsa yalnız bu klasörlere yazar.
  - **Depoda pre-commit hook'u yoktu** (şimdiye kadar commit öncesi kontrol elle yapılıyordu). Depoda duran bir
    hook eklenir (`.githooks/pre-commit`, `git config core.hooksPath .githooks`). Görsel uzantılarını ve bu
    klasörleri commit'e sokmaz; `git add -f` ile zorlansa bile. Bir testle doğrulanır.
  - Her kroki bitince kayıtlar `yedek_klasoru`'na da kopyalanır.
  - Sunucu yalnız `127.0.0.1`.
- Ürünün okuma kodu (`okuma.py` ve Qwen çağrıları) değişmez. 01–02 için `kroki.coz`'a düzeltmeleri uygulayan bir
  giriş eklenir (okuma değil, geometri öncesi).
- Yeni bağımlılık: `fastapi`, `uvicorn` (`.venv`).
- 01–02 ısınması kayıtlı Qwen cevaplarıyla açılır (`--okuma` kayıtları; 3–4 dk bekleme yok). Yeni fotoğraf
  yüklenirse canlı çalışır.

## 6. Testler

- Dışa aktarma: A/B dosyalarındaki emin ve soru sayıları bölüm 13–14'ün sayılarıyla aynı (86 düşük yer; B'de
  uyuşan 13).
- Ayar doğrulama: çapraz düzen bozuksa hata.
- Kayıt: her tür doğru alanlarla yazılıyor; ara verme toplamdan düşülüyor.
- 02: 162 → 102 düzeltmesi uygulanınca plan yeniden kuruluyor, o eksenin kapanma farkı 60 cm değişiyor (02 çizim
  hatalı, yine kapanmayabilir; `tests/test_cizim_hatali.py` ile çelişmemeli).
- API: FastAPI `TestClient` ile uçtan uca (yükle → düzelt → bitti → DXF var).
- Arayüz: elle, pilot denemesiyle.

## 7. Kurucuya bırakılanlar (benim kararım, onayda kontrol et)

- Dosya ve klasör adları (`mimarlik/ekran/`, `veri/ekran/`, `kayitlar/`, `ayarlar/olcum.json`).
- 01–02'de eklenen sayı en yakın sayı bölgesine bağlanır. Bölge yoksa kaydedilir ama plana girmez (ekranda
  söylenir).
- Onaylananlar (kullanıcı): localhost, kayıtlı okumayla ısınma, `kroki.coz` girişi testleriyle, pilot = 04,
  2 dk boşta, `duzeltme-ekrani` dalı (`mimar-cevaplari`'den), her adımdan sonra push.
