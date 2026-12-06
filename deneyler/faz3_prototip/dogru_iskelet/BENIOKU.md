# Doğru iskeletler (Faz 3 prototip): DONDURULDU 2026-12-06

Her kroki için elle hazırlanmış "doğru iskelet": duvarlar (piksel, fotoğraf koordinatı), kapı/pencere açıklıkları,
kolonlar, odalar (çevre duvarları) ve ortak duvarlar. Aşama 1'in (ölçüsüz iskelet) ölçümü ve Aşama 2'nin "doğru
iskeletle" testi buna dayanır.

- `<kod>_taslak.json`: Claude'un ızgaralı kesitlerden elle koyduğu koordinatlar.
- `<kod>.json`: `iskelet_araci.py oturt` ile en yakın mürekkep çizgisine oturtulmuş hali (asıl doğru cevap).
- Kontrol görselleri: `../gorseller/kontrol_<kod>.png` (.gitignore'da, depoya girmez).
- Belirsiz yerler (`emin: false`, `varsayim: true`): `sorular_iskelet.md`; önem sırasıyla `docs/mimar_gorusmesi_2.md` D.

**Dondurma kuralı (kullanıcı, 2026-12-06):** İskeletler Aşama 1 yöntemi yazılmadan ÖNCE tamamlandı ve kullanıcı
onayladı. Yöntem bunlara göre ayarlanmaz. `dondurma.json` her dosyanın sha256 özetini tutar; `test_dogru_iskelet.py`
değişikliği yakalar. Bir iskeleti değiştirmek gerekirse (ör. mimarın cevabı): dosya değişir, `dondurma.json`'a yeni
özet ve `degisiklikler` listesine tarih + sebep + kaynak yazılır, ve sebep prototip raporuna da yazılır.

**07:** doğru cevap olarak güvenilir değil (kullanıcı kararı 2026-12-06, yöntem çalıştırılmadan önce). Başarı
ölçütüne girmez (`basari_olcutune_girmez: true`); "zor kroki" olarak ayrıca çalıştırılıp raporlanır. Mimar odaları
açıklayınca güncellenir.

**05, 06:** turuncu yerler Bilinmez olarak kalır (mimara sorulacak).
