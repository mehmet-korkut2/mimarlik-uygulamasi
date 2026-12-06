"""i05 doğru ölçü (cm). Yalnız dış zincirler yazılı; GERÇEK ÇİZİM HATASI üst 1310 / alt 1300. İç duvarlar dış
zincirle aynı aksta olanlarda T, diğerleri B (ölçeksiz oran tahmini, ölçüme girmez)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "i05", "durum": "kullanıcı onayı bekliyor", "basari": True, "kalinlik": {},
 "duvarlar": {"OT1": [(250, "duvar")], "OT2": [(500, "duvar")], "OT3": [(150, "duvar")], "OT4": [(410, "duvar")],
              "OR1": [(400, "duvar"), (150, "duvar")], "OR2": [(400, "duvar")], "OR3": [(150, "duvar")],
              "OB1": [(300, "duvar")], "OB2": [(650, "duvar")], "TB": [(350, "duvar")], "OL4": [(200, "duvar")],
              "OL3": [(350, "duvar")], "OL2": [(400, "duvar")], "OL1": [(150, "duvar")],
              "TA_R": [(T(150, "sol 150"), "duvar")], "TA_B": [(T(250, "üst 250"), "duvar")],
              "C1L": [(B("i05-oran", 245), "duvar")], "C1B": [(T(500, "üst 500"), "duvar")],
              "C1R": [(B("i05-oran", 395), "duvar")], "D1B": [(T(150, "üst 150"), "duvar")],
              "D1R": [(B("i05-oran", 400), "duvar")], "C2B": [(B("i05-oran", 200), "duvar")],
              "D2T": [(B("i05-oran", 215), "duvar")], "D2L": [(T(150, "sağ 150"), "duvar")],
              "D2B": [(B("i05-oran", 215), "duvar")], "CH3T": [(B("i05-oran", 107), "duvar")],
              "SALT": [(T(650, "alt 650"), "duvar")], "C_R": [(B("i05-oran", 143), "duvar")],
              "CB": [(T(250, "üst 250"), "duvar")], "Y_SAM": [(B("i05-oran", 71), "bosluk")],
              "SALL": [(T(350, "sol 350"), "duvar")], "SAMB": [(T(350, "alt 350"), "duvar")],
              "SALL2": [(T(200, "sol 200"), "duvar")], "SALR": [(T(550, "sağ 400 + 150"), "duvar")],
              "CH3B": [(T(300, "alt 300"), "duvar")]},
 "sayilar": [("250", "OT1"), ("500", "OT2"), ("150", "OT3"), ("410", "OT4"), ("350", "TB"), ("650", "OB2"),
             ("300", "OB1"), ("150", "OL1"), ("400", "OL2"), ("350", "OL3"), ("200", "OL4"), ("400", ("OR1", 0)),
             ("150", ("OR1", 1)), ("400", "OR2"), ("150", "OR3")]}
