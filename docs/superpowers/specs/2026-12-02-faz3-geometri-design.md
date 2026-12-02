# Faz 3 geometri: "doğru plan" dosyasından çok odalı DXF/DWG: tasarım

Tarih: 2026-12-02 · Dal: `faz3-geometri` (`main` ve `olcum-v1` ölçüm bitene kadar değişmez) · Durum: **onaylandı (2026-12-02)**

## 1. Amaç ve neden

Faz 3'ün geometri katmanını okuma ve bağlamadan bağımsız kurmak. Girdi, elle hazırlanmış bir **doğru plan dosyası**.
Bu dosya krokide yazanları kaydeder (kullanıcı kararı (a)): her odanın iç ölçüleri, kenar sırası ve açıları,
duvar kalınlıkları, odalar arası ilişkiler. Kod koordinatları bu ölçülerden kurar.

Neden böyle:
- Kapanma her odada gerçek bir denetim olur.
- İleride okuma ve bağlama tam bu dosyayı üretmeyi hedefler.
- Mimarın 04 AutoCAD çizimi gelirse doğru cevap olarak karşılaştırılır.

## 2. Kapsam ve sıra (kullanıcı kararı)

1. **04, tek oda olarak:** WC ve Oda 2 ayrı ayrı. Her birinin kapanması kendi içinde denetlenir.
2. **04, odalar arası ilişki:** ortak duvar, aradaki duvar kalınlığı, kayma.
3. **04, koridor** (en son).
4. Sonra 03 (eğik duvar); ayrı bir adım, bu tasarım veri yapısını ona hazır tutar.

**Dışında:**
- Okuma, bağlama, düzeltme ekranı, ürünün tek oda akışı (`kroki.py`, `plan_cizimi.py` değişmez).
- "Oda 3" (yalnız yazı, plana alınmaz).
- Yükseklik notları (H=248, H=232, K.H=243) ve kutu içi 267: dosyada not olarak tutulur, plana çizilmez.
- Kapı yönü ve kanat çizimi ayrıntısı: açıklık boşluk olarak çizilir, kapı sembolü basit tutulur.

**Başarısızlık sayılır:**
- Bilinmeyen bir değerin sessizce uydurulması. Her varsayım çıktıda işaretli olmalı.
- Kapanmayan odanın kapanıyormuş gibi çizilmesi.
- `main`'in değişmesi.

## 3. Yaklaşım

Tek bir mantıklı yol var: **oda başına kenar zinciri + odalar arası ilişkilerle sıralı yerleştirme.**

Düşünülüp elenenler:
- **Köşe koordinatları (b):** Kullanıcı reddetti; kapanma denetimi anlamsızlaşır.
- **Genel kısıt çözücü** (bütün odaları birlikte en küçük karelerle oturtmak): 04'te odalar bir zincir
  (WC – koridor – Oda 2), döngü yok. Sıralı yerleştirme yeter; fazla ilişki varsa tutarlılığı denetlenir.
  Döngülü planlarda (05–07) gerekirse sonra eklenir.

## 4. Doğru plan dosyası

`deneyler/faz3_geometri/dogru_planlar/plan_04.py`: Python sözlüğü. Biçimi `dogru_cevaplar_03_07.py` ile aynı
gelenekte; yorum yazılabiliyor. Yalnız sayı ve metin içerir; fotoğraf depoya girmez.

```python
PLAN = {
  "kroki": "04",
  "odalar": {
    "WC": {
      # İç yüz, saat yönünde, başlangıç köşesi sol üst. dönüş: bir sonraki kenara geçerken sağa dönüş açısı (derece).
      "kenarlar": [
        {"id": "WC.1", "parcalar": [(175, "duvar")], "donus": 90, "kalinlik": None, "kaynak": "üstte 175"},
        {"id": "WC.4", "parcalar": [(74, "duvar"), (88, "kapi"), (74, "duvar")], "donus": 90, ...},
        ...
      ],
    },
    "Oda 2": {...},
  },
  "iliskiler": [
    # oda_b, oda_a'ya göre yerleşir: kenar_b, kenar_a'ya paralel ve ters yönlü; aralarında kalınlık;
    # kayma: kenar_a'nın başından kenar_b'nin sonuna, kenar boyunca (cm).
    {"oda_a": "Koridor", "kenar_a": "K.3", "oda_b": "WC", "kenar_b": "WC.2", "kalinlik": None, "kayma": Bilinmez("S4", 0)},
  ],
  "notlar": {"yukseklik": ["H=248 (koridor)", "H=232 (WC)", "K.H=243 (Oda 2)"], "kutu": ["267 (Oda 2)"]},
}
```

- **Bilinmeyen değer:** `Bilinmez(soru_id, varsayilan)`. Kod varsayılanı kullanır; çıktıda "varsayım" diye
  işaretler ve soru numarasını yazar.
- **Duvar kalınlığı `None` (krokide yazmıyor):** `varsayimlar.py`'deki varsayılan kullanılır, "varsayım" işaretli.
  - Dış duvar `DIS_DUVAR_KALINLIGI = 25` (zaten var, AÇIK).
  - İç duvar `IC_DUVAR_KALINLIGI = 10` (zaten var, KESİN: yazılmamışsa 10).
  - Odalar arası duvar için yeni `ODALAR_ARASI_DUVAR_KALINLIGI` eklenecek, varsayılan iç duvar.
  - Hepsi "varsayım" diye işaretlenir.
- **Soru listesi:** `deneyler/faz3_geometri/dogru_planlar/sorular_04.md`, mimarın okuyacağı biçimde. Her soru:
  - fotoğrafta hangi yer (sözle tarif: hangi odanın hangi duvarı, yanındaki sayılar),
  - iki olası cevap,
  - her cevabın plana etkisi (hangi duvar ne kadar kayar ya da uzar, hangi oda kapanır),
  - şu an kullanılan varsayım.

  Kesit görselleri istenirse yalnız `.gitignore`'daki bir klasöre yazılır (`output/`), depoya girmez.

## 5. Geometri

- **Oda poligonu:** Başlangıç köşesinden kenar zinciri yürünür: boy = parçaların toplamı, dönüş açısı = verilen
  (dik açılı odada 90; 03'te eğik açı). Çıkan iç yüz poligonu yerel koordinatta.
- **Kapanma (oda başına):** Artık = son köşe − ilk köşe (vektör, cm).
  - |artık| ≤ 1 cm ise "kapanıyor". Değilse "x cm yatay, y cm dikey fark" diye raporlanır; poligon son kenarda
    kapatılarak çizilir ve KONTROL katmanında işaretlenir.
  - Tolerans yuvarlama içindir; mimarın röleve toleransı gelince güncellenir.
- **Duvar gövdesi:** Her kenarın dış yüzü, kenara dik dışarı yönde kalınlık kadar ötelenir; köşelerde uçlar
  birleştirilir (miter).
- **Odalar arası ilişki:** B odası, A'nın kenarına paralel ve ters yönlü kendi kenarıyla, aradaki duvar kalınlığı
  kadar uzağa, kayma kadar kaydırılarak yerleşir. Ortak duvar bir kez çizilir: iki iç yüz arası tek gövde.
  - Yerleştirme sıralı: ilk oda sabit, diğerleri ilişkilerle bir ağaç boyunca.
  - Ağaçta kullanılmayan fazla ilişki varsa denetlenir, uyuşmazlık raporlanır.
  - **Ortak duvarın kalınlığı** ilişkideki kalınlıktır; iki kenarın kendi "kalinlik" alanı o aralıkta yok sayılır.
  - **Kısmen ortak duvar** (ör. WC'nin sağ duvarının yalnız bir kısmı koridora bitişik): iki iç yüzün kenar
    boyunca çakıştığı aralık ortak duvar; kenarın geri kalanı dış duvar (kendi kalınlığı ya da varsayılan).
- **Açıklık (kapı):** Parça türü "kapi" ise duvar gövdesinde boşluk bırakılır. KAPI katmanına ürünün kuralıyla basit
  bir kanat ve yay çizilir (içeri açılır, menteşe kontur yönündeki başta).

## 6. DXF / DWG çıktısı

Ürünün `dxf_yazici` ve `standartlar` modülleri kullanılır; katmanlar ve kalınlıklar aynı.
- **DUVAR:** iç ve dış yüz çizgileri ve duvar gövdelerinde tarama (HATCH, ANSI31; krokideki taralı duvar).
- **KAPI:** açıklıklar.
- **OLCU:** her kenarın iç ölçüsü (krokide yazan değer); varsayım değerleri ayrıca işaretli.
- **KONTROL:** varsayımlar (numaralı daire + planın sağında liste, ürünün KONTROL düzeni) ve kapanmayan odalar.
- **Yazı:** oda adları.
- **DWG:** `mimarlik.dwg.dwg_yaz` (ODA File Converter; yoksa yalnız DXF).

Komut satırı: `python -m mimarlik.cok_oda deneyler/faz3_geometri/dogru_planlar/plan_04.py [--odalar WC "Oda 2"]`.
Çıktı `output/` altında: DXF, DWG ve JSON rapor (oda başına kapanma, varsayımlar).

## 7. Kod yerleşimi

Ürün paketi, yalnız bu dalda:
- `mimarlik/cok_oda/plan.py`: veri sınıfları, `Bilinmez`, dosya yükleme ve doğrulama.
- `mimarlik/cok_oda/geometri.py`: oda poligonu, kapanma, yerleştirme, duvar gövdesi.
- `mimarlik/cok_oda/cizim.py`: DXF.
- `mimarlik/cok_oda/__main__.py`: komut satırı.
- `varsayimlar.py`'ye yalnız ekleme yapılır; değişiklik yok.

Mevcut modüllerin hiçbirinin davranışı değişmez. Bütün eski testler geçmeye devam eder.

## 8. Testler

- **Sentetik planlar:**
  - dikdörtgen oda kapanır;
  - bir değer yanlışsa artık beklenen kadar;
  - L oda;
  - eğik açılı üçgen ya da yamuk (03'e hazırlık);
  - iki oda + ortak duvar: B'nin köşe koordinatları elle hesaplananla aynı (kalınlık ve kayma dahil);
  - fazla ilişki uyuşmazlığı raporlanır;
  - `None` kalınlık ve `Bilinmez` "varsayım" diye işaretlenir.
- **DXF:** katmanlar, kapı boşluğu duvar gövdesinde var, `audit` temiz, ölçü yazıları. Ürünün DXF testleriyle aynı
  düzen.
- **04 dosyası:** yükleniyor; WC ve Oda 2 ayrı ayrı DXF üretiyor; kapanma raporu var.
- **Elle:** AutoCAD Web'de açıp bakmak; mimarın AutoCAD çizimi gelince karşılaştırmak.

## 9. Kurucuya bırakılanlar (benim kararım, onayda kontrol et)

- Dosya ve klasör adları (yukarıda).
- Kapanma toleransı 1 cm.
- Kenar sırası saat yönünde, başlangıç sol üst köşe.
- Kalınlık ve kayma tanımı (yukarıda).
- Duvar gövdesine tarama çizilmesi.
- Oda adlarının yazılması.
- Yükseklik notlarının plana çizilmemesi.
