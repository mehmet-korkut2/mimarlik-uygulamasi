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

## Sınıflar

| Değer | Sınıf | İlk aşamada |
|---|---|---|
| 0 | arka plan (kâğıt, kâğıt çizgisi, sayı, ölçü çizgisi, tik, yazı, eşya, zemin) | evet |
| 1 | duvar: duvarın kapladığı bölge (tek çizgide çizginin kendisi; çift / taralıda iki yüz arası, yüzler dahil) | **evet** |
| 2 | kapı: açıklığın duvar kalınlığındaki bölgesi | maskede var, model öğrenmez |
| 3 | pencere: aynı | maskede var, model öğrenmez |
| 4 | kolon | maskede var, model öğrenmez |

Kopuk kalem izinde duvar maskesi süreklidir (model boşluğu kapatmayı öğrenir). Kapı yayı ve kanadı arka plandır.

## Sentetik (`sentetik.py`)

`python -m deneyler.asama1_seg.veri_seti sentetik_v1 <n> --tohum <t>` → `dataset/sentetik_v1/`. Aynı tohum aynı
örneği üretir. Ayarlar (`AYAR`) gerçek krokilere bakılarak değil, zorluk listesine göre: tek / çift / taralı duvar,
açılı duvar, kopuk ve titrek kalem, kapı yayı, pencere, kolon, ölçü çizgisi ve tikler (eğik, dik, nokta, ok), uzatma
çizgileri, duvara değen sayılar, ikinci renkte ölçüler, oda adları, `H=` notları, X işaretleri, eşya; düz / çizgili /
kareli / noktalı kâğıt; ahşap / kumaş / koyu / açık masa zemini; yan sayfa; eğim, perspektif, ışık eğimi, gölge,
renk sıcaklığı, gürültü, bulanıklık, JPEG.

## Gerçek veri (ileride)

Aynı yapı. Etiketleme için seçenek: yöntem v2 ekranında kullanıcının çizdiği iskelet (duvar orta çizgileri ve
kalınlıkları, açıklıklar) maskeye çevrilebilir. **Test krokileri (01–07, i03–i05) eğitimde kullanılmaz; m01 saklı test.**
