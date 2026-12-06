# Faz 3 prototip: fotoğraftan çok odalı DWG (iki aşama): tasarım

Tarih: 2026-12-06 · Dal: `faz3-prototip` (main'den; `olcum-v2` ve ölçüm ekranı değişmez) · Durum: **onaylandı (2026-12-06)**

## 1. Amaç ve neden (kullanıcı)

Okuma doğruluğu daha fazla zorlanmıyor: okuma hiçbir zaman %100 olmayacak, hatalar kullanıcıya sorulacak. Öncelik
Faz 3: **eğik ve çok odalı krokilerden uçtan uca DWG**. Ürün hedefi "kaç düzeltmede doğru plan" (CLAUDE.md 4):
program taslağı kurar, emin olmadığı her şeyi sorar, cevaplardan sonra plan doğru olmalı.

## 2. Yöntem (kullanıcı kararı): iki aşama, genel mantıkla

Tek bir krokiye göre ayar yok.

**Aşama 1, ölçüsüz iskelet.** Sayılara bakmadan duvarları, kapı boşluklarını ve odaları bulur. Çıktı **duvar
grafiği**: duvarın yeri, paralel / dik / eğik, hangi odaya ait, hangi duvarlar ortak, kapılar.
- Sayılar, ölçü çizgileri, tarama ve mobilya duvar sanılmaz.
- Çift çizgili duvar tek duvar sayılır.

**Aşama 2, ölçüleri oturtma.** Okunan sayıları (okuma v3) iskelete kısıt olarak yerleştirir.
- **Kısıtlar:** karşılıklı kenar toplamları, ortak duvar eşitliği, parçaların toplamı = duvar.
- **Mantık kontrolü:** her sayı için alternatifler üretilir (virgül kaybı 35 ↔ 3,5 ↔ 350; birim m/cm) ve kısıtlara
  uyan seçilir. Akla yatkınlık sınırları var (bir oda duvarı 35 m olamaz).
- **Çizimdeki oranlar** yalnız zayıf ipucu: kısa parçaları büyük çizme kuralı oranları bozuyor.
- **Çözülemeyen her şey soru olur.** Hatalı çizimde en az tutarsız çözüm seçilir ve fark gösterilir.

**Prototip akışı:** fotoğraf → Aşama 1 → Aşama 2 → emin olunmayan her şey ekranda sırayla sorulur → sorular bitince
çok odalı DWG + plan önizlemesi + oda başına kapanma.

Soru türleri:
- "bu sayı hangi duvarın?"
- "burada duvar var mı?"
- "bu iki oda bitişik mi?"
- okuma soruları

## 3. Amaçlar, amaç dışı, başarısızlık

**Amaç**
- 01–06 ve i03–i05'te uçtan uca DWG.
- Her aşamanın ayrı ölçümü.
- Kroki başına rapor.
- Saklı testte bir kez çalıştırma.

**Amaç dışı**
- Okuma modelini iyileştirmek (yeni okuma deneyi yok).
- Ölçüm ekranında (`olcum-v2`) değişiklik.
- 3D, mobilya.
- Tam otomatik (%100) hedef.

**Başarısızlık sayılır**
- Yöntemi doğru iskelete ya da tek bir krokiye göre ayarlamak.
- Bilinmeyen bir değeri sessizce uydurmak.
- Kapanmayan odayı kapanıyormuş gibi çizmek.
- Saklı testi bakıp ayarladıktan sonra çalıştırmak.

## 4. Başarı ölçütü (önceden, kullanıcı)

Kroki başına:
- odalar ve duvarlar doğru planla aynı;
- **en fazla ~20 soru**;
- mimar "doğru" der.

Saklı testte de tutmalı.

**Ana risk (bulgu, kullanıcı kararı: ölçüt değişmez, sonuç dürüstçe raporlanır):** 03–07'de okuma v3 yalnız okuma
için kroki başına ortalama ~21 soru soruyor (toplam 107, `deneyler/okuma_modelleri/RAPOR.md` 5). ≤ 20, ancak Aşama
2'nin kısıtlarla okuma sorularının büyük kısmını kendisinin çözmesiyle tutar.

Diğer bulgular (plana girdi):
- `mimarlik/cok_oda` çok odalı DXF/DWG'yi zaten üretiyor.
- Faz 2'nin `kenar_bulma.py`'si yalnız tek çizgi, yatay/dikey ve 01–02 ayarlı; Aşama 1 neredeyse sıfırdan.
- Doğru plan dosyalarında piksel konumu yok; bu yüzden doğru iskeletler hazırlandı.

## 5. Doğru cevaplar (DONDURULDU) ve krokiler

**Doğru iskelet** (`deneyler/faz3_prototip/dogru_iskelet/`, commit 94f694b, 2026-12-06):
- 10 kroki, kullanıcı onaylı, sha256 ile donduruldu (`test_dogru_iskelet.py`).
- Elle konan koordinatlar en yakın mürekkep çizgisine oturtuldu.
- Belirsizler `emin: false` / `varsayim: true`; mimara sorulacaklar `docs/mimar_gorusmesi_2.md` D.
- Değişiklik ancak sebebi yazılarak (dondurma.json + rapor).

**Doğru ölçü** (Görev 1): her iskelet duvarının krokide yazan iç ölçüsü, cm.
- Parçalar: duvar / kapı / pencere / boşluk.
- Kalınlık: yazıyorsa.
- Yazılmamış ya da şüpheli değer: `Bilinmez(soru, varsayılan)`.
- 03 ve 04 için `plan_03.py` / `plan_04.py`'den aktarılır (Bilinmez'ler varsayılan değerle, kullanıcı kararı).
- 01–02: çizildiği gibi; çizim hatalı, kapanma farkı beklenir.
- i03–i05 ve 05–06: yeni taslak.
- 07: taslak hazırlanır ama başarı ölçütüne girmez (kullanıcı, 2026-12-06).

**Sıra ve roller (kullanıcı):**
1. 04, 03 (doğru planı olanlar).
2. 01, 02 (tek oda, hatalı çizim).
3. i03, i04, i05 (toplamı tutan internet krokileri; i05'te 10 cm gerçek hata).
4. 05–06.
5. 07: "zor kroki", ayrı rapor.
6. **Saklı test:** `ornekler/mimar_evi/`.
   - Yöntem bitene kadar bakılmaz ve ona göre ayar yapılmaz.
   - Yöntem dondurulunca bir kez çalıştırılır.
   - Doğru iskeleti ve doğru ölçüsü ancak o çalıştırmadan sonra hazırlanır.
   - (Ölçüm v2 için `okuma_v3.py mimar_evi` ile okuma verisi hazırlamak "bakmak" sayılmaz: görsel açılmaz, çıktıya
     göre ayar yapılmaz.)

## 6. Yaklaşımlar

### Aşama 1 (fotoğraf → duvar grafiği)
- **(Seçilen) Kural tabanlı görüntü işleme.**
  - Mürekkep (renkten bağımsız) ve okuma v3'ün sayı kutuları maskelenir.
  - Doğru parçaları bulunur.
  - Parçalar sınıflanır: kalınlık, uzunluk, bağlantı, tarama, ölçü çizgisi özellikleri.
  - Çift çizgiler eşlenir, grafik kurulur.
  - Kapı (boşluk + yay / tik) ve pencere (çift tik, ince çizgi) bulunur.
  - Odalar grafiğin yüzlerinden çıkar.
  - Gerekçe: etiketli veri yok (~10 kroki); her karar açıklanabilir ve soruya çevrilebilir.
- **(Elendi) Makine öğrenmesi segmentasyonu:** eğitim verisi yok; 10 krokiyle ezber riski.
- **(Elendi) Görüntü anlayan büyük model:** okuma deneylerinde tutarsız; gizlilik kararı (yerel); konum güvenilmez.

### Aşama 2 (sayılar → geometri)
- **(Seçilen) Grafik üzerinde doğrusal en küçük kareler.**
  - Bilinmeyenler duvar boylarıdır; yönler iskeletten gelir: dik açıya yakınsa 90°'ye yakalanır, eğikse açı
    korunur.
  - Her oda çevresi kapanmalı: Σ boy·yön = 0, iki denklem.
  - Her sayı bir duvarın ya da duvar parçaları zincirinin boyuna eşit.
  - Ortak duvar iki odada tek değişken olduğu için eşitlik kendiliğinden sağlanır.
  - Sayı alternatifleri (virgül, birim) ve sayı → duvar adayları küçük bir kombinasyon araması: en az artık + akla
    yatkınlık.
  - Artık oda başına "kapanma farkı" olur; çözümü belirsiz kalan sayı ya da duvar soru olur.
  - Gerekçe: döngülü planlarda da çalışır (05–06); doğrusal olduğu için hızlı ve açıklanabilir.
- **(Elendi) `cok_oda` sıralı yerleştirme** (oda zinciri + ilişkiler): döngüyü ve sayı seçimini çözmez.
  `cok_oda`'nın çizim parçaları yeniden kullanılır.

### Soru ekranı
- **(Seçilen) Ayrı küçük sayfa** (FastAPI + düz HTML/JS, ölçüm ekranının yapısını örnek alır, kodunu değiştirmez).
- Soruları cevaplayan **otomatik "kâhin"**: doğru iskelet + doğru ölçüden cevap verir. Ölçüm insan beklemeden
  tekrarlanabilir; insan denemesi sonra.

## 7. Ölçüm (her kroki ayrı rapor, kullanıcı)

1. **Aşama 1 ayrı** (doğru iskelete göre). Eşleme Macar yöntemiyle; eşik fotoğraf boyutuna ve karakter
   yüksekliğine oranlı, aşağıda önceden yazıldı.
   - duvar: kesinlik / duyarlılık / F1;
   - kapı / pencere;
   - oda (çokgen IoU ≥ 0,5);
   - ortak duvar doğru mu;
   - fazla duvar türleri (sayı, ölçü çizgisi, tarama, mobilya).
2. **Aşama 2 ayrı** (doğru iskeletle). İki girdiyle çalışır: (a) doğru ölçü sayıları, doğru duvara bağlı; (b) okuma
   v3'ün gerçek okumaları. Ölçülenler:
   - duvar boyu hatası (cm, ortalama mutlak ve en büyük);
   - oda başına kapanma;
   - soru sayısı;
   - kâhin cevaplarından sonra plan doğru planla aynı mı.
3. **Uçtan uca:**
   - kaç soru soruldu (türüne göre);
   - DWG doğru plana ne kadar uyuyor: oda ve duvar eşleşmesi, boy hatası;
   - süre.
4. **Başarı:** 01–06, i03–i05 ve saklı test, bölüm 4'e göre. 07 ayrı.

**Önceden konan eşikler** (yöntem yazılmadan; sonuca göre değiştirilmez):
- **Duvar eşleşmesi:** iki uç ortalama uzaklığı ≤ 3h (h: karakter yüksekliği) ve açı farkı ≤ 10°.
- **Açıklık eşleşmesi:** aynı duvarda, orta noktası ≤ 3h.
- **Oda eşleşmesi:** IoU ≥ 0,5.
- **Boy "aynı":** ≤ 2 cm.
- **Mimar onayı:** ayrıca, DWG ile.

**Aşama 1 B planı (kullanıcı, 2026-12-06).** Aşama 1 "zayıf" çıkarsa iskelet soru ekranında gösterilir: kullanıcı
duvar ekler / siler, kapıyı düzeltir, odaları onaylar; her ekleme / silme / onay bir düzeltme sayılır (ölçümde
kâhin yapar). **"Zayıf" eşiği (Görev 6'dan önce yazıldı, değişmez):** başarı kümesinde (01–06, i03–i05; 07 hariç)
- ortalama duvar F1 < 0,80, **ya da**
- ortalama oda duyarlılığı (IoU ≥ 0,5) < 0,70, **ya da**
- en az üç krokide oda duyarlılığı < 0,50.
Görev 7'den sonra Claude bu eşiğe göre karar verir ve gerekçesini rapora yazar; B planı seçilirse Görev 8 iskelet
düzeltme adımını içerir.

## 8. Kod yerleşimi (benim kararım)

Yeni paket `mimarlik/faz3/`, yalnız bu dalda; mevcut modüllerin davranışı değişmez.
- **`iskelet.py`:** duvar grafiği veri yapısı (doğru iskelet JSON'u ile aynı biçim).
- **`asama1/`:** `murekkep.py`, `parcalar.py`, `cift_cizgi.py`, `grafik.py`, `acikliklar.py`, `odalar.py`.
- **`asama2/`:**
  - `sayilar.py`: alternatifler, akla yatkınlık;
  - `baglama.py`: sayı → duvar adayları;
  - `cozucu.py`: en küçük kareler, kombinasyon;
  - `sorular.py`.
- **`cizim.py`:** çözülmüş grafik → DXF / DWG / PNG. `dxf_yazici`, `standartlar`, `dwg` ve `cok_oda.cizim`
  parçaları kullanılır.
- **`ekran/`:** ayrı sayfa. Port 8001, ölçüm ekranından ayrı.
- **`__main__.py`:** komut satırı, `python -m mimarlik.faz3 <foto>`.

Deney ve ölçüm `deneyler/faz3_prototip/`:
- doğru ölçüler;
- `olc.py` (metrikler);
- `kahin.py`;
- rapor.

## 9. Kurucuya bırakılanlar (benim kararlarım, onayda kontrol et)

- Klasör ve dosya adları; port 8001.
- **Ölçü yorumu:** iç ölçü (mimar A-6). Duvar boyu = iskelet orta çizgisi − iki uçtaki komşu duvarların yarım
  kalınlıkları.
- **Kalınlık yazılmamışsa:** `varsayimlar.py` değerleri (dış 25, iç 10), "varsayım" işaretli.
- **Açı yakalama:** eksene 8°'den yakınsa dik; değilse eğik, açı fotoğraftan alınır ve soru olabilir (03'teki gibi).
- **Ölçek:** ölçeksiz (sayı yoksa duvar boyu soru olur, oran yalnız sıralama ve zayıf ipucu).
- **Soru sırası:** plana etkisi büyük olan önce (oda / duvar varlığı → bağlama → okuma).
- **Kâhin:** yalnız doğru iskelet + doğru ölçüden cevap verir; doğru cevapta "Bilinmez" varsa varsayılanı verir ve
  bunu sayar.
