"""i06 doğru ölçü (uçtan uca v1; `faz3_prototip/dogru_olcu` biçimi, değerler cm, iskelet `i06.json`).

Fransızca mimari çizim: çift çizgili duvarlar, cm, iki sıra zincir ölçü. Dış ölçü 750 × 910.
**Kalınlıklar yazılı:** dış duvarlar ve orta duvar 15, banyo üst/alt duvarı 10, teras alt kenarı 20 ("30 de olabilir";
250 = 230 + 20 ile tutar). Yazılmamış: banyo sol duvarı (iç duvar varsayımı 10, ürünün varsayımıyla aynı), Ch1 içindeki
çıkıntı ST (10, banyo duvarlarıyla aynı çizim; `kalinlik` alanında).
**Duvarlar kavşakta bölünmedi** (i09 ve i02'den farklı): çözücü T düğümünde parçalara ayırır ve her parçadan komşu
duvarın yarım kalınlığını düşer; aynı doğrultudaki duvarı bölmek sahte bir kalınlık düşümü yaratır ("410" gibi T
düğümünden geçen yazılı ölçüler ifade edilemez). Kesişen duvarın kalınlığı "kesisim" parçası.
**Koridor (Ch1, Ch2 ve banyonun kapıları):** Ch1 ve Ch2 kapıları (90) koridorun bütün genişliği; eşikleri K ve Lc
kalınlıksız çizgi (tek), "90" bütün K / Lc'ye bağlı (kapı parçası çözücünün düğüm birleştirme payı, ~11 cm, yüzünden
B). Orta duvardaki 100'lük aralık noktalı (kapısız boşluk); aralığın altı Ch2 eşiğinden 10 cm yukarıda (410 + 100 +
120 = 630; banyo 355 + 10 + 150 + 10 sağda).
**Dış zincir ölçüleri hedefsiz (21 sayı):** üst ve alt zincir pencere yerleri (pencereler doğru plana girmedi; i09
kuralı), dış toplamlar (750, 400, 350, 660, 250, 415, 80, 415, 910). Ürünün kısıt modelinde dış yüz ölçüsü yok.
**Çözücü kuralının bilinen farkı:** A2 (Ch2 alt duvarı) orta duvarın dibindeki düğümde komşuların en kalınının
(teras alt kenarı 20) yarısını düşer: gerçek iç ölçü 320, çözücü doğru geometride 317,5 verir. Ayrıca teras alt kenarı
(20) ile Ch2 alt duvarının (15) dış yüzleri aynı hizada, eksenleri 2,5 cm farklı; çözücü düz eksen varsayar. Bu iki
fark ölçümde "çözücü kalan" olarak görünür (doğru plana uydurulmadı).
Durum: KULLANICI ONAYI BEKLİYOR (kontrol listesi RAPOR.md 2.3).
"""

from deneyler.faz3_prototip.dogru_olcu import B, T

OLCU = {
    "kroki": "i06",
    "birim": "cm",
    "durum": "kullanıcı onayı bekliyor",
    "basari": True,
    "kalinlik": {"ST": 10},
    "egik": [],
    "duvarlar": {
        "U": [(385, "duvar"), (15, "kesisim"), (320, "duvar")],
        "L": [(630, "duvar"), (15, "kesisim"), (230, "duvar")],
        "R": [(T(355, "910 − 15 − 10 − 150 − 10 − 355 − 15 (Ch1)"), "duvar"), (10, "kesisim"),
              (T(150, "banyo"), "duvar"), (10, "kesisim"), (355, "duvar")],
        "A1": [(T(385, "teras genişliği = salon (sol duvar düz)"), "duvar")],
        "A2": [(T(320, "Ch2 genişliği = Ch1 320"), "duvar")],
        "M": [(T(360, "Ch1 355 + banyo üst duvarının yarısı (eşik K kalınlıksız)"), "duvar"),
              (T(50, "410 − 360"), "duvar"), (100, "bosluk"), (T(10, "aralığın altından Ch2 eşiğine"), "duvar"),
              (T(110, "120 − 10"), "duvar"), (15, "kesisim"), (T(230, "teras"), "duvar")],
        "W9": [(B("teras kapısına kadar?", 285), "duvar"), (B("teras kapısı genişliği?", 94), "kapi"),
               (B("kapıdan orta duvara?", 6), "duvar")],
        "W4": [(T(220, "Ch1 320 − koridor 90 − banyo sol duvarı 10"), "duvar")],
        "W8": [(T(220, "banyo genişliği"), "duvar")],
        "SL": [(B("banyo kapısına kadar?", 8), "duvar"), (80, "kapi"), (B("kapıdan banyo alt duvarına?", 62), "duvar")],
        "ST": [(B("Ch1 içindeki çıkıntının boyu?", 78), "duvar")],
        "K": [(B("orta duvardan Ch1 kapısına?", 5), "duvar"), (B("Ch1 kapısı (koridor genişliği 90 içinde)?", 76), "kapi"),
              (B("kapıdan banyo duvarına?", 9), "duvar")],
        "Lc": [(B("orta duvardan Ch2 kapısına?", 5), "duvar"), (B("Ch2 kapısı (koridor genişliği 90 içinde)?", 76), "kapi"),
               (B("kapıdan banyo duvarına?", 9), "duvar")],
    },
    # (yazılan, hedef, not, kutu (özgün piksel x0, y0, x1, y1), kâğıtta yazıldığı gibi)
    "sayilar": [
        ("750", None, "üst dış toplam", (138, 43, 158, 54), "750"),
        ("110", None, "üst zincir: pencere yeri", (69, 75, 90, 85), "110"),
        ("100", None, "üst zincir: salon penceresi", (95, 75, 113, 85), "100"),
        ("305", None, "üst zincir: pencereler arası", (135, 73, 156, 84), "305"),
        ("120", None, "üst zincir: Ch1 penceresi", (194, 73, 214, 84), "120"),
        ("115", None, "üst zincir: pencere yeri", (222, 73, 242, 84), "115"),
        ("15", ("t", "L"), "iç yatay sıra, sol duvar", (75, 142, 86, 152), "15"),
        ("385", ("U", 0), "iç yatay sıra, salon", (108, 141, 127, 152), "385"),
        ("15", ("t", "M"), "iç yatay sıra, orta duvar", (169, 142, 179, 152), "15"),
        ("320", ("U", 2), "iç yatay sıra, Ch1", (197, 140, 214, 150), "320"),
        ("15", ("t", "R"), "iç yatay sıra, sağ duvar (yarısı çizgide)", (239, 141, 248, 152), "15"),
        ("15", ("t", "U"), "iç, üst duvar, yan yazı", (96, 123, 104, 137), "15"),
        ("630", ("L", 0), "iç, salon, yan yazı", (95, 196, 105, 217), "630"),
        ("410", [("M", 0), ("M", 1)], "iç, orta duvar boyunca, yan yazı", (138, 175, 148, 195), "410"),
        ("100", ("M", 2), "iç, orta duvar aralığı (noktalı), yan yazı", (139, 223, 150, 244), "100"),
        ("120", [("M", 3), ("M", 4)], "iç, aralıktan teras duvarına, yan yazı", (139, 250, 150, 264), "120"),
        ("15", ("t", "W9"), "iç, salon alt duvarı, yan yazı", (96, 258, 105, 269), "15"),
        ("230", ("L", 2), "iç, teras, yan yazı", (96, 293, 105, 314), "230"),
        ("20", ("t", "A1"), "iç, teras alt kenarı, yan yazı ('30' de olabilir)", (96, 330, 104, 341), "20"),
        ("90", "K", "Ch1 kapısı (koridor genişliği)", (170, 195, 184, 205), "90"),
        ("90", "Lc", "Ch2 kapısı (koridor genişliği)", (172, 240, 186, 250), "90"),
        ("80", ("SL", 1), "banyo kapısı, yan yazı", (188, 206, 196, 217), "80"),
        ("10", ("t", "W4"), "iç, banyo üst duvarı, yan yazı", (205, 191, 212, 202), "10"),
        ("150", "SL", "iç, banyo yüksekliği, yan yazı", (205, 213, 214, 230), "150"),
        ("10", ("t", "W8"), "iç, banyo alt duvarı, yan yazı", (205, 245, 214, 254), "10"),
        ("355", ("R", 4), "iç, Ch2, yan yazı", (203, 281, 214, 302), "355"),
        ("15", ("t", "A2"), "iç, Ch2 alt duvarı, yan yazı", (205, 325, 214, 335), "15"),
        ("660", None, "sol dış (salon + duvarlar)", (23, 196, 33, 220), "660"),
        ("250", None, "sol dış (teras + alt kenar)", (23, 301, 33, 320), "250"),
        ("415", None, "sağ dış zincir: banyo penceresi yeri", (269, 151, 281, 174), "415"),
        ("80", None, "sağ dış zincir: banyo penceresi (kutu içinde)", (269, 213, 281, 230), "80"),
        ("415", None, "sağ dış zincir", (269, 288, 281, 310), "415"),
        ("910", None, "sağ dış toplam", (298, 213, 311, 237), "910"),
        ("110", None, "alt zincir: pencere yeri", (67, 363, 86, 374), "110"),
        ("100", None, "alt zincir: teras açıklığı/penceresi", (93, 363, 114, 374), "100"),
        ("90", None, "alt zincir (30 gibi görünüyor)", (119, 363, 135, 374), "90"),
        ("100", None, "alt zincir: teras açıklığı/penceresi", (141, 363, 161, 374), "100"),
        ("115", None, "alt zincir", (167, 361, 189, 372), "115"),
        ("120", None, "alt zincir: Ch2 penceresi", (198, 361, 219, 372), "120"),
        ("115", None, "alt zincir", (228, 361, 248, 372), "115"),
        ("400", None, "en alt dış", (98, 395, 122, 407), "400"),
        ("350", None, "en alt dış", (188, 395, 212, 407), "350"),
    ],
}
