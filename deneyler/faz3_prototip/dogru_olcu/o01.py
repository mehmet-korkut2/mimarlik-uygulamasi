"""01 doğru ölçü (çizildiği gibi; ÇİZİM HATALI, mimar 2026-11-24). Sayılar ocr_karsilastirma/dogru_cevaplar.py."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

OLCU = {"kroki": "01", "durum": "kullanıcı onayı bekliyor", "basari": True, "kalinlik": {},
 "duvarlar": {"D1": [(180, "duvar")], "D2": [(50, "duvar")], "D3": [(40, "duvar")], "D4": [(120, "duvar")],
              "D5": [(140, "duvar")], "D6": [(10, "duvar"), (90, "kapi"), (15, "duvar")], "D7": [(120, "duvar")],
              "D8": [(108, "duvar")]},
 "sayilar": [("180", "D1"), ("50", "D2"), ("40", "D3"), ("108", "D8"), ("120", "D7"), ("120", "D4"),
             ("15", ("D6", 2)), ("90", ("D6", 1)), ("10", ("D6", 0)), ("140", "D5")]}
