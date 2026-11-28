# Düzeltme ekranı: yürütme kaydı (kararlar, inceleme bulguları)

Yürütme sırasında tutulan ilerleme kaydının kopyası (Ruling = plandan sapma ya da plan dışı karar, gerekçesi ve yanlışsa bedeli).

```text
# SDD ledger — plan: docs/superpowers/plans/2026-11-28-duzeltme-ekrani.md
Spec: docs/superpowers/specs/2026-11-28-duzeltme-ekrani-design.md
Pre-flight:
- T2 → T3: T2 `GET /api/kroki/{kod}?kaynak=` ; T3 kaynağı ayardan alır ve yanıttan çıkarır — planlı evrim, çakışma yok.
- T2 → T4/T6/T7: `veri.Yer/KrokiVerisi` — T7 `duvar` alanını kullanır (T2'de tanımlı, varsayılan None) — uyumlu.
- T4 → T7: `ekleme` olayının `kutu` alanı → T7 `Duzeltme.eklenenler` — uyumlu.
- T2/T4/T5 → T8: olay alanları + `yeni_deger` (T4) + `_ozet.json` (T5) — uyumlu.
Ruling: worktree açılmadı, `duzeltme-ekrani` dalında ana çalışma kopyasında — kullanıcının yerleşik akışı, dal main değil — bedeli yok.
Ruling: her görevden sonra durulur (kullanıcı talimatı, becerinin "kesintisiz" kuralının önünde) — bedeli: yok.
Task 1: complete (commits 20786f1..fed7734, tests: .venv/Scripts/python -m pytest -q → 195 passed in 9.26s)
Task 1: Ruling: PDF/DWG/DXF eklendi (kullanıcı); docs/gorseller/ istisnası PDF'e de uygulandı — klasör yalnız sentetik demo dosyaları içindir — bedeli: o klasöre fotoğraflı PDF konursa geçer
Task 2: complete (commits 3f1b143..63ee279, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py → 211 passed, 1 warning in 9.76s)
Task 2: Ruling: ön yüz bu görevde olaya rol="pilot" yazıyor (deneme kayıtları ölçüme girmesin) — Görev 3'te sunucu rolü ayardan koyacak — bedeli: yok.
Task 2: Ruling: kişi ve kroki adları yol kaçışına karşı doğrulanıyor (`guvenli_ad`: harf/rakam/_/boşluk), fotoğraf yolu foto_kok dışına çıkamıyor — plan söylemiyordu, güvenlik — bedeli: tire ya da nokta içeren isim reddedilir.
Task 2: Ruling: requirements.txt `pip freeze` ile yenilendi (fastapi, starlette, uvicorn, click, annotated-doc, opentelemetry-api) — mevcut dosya freeze biçiminde — bedeli: yok.
Task 3: Ruling: `uygulama(veri_kok, kayit_kok, foto_kok, ayar_yolu)` — Görev 2'nin 3 parametreli imzası ayar için genişledi; `?kaynak=` kalktı, kaynak ayardan — bedeli: yok (tek çağıran __main__ ve testler).
Task 3: Ruling: verisi olmayan kroki (02 canlı Görev 7'ye, B'ler Görev 6'ya kadar) oturumda `hazir: false`, ekran "henüz hazır değil, atlandı" der; başlangıçta eksik dosyalar uyarı (hata değil) — tasarım "eksik dosya var mı" diyordu ama B henüz yok — bedeli: Görev 6'ya kadar mimar/iç mimar listesinde hangi krokinin atlandığı B'yi belli eder; o zamana kadar yalnız pilot kullanmalı.
Task 3: Ruling: olaya `kaynak` ve `rol`'ü sunucu koyar, istemcinin gönderdiği yok sayılır; listede olmayan kişi/kroki 422 — kaynak gizliliği — bedeli: yok.
Task 3: Ruling: `bitti` = `<kayit>/<kişi>/<kroki>_ozet.json` içinde `bitis` var (Görev 5 bu dosyayı yazacak) — ileriye uyumlu — bedeli: yok.
Task 3: complete (commits 63ee279..0a872eb, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py → 222 passed, 1 warning in 10.02s)
Task 4: Ruling: yükseklik testi 03 yerine 04–07 ile — Florence 03'ün h1/h2 notlarını önekle hiç okumamış (veriyle doğrulandı), 7 yükseklik yeri — bedeli: 03'te yükseklik notları ölçü gibi görünür.
Task 4: Ruling: `yeni_deger` her olayda var (sayı türlerinde hesaplanan, diğerlerinde `yeni`, sayı yokta null); toplama Decimal ile — analiz tek alana baksın, kayan nokta hatası olmasın — bedeli: yok.
Task 4: Ruling: ekleme id'si `e<Date.now()>` — yeniden açılışta çakışmasın (Görev 5 kaldığı yerden devam) — bedeli: yok.
Task 4: Ruling: 409 (soru zaten cevaplı) ön yüzde "sıradakine geç" sayılır — yeniden açılınca takılmasın — bedeli: yok.
Task 4: Ruling: ön yüz başsız Edge ile ekran görüntüsü ve DOM'dan doğrulandı (görüntü scratchpad'de); tıklama akışları (ekleme/düzeltme kutucuğu) otomatik test edilmedi — tarayıcı test aracı yok — bedeli: kutucuk hataları kullanıcı denemesinde çıkar.
Task 4: complete (commits 0a872eb..403ef57, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py → 246 passed, 1 warning in 9.85s)
Review(T1-4): fresh reviewer (opus), 403ef57. Re-graded: 7 (değişmeyen düzeltme kaydı) ve 9 (bozuk satır yazmayı durdurur) Minor → Important (ölçütü şişirir / veri kaybı).
Review(T1-4): fixed 1 hook Türkçe yollar — test_turkce_karakterli_yollar_yakalanir RED→GREEN, suite 256/256
Review(T1-4): fixed 4 istemci zaman/fazla alan, sure_ms doğrulama — test_zaman_sunucunun_ve_fazla_alan_atilir, test_sure_ms_negatif_olmayan_tamsayi RED→GREEN
Review(T1-4): fixed 7 değişmeyen emin_duzeltme (sunucu 422 + istemci olay yazmaz) — test_degismeyen_emin_duzeltme_reddedilir + akis degisti RED→GREEN
Review(T1-4): fixed 9 bozuk satır atlanır — test_bozuk_son_satir_yazmayi_durdurmaz RED→GREEN
Review(T1-4): fixed 2 sırasız cevap/sayaç, 5 süre kuralı (tek saat: önceki olaydan bu yana etkin süre), 6 cevaplı soru düzeltilebilir — akis.js + tests/js/akis.test.cjs (node --test, pytest test_ekran_js) RED→GREEN
Review(T1-4): fixed 3 ağ hatası (try/catch, mesgul sıfırlanır, mesaj, saat geri alınır) — test yok (DOM/fetch); başsız Edge duman testi
Ruling: süre kuralı = her olay önceki olaydan (ya da kroki açılışından) bu yana etkin süre; "Ara ver" düşülür (Görev 5) — toplam = etkin süre, çift sayım/kayıp yok (tasarım "ya da önceki olaydan" diyordu) — bedeli: soru başına süre gezinme süresini de içerir; analiz tür bazında ortalamada bunu bilmeli.
Review(T1-4): minor (deferred): 8 olay_yaz kilitsiz (iki sekme aynı anda); 10 pointercancel işleyicisi yok; 11 pencere boyutu değişince yakınlık sıfırlanır; 12 başlangıç uyarısı B dosya adlarını yazıyor (Görev 6'da kalkar); 13 ayardaki kroki kodları yüklemede doğrulanmıyor; 14 onay/aday_secimi sunucuda adaylara karşı doğrulanmıyor.
Task 5: Ruling: `GET /api/gecmis/{kod}?kisi=` eklendi (kaynak/rol çıkarılmış olaylar) ve `akis.gecmisiUygula` — "kaldığın sorudan devam" denemesi için gerekli, plan uç tanımlamamıştı — bedeli: yok.
Task 5: Ruling: göreli `yedek_klasoru` ayar dosyasının yanına çözülür — testler depoya yazmasın — bedeli: yok (depodaki ayar mutlak ~/MimarlikYedek).
Task 5: Ruling: özete `etkin_ms` (olay süreleri toplamı), `olay_sayisi`, `acilislar`, `aralar` eklendi; `bosta` aralar düşülerek hesaplanır — toplam_ms tarayıcı kapalı süreyi de içerir, analiz ikisini ayırabilsin — bedeli: yok.
Task 5: Ruling: Bitti cevapsız soru varsa onay ister (confirm); son_sayilar istemcide `akis.sonSayilar` ile — bedeli: cevapsız sorular doğru cevaba girmez.
Task 5: Not: duman testi gerçek ~/MimarlikYedek'e yazdı; benim deneme dosyalarım silindi (klasör o anda oluşmuştu, başka içerik yoktu).
Task 5: complete (commits 66fa634..c700573, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py → 262 passed, 1 warning in 11.79s)
Ruling: kullanıcı 2026-11-29 'hepsini bitir bana sorma' dedi — Görev 6–8 durmadan
Task 6: Ruling: B'de cevapsız yerin 1. adayı (ve 'eski' değeri) Qwen'in hedef değeri; emin yerde Florence'ın 1. adayı — Qwen hedefte bir şey okuduysa onu önce göstermek B'nin farkı — bedeli: B'de 'onay' oranı Qwen'in isabetine bağlı; analiz bunu bilmeli.
Task 6: complete (commits c700573..20ea99f, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py → 263 passed, 1 warning in 12.07s)
Task 7: Ruling: `Duzeltme` yalnız degerler + eklenenler; kapı cevabı (kapi_cevabi) kaydedilir ama planı değiştirmez — ürünün kapı kuralı açıklık boyunu ipucunun değerinden alıyor, kanıtsız boşlukta değer yok (0 verilirse açıklık 0 cm çizilirdi) — bedeli: mimar "evet kapı" dese de plan kapısız; ekran bunu söylüyor.
Task 7: Ruling: sentetik testte "tam 60 cm" yerine "en az 60 cm" — okunmamış duvarlar pikselden ölçekle hesaplanıyor, değer değişince ölçek de kayıyor; tam 60 kontrolü gerçek 02 testinde (geçti) — bedeli: yok.
Task 7: Ruling: tıklanan yerin yakınında ölçüye dönüşmeyen ekleme "bağlanamadı" sayılır ve plan onsuz yeniden kurulur — ürünün değer atamasında uzaklık sınırı yok, uzak bölgeye yanlış bağlanıyordu (testle bulundu) — bedeli: coz iki kez çalışır (~1 s).
Task 7: Ruling: canlı yerlerde tur hep "olcu" — 01–02'de yükseklik notu yok; ürün ham metni olcu'ya taşımıyor — bedeli: başka bir canlı krokide H= notu ölçü sayılır.
Task 7: Ruling: 02'nin kayıtlı okuması yenilendi (`python -m mimarlik.kroki ... --okuma <eski kopya> --dwgsiz`; Y2 Qwen'e yeniden soruldu, kenar bulma 24 Kasım'dan beri değişmişti) — output/ yerel, yeniden üretilebilir; eski kopya scratchpad'de — bedeli: Y2 rastgele; 02'nin bağlaması mimarın onayladığından farklı olabilir.
Task 7: Ruling: değer çok sayılıysa ("1,5 20") ilki, ondalıklı ise yuvarlanmış cm planda kullanılır (ürün değerleri tam sayı) — bedeli: ondalık kaybı.
Task 7: Not: "dikeyde" ek düzeltmesi testten önce yazıldı (küçük metin hatası), test sonra eklendi.
Task 7: Not: duman testi yine gerçek ~/MimarlikYedek'e yazdı; benim 02 deneme dosyalarım silindi (klasörde başka içerik yoktu).
Task 7: complete (commits 20ea99f..ece8245, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py → 273 passed, 1 warning in 18.31s)
Task 8: complete (commits ece8245..e9ea92e, tests: .venv/Scripts/python -m pytest -q tests deneyler/konum_florence/test_ekran_verisi.py deneyler/duzeltme_olcumu/test_analiz.py → 277 passed, 1 warning in 19.58s)
Final: fresh reviewer (opus) e9ea92e — Critical yok. Re-graded: Minor 1 (yanlış duvar tekrarı) → Important (düzeltme sayısını şişirir).
Final: fixed I1 Bitti son durum (olay/ara/ikinci bitti 409; ön yüz salt okunur) — test_bittiden_sonra_olay_ara_ve_ikinci_bitti_reddedilir RED→GREEN
Final: fixed I2 plan kurulamazsa 200 + mesaj; yedek yazılamazsa bitiş kaydedilir, yedek_hatasi — test_plan_kurulamazsa_bitti_yine_200, test_yedek_yazilamazsa_bitis_yine_kaydedilir RED→GREEN
Final: fixed I3 son kontrol süresi (kalan_ms → son_ms, etkin_ms'e eklenir) — test_bittiden_sonra..., test_kalan_ms_dogrulanir RED→GREEN
Final: fixed I4 emin yanlış: kullanıcının kendi cevabı/eklemesi sayılmaz — test_emin_yanlis_yalniz_programin_emin_yerleri RED→GREEN
Final: fixed I5 bitmemiş krokiler toplamlara girmez, ayrıca listelenir — test_bitmemis_kroki_toplamlara_girmez RED→GREEN
Final: fixed M1 yanlış duvar aynı yere ikinci kez 409 — test_yanlis_duvar_ikinci_kez_sayilmaz RED→GREEN; suite 284/284
Final: minor (deferred): M2 ekleme bölge kutularını değiştirirse değer düzeltmesi sessizce düşebilir (yalnız 01–02 canlı, ısınma).
Final: minor (deferred): M3 özet yazımları kilitsiz (iki sekme); Windows'ta okunan dosyaya replace PermissionError.
Final: minor (deferred): M4 ilk_acilis fotoğraf yüklenmeden; toplam_ms yükleme süresini içerir.
Final: minor (deferred): M5 kroki CLI JSON'a parcalar_px eklendi (yalnız ekleme).
Final: minor (deferred): M6 ara sırasında tarayıcı kapanırsa ara kaydedilmez (toplam ve boşta'ya düşer).
Final: minor (deferred): M7 b_verisi aday yoksa IndexError (mevcut veride olmuyor).
```
