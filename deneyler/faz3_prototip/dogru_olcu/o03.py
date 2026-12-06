"""03 doğru ölçü: plan_03.py'den (kenar adları aynı); Bilinmez'ler varsayılanla (kullanıcı kararı)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "03", "durum": "kullanıcı onayı bekliyor (plan_03 taslağı)", "basari": True, "kalinlik": {},
 "duvarlar": {"E1": [(B("03-S1", 57), "duvar")], "E2": [(17, "duvar")], "E3": [(39, "duvar")],
              "E4": [(B("03-S3", 17), "duvar")], "E5": [(B("03-S4", 97), "duvar")], "E6": [(B("03-S5", 196), "duvar")],
              "E7": [(24, "duvar")], "E8": [(236, "duvar")],
              "E9": [(B("03-S9", 23), "duvar"), (B("03-S10", 61), "kapi"), (B("03-S11", 31), "duvar"), (65, "duvar")],
              "E10": [(B("03-S6", 5), "duvar")], "E11": [(36, "duvar")], "E12": [(B("03-S6", 5), "duvar")],
              "E13": [(180, "duvar")], "E14": [(429, "duvar")]},
 "sayilar": [("57", "E1", "52 olabilir (S1)"), ("17", "E2"), ("39", "E3"), ("56", "E4", "17 mi 56 mı (S3)"),
             ("97", "E5", "98 olabilir"), ("225", None, "kesikli çizgi üstünde (S8)"), ("h2:217", None),
             ("429", "E14"), ("24", "E7"), ("236", "E8"), ("h1:263", None), ("5", "E10", "55 olabilir (S6)"),
             ("36", "E11"), ("65", ("E9", 3)), ("115", [("E9", 0), ("E9", 1), ("E9", 2)]), ("180", "E13")]}
