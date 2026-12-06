# CubiCasa5K hazır modeliyle duvar bulma (küçük deney)

Tarih: 2026-12-06 · Dal `cubicasa-deney` (`faz3-prototip`'ten) · Ürün kodu değişmedi · m01'e dokunulmadı ·
Süre ~10 dk (indirme dahil). Betik `calistir.py`, sonuç `sonuclar/duvar_f1.json`.

## 1. Lisans

| Ne | Lisans | Kaynak |
|---|---|---|
| Kod (github.com/CubiCasa/CubiCasa5k) | **CC BY-NC 4.0** (Attribution-NonCommercial) | depodaki `LICENSE` |
| Veri (zenodo.org/record/2613548) | **CC BY-NC-SA 4.0** (NonCommercial-ShareAlike) | Zenodo API `metadata.license` |
| Ağırlık (`model_best_val_loss_var.pkl`, Google Drive) | ayrı lisans yazılmamış; NC veriyle eğitilmiş, NC depoda dağıtılıyor → **NC sayılmalı** | README |

**Ticari kullanım serbest değil** (kod, veri ve büyük olasılıkla ağırlık). Ürüne alınamaz; yalnız araştırma /
karşılaştırma. Bu yüzden CubiCasa kodu depoya kopyalanmadı: betik klonlanmış depoyu dışarıdan (`CUBICASA_KOK`)
okur; kullanılmayan iki bağımlılık (`lmdb`, `svgpathtools`) için içi boş yer tutucu kullanıldı.

## 2. Güncel PyTorch'ta çalışıyor mu?

**Evet** (PyTorch 2.14.1 + CUDA, GTX 1650; kroki başına ~1,5 s, iki koşul ve 4 döndürmeyle). Gereken üç uyum
düzeltmesi, CubiCasa deposu değiştirilmeden betikte:
- `get_model` eğitim başlangıç ağırlığını (`model_1427.pth`, dağıtılmıyor) arıyor → model sınıfı doğrudan kuruldu;
- veri yükleyicisinin bağımlılıkları (`lmdb`, `svgpathtools`) → yer tutucu;
- güncel scipy'de `stats.mode` tek değer döndürüyor → `keepdims=True`.
Boru hattı denetimi: temiz sentetik planda (beyaz zemin, kalın siyah duvar, iki oda) 9 duvar çokgeni buluyor.

## 3. Duvar F1 (v1 Aşama 1 ile aynı ölçüt)

Ayarlar sonuç görülmeden sabitlendi (`calistir.py` başı): CubiCasa örnek defteri (4 döndürme, eşik 0,2), uzun kenar
1024 px, duvar çokgeninin uzun ekseni = orta çizgi. Ölçüt `asama1_olc` (iki uç ortalaması ≤ 3 h, açı ≤ 10°).
**Hiçbir eşik doğru iskeletlere bakılarak ayarlanmadı.**

| kroki | v1 Aşama 1 | CubiCasa ham | (P / R, bulunan) | defter çizgisi silinmiş | (P / R, bulunan) | doğru duvar |
|---|---|---|---|---|---|---|
| 01 | 0,44 | 0,00 | 0 / 0, 0 | 0,00 | 0 / 0, 0 | 8 |
| 02 | 0,36 | 0,00 | 0 / 0, 0 | 0,00 | 0 / 0, 0 | 12 |
| 03 | 0,25 | 0,00 | 0 / 0, 0 | 0,00 | 0 / 0, 0 | 14 |
| 04 | 0,15 | 0,25 | 0,33 / 0,20, 6 | 0,42 | 0,44 / 0,40, 9 | 10 |
| 05 | 0,29 | 0,25 | 0,43 / 0,18, 7 | 0,27 | 0,60 / 0,18, 5 | 17 |
| 06 | 0,19 | 0,17 | 0,33 / 0,12, 6 | 0,20 | 0,67 / 0,12, 3 | 17 |
| i03 | 0,11 | 0,33 | 0,25 / 0,50, 20 | 0,44 | 0,50 / 0,40, 8 | 10 |
| i04 | 0,30 | 0,39 | 0,39 / 0,39, 13 | 0,00 | 0 / 0, 0 | 13 |
| i05 | 0,23 | **0,83** | 0,81 / 0,85, 36 | 0,00 | 0 / 0, 0 | 34 |
| **ortalama (9)** | **0,256** | **0,247** | | **0,149** | | |
| 07 (ayrı) | 0,30 | 0,11 | 1,00 / 0,06, 2 | 0,00 | 0 / 0, 0 | 35 |

## 4. Yorum

- **Ortalamada kazanç yok:** ham 0,247 ≈ v1 0,256; defter çizgisi silinince 0,149.
- **Çizim türüne çok bağlı:** temiz, kalın, CubiCasa'ya benzeyen internet çizimi i05'te 0,83 (v1 0,23); defterde
  kalemle çizilmiş röleve krokilerinde (01, 02, 03) hiç duvar bulmuyor. Model taranmış / çizilmiş mimari planlarla
  eğitildi; el krokisi, defter çizgisi ve fotoğraf görmedi.
- **Defter çizgisi silme** (`cizgileri_sil`, renk tabanlı; çizgili defter için) kareli/çizgili kâğıttaki 04 ve i03'te
  yardım ediyor (0,25 → 0,42; 0,33 → 0,44), siyah mürekkepli internet çizimlerinde (i04, i05) mürekkebi de siliyor
  (→ 0). Yani ön işlem krokiye göre seçilmeli; tek ayarla iki koşulun en iyisi alınamaz.
- **Sınırlar:** tek görüntü ölçeği (1024 px) denendi; ölçek ve eşik ayarı yapılmadı (önceden yasak). Ölçüt v1 ile
  aynı ama CubiCasa duvarları T birleşimlerinde doğru iskeletten farklı bölünebilir (v1 için de geçerli).
- **Sonuç:** hazır model Aşama 1'in yerine geçmez; lisansı da ürüne almayı engelliyor. Yöntem v2'de (kullanıcı
  çizer) öneri kaynağı olarak, temiz çizimlerde (i05 gibi) işe yarayabilir; ama ticari ürün için kendi verimizle
  eğitilmiş bir model gerekir (CubiCasa verisiyle eğitmek de NC-SA nedeniyle ticari olamaz).
