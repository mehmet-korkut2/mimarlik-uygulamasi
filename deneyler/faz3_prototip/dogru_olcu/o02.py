"""02 doğru ölçü (çizildiği gibi; ÇİZİM HATALI; şekli mimar doğru buldu). 102 (Qwen 162 okuyordu)."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "02", "durum": "kullanıcı onayı bekliyor", "basari": True, "kalinlik": {},
 "duvarlar": {"D1": [(300, "duvar")], "D2": [(45, "duvar")], "D3": [(45, "duvar")], "D4": [(240, "duvar")],
              "D5": [(200, "duvar")], "D6": [(40, "duvar")], "D7": [(40, "duvar")], "D8": [(40, "duvar")],
              "D9": [(102, "duvar")], "D10": [(200, "duvar")], "D11": [(45, "duvar")],
              "D12": [(40, "duvar"), (90, "kapi"), (15, "duvar")]},
 "sayilar": [("15", ("D12", 2)), ("300", "D1"), ("45", "D2"), ("45", "D3"), ("90", ("D12", 1)), ("40", ("D12", 0)),
             ("45", "D11"), ("200", "D10"), ("240", "D4"), ("40", "D6"), ("40", "D7"), ("40", "D8"), ("102", "D9"),
             ("200", "D5")]}
