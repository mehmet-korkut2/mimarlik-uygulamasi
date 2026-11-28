# Düzeltme Ekranı İlk Sürüm: Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Amaç:** Mimarın kayıtlı ya da canlı okumayı düzelttiği, her düzeltmenin türünü ve süresini kaydeden yerel web ekranı;
01–02'de sonunda plan + DXF/DWG + kapanma.

**Mimari:** FastAPI sunucusu (`127.0.0.1`), sade HTML/JS/CSS (derleme yok). Ekran yalnız ortak biçimi
(`mimarlik/ekran/veri.py`) okur.
- 03–07 için A/B okumaları deney kayıtlarından bu biçime dışa aktarılır.
- 01–02 için ürünün `kroki.coz` çıktısı çevrilir.
- Olaylar kişi/kroki başına JSONL'e yazılır.

**Teknoloji:** Python 3.13 (`.venv`), FastAPI, uvicorn, pytest + FastAPI `TestClient`, mevcut `mimarlik` ve
`araclar.dxf_resim`.

**Tasarım:** `docs/superpowers/specs/2026-11-28-duzeltme-ekrani-design.md`

## Yürütme kararları (kullanıcı, 2026-11-28; yeni oturum buradan devam eder)

- Görevleri ana oturum yapar; her görevde önce test (TDD).
- **Her görevden sonra dur**, kullanıcıya ne deneyeceğini söyle; kullanıcı denemeden sonraki göreve geçme.
- Taze inceleyici iki kez: **Görev 4'ten sonra** ve **en sonda** (bütün dal).
- Bağlam dolmaya yaklaşınca kullanıcıya söyle; ilerlemeyi bu dosyadaki kutucuklara işle.
- Onay değişiklikleri: yazma kutusu "+" kabul eder (Görev 4'teki kural); hook Görev 1'e alındı.
- **2026-11-29 (kullanıcı): "Görevlerin hepsini bitir, bana sorma."** Görev 6–8 durmadan yapılır, sonra son taze inceleme ve düzeltmeler; kullanıcıya en sonda tek rapor.

**İlerleme:** (her görev bitince güncellenir)
- Görev 1 bitti (fed7734, 3f1b143): hook kurulu; kullanıcı denedi, çalışıyor. Ek (kullanıcı): PDF/DWG/DXF de engelli, docs/gorseller/ hariç.
- Görev 2 bitti (63ee279): kullanıcı denedi (04 açıldı, kayıt yazıldı); ön yüz notları Görev 4'e işlendi.
- Görev 3 bitti (0a872eb): kişi seçimi, ayar + çapraz doğrulama, kaynak gizli; verisi olmayan kroki "hazır değil" diye atlanıyor.
- Görev 4 bitti (403ef57) + taze inceleme düzeltmeleri (7e43ad7): hook Türkçe yollar (kritik), soru akışı, süre kuralı (her olay = önceki olaydan bu yana etkin süre), ağ hatası, cevaplı soruyu düzeltme, değişmeyen düzeltme kaydedilmez. Ertelenen küçükler: ilerleme kaydında (progress.md). Kullanıcı denemesi bekleniyor.
- Görev 5 bitti: özet (ilk açılış, ara, bitiş, boşta, etkin süre, son sayılar), yedek, kaldığın yerden devam (/api/gecmis), Ara ver ve Bitti; kullanıcı denemesi bekleniyor.
- Görev 6 bitti (20ea99f): B dışa aktarımı (13 uyuşan, 73 soru).
- Görev 7 bitti: 01–02 canlı akış (kroki.coz düzeltme girişi, canli.py, ısınma hazırlığı, duvar vurgusu, yanlış duvar, kapı soruları, plan + DXF/DWG + kapanma). Kapı cevabı planı değiştirmez (ruling).
- Görev 8 bitti (e9ea92e): analiz betiği.
- Son taze inceleme: kritik yok; 5 önemli + 1 yükseltilmiş küçük düzeltildi (Bitti son durum, plan hatası 200, son kontrol süresi, emin yanlış tanımı, bitmemiş krokiler, yanlış duvar tekrarı). Ertelenen küçükler progress.md'de. **Bütün görevler bitti; main'e birleştirme kullanıcı onayında.**

## Genel kısıtlar

- Sunucu yalnız `127.0.0.1`.
- Ürünün okuma kodu değişmez: `mimarlik/okuma.py` ve Qwen çağrıları.
- Gizli (`.gitignore` + hook): `kayitlar/`, `veri/ekran/`, `yuklenen/`, fotoğraflar. Kesitler tarayıcıda
  kırpılır, dosya olarak yazılmaz.
- Olay türleri tam olarak: `onay`, `aday_secimi`, `yazma`, `sayi_yok`, `emin_duzeltme`, `ekleme`, `kapi_cevabi`,
  `baglama_yanlis`.
- Olay alanları: `zaman`, `kisi`, `kroki`, `kaynak`, `rol` (`olcum` | `isinma` | `pilot`), `yer`, `tur`,
  `sure_ms`, `eski`, `yeni` (girilen metin), `yeni_deger` (hesaplanmış; "45+2" → "47").
- Ekran A/B'yi hiçbir yerde göstermez: metin, renk ya da sırayla belli etmez. Kaynak yalnız sunucuda ve kayıtta.
- Düşük destek eşiği 2,5 (A ve B).
- Boşta eşiği 2 dakika.
- Isınma 02 (iki kişide). Pilot = 04, ölçüme girmez.
- 03–07 plan metni tam olarak: "Bu kroki için plan henüz kurulamıyor (çok oda / eğik duvar, Faz 3)".
- Arayüz metinleri Türkçe, düğmeler büyük.
- Dal `duzeltme-ekrani`; her görevden sonra commit + push.

## İnceleme odağı (testi olmayan, en çok can yakabilecekler)

1. **Fotoğraf yok:** `ornekler/` içinde fotoğraf yoksa (başka bilgisayar) ekran açık bir hata vermeli, çökmemeli.
   → Görev 2, `test_fotograf_yoksa_404_ve_mesaj`.
2. **Aynı soruya iki kez basmak** (çift tıklama) iki olay yazmamalı. → Görev 4, `test_ayni_yer_iki_kez_tek_cevap`.
3. **Sayı kutusuna sayı olmayan yazı** ("12o", boş): kayda girmemeli, kutu uyarmalı. → Görev 4,
   `test_yazma_gecersiz_deger_reddedilir`.
4. **Tarayıcı yarıda kapanırsa** kayıt kaybolmamalı. Her olay anında diske yazılır; kroki yeniden açılınca kaldığı
   yerden devam eder ve ilk açılış zamanı korunur. → Görev 5, `test_yeniden_acinca_ilk_acilis_korunur`.
5. **Ayar dosyasında çapraz düzen bozuk:** sunucu başlamamalı, nedenini söylemeli. → Görev 3,
   `test_capraz_duzen_bozuksa_hata`.

---

### Task 1 (Görev 1): Gizlilik hook'u (kayitlar/ oluşmadan önce)

**Dosyalar:**
- Oluştur: `.githooks/pre-commit`, `araclar/gizlilik_kontrol.py`.
- Test: `tests/test_gizlilik_kontrol.py`.

**Arayüzler:**
- Üretir: `yasakli(yollar: list[str]) -> list[str]`, reddedilen yollar.
  - Reddedilenler: uzantısı jpg/jpeg/png/bmp/tif/tiff/webp/heic/gif olanlar (`docs/gorseller/` hariç: yalnız
    programın ürettiği sentetik görseller); `kayitlar/`, `veri/ekran/`, `yuklenen/`, `ornekler/`, `output/`
    altındakiler.
- `main() -> int`: `git diff --cached --name-only --diff-filter=ACMR` → yasak varsa listeler, 1 döner.
- `.githooks/pre-commit`: `.venv/Scripts/python -m araclar.gizlilik_kontrol` (yoksa `python`).
- Kurulum: `git config core.hooksPath .githooks`. README'ye bir satır (yeni klonda gerekiyor).

- [ ] **Adım 1: Başarısız test.**
  - `test_yasak_yollar`:
    - `["kayitlar/mimar/04.jsonl", "veri/ekran/04_A.json", "yuklenen/a.jpg", "x/foto.JPG", "deneyler/a/gorseller/k.png"]`
      hepsi yasak.
    - `["docs/gorseller/demo_oda.png", "mimarlik/ekran/sunucu.py"]` serbest.
  - `test_zorla_eklenen_dosya_yakalanir`: `tmp_path`'te `git init`, hook kurulu, `kayitlar/x.jsonl` için
    `git add -f` + `git commit` → çıkış kodu ≠ 0, çıktıda yol var.
- [ ] **Adım 2:** `.venv/Scripts/python -m pytest tests/test_gizlilik_kontrol.py -v` → FAIL.
- [ ] **Adım 3:** Yaz, hook'u kur.
- [ ] **Adım 4:** Test → PASS. Bu deponun kendi commit'i hook'tan geçer.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:**
1. Rastgele bir `.jpg` dosyasını `git add -f` ile ekleyip `git commit` dene. Commit reddedilmeli ve hangi dosya
   olduğu yazmalı.
2. Sonra `git reset` ile geri al.

---

### Task 2 (Görev 2): En küçük çalışan parça (tek kroki, tek soru, kayıt)

**Dosyalar:**
- Oluştur:
  - `mimarlik/ekran/__init__.py`, `mimarlik/ekran/__main__.py`
  - `mimarlik/ekran/veri.py`, `mimarlik/ekran/kayit.py`, `mimarlik/ekran/sunucu.py`
  - `mimarlik/ekran/static/index.html`, `ekran.js`, `ekran.css`
  - `deneyler/konum_florence/ekran_verisi.py`
- Değiştir: `.gitignore` (`kayitlar/`, `veri/ekran/`, `yuklenen/`), `requirements.txt` (`fastapi`, `uvicorn`).
- Test: `tests/test_ekran_veri.py`, `tests/test_ekran_kayit.py`, `tests/test_ekran_sunucu.py`,
  `deneyler/konum_florence/test_ekran_verisi.py`.

**Arayüzler:**
- Üretir: `veri.py`
  - `Yer(id: str, kutu: list[float], yon: int, deger: str | None, adaylar: list[str], emin: bool,
    duvar: list[list[float]] | None = None)`
  - `KapiSorusu(id: str, nokta: list[float])`
  - `KrokiVerisi(kroki: str, kaynak: str, fotograf: str, plan_kurulabilir: bool, yerler: list[Yer],
    kapi_sorulari: list[KapiSorusu])`; `kaynak` ∈ {"A", "B", "canli"}.
  - `yukle(yol: Path) -> KrokiVerisi`, `kaydet(v: KrokiVerisi, yol: Path) -> None` (JSON, UTF-8).
  - `deger` bir okumanın sayıları boşlukla birleşmiş hali ("1,5 20" gibi); `adaylar` en çok 3.
- Üretir: `kayit.py`
  - `TURLER: tuple[str, ...]` (genel kısıtlardaki 8 tür).
  - `olay_yaz(kok: Path, olay: dict) -> Path`: `kok/<kisi>/<kroki>.jsonl`'e bir satır ekler, `zaman`'ı sunucu
    koyar (ISO, yerel saat). Tür ya da alan eksikse `ValueError`.
- Üretir: `sunucu.py`
  - `uygulama(veri_kok: Path, kayit_kok: Path, foto_kok: Path) -> FastAPI`
  - `GET /` → `index.html`
  - `GET /api/kroki/{kod}?kaynak=A` → `KrokiVerisi` JSON. Bu görevde `kaynak` parametreyle; Görev 3'te ayardan
    gelir ve yanıttan çıkarılır.
  - `GET /foto/{kod}` → fotoğraf; yoksa 404 + `{"hata": "Fotoğraf bulunamadı: ornekler/..."}`.
  - `POST /api/olay` → `olay_yaz`.
- Üretir: `ekran_verisi.py`
  - `a_verisi(kod: str) -> KrokiVerisi`
    - Yerler `hafif_b_03_07.f_yerler(Florence karo kaydı)`.
    - `emin = destek >= 2.5`, `adaylar` = ilk 3 aday, `yon = kesit_b_03_07.yon(yer)`.
    - `plan_kurulabilir=False`, `fotograf = "ornekler/<ADLAR[kod]>.jpg"`.
  - `main()` 03–07 için `veri/ekran/<kod>_A.json` yazar.

- [ ] **Adım 1: Başarısız testleri yaz**
  - `test_ekran_veri.py::test_kaydet_yukle_ayni`: bir `KrokiVerisi` kaydedilip yüklenince eşit.
  - `test_ekran_kayit.py::test_olay_satiri_yazilir`: `olay_yaz` sonrası dosyada 1 satır, alanlar aynı, `zaman` var.
  - `test_ekran_kayit.py::test_bilinmeyen_tur_hata`: `tur="tıklama"` → `ValueError`.
  - `test_ekran_sunucu.py::test_kroki_ve_olay`: `tmp_path`'te sentetik veri ve sentetik fotoğraf
    (`tests/sentetik.py` deseni) → `GET /api/kroki/99?kaynak=A` 200, `POST /api/olay` (`tur="aday_secimi"`) 200,
    `kayit_kok/deneme/99.jsonl` 1 satır.
  - `test_ekran_sunucu.py::test_fotograf_yoksa_404_ve_mesaj`.
  - `deneyler/konum_florence/test_ekran_verisi.py::test_a_sayilari`: 03–07 toplam yer 136, `emin=False` 86,
    her yerde `len(adaylar) <= 3` (fotoğraf gerekmez).
- [ ] **Adım 2: Çalıştır, başarısız olduğunu gör.** `.venv/Scripts/python -m pytest tests/test_ekran_*.py deneyler/konum_florence/test_ekran_verisi.py -v` → FAIL (modül yok).
- [ ] **Adım 3: Kur ve yaz.**
  - `.venv/Scripts/pip install fastapi uvicorn`, `requirements.txt`'e sürümleriyle ekle.
  - `.gitignore` satırlarını ekle.
  - `veri.py`, `kayit.py`, `sunucu.py`, `__main__.py`: `python -m mimarlik.ekran [--port 8000]` uvicorn'u
    `host="127.0.0.1"` ile başlatır.
  - `ekran_verisi.py`.
- [ ] **Adım 4: Ön yüz (en küçük hali).** `index.html?kroki=04&kaynak=A&kisi=deneme`:
  - Solda fotoğraf. Yerler kutu çerçevesiyle çizilir: emin yeşil, soru turuncu.
  - Sağda **yalnız ilk soru**: adaylar düğme, "Başka" kutusu + ✓, "Burada sayı yok".
  - Cevapta `POST /api/olay`, `sure_ms` = soru görünmesinden cevaba (`performance.now()`). Sonra "Kaydedildi".
  - Kesit henüz yok.
- [ ] **Adım 5: Testleri çalıştır.** Aynı komut → PASS. `.venv/Scripts/python -m pytest -q` → eski testler de geçer.
- [ ] **Adım 6: Dışa aktar ve elle dene.**
  - `PYTHONIOENCODING=utf-8 .venv/Scripts/python deneyler/konum_florence/ekran_verisi.py` →
    `veri/ekran/0[3-7]_A.json`.
  - `.venv/Scripts/python -m mimarlik.ekran`.
- [ ] **Adım 7: Commit + push.** `git status` ile `veri/`, `kayitlar/` ve görsel görünmediğini kontrol et.

**Deneyebileceğin:**
1. `python -m mimarlik.ekran` çalıştır, tarayıcıda `http://127.0.0.1:8000/?kroki=04&kaynak=A&kisi=deneme` aç.
2. 04'ün fotoğrafı yeşil ve turuncu çerçevelerle görünür.
3. Sağdaki ilk soruyu bir düğmeyle cevapla.
4. `kayitlar/deneme/04.jsonl` dosyasında bir satır olmalı: tür, süre, eski ve yeni değer.

---

### Task 3 (Görev 3): Kişi seçimi ve ayar dosyası

**Dosyalar:**
- Oluştur: `mimarlik/ekran/ayar.py`, `ayarlar/olcum.json`.
- Değiştir: `sunucu.py`, `ekran.js`, `index.html`.
- Test: `tests/test_ekran_ayar.py`, `tests/test_ekran_sunucu.py`.

**Arayüzler:**
- Üretir: `Kisi(ad, isinma, sira: list[str], kaynak: dict[str, str], olcume_girmez: bool = False)`.
- `ayar_yukle(yol: Path) -> tuple[dict[str, Kisi], Path]` (kişiler, `yedek_klasoru`).
  - Doğrulama: ölçüme giren kişilerde (`olcume_girmez` değil) her ölçüm krokisi için kaynaklar zıt; `sira`
    kaynak anahtarlarıyla aynı küme. Bozuksa `ValueError` + neden.
- `rol(kisi: Kisi, kod: str) -> str`: `isinma` | `pilot` | `olcum`.
- `ayarlar/olcum.json`: tasarım 4.3'teki içerik, ısınma ikisinde `"02"`, `yedek_klasoru: "~/MimarlikYedek"`.
- API:
  - `GET /api/kisiler` → isim listesi.
  - `GET /api/oturum/{kisi}` → sıradaki krokiler: önce ısınma, sonra `sira`; bitenler işaretli.
  - `GET /api/kroki/{kod}?kisi=` → kaynak ayardan seçilir; **yanıtta `kaynak` alanı yoktur.**
  - `POST /api/olay` → sunucu `kaynak` ve `rol`'ü kendisi ekler.

- [ ] **Adım 1: Başarısız testler.**
  - `test_capraz_duzen_bozuksa_hata`: iki kişide 03 = A → `ValueError`, mesajda "03".
  - `test_pilot_capraza_katilmaz`.
  - `test_rol`: 02 → `isinma`; pilot'un 04'ü → `pilot`; mimarın 05'i → `olcum`.
  - `test_yanitta_kaynak_yok`: `GET /api/kroki/04?kisi=mimar` JSON'unda "kaynak" anahtarı ve "A"/"B" değeri yok.
  - `test_olaya_kaynak_sunucuda_eklenir`: kayıtta mimar 04 için `kaynak="B"`.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
  - Başlangıç ekranı: "Kimsiniz?" ve büyük isim düğmeleri (mimar, iç mimar, pilot).
  - Sonra sıradaki kroki açılır, üstte "Kroki 2/6" yazar.
- [ ] **Adım 4:** PASS. Tam test takımı geçer.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:**
1. Ekranı aç, "pilot"u seç. Önce 02, sonra 04 gelmeli.
2. Tarayıcının sayfa kaynağında ve ağ yanıtlarında A/B'nin görünmediğini kontrol edebilirsin.

---

### Task 4 (Görev 4): Bütün sorular, kesit, emin yer düzenleme, ekleme

**Kullanıcı notları (Görev 2 denemesi, 2026-11-29), bu görevin gereği:**
1. Fotoğraf ekrana sığsın (kaydırma olmadan; sağ panel yanında), yakınlaştırılabilsin, etkin soruya otomatik
   odaklansın (yakınlaşıp ortalasın).
2. Sayaç: "Soru 12 / 86".
3. Renk açıklaması: yeşil = okundu, turuncu = soru, mavi = şu anki (ve yükseklik notunun rengi).
4. Yükseklik notları ("K.H=243", "h1.217", "H=260") duvar ölçüsü değil: `Yer.tur = "yukseklik"` (varsayılan
   `"olcu"`), ayrı renk, duvara bağlanmaz. Dışa aktarmada kazanan okumaların ham metni `[hH]\s*\d{0,2}\s*[.:=]`
   içeriyorsa yükseklik. Testi: `test_ekran_verisi.py::test_yukseklik_turu` (03'ün "h1"/"h2" notları yukseklik,
   bir ölçü olcu).

**Dosyalar:**
- Değiştir: `ekran.js`, `ekran.css`, `index.html`, `sunucu.py` (olay doğrulama).
- Test: `tests/test_ekran_sunucu.py`.

**Arayüzler:**
- Sunucu, `POST /api/olay` için:
  - `yazma`, `emin_duzeltme` ve `ekleme`'de `yeni` sayı biçiminde değilse 422.
    - Kabul edilen: sayı = rakamlar, isteğe bağlı virgüllü kesir; terim = sayılar `+` ile ("45+2"); metin =
      terimler tek boşlukla. Regex `^\d+(,\d+)?(\s*\+\s*\d+(,\d+)?)*( \d+(,\d+)?(\s*\+\s*\d+(,\d+)?)*)*$`.
    - `yeni` girilen metin olduğu gibi kaydedilir. Ayrıca `yeni_deger` = her terimin toplamı, boşlukla birleşik
      ("45+2" → "47", "1,5+0,5 20" → "2 20"; virgül korunur, tam sayıysa kesirsiz).
    - İstisna: `emin_duzeltme`'de `yeni=null` ("sayı yok").
  - Aynı kişi/kroki/yer için ikinci cevap (`onay`, `aday_secimi`, `yazma`, `sayi_yok`) 409.
  - `emin_duzeltme` aynı yere birden çok kez yazılabilir.
  - `ekleme`'de `yer` = `e<n>`, `kutu` alanı (tıklanan nokta etrafında 1 karakter boyu kare).
- Ön yüz:
  - Sorular sırayla (fotoğrafta yukarıdan aşağı, soldan sağa).
  - Kesit tarayıcıda kırpılır: kutunun 3 katı, en az 192 px, `yon` kadar CSS ile döndürülmüş.
  - Soru türleri: 1. aday → `onay`, diğer aday → `aday_secimi`, "Başka" → `yazma`, "Burada sayı yok" →
    `sayi_yok`.
  - Emin yer: listede ya da fotoğrafta tıklayınca küçük düzenleme kutusu → `emin_duzeltme`. Üzerine gelince
    fotoğraftaki kutu parlar.
  - Fotoğrafa (yer olmayan bir noktaya) tıklayınca "Bu noktaya sayı ekle" kutusu → `ekleme`.
  - Yakınlaştır/kaydır: tekerlek + sürükleme.

- [ ] **Adım 1: Başarısız testler.**
  - `test_ayni_yer_iki_kez_tek_cevap`: ikinci `aday_secimi` 409, dosyada 1 satır.
  - `test_yazma_gecersiz_deger_reddedilir`: `"12o"` ve `""` → 422.
  - `test_arti_kabul_ve_hesaplanir`: `"45+2"` → 200, kayıtta `yeni="45+2"`, `yeni_deger="47"`; `"45+"` → 422.
  - `test_emin_duzeltme_tekrar_yazilabilir`.
  - `test_ekleme_kutu_ister`.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:**
1. "pilot" ile 04'ü baştan sona yap: bütün soruları cevapla, bir emin sayıyı düzelt, fotoğrafa tıklayıp eksik bir
   sayı ekle.
2. `kayitlar/pilot/04.jsonl`'de her işlem doğru türle görünmeli.
3. Çift tıklayınca tek satır yazılmalı.

---

### Task 5 (Görev 5): Süre, ara ver, Bitti, yedek

**Dosyalar:**
- Değiştir: `kayit.py`, `sunucu.py`, `ekran.js`, `index.html`.
- Test: `tests/test_ekran_kayit.py`, `tests/test_ekran_sunucu.py`.

**Arayüzler:**
- Üretir (`kayit.py`):
  - `ozet_yolu(kok, kisi, kroki) -> Path` → `kok/<kisi>/<kroki>_ozet.json`.
  - `acilis(kok, kisi, kroki, kaynak, rol) -> dict`: özet yoksa oluşturur (`ilk_acilis`), varsa olduğu gibi döner.
  - `ara(kok, kisi, kroki, ms: int)`: `ara_ms` toplamına ekler.
  - `bitir(kok, kisi, kroki, son_sayilar: list[dict], yedek: Path) -> dict`:
    - Özet alanları: `bitis`, `toplam_ms` = bitis − ilk_acilis − ara_ms, `bosta` (2 dk'yı aşan olay aralıkları),
      `son_sayilar` (`[{yer, kutu, deger}]`, Faz 3 doğru cevabı).
    - `kok/<kisi>/<kroki>.*` dosyalarını `yedek/<kisi>/`'ye kopyalar.
- API: `POST /api/acilis`, `POST /api/ara`, `POST /api/bitti`.
- Ön yüz:
  - "Ara ver" düğmesi örtülü bir "Devam" ekranı açar, süresi `ara`'ya gider.
  - "Bitti" iki durumlu:
    - 03–07: plan metni + "Kaydedildi, sonraki kroki".
    - 01–02: Görev 7'ye kadar aynı metin.
  - `sure_ms`: önceki olaydan ya da sorunun görünmesinden bu olaya; ara süresi düşülmüş.

- [ ] **Adım 1: Başarısız testler.**
  - `test_yeniden_acinca_ilk_acilis_korunur`.
  - `test_toplam_aradan_dusulur`: `ara(…, 60000)` sonrası `toplam_ms` 60000 az.
  - `test_bosta_isaretlenir`: olaylar arası 150 s → `bosta` 1 öğe.
  - `test_bitince_yedege_kopyalanir`: `tmp_path/yedek/<kisi>/04.jsonl` ve `04_ozet.json` var.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:**
1. 04'ü yarıda bırak, tarayıcıyı kapatıp aç. Kaldığın sorudan devam etmeli.
2. "Ara ver"e bas, bir dakika bekle, devam et, sonra "Bitti".
3. `04_ozet.json`'da toplam süreden aranın düşüldüğünü ve `~/MimarlikYedek/pilot/` içindeki kopyayı gör.

---

### Task 6 (Görev 6): B okumalarının dışa aktarımı

**Dosyalar:**
- Değiştir: `deneyler/konum_florence/ekran_verisi.py`.
- Test: `deneyler/konum_florence/test_ekran_verisi.py`.

**Arayüzler:**
- Üretir: `b_verisi(kod: str) -> KrokiVerisi`.
  - Yerler A ile aynı.
  - Düşük destekli yerde Qwen'in hedef değerleri: `puanla_kesit_b.hedefte` + `tespitler`, `kesit_b_qwen_3x.json`.
  - `emin` = destek ≥ 2,5 ya da Qwen değeri = 1. aday.
  - `adaylar` = Qwen değerleri + Florence adayları, tekrarsız, en çok 3.
- `main()` A ile birlikte `veri/ekran/<kod>_B.json` de yazar.

- [ ] **Adım 1: Başarısız test.** `test_b_sayilari`: düşük destekli olup B'de `emin=True` olan yer toplamı 13
  (bölüm 14: 9 + 3 + 1); `emin=False` 73.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS. Dışa aktarmayı yeniden çalıştır.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:** "mimar" ile 04'ü aç (B). Soru sayısı A'dakinden az olmalı ve ekranda bunun dışında bir fark
görünmemeli. Kaydı sonra sil: ölçüme girmesin.

---

### Task 7 (Görev 7): 01–02 uçtan uca (canlı akış, plan, DXF/DWG, kapanma, duvar vurgusu)

**Dosyalar:**
- Değiştir: `mimarlik/kroki.py` (`coz`'a düzeltme girişi, rapora parça koordinatları).
- Oluştur: `mimarlik/ekran/canli.py`.
- Değiştir: `sunucu.py`, `ekran.js`.
- Test: `tests/test_kroki.py`, `tests/test_ekran_canli.py`.

**Arayüzler:**
- Üretir (`kroki.py`): `Duzeltme(degerler: dict[tuple[float, float, float, float], int | None],
  eklenenler: list[tuple[int, Kutu]], kapilar: list[Nokta])`.
- `coz(bgr, sor, kayit=None, duzeltme: Duzeltme | None = None) -> dict`:
  - `eklenenler`, `degerleri_ata`'dan önce Qwen öğelerine eklenir.
  - `kapilar` `KapiIpucu(nokta, "kullanici", None)` olarak 2. geçişe girer.
  - `degerler` (anahtar = ölçünün `bolge` kutusu), `birlestir`'den sonra uygulanır: değer değişir, `emin=True`;
    `None` ise ölçü düşer.
  - Rapora `"parcalar_px": {parca_id: [bas, bit]}` eklenir.
  - `duzeltme=None` iken bugünkü çıktı birebir aynı.
- Üretir (`canli.py`):
  - `canli_verisi(rapor: dict, fotograf: str) -> KrokiVerisi`.
    - Yükseklik notu (Görev 4, `tur="yukseklik"`) duvara bağlanmaz: `duvar=None`, `Duzeltme.degerler`'e girmez.
    - Her ölçü bir `Yer`: `id = "o<i>"`, `kutu = bolge`, `deger`, `adaylar=[deger]`, `emin`,
      `duvar = parcalar_px[parca_id]`.
    - Her boşluk bir `KapiSorusu`. `plan_kurulabilir = rapor["kenarlar"]` boş değil.
  - `yeniden_coz(kod, olaylar, kayit) -> dict`: olaylardan `Duzeltme` kurar, `coz` çalıştırır.
- API:
  - 02 açılınca `output/02_*.json`'daki `ham` ile `coz` (kayıtlı Qwen).
  - `POST /api/bitti` 01–02'de `yeniden_coz` çalıştırır. `output/ekran/<kisi>_02.dxf` (+ DWG) yazar, plan
    önizlemesini `araclar.dxf_resim.dxf_resmi` ile PNG olarak `yuklenen/`'e yazar, kapanma notlarını döner.
  - `GET /indir/{kisi}/{kod}.dxf|.dwg`.
- Ön yüz:
  - Seçili ya da düzeltilmiş yerin duvarı fotoğrafta kalın çizgiyle vurgulanır.
  - "Yanlış duvar" düğmesi → `baglama_yanlis` (düzeltme yapmaz).
  - "Kapı mı?" soruları evet/hayır → `kapi_cevabi`.
  - Bitti'den sonra plan önizlemesi, kapanma ("kapanıyor" ya da "yatayda 48 cm fark") ve indirme düğmeleri.
  - Eklenen bir sayı hiçbir ölçüye dönüşmediyse (bölge yok): "Bu sayı kaydedildi ama plana bağlanamadı".
    Testi: `test_ekran_canli.py::test_baglanamayan_ekleme_bildirilir` (bölgesiz yere ekleme → yanıtta
    `baglanamayan: ["e1"]`).

- [ ] **Adım 1: Başarısız testler.**
  - `test_kroki.py::test_duzeltmesiz_cikti_degismez`: mevcut sentetik testle `duzeltme=None` ve `Duzeltme({}, [], [])`
    aynı rapor.
  - `test_kroki.py::test_deger_duzeltmesi_plani_degistirir`: sentetik krokide bir ölçü 60 artırılınca o eksenin
    `fark_cm`'i 60 değişir, öbürü aynı.
  - `test_ekran_canli.py::test_02_162_102`: `ornekler/02` ve `output/02_*.json` yoksa skip. 162'nin yeri
    `emin_duzeltme` 162 → 102 ile çözülünce o eksenin farkı 60 cm değişir. 02 çizim hatalı, kapanması beklenmez;
    `tests/test_cizim_hatali.py` geçmeye devam eder.
  - `test_ekran_canli.py::test_canli_verisi_duvar_koordinati`.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS. Tam takım geçer.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:**
1. "pilot" ile ısınma 02'yi yap. 162'ye tıklayınca bağlı duvar vurgulanmalı; 102 yap.
2. "Bitti"ye bas. Plan önizlemesi ve kapanma farkı çıkmalı; fark, düzeltmeden öncekinden 60 cm farklı.
3. DWG'yi indirip AutoCAD Web'de aç.

---

### Task 8 (Görev 8): Analiz betiği

**Dosyalar:**
- Oluştur: `deneyler/duzeltme_olcumu/analiz.py`, `deneyler/duzeltme_olcumu/test_analiz.py`.

**Arayüzler:**
- Tüketir: Görev 5'in JSONL ve `_ozet.json` dosyaları (`kayitlar/` ya da yedek klasörü, argümanla).
- Üretir: `analiz(kok: Path, pilot: bool = False) -> dict`. Yalnız `rol="olcum"`; `pilot=True` ise yalnız pilot.
  - `kroki_kaynak`: kroki × kaynak × kişi düzeltme sayısı, `toplam_ms`.
  - `tur_ortalama_ms`.
  - `emin_yanlis`: `emin_duzeltme` sayısı.
  - `gizle_tahmini`: her sorulan yer için cevap sayıysa o kişinin ortalama `ekleme` süresi, `sayi_yok` ise 0;
    `"tahmin": true`.
  - `baglama_yanlis` sayısı.
- `main()` Türkçe tablo basar ve `sonuclar/analiz.json` yazar.

- [ ] **Adım 1: Başarısız test.** `test_analiz_sentetik`:
  - İki kişi, iki kroki, elle yazılmış olaylar. Toplamlar, tür ortalamaları ve `gizle_tahmini` elle hesapla aynı.
  - Isınma ve pilot olayları sayılmıyor.
  - `gizle_tahmini["tahmin"] is True`.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS.
- [ ] **Adım 5:** Commit + push; CLAUDE.md günlüğüne bir satır.

**Deneyebileceğin:** Pilot kayıtlarınla `python deneyler/duzeltme_olcumu/analiz.py kayitlar` çalıştır. Pilot
"ölçüme girmez" olduğu için tablo boş çıkmalı; `--pilot` bayrağıyla seninki görünmeli.
