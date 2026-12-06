"""04 doğru ölçü: plan_04.py'den, iskelet duvar adlarına; Bilinmez'ler varsayılanla (kullanıcı kararı)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "04", "durum": "kullanıcı onayı bekliyor (plan_04 taslağı)", "basari": True, "kalinlik": {},
 "duvarlar": {"W1": [(175, "duvar")], "W5": [(82, "duvar"), (86.5, "kapi"), (B("04-S1", 67.5), "duvar")],
              "W3": [(173, "duvar")], "W2": [(74, "duvar"), (88, "pencere"), (74, "duvar")],
              "W9": [(425, "duvar")], "W10": [(51, "duvar"), (144, "pencere"), (70, "duvar")], "W11": [(425, "duvar")],
              "W7": [(B("04-S8", 8), "duvar"), (B("04-S7", 94), "kapi"), (163, "duvar")],
              "W8": [(B("04-S16", 116), "duvar", "24 + 100 − 8 (S16: 24'ün anlamı)")],
              "W6": [(T(228.5, "296 − 67,5"), "duvar")], "K_UST": [(106, "bosluk")], "K_ALT": [(107, "bosluk")]},
 "sayilar": [("175", "W1"), ("74", ("W2", 0)), ("88", ("W2", 1)), ("74", ("W2", 2)),
             ("238", "W2", "kenar toplamı 236 (S2)"), ("82", ("W5", 0)), ("86,5", ("W5", 1)), ("106", "K_UST"),
             ("164,5", ("W7", 2), "koridor tarafından; Oda 2 tarafında 163 (S14)"),
             ("296", [("W6", None), ("W5", 2)]), ("94", ("W7", 1)), ("107", "K_ALT"),
             ("24", None, "S16"), ("100", None, "S16: W8 = 24 + 100 − 8"), ("H=248", None), ("173", "W3"),
             ("H=232", None), ("K.H=243", None), ("15", None, "425'in solunda (S10)"), ("425", "W9"),
             ("51", ("W10", 0)), ("163", ("W7", 2)), ("144", ("W10", 1)), ("267", None, "kutu (S9)"),
             ("70", ("W10", 2)), ("425", "W11"), ("?", ("W5", 2), "karalanmış (S1)")]}
