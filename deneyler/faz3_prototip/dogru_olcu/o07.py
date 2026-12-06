"""07 doğru ölçü TASLAĞI: BAŞARI ÖLÇÜTÜNE GİRMEZ (kullanıcı kararı 2026-12-06, yöntemden önce). Yalnız yorumu
açık sayılar bağlandı; geri kalan duvarlar B. Mimar odaları açıklayınca güncellenecek."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

_B = lambda d, v: [(B("07-" + d, v), "duvar")]  # noqa: E731
OLCU = {"kroki": "07", "durum": "güvenilir değil; başarı ölçütü dışı", "basari": False, "kalinlik": {},
 "duvarlar": {"T1": [(505, "duvar")], "T7": [(525, "duvar")], "R1": [(418, "duvar")], "SA2": [(333, "duvar")],
              "Wl": [(211, "duvar")], "B0": [(106, "duvar")], "L2": [(306, "duvar")], "B2": [(246, "duvar")],
              "L3": [(107, "duvar"), (267, "duvar")],
              **{w: _B(w, 100) for w in ["T2", "T3", "T4", "T5", "T6", "T8", "T9", "T10", "T11", "T12", "R2", "SA1",
                                          "Wr1", "Wt", "Wl2", "Wlt", "B1", "Bk", "L1", "S1", "S2", "S3", "Wr2",
                                          "SAr", "SAb", "P1"]}},
 "sayilar": [("505", "T1"), ("267", ("L3", 1)), ("107", ("L3", 0)), ("525", "T7"), ("418", "R1"), ("333", "SA2"),
             ("211", "Wl"), ("106", "B0", "WC altı"), ("306", "L2"), ("246", "B2")]}
