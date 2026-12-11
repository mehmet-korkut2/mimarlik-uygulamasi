"""i02 doğru ölçü (uçtan uca v1; `faz3_prototip/dogru_olcu` biçimi, değerler cm, iskelet `i02.json`).

Kareli kâğıt, tek çizgili duvarlar: kalınlık 0, iç ölçü = eksen boyu (faz3 kuralı; i09 ile aynı).
**Birim karışık:** "280cm", "300cm", "400cm" cm; "3,5", "1,8", "3,5" m (alt sıra); diğerleri birimsiz cm. Sayının
6. alanı birimi verir (`dogru.sayi_degeri`).
Sayılar oda iç ölçüsü kabul edildi: üst 300 + 230 + 350 = 880 = alt 350 + 180 + 350; sol 280 + 300 + 400 = 980 =
sağ 430 + 150 + 400. **1100 ve 1000 dış toplam**: iç ölçülerle tek çizgide tutmuyor (fark iki yönde de 120 cm; büyük
olasılıkla yazılmamış 4 × 30 cm duvar kalınlığı). Bu yüzden hedefleri None (duvar ölçüsü değil); kalınlık uydurulmadı.
"1,8" belirsiz okunuyor ("1,7" de olabilir; 1,8 iki yöndeki toplamı tutturuyor).
Yazılmamış her şey (kapı genişlikleri ve yerleri, oda 4'ün girintisi, koridor/giriş derinliği) B: varsayılan çizimin
yerel ölçeğinden (kroki ölçekli değil).
Durum: KULLANICI ONAYI BEKLİYOR (kontrol listesi RAPOR.md 2.2).
"""

from deneyler.faz3_prototip.dogru_olcu import B, T

OLCU = {
    "kroki": "i02",
    "birim": "cm",
    "durum": "kullanıcı onayı bekliyor",
    "basari": True,
    "kalinlik": {},
    "egik": [],
    "duvarlar": {
        "U1": [(T(300, "oda 1 genişliği (alttaki 300)"), "duvar")],
        "U2": [(230, "duvar")],
        "U3": [(350, "duvar")],
        "R1": [(430, "duvar")],
        "R2": [(150, "duvar")],
        "R3": [(400, "duvar")],
        "A1": [(350, "duvar")],
        "A2": [(180, "duvar")],
        "A3": [(350, "duvar")],
        "L1": [(280, "duvar")],
        "L2": [(300, "duvar")],
        "L3": [(400, "duvar")],
        "Y1": [(B("oda 4 üst kısmının genişliği?", 185), "duvar")],
        "Y2": [(B("oda 4 köşesinden oda 1 kapısına?", 31), "duvar"), (B("oda 1 kapısı genişliği?", 59), "kapi"),
               (B("kapıdan oda 2 duvarına?", 25), "duvar")],
        "Y3": [(B("oda 2 kapısına kadar?", 83), "duvar"), (B("oda 2 kapısı genişliği?", 55), "kapi"),
               (B("kapıdan oda 3 duvarına?", 92), "duvar")],
        "W2": [(280, "duvar")],
        "W3a": [(T(280, "oda 2 yüksekliği (sol 280)"), "duvar")],
        "W3b": [(B("oda 3 kapısına kadar?", 48), "duvar"), (B("oda 3 kapısı genişliği?", 35), "kapi"),
                (B("kapıdan banyo duvarına?", 67), "duvar")],
        "W3c": [(B("banyo kapısına kadar?", 51), "duvar"), (B("banyo kapısı genişliği?", 49), "kapi"),
                (B("kapıdan banyo alt duvarına?", 50), "duvar")],
        "W3d": [(B("oda 5 kapısına kadar?", 106), "duvar"), (B("oda 5 kapısı genişliği?", 28), "kapi"),
                (B("kapıdan giriş duvarına?", 186), "duvar")],
        "W3e": [(B("giriş derinliği?", 80), "duvar")],
        "P1": [(150, "duvar")],
        "P2": [(200, "duvar")],
        "S1": [(150, "duvar")],
        "Q1": [(T(150, "banyo genişliği (üstteki 150)"), "duvar")],
        "Q2": [(B("dolap kapısına kadar?", 64), "duvar"), (B("dolap kapısı genişliği?", 61), "kapi"),
               (B("kapıdan sağ duvara?", 75), "duvar")],
        "V1": [(B("oda 4 kapısına kadar?", 40), "duvar"), (B("oda 4 kapısı genişliği?", 40), "kapi"),
               (B("kapıdan oda 4 girintisine?", 25), "duvar")],
        "H1": [(B("oda 4 girintisi genişliği?", 115), "duvar")],
        "V2": [(B("oda 4 girintisinden salon duvarına?", 195), "duvar")],
        "Z1": [(300, "duvar")],
        "Z2": [(T(50, "salon 3,5 − oda 4 300"), "duvar")],
        "C1": [(B("salon açıklığına kadar?", 95), "duvar"), (B("salon–hol açıklığı genişliği?", 44), "bosluk"),
               (B("açıklıktan giriş duvarına?", 181), "duvar")],
        "C2": [(B("giriş derinliği (sol)?", 80), "duvar")],
        "G1": [(B("giriş kapısına kadar?", 55), "duvar"), (B("hol–giriş kapısı genişliği?", 71), "kapi"),
               (B("kapıdan sağ duvara?", 54), "duvar")],
    },
    # (yazılan, hedef, not, kutu (özgün piksel x0, y0, x1, y1), kâğıtta yazıldığı gibi[, birim])
    "sayilar": [
        ("280", "L1", "sol üst, yan yazı", (120, 78, 138, 143), "280cm", "cm"),
        ("280", "W2", "oda 1 / oda 2 duvarı yanında, yan yazı", (298, 118, 320, 172), "280"),
        ("230", "U2", "üst orta", (338, 64, 390, 90), "230"),
        ("350", "U3", "üst sağ, pencere sembolü yanında", (525, 75, 575, 97), "350"),
        ("300", ["Y1", "Y2"], "oda 1 alt duvarının üstünde", (181, 222, 217, 243), "300"),
        ("300", "L2", "sol orta, yan yazı", (112, 314, 138, 357), "300cm", "cm"),
        ("300", "Z1", "oda 4 alt duvarının üstünde", (182, 422, 225, 445), "300"),
        ("1100", None, "sol en dış: dış toplam (iç ölçülerle tutmuyor, fark 120)", (76, 407, 95, 468), "1100"),
        ("400", "L3", "sol alt, yan yazı", (118, 574, 140, 629), "400cm", "cm"),
        ("3,5", "A1", "alt sol, pencere sembolü altında", (223, 814, 258, 837), "3,5", "m"),
        ("1,8", "A2", "alt orta, giriş açıklığının altında ('1,7' de okunabilir)", (389, 807, 418, 828), "1,8", "m"),
        ("3,5", "A3", "alt sağ, pencere sembolü altında", (557, 802, 590, 828), "3,5", "m"),
        ("1000", None, "alt en dış: dış toplam (iç ölçülerle tutmuyor, fark 120)", (402, 855, 460, 875), "1000"),
        ("430", "R1", "sağ üst, yan yazı", (657, 214, 677, 261), "430"),
        ("150", "P1", "banyo üst duvarının altında", (452, 391, 497, 404), "150"),
        ("200", "P2", "dolap üst duvarının altında", (575, 388, 607, 401), "200"),
        ("150", "S1", "banyo / dolap duvarı yanında, yan yazı", (496, 420, 512, 450), "150"),
        ("150", "R2", "sağ, dolap, yan yazı", (675, 393, 690, 430), "150"),
        ("400", "R3", "sağ alt, yan yazı", (667, 617, 686, 658), "400"),
    ],
}
