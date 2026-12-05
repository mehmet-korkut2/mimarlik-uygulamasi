# Faz 3 Geometri: Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Amaç:** Elle hazırlanmış "doğru plan" dosyasından (iç ölçüler, kenar sırası, açılar, kalınlıklar, odalar arası
ilişkiler) çok odalı DXF/DWG üretmek. Kapanma oda başına denetlenir, bilinmeyenler "varsayım" diye işaretlenir.

**Mimari:**
- Python sözlüğü olan plan dosyası `mimarlik/cok_oda/plan.py` ile veri sınıflarına yüklenir.
- `geometri.py` her odayı kenar zinciriyle kurar, kapanmayı ölçer, odaları ilişkilerle sırayla yerleştirir.
- `cizim.py` ürünün `dxf_yazici` modülü ve standartlarıyla DXF çizer.
- Komut satırı DXF, DWG ve JSON rapor yazar.

**Teknoloji:** Python 3.13 (`.venv`), ezdxf (mevcut), pytest. Yeni bağımlılık yok.

**Tasarım:** `docs/superpowers/specs/2026-12-02-faz3-geometri-design.md`

## Genel kısıtlar

- Çalışma yalnız `faz3-geometri` dalında. `main` ve `olcum-v1` ölçüm bitene kadar değişmez.
- Mevcut modüllerin davranışı değişmez (`kroki.py`, `plan_cizimi.py`, `geometri.py`, `ekran/` …); bütün eski
  testler geçer. `varsayimlar.py`'ye yalnız ekleme yapılır.
- Ölçüler iç ölçü (duvar yüzünden duvar yüzüne). Yazılmamış kalınlık:
  - dış duvar `varsayimlar.DIS_DUVAR_KALINLIGI` (25),
  - odalar arası duvar yeni `varsayimlar.ODALAR_ARASI_DUVAR_KALINLIGI` (= `IC_DUVAR_KALINLIGI`, 10).
  - Kullanıldığı her yerde "varsayım" işaretli.
- Kapanma toleransı yeni `varsayimlar.KAPANMA_TOLERANSI_CM = 1.0`.
- Kenar sırası saat yönünde (DXF'te y yukarı), başlangıç sol üst köşe, ilk kenar doğuya (+x). Dönüş = bir sonraki
  kenara geçerken sağa dönüş açısı (derece); dik açılı odada 90.
- Bilinmeyen değer `Bilinmez(soru, varsayilan)`: kod varsayılanı kullanır, çıktıda soru numarasıyla "varsayım"
  yazar. Hiçbir bilinmeyen sessizce uydurulmaz.
- "Oda 3" plana alınmaz. Yükseklik notları ve kutu içi 267 yalnız `notlar`'da durur, çizilmez.
- Fotoğraf ya da kesit görseli depoya girmez (gizlilik hook'u da engeller). Çıktılar `output/` altında.
- Arayüz ve çıktı metinleri Türkçe.

## İnceleme odağı

1. **Açısı bilinmeyen kenar** (`donus` bir `Bilinmez`): oda yine kurulur, açı varsayım diye listelenir. → Görev 2,
   `test_bilinmez_donus_varsayim`.
2. **Kenarın başında ya da sonunda kapı** (köşeye bitişik açıklık): duvar gövdesinde o uçta boşluk kalır, çizim
   çökmez. → Görev 3, `test_koseye_bitisik_kapi`.
3. **Çok kapanmayan oda** (ör. 100 cm fark): DXF yine üretilir, KONTROL'de fark yazılı. → Görev 3,
   `test_kapanmayan_oda_cizilir_ve_isaretlenir`.
4. **Yanlış ilişki referansı** (olmayan oda ya da kenar): yüklemede açık bir hata. → Görev 1,
   `test_iliski_referansi_yoksa_hata`.
5. **Türkçe ve boşluklu oda adı** ("Oda 2", "Çalışma"): DXF yazısı ve dosya adları bozulmaz. → Görev 3,
   `test_turkce_oda_adi`.

---

### Task 1 (Görev 1): Plan veri yapısı ve yükleme

**Dosyalar:**
- Oluştur: `mimarlik/cok_oda/__init__.py`, `mimarlik/cok_oda/plan.py`.
- Değiştir: `mimarlik/varsayimlar.py` (ekleme: `ODALAR_ARASI_DUVAR_KALINLIGI = IC_DUVAR_KALINLIGI`,
  `KAPANMA_TOLERANSI_CM = 1.0`; açıklamalı, AÇIK diye).
- Test: `tests/test_cok_oda_plan.py`.

**Arayüzler:**
- Üretir (`plan.py`):
  - `Bilinmez(soru: str, varsayilan: float)`, frozen dataclass. `Deger = float | int | Bilinmez`.
  - `deger(x: Deger) -> tuple[float, str | None]`: (kullanılacak sayı, soru id ya da None).
  - `Parca(boy: Deger, tur: str, kaynak: str = "")`; `tur` ∈ {"duvar", "kapi"}.
  - `Kenar(id: str, parcalar: list[Parca], donus: Deger = 90, kalinlik: Deger | None = None, kaynak: str = "")`;
    `boy` property = parçaların toplamı (varsayılanlarla).
  - `Oda(ad: str, kenarlar: list[Kenar])`.
  - `Iliski(oda_a, kenar_a, oda_b, kenar_b, kalinlik: Deger | None = None, kayma: Deger = 0)`.
  - `Plan(kroki: str, odalar: dict[str, Oda], iliskiler: list[Iliski], notlar: dict)`.
  - `plandan(d: dict) -> Plan`: doğrular, hata `ValueError` (mesajda oda ve kenar adı). Parça yazılışı
    `(boy, tur)` ya da `(boy, tur, kaynak)` demeti.
  - `yukle(yol: Path) -> Plan`: dosyayı `runpy.run_path` ile çalıştırıp `PLAN` sözlüğünü alır.

- [ ] **Adım 1: Başarısız testler.**
  - `test_dikdortgen_yuklenir`: 4 kenarlı oda; `Kenar.boy`; parça türleri.
  - `test_bilinmez_deger`: `deger(Bilinmez("S3", 25)) == (25.0, "S3")`, `deger(10) == (10.0, None)`.
  - `test_iliski_referansi_yoksa_hata`: olmayan oda ve olmayan kenar → `ValueError`, mesajda ad.
  - `test_gecersiz_plan`: tekrarlanan kenar id, 3'ten az kenar, boy ≤ 0, bilinmeyen parça türü → `ValueError`.
  - `test_yukle_dosyadan`: `tmp_path`'e yazılan plan dosyası (`Bilinmez` içe aktarılarak) yükleniyor.
- [ ] **Adım 2:** `.venv/Scripts/python -m pytest tests/test_cok_oda_plan.py -v` → FAIL (modül yok).
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS. Tam takım: `.venv/Scripts/python -m pytest -q` → hepsi geçer.
- [ ] **Adım 5:** Commit + push (`faz3-geometri`).

**Deneyebileceğin:** Testleri çalıştır. Bir plan sözlüğünde olmayan bir kenara ilişki yaz; hata mesajı hangi oda ve
kenar olduğunu söylemeli.

---

### Task 2 (Görev 2): Tek oda geometrisi ve kapanma

**Dosyalar:**
- Oluştur: `mimarlik/cok_oda/geometri.py`.
- Test: `tests/test_cok_oda_geometri.py`.

**Arayüzler:**
- Tüketir: Görev 1.
- Üretir:
  - `Varsayim(yer: str, ne: str, deger: float, soru: str | None, aciklama: str)`; `ne` ∈ {"boy", "donus",
    "kalinlik", "kayma"}.
  - `OdaGeometri(ad, koseler: list[tuple[float, float]], artik: tuple[float, float], kapali: bool,
    kalinliklar: list[float], varsayimlar: list[Varsayim])`.
    - `koseler`: kenar başlangıçları (n tane) + yürüyüşün son noktası (n + 1).
    - `kapali`: |artık| ≤ `KAPANMA_TOLERANSI_CM`.
  - `oda_geometrisi(oda: Oda, baslangic=(0.0, 0.0), yon_derece: float = 0.0) -> OdaGeometri`.
    - Yürüyüş: kenar boyunca ilerle, sonra `yon -= donus` (sağa dönüş).
    - Kalınlık `None` ise `DIS_DUVAR_KALINLIGI`, `Varsayim(soru=None, aciklama="krokide yazmıyor; dış duvar
      varsayılanı")`.
  - `kapanma_metni(g: OdaGeometri) -> str`: "kapanıyor" ya da "x cm yatay, y cm dikey fark".

- [ ] **Adım 1: Başarısız testler.**
  - `test_dikdortgen_kapanir`: 300 × 200; köşeler (0,0), (300,0), (300,−200), (0,−200); artık (0,0); kapalı.
  - `test_yanlis_deger_artik`: sol kenar 180 → artık (0, −20); kapalı değil; metin "0 cm yatay, 20 cm dikey fark".
  - `test_L_oda`: 6 kenarlı L; kapanır.
  - `test_egik_aci`: dik üçgen 300/400/500 (dönüşler 90, 180 − 36,87, 180 − 53,13): artık < 0,01.
  - `test_bilinmez_donus_varsayim`: `donus=Bilinmez("S7", 90)`; kurulur; `varsayimlar`'da ne="donus", soru="S7".
  - `test_kalinlik_yoksa_dis_duvar_varsayimi`: her kenarda kalınlık 25; 4 varsayım, soru=None.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS, tam takım geçer.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:** Testleri çalıştır. Kısa bir Python satırıyla kendi dikdörtgenini kur, bir değeri değiştirip
`kapanma_metni`'ni gör.

---

### Task 3 (Görev 3): Tek oda DXF ve komut satırı

**Dosyalar:**
- Oluştur: `mimarlik/cok_oda/cizim.py`, `mimarlik/cok_oda/__main__.py`.
- Değiştir: `mimarlik/cok_oda/geometri.py` (dış yüz).
- Test: `tests/test_cok_oda_cizim.py`.

**Arayüzler:**
- Tüketir: Görev 1–2.
- Üretir:
  - `geometri.dis_yuz(koseler, kalinliklar) -> list[tuple[float, float]]`: her kenar, yürüyüş yönünün soluna
    (dışarı) kalınlık kadar ötelenir; köşeler ardışık ötelenmiş doğruların kesişimi (miter).
  - `geometri.PlanSonucu(odalar: dict[str, OdaGeometri], ortak_duvarlar: list, varsayimlar: list[Varsayim],
    uyusmazliklar: list[str])`.
  - `geometri.kur(plan: Plan, odalar: list[str] | None = None) -> PlanSonucu`. Bu görevde ilişkiler yok sayılır;
    odalar yan yana, aralarında 200 cm boşlukla, x ekseninde dizilir. Görev 5 bunu ilişkilerle değiştirir.
  - `cizim.ciz(sonuc: PlanSonucu) -> tuple[Drawing, list[str]]`:
    - DUVAR: iç yüz ve dış yüz çizgileri; parça başına duvar gövdesi (iç parça ile dış yüzdeki karşılığı
      arasındaki dörtgen, köşelerde miter noktası) + `HATCH` (ANSI31). "kapi" parçasında gövde yok.
    - KAPI: kanat (kalınlık kadar çizgi) ve 90° yay; menteşe parçanın başında, içeri açılır.
    - OLCU: her kenarın iç ölçüsü (`olcu_ekle`, kenarın içine 40 cm ötede).
    - Oda adı (`yazi_ekle`), odanın ortasında.
    - KONTROL: her varsayım ve kapanmayan oda için numaralı daire + planın sağında liste (ürünün `plan_cizimi`
      düzeni). İkinci dönüş değeri bu notlar.
  - `__main__`: `python -m mimarlik.cok_oda <plan.py> [--odalar AD ...] [--cikti output] [--dwgsiz]`.
    - Yazdıkları: `<cikti>/<kroki>_cok_oda.dxf`, `.dwg` (`dwg_yaz`) ve `.json` (oda başına artık, kapalı,
      kapanma metni; varsayımlar; uyuşmazlıklar).
    - Konsola özet basar.

- [ ] **Adım 1: Başarısız testler.**
  - `test_dis_yuz_dikdortgen`: 300 × 200, kalınlık 25 → dış köşeler (−25, 25), (325, 25), (325, −225), (−25, −225).
  - `test_dxf_katmanlar_ve_audit`: DUVAR, OLCU, KONTROL var; `doc.audit()` hatasız; ölçü sayısı = kenar sayısı.
  - `test_kapi_boslugu`: 74 / 88 kapı / 74 kenarında KAPI katmanında yay var; 88'lik aralıkta DUVAR gövdesi yok.
  - `test_koseye_bitisik_kapi`: (88 kapı, 150 duvar) kenarı çiziliyor; gövde sayısı = duvar parçası sayısı.
  - `test_kapanmayan_oda_cizilir_ve_isaretlenir`: 100 cm fark; DXF üretiliyor; KONTROL notlarında "100".
  - `test_turkce_oda_adi`: "Çalışma Odası"; DXF'te yazı aynen; `kaydet` + yeniden okuma.
  - `test_komut_satiri`: `tmp_path`'te plan dosyası → `main([...,"--dwgsiz","--cikti",tmp])`; DXF ve JSON var,
    JSON'da oda başına "kapali".
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS, tam takım geçer.
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:** Testlerdeki örnek planı komut satırından çiz, `output/`'taki DXF'i ya da DWG'yi AutoCAD Web'de
aç. Duvar iki yüzlü ve taralı olmalı, kapı boşluklu ve yaylı, ölçüler iç ölçü.

---

### Task 4 (Görev 4): 04, WC ve Oda 2 doğru plan + mimar soruları

**Dosyalar:**
- Oluştur: `deneyler/faz3_geometri/dogru_planlar/plan_04.py` (yalnız WC ve Oda 2; ilişki yok),
  `deneyler/faz3_geometri/dogru_planlar/sorular_04.md`, `deneyler/faz3_geometri/test_plan_04.py`.

**Arayüzler:**
- Tüketir: Görev 1–3.
- Plan dosyası:
  - `dogru_cevaplar_03_07.py`'deki 04 sayılarından ve fotoğraftan (büyütülmüş kesitlere bakarak) yazılır.
  - Her kenar ve parça için `kaynak`'ta krokideki sayı ve yeri.
  - Emin olunmayan her değer `Bilinmez("S<n>", varsayılan)`.
  - Yükseklik notları ve 267 `notlar`'da.
- `sorular_04.md`, her soru `### S<n>: <kısa başlık>` altında:
  - **Fotoğrafta yer** (oda, duvar, yanındaki sayılar),
  - **Seçenek A** ve **etkisi**,
  - **Seçenek B** ve **etkisi**,
  - **Şu an kullanılan** (varsayılan).

  En başta, mimardan 04'ün AutoCAD çiziminin istendiğini yazan bir not.

- [ ] **Adım 1: Başarısız testler** (`test_plan_04.py`).
  - `test_plan_04_yuklenir`: odalar tam olarak {"WC", "Oda 2"}; "Oda 3" yok.
  - `test_her_bilinmez_sorulu`: plandaki her `Bilinmez.soru` `sorular_04.md`'de `### S<n>` olarak var. Her soruda
    "Seçenek A", "Seçenek B", "Şu an kullanılan" geçiyor.
  - `test_wc_ve_oda2_ciziliyor`: `kur(plan)` + `ciz` hatasız; her odanın kapanma raporu var (değeri ne olursa
    olsun).
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Plan dosyasını ve soruları yaz. Kesitler yalnız scratchpad'de. Odaların kapanma sonucu (kapanıyor
  ya da fark) soru listesinin girişine yazılır: kapanmayan oda, değerlerden birinin yanlış okunduğuna ya da çizim
  hatasına işaret eder.
- [ ] **Adım 4:** PASS. Komut satırıyla `output/04_cok_oda.dxf` ve `.dwg`.
- [ ] **Adım 5:** Commit + push (görsel yok).

**Deneyebileceğin:** `sorular_04.md`'yi oku: mimara sorulacak biçimde mi? DWG'yi AutoCAD Web'de açıp WC ile Oda 2'nin
şekillerini fotoğrafla karşılaştır.

---

### Task 5 (Görev 5): Odalar arası ilişki ve yerleştirme

**Dosyalar:**
- Değiştir: `mimarlik/cok_oda/geometri.py` (`kur` ilişkilerle), `mimarlik/cok_oda/cizim.py` (ortak duvar).
- Test: `tests/test_cok_oda_iliski.py`.

**Arayüzler:**
- Tüketir: Görev 1–3.
- Üretir:
  - `geometri.OrtakDuvar(oda_a, kenar_a, oda_b, kenar_b, bas: tuple, bit: tuple, kalinlik: float)`. `bas` ve `bit`,
    A'nın iç yüzünde çakışan aralığın uçları.
  - `kur(plan)`:
    1. İlk oda (plandaki ilk) (0,0)'da.
    2. İlişkiler ağaç boyunca sırayla uygulanır. B, döndürülür (kenar_b, kenar_a'ya ters yönlü olur) ve taşınır:
       kenar_b, A'nın dışına kalınlık kadar ötede; kayma = u yönünde (kenar_a'nın başından kenar_b'nin sonuna)
       uzaklık.
    3. Ağaca girmeyen fazla ilişki: B'nin köşeleri o ilişkinin öngördüğüyle ≤ 1 cm uyuşmuyorsa `uyusmazliklar`'a
       mesaj.
    4. İlişkisiz oda: sağa 200 cm boşlukla + uyuşmazlık değil, not.
  - Kalınlık `None` ise `ODALAR_ARASI_DUVAR_KALINLIGI` (varsayım). Kayma `Bilinmez` olabilir (varsayım).
  - `ciz`: ortak duvar aralığında tek gövde (iki iç yüz arası) çizilir; A ve B'nin o aralıktaki kendi dış gövdesi
    çizilmez. Aralık dışı dış duvar.
- [ ] **Adım 1: Başarısız testler.**
  - `test_iki_oda_yerlesim`: A 300 × 200 (0,0'da); B 200 × 200, B'nin sol kenarı A'nın sağ kenarına; kalınlık 10;
    kayma 0 → B'nin sol üst köşesi (310, 0).
  - `test_kayma`: aynı, kayma 50 → B'nin köşeleri 50 cm aşağıda.
  - `test_ortak_duvar_kismen`: B 100 boyunda → `OrtakDuvar` uzunluğu 100; A'nın sağ kenarının kalan 100'ü dış duvar
    olarak çiziliyor.
  - `test_fazla_iliski_uyusmazlik`: üç oda üçgen ilişki, biri 30 cm tutarsız → `uyusmazliklar`'da mesaj.
  - `test_iliski_kalinligi_varsayim`: kalınlık `None` → varsayım listesinde ne="kalinlik", değer 10.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Yaz.
- [ ] **Adım 4:** PASS, tam takım ve Görev 4'ün 04 testleri geçer (ilişkisiz WC ve Oda 2 hâlâ yan yana).
- [ ] **Adım 5:** Commit + push.

**Deneyebileceğin:** Testteki iki odalı örneği komut satırından çiz. Ortak duvar tek gövde olmalı; kaymayı
değiştirince B kaymalı.

---

### Task 6 (Görev 6): 04, koridor ve odalar arası ilişkiler

**Dosyalar:**
- Değiştir: `deneyler/faz3_geometri/dogru_planlar/plan_04.py` (koridor + ilişkiler),
  `deneyler/faz3_geometri/dogru_planlar/sorular_04.md` (yeni sorular),
  `deneyler/faz3_geometri/test_plan_04.py`.

**Arayüzler:**
- Tüketir: Görev 1–5.
- Plan: "Koridor" odası (106, 164,5, 94, 296, 107/24, 100 vb. krokiden). İlişkiler: WC – Koridor, Koridor – Oda 2.
  Aradaki duvar kalınlıkları ve kaymalar yazılıysa değer, değilse `Bilinmez`.

- [ ] **Adım 1: Başarısız testler.**
  - `test_plan_04_uc_oda`: odalar {"WC", "Koridor", "Oda 2"}.
  - `test_04_yerlesim`: her oda yerleşiyor (ilişkisiz oda yok); `uyusmazliklar` boş ya da her biri bir soruya
    bağlı (mesajda "S<n>").
  - `test_her_bilinmez_sorulu` (Görev 4'teki) yeni sorularla da geçer.
- [ ] **Adım 2:** FAIL.
- [ ] **Adım 3:** Koridoru, ilişkileri ve soruları yaz.
- [ ] **Adım 4:** PASS. `output/04_cok_oda.dxf` / `.dwg` yeniden üretilir.
- [ ] **Adım 5:** Commit + push. CLAUDE.md günlüğüne satır (bu dalda).

**Deneyebileceğin:** 04'ün üç alanlı DWG'sini AutoCAD Web'de aç, fotoğrafla karşılaştır. `sorular_04.md`'nin son
halini mimara götür; cevaplar gelince plan dosyasındaki `Bilinmez`'ler değere çevrilir, DXF yeniden üretilir.
