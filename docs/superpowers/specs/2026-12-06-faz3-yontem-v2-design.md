# Faz 3 yöntem v2: kullanıcı iskeleti çizer, program sayıları ve tutarlılığı üstlenir

Tarih: 2026-12-06 · Dal `faz3-prototip` · Onay: kullanıcı, 2026-12-06 (plan ve hedefler).
Önceki: yöntem v1 (`2026-12-06-faz3-prototip-design.md`, rapor `deneyler/faz3_prototip/RAPOR.md`): başarı ölçütünü
tutmadı; Aşama 2 + çizim doğru iskeletle doğru, Aşama 1 (otomatik duvar bulma) başarısız (duvar F1 0,26).

## 1. Amaç ve neden

v1'de "bu sayı hangi duvarın?" soruları ve otomatik iskeletin düzeltilmesi kroki başına 23–121 işlem tuttu. v2'de
iskeleti kullanıcı fotoğraf üstünde çizer (en güvenilir bilgi kaynağı insan gözü, en pahalı soru bağlama sorusu);
program her çizilen duvara sayısını önerir, Aşama 2 bütün planın tutarlılığını denetler ve DWG üretir.

Hedef dışı: okuma doğruluğunu artırmak (okuma v3 olduğu gibi), Aşama 1'i iyileştirmek, mobil ekran.

## 2. Ekran akışı (ayrı sayfa, port 8001; ölçüm ekranı `olcum-v2` değişmez)

1. **Duvar çizme.** Yakınlaştırma/kaydırma. Köşelere art arda tık: her iki tık bir duvar; var olan köşeye tık
   bağlanır, bir duvarın ortasına tık duvarı böler. Çizilen çizgi mürekkebe oturur (doğru iskelet aracındaki yöntem
   ürüne alınır), tek/çift çizgi ve kalınlık tahmin edilir (kullanıcı değiştirebilir). Aşama 1'in duvarları soluk
   öneri; tıklanınca kabul. Kapı/pencere: duvar üstünde iki nokta. Geri al.
2. **Sayı önerisi.** Duvar bitince yanında en olası okuma v3 sayısı: v1 bağlama puanı + (bulunursa) ölçü çizgisi uç
   tiklerinin duvar köşelerine oturması. Kabul (Enter), başka aday, elle yaz, "ölçü yok". Zincir ölçü: iki köşe +
   sayı (çözücüdeki "mesafe" kısıtı).
3. **Denetim.** Aşama 2 çözer; yalnız uymayanları sorar (kapanmayan oda, en büyük çelişkiyi yaratan sayı virgül/birim
   adaylarıyla, 8–20° sapan duvar). Çözülemeyen fark DWG'de KONTROL katmanında.
4. **DWG.** Önizleme, indirme; her olay süresiyle `kayitlar/faz3/` (gizlilik hook'unda).

## 3. Başarı ölçütü (kod çalıştırılmadan önce yazıldı, 2026-12-06; sonuca göre değişmez)

- **Süre (asıl ölçü):** kroki başına toplam süre, ekranın açılmasından DWG indirilmesine kadar (ısınma ve tanıtım
  hariç). **Hedef ≤ 15 dk** (mimarın elle aktarımına göre ≥ 4 kat), **kabul sınırı ≤ 30 dk** (≥ 2 kat). Saklı testte
  karşılaştırma ölçüsü ~1 saat tahmini değil, mimarın aynı evi AutoCAD'e aktarırken tuttuğu gerçek süredir (aşağıda).
- **DWG doğruluğu (doğru plana göre):** doğru plandaki her duvar ve oda DWG'de var, fazla yok (%100); kapı ve
  pencerelerin hepsi var; yazılı ya da yazılı sayılardan türetilen boyların **≥ %95'i ≤ 2 cm**; **sessiz hata 0**
  (işaretlenmemiş hata yok, kalan her fark KONTROL katmanında yazılı). 01–02 (çizim hatalı) için "doğru", kapanmama
  farkının işaretlenmesidir.
- **07** ölçüt dışı, ayrı raporlanır.
- **Geliştirme ölçümü iyimserdir:** geliştirme krokilerini kullanıcı çizer ve onları tanır. Asıl ölçüm saklı testtir.

### Saklı test düzeni (kullanıcı kararı, 2026-12-06)

- **Kroki:** `ornekler/mimar_evi/` (m01, sonra gelenler). Yöntem dondurulana kadar Claude ve hiçbir betik bakmaz;
  yalnız okuma v3 verisi hazırlanır, çıktısı açılmaz. Çalıştırma kullanıcının onayıyla, bir kez, ayar yapmadan.
- **Ekranı kullanan:** **iç mimar** (krokiyi o çizmedi; ezber etkisi az). Önce 02 ile ısınma (süreye girmez).
- **Doğru plan:** mimarın aynı evin **AutoCAD çizimi**. Mimar çizerken **süresini tutar**; bu süre "elle aktarım
  süresi" olarak gerçek karşılaştırma ölçüsüdür. Karşılaştırma DWG ↔ DWG (görev 5'teki karşılaştırıcı); Claude m01
  için doğru iskelet hazırlamaz.
- **AutoCAD gelmezse:** mimarın ölçü listesi + değerlendirmesi birlikte kullanılır; raporda bunun **daha zayıf bir
  ölçüt** olduğu yazılır.

## 4. Yaklaşımlar

- **Seçilen:** kullanıcı çizer, program önerir ve denetler (kullanıcının kararı).
- Elenen: v1 (otomatik iskelet + düzeltme): Aşama 1 F1 0,26, düzeltme işlemi çok. Aşama 1'i iyileştirmek: okuma ve
  iskelet deneyleri gösterdi ki kural tabanlı yöntem defter/ölçü çizgilerini ayıramıyor; ML için veri yok.

## 5. Görevler

1. Kalın duvar köşe kusuru (yüzleri köşede kesiştirme; L, T, X; açık uç düz).
2. Mürekkebe oturtma ürün koduna; ölçü: gürültülü tıklamadan oturan ucun doğru köşeye uzaklığı.
3. Duvar başına sayı önerisi; ölçü: doğru iskeletle doğru sayının ilk 1 / ilk 3'te çıkma oranı, v1 bağlamasıyla.
4. Ekran v2.
5. DWG karşılaştırıcı (hizalama, duvar/oda eşleştirme, boy farkları).
6. Kâhinli benzetim: işlem sayısı, tahmini süre (v1 ölçümünde ~5,5 s/işlem), DWG doğruluğu.
7. **Durak:** insanla geliştirme ölçümü (kullanıcı 04, 03, i05'i çizer).
8. **Durak:** yöntemi dondurma; saklı test yalnız kullanıcı onayıyla.

Bilinen risk: ölçü çizgisi yakınlığı v1'de yanlış okumayı ayırmakta işe yaramadı (AUC ~0,5); görev 3'te bağlamada
deneniyor. İşe yaramazsa öneri yalnız uzaklık puanıyla.
