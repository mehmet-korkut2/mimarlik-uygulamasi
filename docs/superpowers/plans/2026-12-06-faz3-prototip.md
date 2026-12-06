# Faz 3 prototip Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fotoğraftan (Aşama 1: ölçüsüz iskelet → Aşama 2: sayıları kısıtla oturtma → sorular) çok odalı DWG ve
her aşamanın ayrı ölçümü.

**Architecture:**
- Aşama 1: kural tabanlı görüntü işleme ile duvar grafiği (doğru iskelet JSON biçimi).
- Aşama 2: grafik üzerinde doğrusal en küçük kareler + sayı alternatifleri / bağlama aramasıyla duvar boyları;
  çözülemeyen her şey soru.
- Çizim: mevcut DXF / DWG modülleriyle.
- Ölçüm: dondurulmuş doğru iskelet + doğru ölçüye göre; soruları otomatik "kâhin" cevaplar.

**Tech Stack:** Python, OpenCV, NumPy (+ SciPy `linear_sum_assignment`, `lstsq`), ezdxf, FastAPI.

**Spec:** `docs/superpowers/specs/2026-12-06-faz3-prototip-design.md`

## Global Constraints

- Dal `faz3-prototip`; `olcum-v2`, ölçüm ekranı ve mevcut modüllerin davranışı değişmez; main'e birleştirme yalnız
  kullanıcı onayıyla.
- Fotoğraf, kontrol görseli, DXF/DWG depoya girmez (`ornekler/`, `output/`, `gorseller/` .gitignore; gizlilik hook'u).
- Doğru iskeletler donduruldu (`test_dogru_iskelet.py`); Aşama 1 ve 2 kodu `dogru_iskelet/` ve doğru ölçüleri
  okumaz (yalnız `deneyler/faz3_prototip/olc.py` ve `kahin.py` okur). Bir test bunu denetler.
- Saklı test (`ornekler/mimar_evi/`): Görev 9'a kadar hiçbir betik, test ya da Claude açmaz.
- 07 başarı ölçütüne girmez; ayrı "zor kroki" raporu.
- Ölçüm eşikleri tasarım 7'de önceden yazıldı; sonuca göre değiştirilmez.
- Türkçe yorum ve çıktı; her görevden sonra dur, kullanıcıya ne deneyeceğini söyle.

## Review Focus

1. **Doğru cevaba sızıntı:** Aşama 1 / 2 modülü `dogru_iskelet` ya da `dogru_olcu` yoluna, sabit bir krokiye özel
   değere dokunursa ölçüm geçersiz. Görev 2'de import / yol denetim testi.
2. **Eksik ya da çelişkili sayı:** çözücü tekil matrisle çökmemeli; belirsiz duvar soru olmalı. Görev 3'te "sayısı
   eksik oda", "iki sayı çelişiyor" testleri.
3. **Kapanmayan çizim (01, 02, i05):** en az tutarsız çözüm + fark raporu; kapanıyor gibi çizilmemeli. Görev 3–5.
4. **Duvar sanılan sayı, ölçü çizgisi, tarama:** Aşama 1 testleri sentetik görsellerle (ince ölçü çizgisi + tik, tarama
   şeridi, mobilya dikdörtgeni). Görev 6.
5. **Soru sayısı patlaması:** soru listesi tekrarsız ve sıralı; okuma soruları kısıtla çözülebiliyorsa sorulmaz.
   Görev 4'te "kısıtla çözülen okuma sorulmaz" testi.

---

### Task 1 (Görev 1): Doğru ölçüler (cm) ve mimara "?" listesi — DONDURULUR

**Files:**
- Create: `deneyler/faz3_prototip/dogru_olcu/<kod>.py` (01–07, i03–i05)
- Create: `deneyler/faz3_prototip/dogru_olcu/sorular_olcu.md`
- Modify: `docs/mimar_gorusmesi_2.md` (D'ye "D4. 05–07 ölçü soruları")
- Modify: `deneyler/faz3_prototip/dogru_iskelet/dondurma.json`
- Test: `deneyler/faz3_prototip/test_dogru_olcu.py`

**Interfaces:**
- Produces: `OLCU = {"kroki", "birim": "cm", "duvarlar": {duvar_id: {"parcalar": [(deger, tur, not)],
  "kalinlik": deger | None, "kaynak": str}}}`
  - `deger`: sayı ya da `Bilinmez(soru, varsayilan)`;
  - `tur`: `"duvar" | "kapi" | "pencere" | "bosluk"`.
- Produces: `yukle_olcu(kod) -> dict` (`deneyler/faz3_prototip/dogru_olcu/__init__.py`).

- [ ] **Step 1: Write the failing test.** `test_her_kroki_icin_olcu_var` (10 dosya); `test_duvar_idleri_iskeletle_ayni`
  (her ölçü anahtarı o krokinin iskeletinde; "yok" türü duvarlar hariç her duvarın ölçüsü var);
  `test_acikliklar_parcalarla_uyumlu` (iskeletteki her açıklık için o duvarda aynı türde bir parça);
  `test_04_plan_04_ile_ayni` (WC.1 = 175, O2.2 = 51 + 144 pencere + 70 ...).
- [ ] **Step 2:** `pytest deneyler/faz3_prototip/test_dogru_olcu.py -v` → FAIL (modül yok).
- [ ] **Step 3: Dosyaları yaz.**
  - 03 / 04: `plan_03.py` / `plan_04.py` kenarları → iskelet duvar adları; Bilinmez varsayılanla.
  - 01 / 02: `ocr_karsilastirma/dogru_cevaplar.py` + iskelet sırası.
  - i03–i05: `internet_krokileri/dogru_cevaplar.py` (m → cm).
  - 05–07: `dogru_cevaplar_03_07.py` + fotoğraf; emin olunmayan Bilinmez, `sorular_olcu.md`'ye.
- [ ] **Step 4:** test → PASS; `test_dogru_iskelet.py` hâlâ PASS.
- [ ] **Step 5:** `dondurma.json`'a doğru ölçü özetleri; commit "Faz 3: doğru ölçüler (DONDURULDU)".
- **Kullanıcının deneyeceği:**
  - `sorular_olcu.md` ve görüşme D4'ü okumak;
  - 05 / 06'da bir iki duvarın değerini fotoğrafla karşılaştırmak;
  - onaylayınca donar.

### Task 2 (Görev 2): Ölçüm altyapısı ve kâhin

**Files:**
- Create: `deneyler/faz3_prototip/olc.py`
- Create: `deneyler/faz3_prototip/kahin.py`
- Create: `mimarlik/faz3/__init__.py`
- Create: `mimarlik/faz3/iskelet.py`
- Test: `deneyler/faz3_prototip/test_olc.py`, `tests/faz3/test_iskelet.py`, `tests/faz3/test_sizinti.py`

**Interfaces:**
- Produces `mimarlik/faz3/iskelet.py`:
  - dataclasses `Duvar(id, a, b, cizgi, kalinlik_px, emin)`, `Aciklik(id, duvar, a, b, tur, emin)`,
    `Kolon(id, a, b)`, `Oda(ad, duvarlar, emin)`, `Iskelet(kroki, duvarlar, acikliklar, kolonlar, odalar)`;
  - `iskelet_yukle(yol) -> Iskelet`, `iskelet_yaz(isk, yol)`, `karakter_yuksekligi(bgr) -> float`
    (on_isleme'nin renkten bağımsız sürümü).
- Produces `olc.py`:
  - `asama1_olc(bulunan: Iskelet, dogru: Iskelet, h: float) -> dict`: duvar P/R/F1, açıklık P/R, oda P/R
    (IoU ≥ 0,5), ortak duvar doğruluğu, eşleme listesi;
  - `geometri_olc(cozum, dogru_olcu, eslesme) -> dict`: boy MAE / en büyük, oda kapanması;
  - `rapor_satiri(...)`.
- Produces `kahin.py`: `Kahin(dogru_iskelet, dogru_olcu).cevapla(soru) -> cevap`. Soru türleri Görev 4'te sabitlenir;
  burada arayüz + "bilinmeyen soru türü" hatası.

- [ ] **Step 1: Failing tests.**
  - `test_kendisiyle_tam_puan` (her doğru iskelet kendisiyle F1 = 1);
  - `test_bir_duvar_silinince_duyarlilik_duser` (04'ten W1 silinince duvar R = 11/12);
  - `test_kaydirilmis_duvar_esik_icinde` (2h kayma eşleşir, 4h eşleşmez);
  - `test_oda_iou`;
  - `test_sizinti`: `mimarlik/faz3/**` içinde "dogru_iskelet", "dogru_olcu", "kahin", "ornekler/mimar_evi" metni
    ve kroki kodu sabiti ("04" vb.) yok.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3: Uygula.** Eşleme `scipy.optimize.linear_sum_assignment`, maliyet = iki uç ortalama uzaklığı (ters yön
  de denenir); eşikler tasarım 7.
- [ ] **Step 4:** PASS. **Step 5:** commit.
- **Kullanıcının deneyeceği:** `python deneyler/faz3_prototip/olc.py --kendisi` → 10 krokinin hepsinde 1,00 tablosu.

### Task 3 (Görev 3): Aşama 2 çözücü (doğru iskelet + doğru bağlanmış sayılar)

**Files:**
- Create: `mimarlik/faz3/asama2/__init__.py`
- Create: `mimarlik/faz3/asama2/cozucu.py`
- Test: `tests/faz3/test_cozucu.py`

**Interfaces:**
- Consumes: `Iskelet`.
- Produces:
  - `Kisit(duvar_idler: list[str], deger_cm: float, kaynak: str)` (parça zinciri = toplam);
  - `cozu(isk: Iskelet, kisitlar: list[Kisit], kalinlik: dict[str, float]) -> Cozum`;
  - `Cozum(boylar: dict[str, float], kose: dict[str, (x, y)] cm, artik_oda: dict[str, (dx, dy)], belirsiz:
    list[str], kullanilan: list[Kisit], celisen: list[Kisit])`.
- Yön: iskelet açısı, eksene ≤ 8° ise baskın eksene yakalanır (baskın eksen = duvar açılarının ağırlıklı modu).
- Denklemler: oda başına Σ Lᵢ·uᵢ = 0; her kısıt Σ L = değer; en küçük kareler (`numpy.linalg.lstsq`), ağırlık: sayı
  kısıtı 1, kapanma 1. Belirsiz = sıfır uzayına giren duvar (rank analizi). İç ölçü − yarım kalınlık düzeltmesi
  tasarım 9.

- [ ] **Step 1: Failing tests.**
  - `test_dikdortgen_kapanir` (4 duvar, 2 sayı → karşılıklar eşit, artık 0);
  - `test_l_oda`;
  - `test_egik_duvar` (03 benzeri, açı korunur);
  - `test_iki_oda_ortak_duvar_tek_degisken`;
  - `test_sayisi_eksik_duvar_belirsiz` (3 sayılı dikdörtgende değil, 1 sayılıda belirsiz listesinde; çökme yok);
  - `test_celiski_artik_raporlanir` (02 gibi kapanmayan: artık ≈ beklenen fark);
  - `test_parca_zinciri` (74 + 88 + 74 = sol duvar).
- [ ] **Step 2:** FAIL. **Step 3:** uygula. **Step 4:** PASS.
- [ ] **Step 5:** `deneyler/faz3_prototip/asama2_dogru.py`: 01–06, i03–i05 doğru iskelet + doğru ölçü kısıtları.
  - Rapor: boy MAE, oda artığı.
  - Beklenen: 03 / 04 / i03 / i04 artık ≤ 2 cm (Bilinmez varsayılanlarıyla); 01, 02, i05 bilinen fark (40 / 53,
    48 / 60, 10 cm).
- [ ] **Step 6:** commit.
- **Kullanıcının deneyeceği:** tabloyu okumak; 02'de çözücünün bulduğu farkın mimarın doğruladığı 48 / 60 cm ile
  aynı olduğunu görmek.

### Task 4 (Görev 4): Aşama 2 tam: sayı alternatifleri, bağlama, sorular (doğru iskeletle)

**Files:**
- Create: `mimarlik/faz3/asama2/sayilar.py`, `baglama.py`, `sorular.py`, `akis.py`
- Test: `tests/faz3/test_sayilar.py`, `test_baglama.py`, `test_sorular.py`
- Create: `deneyler/faz3_prototip/asama2_okuma.py`

**Interfaces:**
- Consumes: okuma v3 yerleri (`mimarlik.ekran.veri.KrokiVerisi` biçimi: kutu, değer, adaylar, emin, tur); `cozu`.
- Produces:
  - `alternatifler(deger: str, birim_ipucu) -> list[(cm, ceza)]`: virgül kaybı ×10 / ÷10, m ↔ cm, adaylar;
  - akla yatkınlık: oda duvarı 20–3000 cm, kalınlık 5–60;
  - `adaylar(yer, isk) -> list[(duvar_zinciri, puan)]`: kutu–duvar uzaklığı, yazı yönü ∥ duvar, aynı taraf, ölçü
    çizgisi uçları (zayıf);
  - `ara(isk, yerler) -> Secim`: en az artık + ceza; ışın araması, en çok N kombinasyon;
  - `Soru(id, tur: "okuma" | "baglama" | "duvar_var_mi" | "bitisik_mi" | "kapi_mi" | "aci", hedef, secenekler,
    etki_cm)`;
  - `soru_listesi(secim, cozum) -> list[Soru]`: etkiye göre sıralı, tekrarsız;
  - `akis(isk, yerler, cevaplayici) -> (Cozum, list[(Soru, cevap)])`: soru → cevap → yeniden çöz, sorular bitene
    kadar.
- `Kahin.cevapla` Görev 2'deki arayüzle bu soru türlerine bağlanır.

- [ ] **Step 1: Failing tests.**
  - `test_virgul_kaybi_alternatifi` ("35" m'li krokide 3,5 m);
  - `test_akla_yatkinlik_eler` (35 m oda duvarı elenir);
  - `test_baglama_en_yakin_paralel_duvar`;
  - `test_kisitla_cozulen_okuma_sorulmaz` (162 / 102 çelişkisinde kapanan seçilir, emin olmayan okuma soru olmaz);
  - `test_cozulemeyen_soru_olur`;
  - `test_soru_sirasi_etkiye_gore`;
  - `test_akis_kahinla_dogru_plana_varir` (sentetik iki oda).
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5:** `asama2_okuma.py`: doğru iskelet + okuma v3 + kâhin.
  - Kroki başına soru sayısı (türüne göre), cevaplardan sonra boy MAE.
  - Okuma v3 verisi: 03–07 `veri/okuma_v3/`; 01–02 ve i03–i05 için `okuma_v3.py`'ye genel bir giriş eklenir.
  - Sonuçlar `sonuclar/asama2_okuma.json`.
- [ ] **Step 6:** commit.
- **Kullanıcının deneyeceği:**
  - tabloda ≤ 20 soru tutuyor mu (ana risk) bakmak;
  - 04'te sorulan soruların listesini okuyup "bunu ben de sorardım" demek.

### Task 5 (Görev 5): Çizim: çözümden çok odalı DXF / DWG / önizleme

**Files:**
- Create: `mimarlik/faz3/cizim.py`
- Test: `tests/faz3/test_cizim.py`

**Interfaces:**
- Consumes: `Iskelet`, `Cozum`.
- Produces: `ciz(isk, cozum, cikti_klasoru, ad) -> {"dxf", "dwg" | None, "png", "rapor_json"}`.
- Katmanlar ürünle aynı:
  - DUVAR: iki yüz + tarama;
  - KAPI;
  - PENCERE;
  - OLCU: iç ölçüler;
  - KONTROL: varsayımlar, oda kapanma farkı, cevaplanmamış sorular;
  - yazı: oda adları.
- Ortak duvar bir kez çizilir; kalınlık yazılmamışsa varsayım işaretli. PNG: matplotlib ya da OpenCV ile plan
  önizlemesi.

- [ ] **Step 1: Failing tests.**
  - `test_katmanlar_ve_audit` (audit temiz);
  - `test_ortak_duvar_bir_kez`;
  - `test_kapi_boslugu_govdede`;
  - `test_kapanmayan_oda_kontrolde`.
- [ ] **Step 2–4:** FAIL → uygula (`cok_oda.cizim` gövde / kapı fonksiyonları yeniden kullanılır) → PASS.
- [ ] **Step 5:** `python -m mimarlik.faz3 --iskelet-dogru 04` (yalnız deney bayrağı: doğru iskelet + okuma v3 +
  kâhin) → `output/faz3/04.dwg`. Commit.
- **Kullanıcının deneyeceği:** 04 ve 03 DWG'lerini AutoCAD Web'de açmak (katmanlar, ölçüler, kapanma notu).

### Task 6 (Görev 6): Aşama 1a: mürekkep, sayı / ölçü çizgisi ayıklama, doğru parçaları, çift çizgi

**Files:**
- Create: `mimarlik/faz3/asama1/__init__.py`, `murekkep.py`, `parcalar.py`, `cift_cizgi.py`
- Test: `tests/faz3/test_asama1_parcalar.py` (sentetik görsellerle)
- Create: `deneyler/faz3_prototip/asama1_olc.py`

**Interfaces:**
- Produces:
  - `koyuluk(bgr) -> ndarray` (renkten bağımsız);
  - `metin_maskesi(yerler, sekil) -> mask` (okuma v3 kutuları);
  - `parcalar(bgr, maske, h) -> list[Parca(a, b, kalinlik, koyuluk, tarama_mi, olcu_cizgisi_mi)]`;
  - `cift_eslestir(parcalar, h) -> list[Duvar]` (orta çizgi + kalınlık; tarama arası tek duvar).
- Sınıflama özellikleri (genel, h'ye oranlı): çizgi kalınlığı, uzunluk, ucunda tik / ok, paralel duvar parçasına
  sabit uzaklıkta, metin kutusuna değmesi, renk farkı (varsa), kısa çapraz çizgi yoğunluğu (tarama).

- [ ] **Step 1: Failing tests** (sentetik):
  - `test_kalin_cizgi_duvar_ince_olcu_cizgisi_degil`;
  - `test_tarama_tek_duvar`;
  - `test_cift_cizgi_tek_duvar_kalinlikla`;
  - `test_sayi_kutusu_duvar_uretmez`;
  - `test_mobilya_dikdortgeni_bagimsiz`;
  - `test_egik_cizgi_korunur`.
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5:** `asama1_olc.py` duvar P / R / F1 (henüz oda yok) 01–06, i03–i05 + 07 ayrı → `sonuclar/asama1.json`.
  **Ayar kuralı:** eşikler yalnız sentetik testlerden ve h'den; doğru iskelet sonucuna bakıp eşik değiştirmek
  yasak, değiştirilirse rapora "sonuca göre değiştirildi" yazılır.
- [ ] **Step 6:** commit.
- **Kullanıcının deneyeceği:** `gorseller/asama1_<kod>.png` (bulunan duvarlar + doğru iskelet üst üste) birkaç krokide.

### Task 7 (Görev 7): Aşama 1b: grafik, açıklıklar, odalar, ortak duvar, iskelet soruları

**Files:**
- Create: `mimarlik/faz3/asama1/grafik.py`, `acikliklar.py`, `odalar.py`, `iskelet_bul.py`
- Test: `tests/faz3/test_asama1_grafik.py`

**Interfaces:**
- Consumes: `Duvar` listesi, okuma v3 yerleri (oda adı yazıları için yalnız konum).
- Produces:
  - `grafik(duvarlar, h) -> Iskelet` (uç birleştirme, T kesişim, açı yakalama);
  - `acikliklar(isk, parcalar, h)`: aynı doğrudaki iki duvar arası boşluk + yay / tik → kapı / pencere / boşluk,
    emin bayrağı;
  - `odalar(isk) -> list[Oda]`: düzlemsel grafiğin iç yüzleri, açıklıklar sanal kenarla kapatılır; açık uçlar soru;
  - `iskelet_bul(bgr, yerler) -> (Iskelet, list[Soru])`: "burada duvar var mı?", "bu iki oda bitişik mi?",
    "kapı mı?".

- [ ] **Step 1: Failing tests** (sentetik):
  - `test_iki_oda_ortak_duvar`;
  - `test_kapi_boslugu_ve_yay`;
  - `test_pencere_cift_tik`;
  - `test_acik_uclu_koridor_soru_uretir`;
  - `test_t_kesisim`.
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5:** `asama1_olc.py` tam metrikler (duvar, açıklık, oda, ortak duvar) → kroki başına tablo. Commit.
- **Kullanıcının deneyeceği:** bulunan odaları doğru iskeletle yan yana görmek (`gorseller/asama1_<kod>.png`).

### Task 8 (Görev 8): Uçtan uca + soru ekranı

**Files:**
- Create: `mimarlik/faz3/__main__.py`, `mimarlik/faz3/ekran/` (sunucu + statik)
- Test: `tests/faz3/test_ekran.py` (TestClient)
- Create: `deneyler/faz3_prototip/uctan_uca.py`

**Interfaces:**
- Komut satırı: `python -m mimarlik.faz3 <foto>` → okuma v3 → Aşama 1 → Aşama 2 → sorular (komut satırında
  `--kahin` deney bayrağıyla ya da ekranda) → DWG.
- Ekran: port 8001.
  - Fotoğraf + soru kartı (türüne göre: duvar / sayı vurgulu);
  - cevap → yeniden çöz;
  - bitince plan önizlemesi, oda kapanması, DWG indirme;
  - her soru ve süre JSONL kaydı (`kayitlar/faz3/`, gizlilik hook'unda).

- [ ] **Step 1: Failing tests.**
  - `test_soru_cevap_dongusu`;
  - `test_sorular_bitince_dwg_baglantisi`;
  - `test_kayit_yaziliyor`.
- [ ] **Step 2–4:** FAIL → uygula → PASS.
- [ ] **Step 5:** `uctan_uca.py` kâhinle 01–06, i03–i05 + 07 ayrı.
  - Ölçülenler: soru sayısı (türüne göre), aşama hataları, DWG ↔ doğru plan (oda / duvar eşleşmesi, boy MAE),
    başarı ölçütü (bölüm 4).
  - Rapor taslağı `deneyler/faz3_prototip/RAPOR.md`.
- [ ] **Step 6:** commit.
- **Kullanıcının deneyeceği:** `python -m mimarlik.faz3.ekran` ile 04'ü kendisi cevaplamak; DWG'yi AutoCAD Web'de
  açmak; sonra mimara göstermek (mimar "doğru" der mi).

### Task 9 (Görev 9): Yöntemi dondur, saklı test, rapor

**Files:**
- Create: `deneyler/faz3_prototip/yontem_dondurma.json` (git commit + modül özetleri)
- Modify: `deneyler/faz3_prototip/RAPOR.md`, `CLAUDE.md` (günlük)

- [ ] **Step 1:** Yöntemi dondur: commit karması ve `mimarlik/faz3` özetleri dosyaya; kullanıcı onayı.
- [ ] **Step 2:** `mimar_evi` fotoğraflarına **bir kez**, ayar yapmadan: okuma v3 + uçtan uca. Kâhin yok; çıktı
  kaydedilir.
- [ ] **Step 3:** Ancak şimdi: mimar_evi doğru iskeleti (aynı araçla, kullanıcı onayı) + doğru ölçü (mimarın
  listesinden) → ölçüm.
- [ ] **Step 4:** Rapor.
  - Kroki başına tablo; aşama ayrımı; başarı ölçütü evet / hayır.
  - "≤ 20 soru" ana risk sonucu.
  - 07 ayrı.
  - Saklı test sonucu.
  - Yöntemde dondurmadan sonra değişiklik yok: varsa sebebiyle.
- [ ] **Step 5:** commit; main'e birleştirme kullanıcı kararı.
- **Kullanıcının deneyeceği:** raporu okumak; mimarla saklı testin DWG'sine bakmak.

---

## İlerleme (ledger; yeni oturum buradan devam eder)

Kullanıcı (2026-12-06): Görev 1–8 durmadan; **Görev 9'dan önce DUR**. Onay gereken yerde en makul seçim + "kullanıcı
onayı bekliyor". Görev 4 ve 8'den sonra taze alt ajanla inceleme. Takılırsa (2 deneme) not al, sonrakine geç.
mimar_evi: fotoğraf yok (2026-12-06); gelince okuma v3 verisi çıktısına bakmadan hazırlanır.

- Hazırlık: tasarıma B planı + "zayıf" eşiği; görüşme D4 (kalınlık) eklendi.
- Görev 1: complete. `dogru_olcu/o<kod>.py` (10), `sorular_olcu.md`, görüşme D5, dondurma.json `olcu_dosyalari`,
  testler 24/24. Ruling: geometri orta çizgide, iç ölçü = orta − uç komşu yarım kalınlıklar; kalınlık yazılı → o,
  çift → varsayım, tek → 0 — oran yorumu sade — yanlışsa çözücüde kalınlık düzeltmesi değişir. Ruling: B değerleri
  boy hatası ölçümüne girmez (ölçeksiz oran tahmini) — yanlışsa ölçülen duvar azalır. Ruling: açıklık parçası yalnız
  genişlik yazılıysa — test gevşetildi.
- Görev 2: complete. mimarlik/faz3/iskelet.py, olc.py (asama1_olc, geometri_olc, --kendisi hepsi 1,00), kahin.py iskeleti, sızıntı testi; 29 test.
- Görev 3: complete. `mimarlik/faz3/asama2/cozucu.py` (düğüm konumları en küçük kareler; yön sert; sayılar iç ölçü;
  oran ipucu yalnız sıfır uzayında), `kalinlik.py`, `asama2_dogru.py` → sonuclar/asama2_dogru.json. 01 kapanma 66,3
  (40/53 ✓), 02 76,8 (48/60 ✓), 03 0, i05 MAE 0,4. Ruling: değişkenler duvar boyu değil düğüm konumu — kısmi ortak
  duvar / T birleşimi / döngü doğal — planla fark, sonuç aynı arayüz. Ruling: 8–20° sapan duvar için açı sorusu
  (SORU_BANDI); doğru cevap eki `dogru_olcu/egik.py` (dondurma.json degisiklikler'e yazıldı). Ruling: parça sınırı =
  açıklık ucu + çizgili duvar birleşimi; zincir ölçü (i03, 06) düğümle hizalanmazsa kısıt olamıyor (i03 2/32) —
  bilinen sınır, rapora. Ruling: kapanma vektörü yalnız ortak duvarsız odada; çok odalıda en büyük artık.
- Görev 4: (sürüyor) `asama2/sayilar.py`, `baglama.py`, `akis.py` (arama + sorular + akış), kâhin cevapları,
  `asama2_okuma.py`; testler 14/14. okuma v3 `okuma_v3.py hazirla` (01, 02, i03–i05). İlk sonuç 03: 16 soru, 6/7
  ≤2 cm; 04: 19 soru, 4/9 (okuma cevabı hedefi sabitlemiyordu → düzeltildi). Sonra: bütün krokiler, inceleme
  (taze alt ajan), commit.
- Görev 5: kod hazır (`mimarlik/faz3/cizim.py`, test 1/1, `ciz_dogru.py`); DWG üretimi tam okumalar gelince.
  Düzeltme: açıklık düğümleri serbest kalıyordu → oran ipucu her düğüm aralığına, sabitleme ağırlığı artırıldı.
- Görev 6–7 (birlikte, tek modül `asama1/iskelet_bul.py`; Ruling: planın 6 dosyası tek modülde — küçük prototip):
  sentetik testler 3/3; gerçek 03–07 ilk ölçüm duvar F1 0,21–0,35, oda 0 → Aşama 1 ZAYIF. 1. deneme (soluk kâğıt
  çizgisi ayırma) kötüleştirdi (F1 0,28 → 0,14), geri alındı (kodda not). Karar Görev 7 sonunda: B planı.
- Görev 4 bağımsız inceleme (taze alt ajan): 5 hata + 6 ölçüm geçerliliği bulgusu. Düzeltilenler: parça iç boyu
  (doğrulama orta çizgiyle yapılıyordu), açıklık türü (pencere kapı oluyordu), açıklık düğümü yalnız kendi
  duvarında, bağlama eşitlik karşılaştırması, parça belirsizliği, sıfır boy koruması; kâhin artık yazılı değeri ve
  doğru ölçüdeki hedefi veriyor (önce programın bağladığı hedefin doğru boyunu veriyordu: iyimser), okuma cevabı
  hedefi sabitlemiyor; asama2_dogru açı cevabı yalnız soru bandında; geometri_olc belirsiz duvarı saymıyor; oda
  "doğrulanamadı" listesi; çalışma zamanı sızıntı testi (audit hook). Ertelenen (küçük): aynı duvara iki sayı →
  kapanmada sonuncusu; ölçek iç/orta çizgi oranı; kâhin parca_esle duvar yönü (Aşama 1 eşlemesinde); asama2_dogru
  çok sayılı metin; dar açıklığın iki ucu aynı düğüm. Testler 48/48.
- Görev 7 kararı: Aşama 1 ZAYIF (başarı kümesi duvar F1 0,25 < 0,80; oda duyarlılığı 0,04 < 0,70; 9 krokide < 0,5)
  → B PLANI: iskelet ekranda kullanıcıya gösterilir (duvar ekle / sil, iskelet tamam); ölçümde her düzeltme sayılır.
- Görev 8: ekran (`mimarlik/faz3/ekran/`, port 8001, iskelet düzeltme + sorular + DWG, JSONL kayıt; test), uçtan
  uca ölçüm `uctan_uca.py` (iskelet düzeltmesi = Aşama 1 FP + FN + açıklık FP + FN + oda onayı; + Aşama 2 soruları).
- Görev 8 bağımsız inceleme (taze alt ajan): 17 bulgu; düzeltilen ve ertelenenler RAPOR.md bölüm 5. Aşama 1'de
  kesişimsiz çizgi düzeltmesinden sonra ölçümler yenilendi. Testler 49/49.
- Görev 1–8 complete. **Görev 9: DURULDU** (kullanıcı talimatı). mimar_evi fotoğrafı yok.
