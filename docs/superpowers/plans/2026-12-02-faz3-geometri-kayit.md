# Faz 3 geometri: yürütme kaydı (kararlar, inceleme bulguları)

```text
# SDD ledger — plan: docs/superpowers/plans/2026-12-02-faz3-geometri.md
Spec: docs/superpowers/specs/2026-12-02-faz3-geometri-design.md
Pre-flight:
- T1 → T2..T6: plan veri sınıfları (Bilinmez, Parca, Kenar, Oda, Iliski, Plan, deger) — uyumlu.
- T2 → T3/T5: OdaGeometri, Varsayim; T3 kur() ilişkisiz, T5 kur() ilişkili — planlı evrim.
- T3 → T5: ciz() ortak duvar ekler; PlanSonucu.ortak_duvarlar T3'te boş liste — uyumlu.
Ruling: worktree yok, faz3-geometri dalında ana çalışma kopyası — kullanıcının akışı — bedeli yok.
Ruling: her görevden sonra durulur (kullanıcı) — bedeli yok.
Task 1: Not: varsayimlar.py'ye iki sabit eklendi; ürünün kroki JSON'undaki 'varsayimlar' alanı (bütün büyük harfli sabitler) artık bu ikisini de içerir — yalnız ekleme, davranış değişmez.
Task 1: complete (commits a373fe9..baa01ae, tests: .venv/Scripts/python -m pytest -q → 287 passed, 1 warning in 21.11s)
Ruling: kullanıcı 2026-12-02 'bütün görevleri bitir, raporu görev görev en son sun' dedi — Görev 2–6 durmadan, sonra taze inceleme
Task 2: complete (commits baa01ae..3719e0b, tests: .venv/Scripts/python -m pytest -q → 296 passed, 1 warning in 21.12s)
Task 3: Ruling: duvar gövdesinin uç (birleşim) çizgileri çizilmiyor, yalnız iç ve dış yüz + tarama; kapı söveleri ayrı — köşede çapraz miter çizgisi mimari çizimde olmaz (önizlemede görüldü) — bedeli: yok.
Task 3: Ruling: kapanmayan odada çizim son kenarı ilk köşeye kapatır; parçalar yazılı boylarıyla yerleşir, kenardan taşan kısım kırpılır — tasarım "son kenarda kapatılarak çizilir" — bedeli: kapanma farkı son kenarda görünür, KONTROL'de yazılı.
Task 3: Ruling: PlanSonucu'na `plan` alanı (çizim, odaların kenar parçalarına erişsin) ve ciz'de `haric` (ortak duvar aralıkları, Görev 5) eklendi — plan arayüzünde yoktu — bedeli: yok.
Task 3: complete (commits 3719e0b..3452ec1, tests: .venv/Scripts/python -m pytest -q → 305 passed, 1 warning in 21.37s)
Task 4: Ruling: parça türüne "pencere" eklendi (duvarda boşluk + PENCERE katmanında iki çizgi; test_pencere) — 04'te WC solundaki 88 ve Oda 2 sağındaki 144 pencere görünüyor; duvar saymak plana yanlış girerdi — bedeli: mimar "kapı" derse (S4, S6) tür değişir.
Task 4: Ruling: ortadaki dikey ölçüler (WC 238, Oda 2 kutu 267) plana girmiyor, kenar parçaları kullanılıyor; çelişkiler S2 ve S9'da soruldu — bedeli: derinlik 2 cm farklı olabilir.
Task 4: Ruling: "15" (Oda 2 sol üst) yok sayıldı (S10) — bedeli: kolonsa sol üst köşe eksik.
Task 4: Ruling: koridor test komutu `pytest tests deneyler/faz3_geometri` (deney testi testpaths dışında) — bedeli: yok.
Task 4: complete (commits 3452ec1..fc4fa79, tests: .venv/Scripts/python -m pytest -q tests deneyler/faz3_geometri → 309 passed, 1 warning in 20.60s)
Task 5: Ruling: ilişki iki yönde çalışır (yerleşik oda A ya da B olabilir; test_ters_sira_ayni_sonuc) — plan sırası ilişki yönünden bağımsız olsun — bedeli: yok.
Task 5: Ruling: ortak duvar gövdesi = A'nın duvar parçaları ∩ çakışma ∩ B'nin duvar parçaları; kapı/pencere hangi tarafta yazılıysa orada boşluk; söveler ortak duvar kalınlığında — veri yalnız bir tarafta kapı yazsın, kanat çift çizilmesin — bedeli: iki tarafta da kapı yazılırsa iki kanat.
Task 5: Ruling: boyunun tamamı ortak olan kenarın kalınlığı = ortak duvar kalınlığı, o kenarın "dış duvar varsayılanı" varsayımı kalkar (test_tamami_ortak_kenarin_kalinligi_ortak_duvar) — görüntüde B'nin dış yüzü A'nın içine taşıyordu — bedeli: kısmen ortak kenar kendi kalınlığında kalır, birleşim köşesi mimari detay kadar temiz değil (minor).
Task 5: Ruling: PlanSonucu'na `haric` ve `iliskisiz` alanları, OrtakDuvar'a govdeler/p0/u/n eklendi; ilişkisiz oda KONTROL'de not (yalnız planda ilişki varsa) — bedeli: yok.
Task 5: complete (commits fc4fa79..1c9a5da, tests: .venv/Scripts/python -m pytest -q tests deneyler/faz3_geometri → 318 passed, 1 warning in 21.23s)
Task 6: Ruling: parça türüne "bosluk" eklendi (duvarsız açıklık; koridorun iki açık ucu; test_bosluk), bosluk kenarına kalınlık varsayımı yazılmaz — koridor kapalı oda değil — bedeli: mimar uçları kapalı derse (S17) tür değişir.
Task 6: Ruling: kayan nokta payı EPS=1e-6 (kapanma) ve KIRINTI=0,01 cm (ortak duvar gövdesi) — döndürülmüş odada 1 cm fark 1,0000001 çıkıyor, 0,001 cm'lik gövde oluşuyordu (test_dondurulmus_odada_tolerans_ve_kirinti_govde_yok) — bedeli: yok.
Task 6: Ruling: kaymalar kapı hizalarından çıkarıldı (WC–Koridor 82: koridor üst ucu WC kapısı hizasında; Koridor–Oda 2 1,5: kapılar hizalı), ikisi Bilinmez (S12, S14) — bedeli: varsayım yanlışsa odalar o kadar kayar.
Task 6: Ruling: CLAUDE.md günlük satırı bu dalda (main ölçüm bitene kadar değişmez) — bedeli: main'e birleştirmede gelir.
Task 6: complete (commits 1c9a5da..e98144f, tests: .venv/Scripts/python -m pytest -q tests deneyler/faz3_geometri → 323 passed, 1 warning in 24.76s)
Final: fresh reviewer (opus) e98144f — Critical yok. Re-graded: Minor 2 (yazılmamış kayma sessizce 0) → Important ("hiçbir bilinmeyen sessizce uydurulmaz" kuralı).
Final: fixed I1 kısmen ortak kenarın ucundaki köşe ortak duvar kalınlığıyla (uc_kalinliklari; 04'te WC alt duvar taraması koridora taşmıyor) — test_kismen_ortak_kenarin_kosesi_ortak_kalinlikta, test_04_tarama_koridora_tasmiyor RED→GREEN
Final: fixed I2 kapatma kenarının yazılandan uzun ucu duvar olarak çizilir, ölçüde yazılı değer (metin geçersiz kılma), kapanma notu kapatma kenarının ortasında — test_kapatma_kenari_tam_cizilir_ve_yazili_olcu RED→GREEN
Final: fixed I3 aynı yerdeki KONTROL daireleri yana kaydırılır (ürünün plan_cizimi düzeni) — test_kontrol_daireleri_ust_uste_binmiyor RED→GREEN
Final: fixed I4 miter sınırı 3 × kalınlık, aşılırsa düz kesim — test_neredeyse_duz_koside_miter_sivrisi_yok RED→GREEN
Final: fixed M2→I yazılmamış kayma varsayım ("0 cm kabul edildi"), Iliski.kayma varsayılanı None — test_yazilmamis_kayma_varsayim RED→GREEN; suite 329/329
Final: minor (deferred): eksik anahtarlarda (kenar_b, id, parcalar…) düz KeyError, açık hata mesajı değil.
Final: minor (deferred): negatif/NaN kalınlık ve dönüş doğrulanmıyor.
Final: minor (deferred): Varsayim.yer yalnız kenar id; iki odada aynı id varsa notlar belirsiz (oda adı öneki ya da genel benzersizlik).
Final: minor (deferred): ortak aralıklar birleştirilmeden toplanıyor (çakışan iki ilişki kenarı yanlışlıkla "tamamen ortak" sayabilir); odaların üst üste binmesi denetlenmiyor.
Final: minor (deferred): ilişki kenarı kapanmayan odanın kapatma kenarıysa yazılı ve çizilen boy farkı (04 koridor: tolerans içinde, 1 cm).
Final: minor (deferred): ikinci bağımsız bileşen yalnız kökün soluna göre kaydırılıyor, çakışabilir.
Final: minor (deferred): --odalar bilinmeyen adı sessizce yok sayıyor; alt kümede ilişkili odalara "ilişkisi yok" notu; kroki adı dosya adına doğrudan.
Final: minor (deferred): kapı menteşe tarafı (parçanın başı) varsayım diye işaretlenmiyor.
Final: minor (deferred): varsayimlar.py eklemeleri ürünün tek oda JSON'unda görünür (yalnız ekleme); EPS gizli pay.
```
