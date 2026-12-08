# Aşama 1 veri seti yapısı

`dataset/` depoya girmez (`.gitignore` ve `.githooks/pre-commit` → `araclar/gizlilik_kontrol.py`): gerçek veri müşteri
işidir. Kod: `deneyler/asama1_seg/veri_seti.py`.

```
dataset/<ad>/
  images/<id>.jpg          fotoğraf
  masks/<id>.png           sınıf maskesi (uint8; piksel = sınıf)
  annotations/<id>.json    etiket
  cad/<id>.dxf             (gerçek veri: mimarın AutoCAD çizimi; sentetikte boş)
```

## Maske tanımı (eğitim = test; kullanıcı onayı 2026-12-08)

Tek işlev: `deneyler/asama1_seg/sentetik/maske.py` → `maske_ciz`. Sentetik üretici VE A5'te doğru iskeletten çizilecek
test maskesi bunu kullanır. Maske görüntünün kendi pikselinde ve duvarın ideal (düz) geometrisinden çizilir.

| Değer | Sınıf | Tanım |
|---|---|---|
| 0 | arka plan | kâğıt, kâğıt çizgisi, sayı, ölçü çizgisi, tik, yazı, eşya, X, kesikli çizgi, zemin |
| 1 | duvar | tek çizgi: orta çizgi etrafında G = max(3 px, 0,3 h) şerit; çift / taralı: iki yüz arası gövde dahil, k + G; uçlar köşede max(k, G)/2 uzatılır |
| 2 | kapı | açıklık aralığı, duvarın genişliğinde (duvar maskesinden çıkar) |
| 3 | pencere | aynı |
| 4 | kolon | çokgen |

İlk aşamada model yalnız duvarı (1) öğrenir. **Ana başarı ölçütü duvar F1'dir** (uç noktası eşleşmesi,
`deneyler/faz3_prototip/olc.asama1_olc`); maskeler piksel IoU / Dice ve toleranslı ölçüt içindir.

## Sentetik (`sentetik/`, sürüm 2)

`python -m deneyler.asama1_seg.veri_seti <ad> <plan sayısı> --gorunum <n> --surec 10` (.venv-deney). Örnek kimliği
`p<plan>_g<görünüm>`. Plan tohumu: odalar, duvarlar, açıklıklar, ölçü ve yazı içeriği (`plan.py`); görünüm tohumu:
kâğıt (`kagit.py`), kalem ve çizgi (`kalem.py`), yazar üslubu (`yazi.py`; OFL yazı tipleri + çizgi tabanlı rakamlar,
lisanslar `varliklar/yazi_tipleri/LISANSLAR.md`), sahne ve fotoğraf (`sahne.py`). **Küme ayrımı plan düzeyinde**
(`veri_seti.kume`, plan tohumunun özeti; %80 / 10 / 10): aynı planın görünümleri aynı kümede. Görüntü kayıtta
eğitim çözünürlüğüne (varsayılan uzun kenar 1024) küçültülür, maske o çözünürlükte yeniden çizilir. Her örneğin
etiketi bütün rastgele seçimleri (`parametreler`) ve tohumları saklar; `bolunme.csv`, `istatistik.json`.

Ayarlar gerçek test krokilerine bakılarak değil; zorluk listesi, kroki çizim kuralları belgesi ve geliştirme seti
(i01, i02, i06, i07, i08, i09; yalnız görsel referans) ile. Test seti (01–06, i03–i05), 07 ve m01 referans alınmaz.

## Gerçek veri (ileride)

Aynı yapı. Etiketleme için seçenek: yöntem v2 ekranında kullanıcının çizdiği iskelet (duvar orta çizgileri ve
kalınlıkları, açıklıklar) `maske_ciz` ile maskeye çevrilebilir. **Test krokileri (01–07, i03–i05) eğitimde
kullanılmaz; m01 saklı test.**
