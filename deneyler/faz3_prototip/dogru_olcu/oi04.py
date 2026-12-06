"""i04 doğru ölçü (m → cm). Dış zincirler TOTAL'lerle tutuyor. Mutfaktaki '2', '2' tezgâh/mutfak ölçüsü (duvar değil)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "i04", "durum": "kullanıcı onayı bekliyor", "basari": True, "kalinlik": {},
 "duvarlar": {"U1": [(300, "duvar")], "U2": [(200, "duvar")], "U3": [(200, "duvar")], "S_UST": [(450, "duvar")],
              "S_SAG": [(400, "duvar"), (300, "duvar")], "ALT": [(300, "duvar"), (150, "duvar"), (300, "duvar")],
              "SOL": [(300, "duvar"), (200, "duvar"), (400, "duvar")], "C1": [(300, "duvar")],
              "YC": [(T(200, "sol 2"), "bosluk")], "C2": [(T(300, "alt sol 3"), "duvar")], "Q1R": [(300, "duvar")],
              "BHT": [(T(150, "alt 1,5"), "duvar")], "Q2L": [(300, "duvar")], "Q2T": [(300, "duvar")]},
 "sayilar": [("7,5", ["U1", "S_UST"]), ("3", "U1"), ("4,5", "S_UST"), ("9", "SOL"), ("4", ("SOL", 2)), ("2", ("SOL", 1)),
             ("3", ("SOL", 0)), ("7", "S_SAG"), ("4", ("S_SAG", 0)), ("3", ("S_SAG", 1)), ("3", ("ALT", 2)),
             ("1,5", ("ALT", 1)), ("3", ("ALT", 0)), ("7,5", "ALT"), ("4", ("mesafe", "U1", "C1")),
             ("3", ("mesafe", "SOL", "U3")), ("2", "U2"), ("2", "U3"), ("2", None, "mutfak"), ("2", None, "mutfak"),
             ("3", "Q1R"), ("3", "Q2T"), ("3", "Q2L")]}
