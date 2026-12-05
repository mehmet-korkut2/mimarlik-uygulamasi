"""İnternet krokileri: doğru cevap listesi TASLAĞI (2026-12-06, fotoğraftan elle; çizenin onayı yok).

Yalnız toplamları tutarlı (ya da bilinen tek hatası olan) krokiler: i03, i04, i05 (bilinen çizim hatası, kapanma
testi), i06, i09. i01, i02, i07, i08 için liste yok (RAPOR.md bölüm 1: toplam denetlenemiyor ya da tutmuyor).
Okuma ve sağlamlık testi içindir, geometri doğruluğu için değil (CLAUDE.md 5.1).

Biçim (mimarın kendi krokileri için de aynı; `ornekler/mimar_evi/dogru_cevaplar.py`):
    KROKILER = {kod: {"dosya", "birim" (baskın), "ozellik", "toplamlar", "sayilar": [
        (yazilan, birim, tur, yon, emin, not), ...]}}
    yazilan : krokide yazıldığı gibi, virgüllü ("0,15", "7,5", "1310"); birim yazılmışsa bile burada yalnız sayı
    birim   : "cm" | "m" (sayının birimi; krokide "M" / "m" yazısı olsun olmasın)
    tur     : "olcu" (duvar/parça), "toplam" (zincirin toplamı), "kalinlik" (duvar kalınlığı), "yukseklik", "alan"
    yon     : yazının fotoğraftaki yönü: "duz" | "yan" (90° dönük) | "ters"
    emin    : True ya da False (False: okunuşu belirsiz; not'ta seçenek "X de olabilir")
cm değeri `cm(yazilan, birim)` ile; okuma puanı yazılan değerle (birim çevrimi ayrı ölçülür).
"""

from decimal import Decimal

KROKILER = {
    "i03": {
        "dosya": "ornekler/internet/i03_duvar_kalinlikli_7x9.jpg",
        "birim": "m",
        "ozellik": "zincir ölçü + çift tik, duvar kalınlıkları zincirde (0,15); metre, virgüllü; düz kâğıt",
        "toplamlar": "üst 0,15+3,55+0,15+3,00+0,15 = 7,00 ✓; alt aynı ✓; sağ 1,70+0,15+3,10+0,15+3,75+0,15 = 9,00 ✓; "
                     "sol 0,15+3,45+0,15+1,35+0,15+2,30+0,15+0,80+0,30 = 8,80 ✗ (9,00; en alttaki 0,30 büyük olasılıkla "
                     "0,50 → 9,00)",
        "sayilar": [
            ("7,00", "m", "toplam", "duz", True, "üst"),
            ("0,15", "m", "kalinlik", "duz", True, "üst zincir"),
            ("0,15", "m", "kalinlik", "duz", True, "üst zincir"),
            ("0,15", "m", "kalinlik", "duz", True, "üst zincir"),
            ("3,55", "m", "olcu", "duz", True, "üst"),
            ("3,00", "m", "olcu", "duz", True, "üst"),
            ("3,55", "m", "olcu", "duz", True, "alt"),
            ("3,00", "m", "olcu", "duz", True, "alt"),
            ("0,15", "m", "kalinlik", "duz", True, "alt zincir"),
            ("0,15", "m", "kalinlik", "duz", True, "alt zincir"),
            ("0,15", "m", "kalinlik", "duz", True, "alt zincir"),
            ("7,00", "m", "toplam", "duz", True, "alt"),
            ("9,00", "m", "toplam", "yan", True, "sol"),
            ("0,15", "m", "kalinlik", "yan", True, "sol zincir"),
            ("0,15", "m", "kalinlik", "yan", True, "sol zincir"),
            ("0,15", "m", "kalinlik", "yan", True, "sol zincir; üstünde mavi leke"),
            ("0,15", "m", "kalinlik", "yan", True, "sol zincir"),
            ("3,45", "m", "olcu", "yan", True, "sol"),
            ("1,35", "m", "olcu", "yan", True, "sol"),
            ("2,30", "m", "olcu", "yan", True, "sol"),
            ("0,80", "m", "olcu", "yan", True, "sol"),
            ("0,30", "m", "olcu", "yan", False, "sol en alt; 0,50 de olabilir (0,50 ile sol toplam 9,00 tutar)"),
            ("9,00", "m", "toplam", "yan", True, "sağ"),
            ("1,70", "m", "olcu", "yan", True, "sağ"),
            ("0,15", "m", "kalinlik", "yan", True, "sağ zincir"),
            ("0,15", "m", "kalinlik", "yan", True, "sağ zincir"),
            ("0,15", "m", "kalinlik", "yan", True, "sağ zincir"),
            ("3,10", "m", "olcu", "yan", True, "sağ"),
            ("3,75", "m", "olcu", "yan", True, "sağ"),
            ("2,50", "m", "olcu", "duz", True, "iç, banyo genişliği"),
            ("0,15", "m", "kalinlik", "duz", True, "iç, 2,50'nin yanında"),
            ("63", "m2", "alan", "duz", True, "sağ alt köşe, 63 m²"),
        ],
    },
    "i04": {
        "dosya": "ornekler/internet/i04_portekizce_yan_donmus.jpg",
        "birim": "m",
        "ozellik": "fotoğraf 90° dönük (bütün yazılar yan); metre, sayıdan sonra 'M' ('3M'); toplamlar 'TOTAL' yazılı",
        "toplamlar": "üst 3+4,5 = 7,5 ✓; alt 3+1,5+3 = 7,5 ✓; sol 4+2+3 = 9 ✓; sağ 4+3 = 7 ✓; iç 2+2 = 4 (süit) ✓",
        "sayilar": [
            ("7,5", "m", "toplam", "yan", True, "üst, '7,5M TOTAL'"),
            ("3", "m", "olcu", "yan", True, "üst"),
            ("4,5", "m", "olcu", "yan", True, "üst"),
            ("9", "m", "toplam", "yan", True, "sol, '9 M TOTAL'"),
            ("4", "m", "olcu", "yan", True, "sol"),
            ("2", "m", "olcu", "yan", True, "sol"),
            ("3", "m", "olcu", "yan", True, "sol"),
            ("7", "m", "toplam", "yan", True, "sağ, '7M TOTAL'"),
            ("4", "m", "olcu", "yan", True, "sağ"),
            ("3", "m", "olcu", "yan", True, "sağ"),
            ("3", "m", "olcu", "yan", True, "alt"),
            ("1,5", "m", "olcu", "yan", True, "alt"),
            ("3", "m", "olcu", "yan", True, "alt"),
            ("7,5", "m", "toplam", "yan", True, "alt, '7,5M TOTAL'"),
            ("4", "m", "olcu", "yan", True, "iç, süit (ok)"),
            ("3", "m", "olcu", "yan", True, "iç, süit (ok)"),
            ("2", "m", "olcu", "yan", True, "iç, süit–salon arası üst"),
            ("2", "m", "olcu", "yan", True, "iç, süit–salon arası alt"),
            ("2", "m", "olcu", "yan", True, "iç, mutfak (birimsiz '2')"),
            ("2", "m", "olcu", "yan", True, "iç, mutfak (birimsiz '2')"),
            ("3", "m", "olcu", "yan", True, "iç, sol yatak odası (ok)"),
            ("3", "m", "olcu", "yan", True, "iç, sağ yatak odası (ok)"),
            ("3", "m", "olcu", "yan", True, "iç, sağ yatak odası (ok)"),
        ],
    },
    "i05": {
        "dosya": "ornekler/internet/i05_fransizca_1310_1300_hata.jpg",
        "birim": "cm",
        "ozellik": "zincir ölçü + tik, cm, kurşun kalem; oda adları Fransızca",
        "toplamlar": "üst 250+500+150+410 = 1310, alt 350+650+300 = 1300 → 10 cm GERÇEK ÇİZİM HATASI (kapanma/tolerans "
                     "testi); sol 150+400+350+200 = 1100 ✓, sağ 400+150+400+150 = 1100 ✓",
        "cizim_hatasi": {"eksen": "yatay", "fark_cm": 10},
        "sayilar": [
            ("250", "cm", "olcu", "duz", True, "üst"),
            ("500", "cm", "olcu", "duz", True, "üst"),
            ("150", "cm", "olcu", "duz", True, "üst"),
            ("410", "cm", "olcu", "duz", True, "üst"),
            ("350", "cm", "olcu", "duz", True, "alt"),
            ("650", "cm", "olcu", "duz", True, "alt"),
            ("300", "cm", "olcu", "duz", True, "alt"),
            ("150", "cm", "olcu", "yan", True, "sol"),
            ("400", "cm", "olcu", "yan", True, "sol"),
            ("350", "cm", "olcu", "yan", True, "sol"),
            ("200", "cm", "olcu", "yan", True, "sol"),
            ("400", "cm", "olcu", "yan", True, "sağ"),
            ("150", "cm", "olcu", "yan", True, "sağ"),
            ("400", "cm", "olcu", "yan", True, "sağ"),
            ("150", "cm", "olcu", "yan", True, "sağ"),
        ],
    },
    "i06": {
        "dosya": "ornekler/internet/i06_fransizca_750x910.jpg",
        "birim": "cm",
        "ozellik": "zincir ölçü + tik, iki sıra zincir, cm, duvar kalınlığı 15 (iç ölçülerde); DÜŞÜK ÇÖZÜNÜRLÜK (344×459)",
        "toplamlar": "üst 110+100+305+120+115 = 750 ✓; alt 110+100+90+100+115+120+115 = 750 ✓, 400+350 = 750 ✓; "
                     "sol 660+250 = 910 ✓; sağ 415+80+415 = 910 ✓; iç 15+385+15+320+15 = 750 ✓; 15+630+15 = 660 ✓; "
                     "230+20 = 250 ✓",
        "sayilar": [
            ("750", "cm", "toplam", "duz", True, "üst"),
            ("110", "cm", "olcu", "duz", True, "üst zincir"),
            ("100", "cm", "olcu", "duz", True, "üst zincir"),
            ("305", "cm", "olcu", "duz", True, "üst zincir"),
            ("120", "cm", "olcu", "duz", True, "üst zincir"),
            ("115", "cm", "olcu", "duz", True, "üst zincir"),
            ("15", "cm", "kalinlik", "duz", True, "iç yatay sıra"),
            ("385", "cm", "olcu", "duz", True, "iç yatay sıra"),
            ("15", "cm", "kalinlik", "duz", True, "iç yatay sıra"),
            ("320", "cm", "olcu", "duz", True, "iç yatay sıra"),
            ("15", "cm", "kalinlik", "duz", False, "iç yatay sıra, sağ uç; yarısı çizgide ('1§')"),
            ("110", "cm", "olcu", "duz", True, "alt zincir"),
            ("100", "cm", "olcu", "duz", True, "alt zincir"),
            ("90", "cm", "olcu", "duz", True, "alt zincir (30 gibi görünüyor; toplam 90 ile tutar)"),
            ("100", "cm", "olcu", "duz", True, "alt zincir"),
            ("115", "cm", "olcu", "duz", True, "alt zincir"),
            ("120", "cm", "olcu", "duz", True, "alt zincir"),
            ("115", "cm", "olcu", "duz", True, "alt zincir"),
            ("400", "cm", "olcu", "duz", True, "en alt"),
            ("350", "cm", "olcu", "duz", True, "en alt"),
            ("660", "cm", "olcu", "yan", True, "sol"),
            ("250", "cm", "olcu", "yan", True, "sol"),
            ("415", "cm", "olcu", "yan", True, "sağ"),
            ("80", "cm", "olcu", "yan", True, "sağ, kutu içinde '|80|'"),
            ("415", "cm", "olcu", "yan", True, "sağ"),
            ("910", "cm", "toplam", "yan", True, "sağ"),
            ("15", "cm", "kalinlik", "yan", True, "iç, üst duvar (pencere yanı)"),
            ("630", "cm", "olcu", "yan", True, "iç, salon"),
            ("410", "cm", "olcu", "yan", True, "iç"),
            ("100", "cm", "olcu", "yan", True, "iç, kapı aralığı (noktalı)"),
            ("120", "cm", "olcu", "yan", True, "iç, kapı"),
            ("90", "cm", "olcu", "duz", True, "iç, kapı (üst)"),
            ("90", "cm", "olcu", "duz", True, "iç, kapı (alt)"),
            ("80", "cm", "olcu", "yan", True, "iç, banyo kapısı"),
            ("10", "cm", "kalinlik", "yan", True, "iç, banyo üst duvarı"),
            ("150", "cm", "olcu", "yan", True, "iç, banyo"),
            ("10", "cm", "kalinlik", "yan", True, "iç, banyo alt duvarı"),
            ("355", "cm", "olcu", "yan", True, "iç, yatak odası 2"),
            ("15", "cm", "kalinlik", "yan", True, "iç, salon alt duvarı"),
            ("230", "cm", "olcu", "yan", True, "iç, teras"),
            ("20", "cm", "olcu", "yan", False, "iç, teras alt; 30 de olabilir (250 = 230 + 20 ile tutar)"),
            ("15", "cm", "kalinlik", "yan", True, "iç, yatak odası 2 alt duvarı"),
        ],
    },
    "i09": {
        "dosya": "ornekler/internet/i09_fransizca_kareli_7m.png",
        "birim": "m",
        "ozellik": "kareli kâğıt, mavi kalem, ok uçlu ölçü çizgisi; metre ('7 m', bazıları birimsiz '1,5'); altlarında "
                   "karalanmış yazı; ekran görüntüsü, DÜŞÜK ÇÖZÜNÜRLÜK (350×498)",
        "toplamlar": "üst 7 = alt 3,5+3,5 ✓; sol 3+1,5+4 = 8,5 ✓; sağ 2+5 = 7 yalnız salonun altına kadar (sağ alt "
                     "köşedeki kolon/teras parçası ölçülmemiş), çelişki değil",
        "sayilar": [
            ("7", "m", "toplam", "duz", True, "üst, '7 m'"),
            ("3,5", "m", "olcu", "duz", True, "alt sol"),
            ("3,5", "m", "olcu", "duz", True, "alt sağ"),
            ("8,5", "m", "toplam", "yan", False, "sol en dış; kenarda kesik"),
            ("3", "m", "olcu", "yan", True, "sol"),
            ("1,5", "m", "olcu", "yan", True, "sol (birimsiz)"),
            ("4", "m", "olcu", "yan", True, "sol"),
            ("2", "m", "olcu", "yan", True, "sağ"),
            ("5", "m", "olcu", "yan", True, "sağ"),
        ],
    },
}


def cm(yazilan: str, birim: str) -> Decimal | None:
    """Uzunluğu cm'ye çevirir ('8,75', 'm' → 875); alan ve bilinmeyen birim → None."""
    d = Decimal(yazilan.replace(",", "."))
    return {"cm": d, "m": d * 100}.get(birim)
