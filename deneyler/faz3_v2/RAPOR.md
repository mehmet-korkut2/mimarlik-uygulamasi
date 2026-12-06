# Faz 3 yöntem v2: Görev 1–6 raporu

Tarih: 2026-12-06 · Dal `faz3-prototip` · Tasarım ve başarı ölçütü (kod öncesi, `c687bb4`):
`docs/superpowers/specs/2026-12-06-faz3-yontem-v2-design.md` · Plan ve ilerleme kaydı (bütün "Ruling" satırları):
`docs/superpowers/plans/2026-12-06-faz3-yontem-v2.md`. **Görev 7'de (kullanıcının çizimi) DURULDU; saklı test
çalıştırılmadı** (m01 için yalnız okuma v3 verisi hazırlandı, içeriğine bakılmadı).

## Özet

- **Kâhinli benzetimde 01, 02, 03, 04 başarı ölçütünü tutuyor** (tahmini 3–7 dk; odalar tam; boylar ≤ 2 cm, 01–02'de
  kapanmama işaretli; sessiz hata 0). **05, 06, i03, i04, i05 tutmuyor.** i04'te 2 sessiz hata: kök neden bulundu
  (çizgisiz duvar açı sorusu dışında), düzeltme bellekte denendi (i04 başarılı, i05 boy 24/24, hiçbir krokide sessiz
  hata yok), Görev 7 bitince ürüne uygulanacak. Bütün krokilerde tahmini süre ≤ 15 dk (en uzun i05 14,9 dk).
- **Bu bir alt sınır / iyimser tahmin:** kâhin hiç yanlış tıklamaz, öneriyi hep doğru tanır, iskeleti bilir;
  süre işlem başına 5,5 s (v1 ölçümü, kaba). Asıl ölçüm insanla (Görev 7) ve saklı testte (iç mimar).
- v1'e göre: v1'de kroki başına 23–121 işlem/soru ve hiçbir kroki başarılı değildi; v2'de kroki başına 34–163
  işlem ama **işlemlerin çoğu tık** (soru 1–11), ve 4 kroki başarılı.

## Görevler

| Görev | Ne yapıldı | Sonuç |
|---|---|---|
| 1 | Kalın duvar köşe birleştirme (`mimarlik/faz3/cizim.py`) | L / T / X köşeler boşluksuz, açık uç ve söve kapaklı; testler |
| 2 | Mürekkebe oturtma ürüne (`mimarlik/faz3/oturt.py`) | Uç hatası ortanca 0,7 h → tek çizgili 0,05–0,26 h, çift çizgili 0,24–0,58 h; tek/çift doğru %59–90 |
| 3 | Sayı önerisi (`mimarlik/faz3/oneri.py`) | 111 hedef: kabul 42, seç 26, yaz 43; "yaz"ın sebebi okuma. Ölçü çizgisi uyumu ayırt etmedi, kaldırıldı |
| 4 | Ekran v2 (`oturum.py`, `ekran/`) | Çizim, öneri, açıklık, zincir ölçü, geri al, plan genelinde tutarlılık denetimi, DWG; başsız tarayıcıda çiziliyor; **tıklamayla uçtan uca denenmedi** |
| 5 | DXF karşılaştırıcı (`deneyler/faz3_v2/karsilastir.py`) | Birim, döndürme/kaydırma, parça birleştirme, duvar yüzü ve açıklık eşleme; testler |
| 6 | Kâhinli benzetim (`deneyler/faz3_v2/benzetim.py`) | Aşağıdaki tablo |

## Görev 6: benzetim (`sonuclar/benzetim.json`)

Kâhin düzeltmesinden sonra (2026-12-06, kullanıcının Görev 7 denemesi sırasında): kâhin öneriyi ancak yazılı değerin
kendisiyse (≤ 0,5 cm) kabul eder; önce %3 tolerans vardı ve i05'te 410 yazılı yere 400'ü seçip sahte bir sessiz
hata üretiyordu. Görev 3 ölçümü de buna göre yenilendi (kabul 42, seç 26, yaz 43).

| kroki | işlem | tahmini dk | soru | oda | boy ≤ 2 cm | sessiz hata | DXF duvar | DXF açıklık | başarı |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 34 | 3,1 | 1 | 1/1 | (çizim hatalı: işaretli) | 0 | 9/9 | 1/1 | **evet** |
| 02 | 40 | 3,7 | 1 | 1/1 | (çizim hatalı: işaretli) | 0 | 13/13 | 1/1 | **evet** |
| 03 | 40 | 3,7 | 4 | 1/1 | 7/7 | 0 | 14/14 | 1/1 | **evet** |
| 04 | 79 | 7,2 | 3 | 3/3 | 8/8 | 0 | 11/30 | 2/6 | **evet** |
| 05 | 99 | 9,1 | 2 | 3/3 | 4/10 | 0 | 24/32 | 0/2 | hayır |
| 06 | 84 | 7,7 | 6 | 2/2* | 6/11 | 0 | 3/36 | 0/5 | hayır |
| i03 | 88 | 8,1 | 7 | 5/5 | 2/4 | 0 | 2/43 | 0/8 | hayır |
| i04 | 101 | 9,3 | 5 | 6/6 | 7/10 | **2** | 11/21 | 6/15 | hayır |
| i05 | 163 | 14,9 | 11 | 8/10* | 5/24 | 0 | 12/22 | 4/9 | hayır |
| 07 | 119 | 10,9 | 24 | 2/2* | 9/9 | 0 | 1/33 | 0/2 | (ölçüt dışı) |

\* Oda ölçümü iki tarafta aynı tanımla: T birleşimlerinde bölünmüş iskeletin kapalı yüzleri. 06 (4 doğru oda / 2
yüz), i05 (12 / 10) ve 07 (3 / 2) doğru iskeletinde bazı odalar çizgisiz sınır olmadan tanımlı; ölçüm bunları
değerlendiremiyor.

**DXF düzeyi neden düşük:** doğru DXF, Bilinmez değerlerin varsayılanıyla çizildi (kapı yeri, yazılmamış duvarlar).
Program bunları bilemez ("fotoğraftan oranla" notuyla çizer); orada yüzler kayık olur. İskelet düzeyi (yalnız yazılı
ve türetilmiş boylar) başarı ölçütünün tanımına uyan ölçüdür; DXF düzeyi saklı testte mimarın AutoCAD'iyle
karşılaştırma için hazırlandı.

### i04 sessiz hatası: kök neden ve düzeltme (Görev 8'den önce uygulanacak, kullanıcı Görev 7'yi bitirince)

- **Neden:** i04'te YC (mutfak açıklığının çizgisiz sınırı) gürültülü tıklarla 9,3° eğik çizildi. Açı sorusu (8–20°)
  çizgisiz duvarları dışarıda bırakıyor (`Oturum.soru`: `w.cizgi != "yok"`), bu yüzden YC sorulmadan eğik kaldı ve
  C2 = 300 + 202,5 × sin 9,3° ≈ 331,5 cm çıktı (doğrusu 300). KONTROL'de iz yok: **sessiz hata**.
- **Düzeltme (önerilen):** açı sorusu çizgisiz duvarlara da sorulur (tek satır). Bellekte yamayla denendi (dosyalar
  değişmedi): i04 boy 7/10 → **10/10, sessiz hata 2 → 0, başarılı**; i05 boy 5/24 → **24/24** (süre 15,1 dk: hedefin
  0,1 dk üstünde, kabul sınırı 30 dk içinde); 07 9/9; diğerleri aynı. Yamalı benzetimde **hiçbir krokide sessiz hata
  yok**.
- **Ek önlem (önerilen):** kullanıcının "eğik" demediği ve eksenden 8°'den fazla sapan her duvar KONTROL'de
  işaretlensin (açı sorusu atlanırsa bile sessiz kalmasın).
- Ekran kodu Görev 7 sürerken değiştirilmedi: kullanıcı her krokide sunucuyu yeniden başlattığı için ölçümün ortasında
  davranış değişirdi. **Not:** Görev 7'de i04 çizilmiyor; 04, 03, i05'te çizgisiz duvar eğik çizilirse aynı hata
  kullanıcı ölçümünde de görülebilir.

### Açık sorunlar (raporda kalır)

- **i03, zincir ölçüler:** 10 sayı girilemedi; sayıların çoğu duvar boyu değil, düğümlere oturmayan zincir aralığı.
  Ekranda zincir yalnız iki paralel duvar arası ("mesafe"); düğüm eklemeden ara noktaya ölçü verilemiyor.
- **05–06, doğru bağlamalar (mimar görüşmesi 2, D5 bekliyor):** çok sayıda "tutmayan sayı" (05: 16, 06: 5); kâhin
  okunan değer yazılı değerle aynı olduğu için "krokide böyle" diyor. Ya krokide gerçek tutarsızlık var ya da benim
  yorumladığım bağlamalar yanlış. 06'da 15 sayı girilemedi (hedefi çizilen iskelette yok).
- **07:** 24 soru, 6 duvar çizilemedi (çok kısa); ölçüt dışı.

### Benzetim sırasında bulunup düzeltilen ürün hataları

- Köşeye yakın uç (0,8–2 × pay) duvarı köşenin yanında bölüp küçük parça bırakıyordu (04'te −13 cm'lik parça → 425'ler
  tutmuyordu): artık 2 × pay içinde köşeye yapışır.
- T birleşiminde kol önce çizilirse gövde sonra çizilince bağlanmıyordu (i04'te iki oda birleşikti): yeni duvarın
  üstüne düşen var olan uçlar duvara taşınır ve duvar bölünür.
- Hiçbir duvara düşmeyen sayı ataması sessizce atlanıyordu: artık KONTROL'de "Kullanılmayan sayı".
- Karşılaştırıcı yayılmış küçük hatalarda 180° / 270° hizalıyordu: puan eşleşme eşiğine göre, eşitlikte küçük döndürme.

## Görev 7 için

Kullanıcı 04, 03 ve i05'i ekranda çizer (önce 02 ile ısınma):

```
python -m mimarlik.faz3.ekran ornekler/02_kolay_tek_oda_300x240.jpg veri/okuma_v3/02_v3_ekran.json
python -m mimarlik.faz3.ekran ornekler/04_orta_oda2_wc.jpg veri/okuma_v3/04_v3_ekran.json
python -m mimarlik.faz3.ekran ornekler/03_orta_egik_duvar.jpg veri/okuma_v3/03_v3_ekran.json
python -m mimarlik.faz3.ekran ornekler/internet/i05_fransizca_1310_1300_hata.jpg veri/okuma_v3/i05_v3_ekran.json
```

Tarayıcıda http://127.0.0.1:8001. Süre ve işlemler `kayitlar/faz3/<ad>.jsonl`'a yazılır; DWG `output/faz3/`.
Ekran tarayıcıda tıklamayla denenmedi: ilk kullanımda arayüz hataları çıkabilir.
