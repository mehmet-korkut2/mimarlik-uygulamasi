"""Görev 3: Aşama 2 çözücü, DOĞRU iskelet + DOĞRU bağlanmış yazılı sayılarla (okuma ve bağlama hatası yok).
Hata buradan çıkıyorsa çözücüden ya da krokinin kendisinden (çizim hatası) gelir.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_prototip.asama2_dogru
Çıktı: tablo + sonuclar/asama2_dogru.json
"""

import json
import math
import re
from pathlib import Path

from deneyler.faz3_prototip.dogru_olcu import B, KROKILER, sayi, yukle_olcu
from deneyler.faz3_prototip.olc import dogru_iskelet, geometri_olc
from deneyler.faz3_prototip.dogru_olcu.egik import EGIK
from mimarlik.faz3.asama2.cozucu import SORU_BANDI, YAKALAMA_DERECE, Kisit, cozu, parcalar, sapmalar
from mimarlik.faz3.asama2.kalinlik import kalinliklar

KLASOR = Path(__file__).resolve().parent
BIRIM_M = {"i03", "i04"}


def deger(yazilan: str, kod: str) -> float | None:
    m = re.search(r"\d+(?:[.,]\d+)?", yazilan)
    if not m or yazilan.startswith(("H", "h", "K")):
        return None
    v = float(m.group().replace(",", "."))
    return v * 100 if kod in BIRIM_M else v


def parca_esle(dogru_parcalar, cozucu_parcalari) -> dict[int, int]:
    """Doğru ölçü parça indisi → çözücü parça indisi ("kesisim" parçaları atlanır; sayı tutmazsa boş)."""
    idx = [i for i, p in enumerate(dogru_parcalar) if p[1] != "kesisim"]
    return {i: k for k, i in enumerate(idx)} if len(idx) == len(cozucu_parcalari) else {}


def dik_cevaplari(kod, isk) -> tuple[dict[str, bool], int]:
    """Kâhin gibi: sapması soru bandında olan duvarlara doğru cevabı ver. → (dik sözlüğü, açı sorusu sayısı)"""
    sp = sapmalar(isk)
    soru = {w: sp[w] > YAKALAMA_DERECE and sp[w] <= SORU_BANDI for w in sp}
    return {w: (w not in EGIK[kod]) for w in sp if sp[w] <= SORU_BANDI}, sum(soru.values())


def kisitlar(kod: str, isk, olcu) -> tuple[list[Kisit], dict[str, float]]:
    """Doğru ölçünün yazılı sayılarından kısıtlar. Parça indisi, çözücünün parçalarıyla (açıklık uçları) aynı sayıda
    parçası olan duvarda kullanılır; değilse o parça kısıtı atlanır (raporda sayılır)."""
    par = parcalar(isk)
    out, yazili_t = [], dict(olcu.get("kalinlik", {}))
    for yazilan, hedef, *_ in olcu["sayilar"]:
        v = deger(yazilan, kod)
        if v is None or hedef is None:
            continue
        if isinstance(hedef, tuple) and hedef[0] == "t":
            yazili_t[hedef[1]] = v
            continue
        if isinstance(hedef, tuple) and hedef[0] == "mesafe":
            out.append(Kisit([(hedef[1], None), (hedef[2], None)], v, yazilan, "mesafe"))
            continue
        hs = [hedef] if isinstance(hedef, (str, tuple)) else hedef
        hs = [(h, None) if isinstance(h, str) else h for h in hs]
        es = [(d, None if p is None else parca_esle(olcu["duvarlar"][d], par[d]).get(p)) for d, p in hs]
        if any(p is not None and e is None for (_, p), (_, e) in zip(hs, es)):
            continue
        out.append(Kisit(es, v, yazilan))
    return out, yazili_t


def calistir(kod):
    isk, olcu = dogru_iskelet(kod), yukle_olcu(kod)
    ks, yazili_t = kisitlar(kod, isk, olcu)
    t = kalinliklar(isk, yazili_t)
    dik, aci_soru = dik_cevaplari(kod, isk)
    c = cozu(isk, ks, t, dik=dik)
    g = geometri_olc(c.ic_boy, olcu)
    kap = {o: round(math.hypot(*v), 1) for o, v in c.kapanma.items()}
    return {"kisit": len(ks), "sayi": len(olcu["sayilar"]), "aci_sorusu": aci_soru, "geometri": g, "kapanma": kap,
            "belirsiz": c.belirsiz, "olcek": c.olcek}


def main():
    sonuc = {}
    print(f"{'kroki':<6}{'kısıt/sayı':>11}{'ölçülen':>8}{'≤2 cm':>7}{'MAE':>7}{'en büyük':>9}{'belirsiz':>9}{'açı?':>5}  kapanma (cm)")
    for kod in KROKILER:
        r = calistir(kod)
        sonuc[kod] = r
        g = r["geometri"]
        print(f"{kod:<6}{r['kisit']:>5}/{r['sayi']:<5}{g['duvar'] - g['eksik']:>8}{g['ayni']:>7}"
              f"{g['mae_cm'] if g['mae_cm'] is not None else '-':>7}{g['en_buyuk_cm'] or '-':>9}"
              f"{len(r['belirsiz']):>9}{r['aci_sorusu']:>5}  {r['kapanma']}")
    (KLASOR / "sonuclar").mkdir(exist_ok=True)
    (KLASOR / "sonuclar" / "asama2_dogru.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")


if __name__ == "__main__":
    main()
