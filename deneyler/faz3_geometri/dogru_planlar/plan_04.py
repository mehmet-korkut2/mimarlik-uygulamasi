"""04 (`ornekler/04_orta_oda2_wc.jpg`) doğru planı: TASLAK, mimar kontrol edecek (sorular: sorular_04.md).

Okuyan: Claude, büyütülmüş kesitlerden (2026-12-02). Sayılar `deneyler/konum_florence/dogru_cevaplar_03_07.py` ile
aynı. Ölçüler iç ölçü (mimar, A-6). Kenarlar iç yüzde, saat yönünde, sol üst köşeden doğuya; parçalar yürüyüş
sırasıyla (sol duvar aşağıdan yukarı, sağ duvar yukarıdan aşağı).

Görev 4: WC ve Oda 2 (her biri kendi içinde kapanma denetimi). Görev 6: koridor ve odalar arası ilişkiler
(WC – Koridor, Koridor – Oda 2). "Oda 3" yalnız yazı, plana alınmadı. Duvar kalınlıkları krokide yazmıyor: None
(dış duvar varsayılanı, soru S11); odalar arası duvarlar S13, S15.

KAPANMAYA GÖRE SEÇİLENLER (okuma değil, doğru cevap sayılmaz): S1 (67,5: karalanmış sayı), S8 (8: yazılmamış),
S12 ve S14 (kaymalar: kapı hizası). Hepsi Bilinmez; mimarın cevabıyla değişecek (sorular_04.md, ölçümden SONRA).

Koridor iki ucu açık (S17): üst ve alt kenar "bosluk". Kapılar yalnız oda tarafında "kapi" yazılır (WC'nin 86,5'i,
Oda 2'nin 94'ü); koridor tarafında aynı aralık "duvar" yazılır, ortak duvar o aralıkta yine boşluk bırakır.
"""

from mimarlik.cok_oda.plan import Bilinmez

PLAN = {
    "kroki": "04",
    "odalar": {
        "WC": {"kenarlar": [
            {"id": "WC.1", "parcalar": [(175, "duvar", "üstte 175")], "kaynak": "üst duvar (S3: altta 173)"},
            {"id": "WC.2", "parcalar": [(82, "duvar", "sağ üst 82"),
                                        (86.5, "kapi", "86,5: koridora açıklık (S5)"),
                                        (Bilinmez("S1", 67.5), "duvar", "sağ alt, karalanmış sayı; 67,5 kapanmaya göre seçildi (S1)")],
             "kaynak": "sağ duvar, koridor tarafı"},
            {"id": "WC.3", "parcalar": [(173, "duvar", "altta 173")], "kaynak": "alt duvar (S3)"},
            {"id": "WC.4", "parcalar": [(74, "duvar", "sol alt 74"), (88, "pencere", "88, kalın çizgi (S4)"),
                                        (74, "duvar", "sol üst 74")], "kaynak": "sol duvar (S2: ortada 238)"},
        ]},
        "Oda 2": {"kenarlar": [
            {"id": "O2.1", "parcalar": [(425, "duvar", "üstte 425 (solunda 15: S10)")], "kaynak": "üst duvar"},
            {"id": "O2.2", "parcalar": [(51, "duvar", "sağ üst 51"), (144, "pencere", "144, V işaretli (S6)"),
                                        (70, "duvar", "sağ alt 70")], "kaynak": "sağ duvar"},
            {"id": "O2.3", "parcalar": [(425, "duvar", "altta 425 (ters yazılmış)")], "kaynak": "alt duvar"},
            {"id": "O2.4", "parcalar": [(Bilinmez("S8", 8), "duvar", "kapının altı, yazılmamış; 8 kapanmaya göre seçildi (S8)"),
                                        (Bilinmez("S7", 94), "kapi", "kapı yayı; 94 koridor tarafında (S7)"),
                                        (163, "duvar", "sol üst 163")], "kaynak": "sol duvar, koridor tarafı"},
        ]},
        "Koridor": {"kenarlar": [
            {"id": "K.1", "parcalar": [(106, "bosluk", "üstte 106, açık uç (S17, S18)")], "kaynak": "üst uç"},
            {"id": "K.2", "parcalar": [(164.5, "duvar", "sağ üst 164,5"),
                                       (94, "duvar", "94: Oda 2 kapısı (kanat Oda 2 tarafında)"),
                                       (24, "duvar", "24 (S16)"), (100, "duvar", "sağ alt 100")],
             "kaynak": "sağ duvar, Oda 2 tarafı"},
            {"id": "K.3", "parcalar": [(107, "bosluk", "altta 107 (ters), açık uç: 'Koridor' (S17, S18)")],
             "kaynak": "alt uç"},
            {"id": "K.4", "parcalar": [(296, "duvar", "sol alt 296"),
                                       (86.5, "duvar", "86,5: WC kapısı (kanat WC tarafında)")],
             "kaynak": "sol duvar, WC tarafı"},
        ]},
    },
    "iliskiler": [
        # WC'nin sağ duvarı (WC.2) koridorun sol duvarına (K.4) bakar. Kayma: koridorun üst ucu WC kapısının üst
        # hizasında (WC'nin sağ üst köşesinden 82 aşağı) varsayıldı (S12). Ara duvar kalınlığı S13.
        {"oda_a": "WC", "kenar_a": "WC.2", "oda_b": "Koridor", "kenar_b": "K.4",
         "kalinlik": Bilinmez("S13", 10), "kayma": Bilinmez("S12", 82)},
        # Koridorun sağ duvarı (K.2) Oda 2'nin sol duvarına (O2.4) bakar. Kayma: kapılar hizalı varsayıldı (koridor
        # tarafında kapı 164,5'te, Oda 2 tarafında 163'te başlıyor: Oda 2'nin üstü 1,5 aşağıda; S14). Duvar S15.
        {"oda_a": "Koridor", "kenar_a": "K.2", "oda_b": "Oda 2", "kenar_b": "O2.4",
         "kalinlik": Bilinmez("S15", 10), "kayma": Bilinmez("S14", 1.5)},
    ],
    "notlar": {
        "yukseklik": ["H=232 (WC)", "K.H=243 (Oda 2, sol üst; kapı yüksekliği?)", "H=248 (koridor)"],
        "kutu": ["267 (Oda 2 ortasında, dikey ölçü çizgisi üstünde; S9)"],
        "yazi": ["Oda 3 (yalnız yazı, plana alınmadı)", "Koridor (alt uçta ok: koridor devam ediyor)"],
    },
}
