"""05 doğru ölçü TASLAĞI (Claude, fotoğraf + dogru_cevaplar_03_07). Sayıların duvara bağlanması yorum; emin
olunmayanlar B ve sorular_olcu.md. Kutu içi 610 / 674 / 543 köşegen (duvar boyu değil)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "05", "durum": "kullanıcı onayı bekliyor (Claude taslağı, bağlamalar yorum)", "basari": True,
 "kalinlik": {},
 "duvarlar": {"F1": [(155, "duvar")], "F4": [(B("05-F4", 99), "duvar")], "F5": [(B("05-60", 60), "duvar")],
              "F6": [(83, "duvar"), (105.5, "bosluk"), (41.5, "duvar")], "F3": [(143, "duvar")],
              "F2": [(B("05-F2", 71), "duvar")], "G1": [(B("05-945", 94.5), "duvar")],
              "X1": [(B("05-X1", 70), "duvar"), (84.5, "kapi"), (B("05-73", 73), "duvar")], "G4": [(174, "duvar")],
              "G3": [(118, "duvar")], "G2": [(B("05-98", 98), "duvar")], "X2": [(164, "duvar")],
              "H5": [(B("05-kapi", 88), "kapi"), (440, "duvar")], "H4": [(130, "duvar")], "H3": [(175, "duvar")],
              "H2": [(158.5, "duvar")], "H1": [(343, "duvar")]},
 "sayilar": [("155", "F1"), ("216", ("mesafe", "F3", "F4")), ("25,5", None), ("H=244", None), ("33", None, "taralı blok"),
             ("40", None, "anlamı belirsiz (F5?)"), ("143", "F3"), ("200", ("mesafe", "F1", "F6")), ("57", None),
             ("94,5", "G1", "95,5 / 96,5 olabilir"), ("98", "G2", "90 olabilir"), ("55", None), ("41,5", ("F6", 2)),
             ("105,5", ("F6", 1)), ("83", ("F6", 0)), ("235", "F6", "41,5 + 105,5 + 83 = 230 ≠ 235"),
             ("84,5", ("X1", 1)), ("610", None, "köşegen"), ("674", None, "köşegen"), ("543", None, "köşegen"),
             ("343", "H1"), ("60", "F5", "160 olabilir"), ("158,5", "H2"), ("175", "H3"),
             ("226,5", ("mesafe", "G1", "G4")), ("118", "G3"), ("H=236,5", None), ("73", ("X1", 2), "23 olabilir"),
             ("174", "G4"), ("164", "X2"), ("303", ("mesafe", "F6", "H5")), ("363", ("mesafe", "H1", "H5")),
             ("130", "H4"), ("H=269", None), ("440", ("H5", 1)), ("?", ("H5", 0), "karalanmış, 88?")]}
