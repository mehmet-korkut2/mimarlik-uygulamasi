"""Sayı → duvar (ya da duvar parçası) adayları: yazının fotoğraftaki yeri ve yönüyle.

Puan (küçük iyi, h: karakter yüksekliği): (kutu merkezinin parçaya dik uzaklığı + 2 × parçanın dışına taşma) / h;
yazı yönü duvarla uyuşmuyorsa +3 (yatay yazı → yatay duvar; eğik duvarda ceza yok). Bütün duvar adayına (birden
çok parçası varsa) +0,5. En çok ADAY_SAYISI aday, puanı ≤ EN_COK_PUAN.
"""

import math

from mimarlik.faz3.asama2.cozucu import parca_bolutleri
from mimarlik.faz3.iskelet import Iskelet

ADAY_SAYISI = 4
EN_COK_PUAN = 10.0
YON_CEZASI = 3.0


def _uzaklik(c, p, q):
    L = math.dist(p, q) or 1e-9
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    t = (c[0] - p[0]) * ux + (c[1] - p[1]) * uy
    d = abs(-(c[0] - p[0]) * uy + (c[1] - p[1]) * ux)
    return d + 2 * max(0.0, -t, t - L), math.degrees(math.atan2(uy, ux)) % 180


def _yon_cezasi(yazi_yonu: int, duvar_acisi: float) -> float:
    sap = min(duvar_acisi % 90, 90 - duvar_acisi % 90)
    if sap > 20:                       # eğik duvar
        return 0.0
    yatay_duvar = duvar_acisi < 45 or duvar_acisi > 135
    yatay_yazi = yazi_yonu % 180 == 0
    return 0.0 if yatay_duvar == yatay_yazi else YON_CEZASI


def adaylar(kutu, yazi_yonu: int, isk: Iskelet, h: float) -> list[tuple[tuple[str, int | None], float]]:
    c = ((kutu[0] + kutu[2]) / 2, (kutu[1] + kutu[3]) / 2)
    out = []
    for w, ps in parca_bolutleri(isk).items():
        for i, (p, q, tur) in enumerate(ps):
            d, aci = _uzaklik(c, p, q)
            out.append(((w, i if len(ps) > 1 else None), d / h + _yon_cezasi(yazi_yonu, aci)))
        if len(ps) > 1:
            d, aci = _uzaklik(c, ps[0][0], ps[-1][1])
            out.append(((w, None), d / h + _yon_cezasi(yazi_yonu, aci) + 0.5))
    out.sort(key=lambda x: x[1])
    return [x for x in out if x[1] <= EN_COK_PUAN][:ADAY_SAYISI]
