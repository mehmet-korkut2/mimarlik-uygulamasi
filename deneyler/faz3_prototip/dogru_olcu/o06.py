"""06 doğru ölçü TASLAĞI (Claude; kroki çok kalabalık, bağlamaların çoğu yorum, güven düşük). Emin olunmayanlar B
ve sorular_olcu.md. Sağ alttaki küçük odanın ölçüleri listede 'Dolap' olarak geçiyor (177, 160, 11)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "06", "durum": "kullanıcı onayı bekliyor (Claude taslağı, güven düşük)", "basari": True,
 "kalinlik": {},
 "duvarlar": {"S1": [(211, "duvar"), (22, "duvar"), (42.5, "duvar"), (160, "duvar"), (145, "duvar"), (101, "duvar")],
              "S5a": [(B("06-S5a", 421), "duvar")], "S6": [(11, "duvar")], "Y1": [(B("06-Y1", 308), "bosluk")],
              "S4": [(422, "duvar")],
              "S3": [(57, "duvar"), (145, "pencere"), (89, "duvar"), (42, "duvar"), (23, "duvar"), (178, "duvar")],
              "S2": [(52, "duvar")], "P1": [(B("06-P1", 483), "duvar")], "O1": [(B("06-O1", 167), "duvar")],
              "O2": [(375, "duvar")], "O3": [(130, "duvar"), (64.5, "duvar"), (139, "duvar")],
              "S5b": [(149, "duvar")], "N1": [(48, "duvar"), (B("06-N1-kapi", 60), "kapi"), (85, "duvar")],
              "N3": [(158, "duvar")], "N6": [(177, "duvar")], "N5": [(11, "duvar")], "N4": [(B("06-N4", 20), "duvar")],
              "N2": [(160, "duvar")], "Y2": [(B("06-Y2", 183), "bosluk")]},
 "sayilar": [("211", ("S1", 0)), ("22", ("S1", 1)), ("42,5", ("S1", 2)), ("160", ("S1", 3)), ("145", ("S1", 4)),
             ("101", ("S1", 5)), ("52", "S2"), ("178", ("S3", 5)), ("23", ("S3", 4)), ("42", ("S3", 3)),
             ("89", ("S3", 2)), ("145", ("S3", 1)), ("57", ("S3", 0)), ("244", None), ("26", None), ("25,5", None),
             ("25,5", None), ("26,6", None), ("H=260", None), ("567", None), ("15", None), ("49", None),
             ("36,5", None), ("483", "P1", "yorum"), ("518", None), ("543,5", None, "köşegen"), ("868", None),
             ("195", None), ("98,5", None), ("11", "S6"), ("99", None), ("149", "S5b"), ("148,5", None),
             ("160", None, "Oda 1 solu?"), ("435", "S4", "salon tarafı; Oda 1 tarafı 422"), ("422", "S4"),
             ("139", ("O3", 2)), ("167", "O1", "yorum"), ("H=259", None), ("267", None), ("64,5", ("O3", 1)),
             ("130", ("O3", 0)), ("88", None), ("375", "O2"), ("45", None, "45+2?"), ("177", "N6"), ("160", "N2"),
             ("11", "N5"), ("158", "N3"), ("39,5", None), ("58", None), ("160", None, "Koridor"), ("24", None),
             ("38", None)]}
