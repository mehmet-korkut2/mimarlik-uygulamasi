"""i09 doğru ölçü (uçtan uca v1; `faz3_prototip/dogru_olcu` biçimi, değerler cm, iskelet `i09.json`).

Kroki metre ile yazılmış ("7 m", "3,5 m"; "1,5" birimsiz). Tek çizgili duvarlar: kalınlık 0, iç ölçü = eksen boyu.
Sayılar duvar eksenine yazılmış zincir ölçü kabul edildi (üst 7 = alt 3,5 + 3,5; sol 8,5 = 3 + 1,5 + 4).
Yazılmamış her şey (kapı genişlikleri, banyo genişliği, kapı yerleri) B: varsayılan, çizimin ölçeğinden
(~0,347 px/cm özgün pikselde; kroki ölçeğe yakın çizilmiş, toplamlar piksel oranıyla %1 içinde tutuyor).
Durum: KULLANICI ONAYI BEKLİYOR (kontrol listesi RAPOR.md 2.1).
"""

from deneyler.faz3_prototip.dogru_olcu import B, T

OLCU = {
    "kroki": "i09",
    "birim": "m",
    "durum": "kullanıcı onayı bekliyor",
    "basari": True,
    "kalinlik": {},
    "egik": [],
    "duvarlar": {
        "U1": [(T(350, "üst: alt sol 3,5 ile aynı eksen"), "duvar")],
        "U2": [(T(350, "üst: 7 − 3,5"), "duvar")],
        "R1": [(200, "duvar")],
        "R2": [(500, "duvar")],
        "R3": [(T(150, "sol 8,5 − sağ (2 + 5)"), "duvar")],
        "L1": [(300, "duvar")],
        "L2": [(150, "duvar")],
        "L3": [(400, "duvar")],
        "B1": [(350, "duvar")],
        "B2": [(350, "duvar")],
        "O1": [(T(200, "sağ 2 m ile aynı hat (mutfak)"), "duvar")],
        "O2": [(T(100, "sol 3 − sağ 2"), "duvar")],
        "O3": [(B("hol–salon boşluğu kaç cm?", 93), "bosluk"), (B("boşluktan sonraki duvar parçası?", 57), "duvar")],
        "O4": [(T(250, "(2 + 5) − (3 + 1,5)"), "duvar")],
        "O5": [(T(150, "8,5 − (2 + 5)"), "duvar")],
        "K1": [(B("mutfak kapısına kadar duvar?", 101), "duvar"), (B("mutfak kapısı genişliği?", 86), "kapi"),
               (B("mutfak kapısından sağ duvara?", 163), "duvar")],
        "C1": [(B("banyo genişliği?", 203), "duvar")],
        "C2": [(B("banyo köşesinden yatak odası kapısına?", 31), "duvar"),
               (B("yatak odası kapısı genişliği?", 78), "kapi"), (B("kapıdan orta duvara?", 38), "duvar")],
        "SB1": [(B("banyo kapısına kadar?", 35), "duvar"), (B("banyo kapısı genişliği?", 62), "kapi"),
                (B("banyo kapısından sonra?", 53), "duvar")],
        "C3": [(B("banyo genişliği (alt)?", 203), "duvar")],
        "C4": [(B("banyo köşesinden yatak odası 2 kapısına?", 32), "duvar"),
               (B("yatak odası 2 kapısı genişliği?", 89), "kapi"), (B("kapıdan orta duvara?", 26), "duvar")],
        "SA1": [(B("salon–teras kapısına kadar?", 97), "duvar"), (B("salon–teras kapısı genişliği?", 102), "kapi"),
                (B("kapıdan sağ duvara?", 151), "duvar")],
    },
    # (yazılan, hedef, not, kutu (özgün piksel x0, y0, x1, y1), kâğıtta yazıldığı gibi); kutu ve metin K2 için
    "sayilar": [
        ("7", ["U1", "U2"], "üst, '7 m'", (145, 49, 180, 63), "7 m"),
        ("3,5", "B1", "alt sol", (90, 410, 137, 429), "3,5 m"),
        ("3,5", "B2", "alt sağ", (200, 410, 265, 429), "3,5 m"),
        ("8,5", ["L1", "L2", "L3"], "sol en dış, kenarda kesik", (0, 235, 10, 253), "8,5"),
        ("3", "L1", "sol", (21, 136, 32, 168), "3 m"),
        ("1,5", "L2", "sol, birimsiz", (24, 218, 32, 240), "1,5"),
        ("4", "L3", "sol", (21, 322, 31, 348), "4 m"),
        ("2", "R1", "sağ", (314, 111, 325, 144), "2 m"),
        ("5", "R2", "sağ", (320, 235, 333, 273), "5 m"),
    ],
}
