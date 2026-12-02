"""04 (`ornekler/04_orta_oda2_wc.jpg`) doğru planı: TASLAK, mimar kontrol edecek (sorular: sorular_04.md).

Okuyan: Claude, büyütülmüş kesitlerden (2026-12-02). Sayılar `deneyler/konum_florence/dogru_cevaplar_03_07.py` ile
aynı. Ölçüler iç ölçü (mimar, A-6). Kenarlar iç yüzde, saat yönünde, sol üst köşeden doğuya; parçalar yürüyüş
sırasıyla (sol duvar aşağıdan yukarı, sağ duvar yukarıdan aşağı).

Bu adım (Görev 4): WC ve Oda 2, ilişkisiz (her biri kendi içinde kapanma denetimi). Koridor ve odalar arası
ilişkiler Görev 6'da eklenecek. "Oda 3" yalnız yazı, plana alınmadı. Duvar kalınlıkları krokide yazmıyor: None
(dış duvar varsayılanı, soru S11).
"""

from mimarlik.cok_oda.plan import Bilinmez

PLAN = {
    "kroki": "04",
    "odalar": {
        "WC": {"kenarlar": [
            {"id": "WC.1", "parcalar": [(175, "duvar", "üstte 175")], "kaynak": "üst duvar (S3: altta 173)"},
            {"id": "WC.2", "parcalar": [(82, "duvar", "sağ üst 82"),
                                        (86.5, "kapi", "86,5: koridora açıklık (S5)"),
                                        (Bilinmez("S1", 67.5), "duvar", "sağ alt, karalanmış sayı (S1)")],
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
            {"id": "O2.4", "parcalar": [(Bilinmez("S8", 8), "duvar", "kapının altı, yazılmamış (S8)"),
                                        (Bilinmez("S7", 94), "kapi", "kapı yayı; 94 koridor tarafında (S7)"),
                                        (163, "duvar", "sol üst 163")], "kaynak": "sol duvar, koridor tarafı"},
        ]},
    },
    "iliskiler": [],
    "notlar": {
        "yukseklik": ["H=232 (WC)", "K.H=243 (Oda 2, sol üst; kapı yüksekliği?)", "H=248 (koridor)"],
        "kutu": ["267 (Oda 2 ortasında, dikey ölçü çizgisi üstünde; S9)"],
        "yazi": ["Oda 3 (yalnız yazı, plana alınmadı)", "Koridor (Görev 6)"],
    },
}
