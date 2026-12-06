"""i03 doğru ölçü (m → cm). Bütün duvarlar 15 cm (zincirde yazılı). Sol zincir 8,80 tutuyor; en alttaki 0,30
büyük olasılıkla 0,50 (toplam 9,00): alt şerit B. Sağdaki 1,70 sonrası 0,15'lik duvar iskelette yok (soru D1-10):
O_SAG'de 'kesisim' parçası olarak tutuldu."""
from deneyler.faz3_prototip.dogru_olcu import B, T  # noqa: F401

K = (15, "kesisim")
OLCU = {"kroki": "i03", "durum": "kullanıcı onayı bekliyor", "basari": True,
 "kalinlik": {w: 15 for w in ["O_UST", "O_SAG", "O_ALT", "O_SOL", "I1", "I2", "I3", "I5", "I6", "I8"]},
 "duvarlar": {"O_UST": [(355, "duvar"), K, (300, "duvar")],
              "O_SAG": [(170, "duvar"), K, (310, "duvar"), K, (375, "duvar")],
              "O_ALT": [(300, "duvar"), K, (355, "duvar")],
              "O_SOL": [(B("i03-alt-serit", 115), "duvar", "0,80 + (0,30 → 0,50) − 0,15"), K, (230, "duvar"), K,
                        (135, "duvar"), K, (345, "duvar")],
              "I1": [(T(345, "sol zincir 3,45"), "duvar")], "I2": [(T(355, "üst 3,55"), "duvar")],
              "I3": [(250, "duvar"), K, (B("i03-banyo-sag", 90), "duvar")],
              "I4": [(T(135, "sol zincir 1,35"), "bosluk")], "I5": [(T(230, "sol zincir 2,30"), "duvar")],
              "I6": [(T(355, "alt 3,55"), "duvar")], "Y1": [(B("i03-alt-serit", 115), "bosluk")],
              "I8": [(B("i03-I8", 90), "duvar")]},
 "sayilar": [("7,00", None, "dış toplam üst"), ("0,15", ("t", "O_SOL")), ("0,15", ("t", "I1")), ("0,15", ("t", "O_SAG")),
             ("3,55", ("O_UST", 0)), ("3,00", ("O_UST", 2)), ("3,55", ("O_ALT", 2)), ("3,00", ("O_ALT", 0)),
             ("0,15", ("t", "O_SOL")), ("0,15", ("t", "I5")), ("0,15", ("t", "O_SAG")), ("7,00", None, "dış toplam alt"),
             ("9,00", None, "dış toplam sol"), ("0,15", ("t", "O_UST")), ("0,15", ("t", "I2")), ("0,15", ("t", "I3")),
             ("0,15", ("t", "I6")), ("3,45", ("O_SOL", 6)), ("1,35", ("O_SOL", 4)), ("2,30", ("O_SOL", 2)),
             ("0,80", ("O_SOL", 0), "alt şerit, 0,30 ile"), ("0,30", None, "0,50 olabilir"),
             ("9,00", None, "dış toplam sağ"), ("1,70", ("O_SAG", 0)), ("0,15", ("t", "O_UST")),
             ("0,15", ("t", "I8")), ("0,15", ("t", "O_ALT")), ("3,10", ("O_SAG", 2)), ("3,75", ("O_SAG", 4)),
             ("2,50", ("I3", 0)), ("0,15", ("t", "I5")), ("63", None, "m²")]}
