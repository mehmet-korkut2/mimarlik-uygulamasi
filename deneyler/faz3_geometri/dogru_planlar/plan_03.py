"""03 (`ornekler/03_orta_egik_duvar.jpg`) doğru planı: TASLAK, mimar kontrol edecek (sorular: sorular_03.md).

Okuyan: Claude, büyütülmüş kesitlerden (2026-12-02). Sayılar `deneyler/konum_florence/dogru_cevaplar_03_07.py` ile
aynı. Ölçüler iç ölçü. Tek oda, sol duvar eğik. Kenarlar iç yüzde, saat yönünde, sol üst köşeden doğuya.

HİÇBİR DEĞER KAPANMAYA GÖRE SEÇİLMEDİ. Yazılmamış ya da okunamayan her değer Bilinmez; varsayılanı ya krokide
yazanın kendisi (okuma şüpheliyse), ya da ÖLÇEKSİZ çizimden oranla kaba tahmin (okuma değil, doğru cevap sayılmaz):
- S5 sağ duvarın üst parçası 196: 236'nın çizimdeki boyuna oranla.
- S7 eğik duvar açısı 9,8°: fotoğraftaki çizginin eğiminden.
- S9–S11 alt sağ 115'in bölümü (23 / 61 kapı / 31): çizimdeki oranlarla.
Bu yüzden oda büyük olasılıkla kapanmayacak; fark KONTROL'de görünür, sorular cevaplanınca düzelir.

Girintiler (üstte 17/39, altta 5/36) odanın içine doğru çıkıntı olarak çizildi (S2, S6). h1/h2, 225 (kesikli çizgi),
"Sıcak su ?", "havalandırma ?" ve üstü çizili 28 notlarda.
"""

from mimarlik.cok_oda.plan import Bilinmez

ACI = 9.8   # S7: eğik duvarın düşeyle açısı, fotoğraftaki çizimden (ölçeksiz; okuma değil)

PLAN = {
    "kroki": "03",
    "odalar": {
        "Oda": {"kenarlar": [
            {"id": "E1", "parcalar": [(Bilinmez("S1", 57), "duvar", "üst sol 57 (52 de olabilir: S1)")],
             "kaynak": "üst duvar, girintiye kadar"},
            {"id": "E2", "parcalar": [(17, "duvar", "üst girinti sol 17")], "donus": 270,
             "kaynak": "üst girinti, sol yan (S2)"},
            {"id": "E3", "parcalar": [(39, "duvar", "üst girinti 39")], "donus": 270, "kaynak": "üst girinti, alt"},
            {"id": "E4", "parcalar": [(Bilinmez("S3", 17), "duvar", "üst girinti sağ: 17 mi, 56 mı? (S3)")],
             "kaynak": "üst girinti, sağ yan"},
            {"id": "E5", "parcalar": [(Bilinmez("S4", 97), "duvar", "üst sağ 97 (98 de olabilir: S4)")],
             "kaynak": "üst duvar, girintiden sağ köşeye"},
            {"id": "E6", "parcalar": [(Bilinmez("S5", 196), "duvar", "sağ üst, YAZILMAMIŞ; çizimden oranla (S5)")],
             "donus": 270, "kaynak": "sağ duvar, kademeye kadar"},
            {"id": "E7", "parcalar": [(24, "duvar", "kademe 24 (S14)")], "kaynak": "sağ duvardaki kademe, dışa"},
            {"id": "E8", "parcalar": [(236, "duvar", "sağ alt 236")], "kaynak": "sağ duvar, kademeden aşağı"},
            {"id": "E9", "parcalar": [(Bilinmez("S9", 23), "duvar", "kapının sağı, yazılmamış (S9)"),
                                      (Bilinmez("S10", 61), "kapi", "kapı, genişlik yazılmamış (S10, S13)"),
                                      (Bilinmez("S11", 31), "duvar", "kapının solu, yazılmamış (S11)"),
                                      (65, "duvar", "65 (S12)")],
             "kaynak": "alt duvar, sağ köşeden girintiye (115 + 65; S9–S12)"},
            {"id": "E10", "parcalar": [(Bilinmez("S6", 5), "duvar", "alt girinti sağ yan: 5 mi 55 mi? (S6)")],
             "donus": 270, "kaynak": "alt girinti, sağ yan"},
            {"id": "E11", "parcalar": [(36, "duvar", "alt girinti 36")], "donus": 270, "kaynak": "alt girinti, üst"},
            {"id": "E12", "parcalar": [(Bilinmez("S6", 5), "duvar", "alt girinti sol yan (S6)")],
             "kaynak": "alt girinti, sol yan"},
            {"id": "E13", "parcalar": [(180, "duvar", "alt sol 180")], "donus": Bilinmez("S7", 90 + ACI),
             "kaynak": "alt duvar, girintiden sol köşeye"},
            {"id": "E14", "parcalar": [(429, "duvar", "eğik duvar 429")], "donus": Bilinmez("S7", 90 - ACI),
             "kaynak": "sol duvar, eğik"},
        ]},
    },
    "iliskiler": [],
    "notlar": {
        "yukseklik": ["h1: 263 (oda ortası)", "h2: 217 (sol üst, kesikli çizginin üstü)"],
        "kesikli_cizgi": ["225: üstte kesikli çizgi boyunca (S8)"],
        "yazi": ["Sıcak su ? (sol, eğik duvarın dışı; S16)", "havalandırma ? (sol; S16)",
                 "28 üstü çizili (sağ, 236'nın solu; yok sayıldı: S18)"],
    },
}
