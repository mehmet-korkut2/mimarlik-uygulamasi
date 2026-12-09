"""A4 zorluk seviyeleri (eşli veri, 2026-12-09; hocanın "kolaydan zora" önerisi).

Aynı plan ve aynı görünüm tohumu her seviyede AYNI içeriği verir (plan, duvar stili ve kalınlıkları, ölçü yerleşimi,
yazılar, negatifler: içerik akışı); seviye yalnız bozulma ailelerini açıp kapar (görünüm akışı):

- `icerik`: ölçüler, ölçü çizgileri, yazılar, negatifler, kesikli çizgi (kapalıysa yalnız duvar / açıklık / kolon);
- `el`: el çizimi (titreme, eğrilik, uç taşması, kalınlık / yoğunluk değişimi, kopukluk, leke, harf düzensizliği,
  kalem rengi ve soluk mürekkep); kapalıyken siyah, sabit kalınlıkta, düz çizgi (SVG gibi);
- `kagit`: kâğıt rengi, deseni (kareli, çizgili, noktalı), katlanma; kapalıyken düz beyaz;
- `foto`: sahne (zemin, perspektif, ışık, gölge) ve fotoğraf (çözünürlük, gürültü, bulanıklık, JPEG); kapalıyken kâğıt
  görüntüsü doğrudan.
"""

SEVIYELER = {
    "yalin": {"icerik": False, "el": False, "kagit": False, "foto": False},
    "temiz": {"icerik": True, "el": False, "kagit": False, "foto": False},
    "el": {"icerik": True, "el": True, "kagit": False, "foto": False},
    "kagit": {"icerik": True, "el": False, "kagit": True, "foto": False},
    "foto": {"icerik": True, "el": False, "kagit": False, "foto": True},
    "gercekci": {"icerik": True, "el": True, "kagit": True, "foto": True},
}
