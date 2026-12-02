"""python -m mimarlik.cok_oda <plan.py> [--odalar AD ...] [--cikti output] [--dwgsiz]

Doğru plan dosyasından çok odalı DXF (+ DWG) ve JSON rapor (oda başına kapanma, varsayımlar, uyuşmazlıklar).
"""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from mimarlik.cok_oda.cizim import ciz
from mimarlik.cok_oda.geometri import kapanma_metni, kur
from mimarlik.cok_oda.plan import yukle
from mimarlik.dxf_yazici import kaydet


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m mimarlik.cok_oda", description="Doğru plandan çok odalı DXF/DWG")
    ap.add_argument("plan", type=Path)
    ap.add_argument("--odalar", nargs="+", help="yalnız bu odalar (varsayılan: hepsi)")
    ap.add_argument("--cikti", type=Path, default=Path("output"))
    ap.add_argument("--dwgsiz", action="store_true", help="DWG'ye dönüştürme, yalnız DXF yaz")
    arg = ap.parse_args(argv)

    plan = yukle(arg.plan)
    sonuc = kur(plan, arg.odalar)
    doc, notlar = ciz(sonuc)
    ad = f"{plan.kroki}_cok_oda"
    dxf = kaydet(doc, arg.cikti / f"{ad}.dxf")
    rapor = {
        "kroki": plan.kroki,
        "odalar": {o: {"artik": [round(v, 2) for v in g.artik], "kapali": g.kapali, "kapanma": kapanma_metni(g)}
                   for o, g in sonuc.odalar.items()},
        "varsayimlar": [asdict(v) for v in sonuc.varsayimlar],
        "uyusmazliklar": sonuc.uyusmazliklar,
        "kontrol_notlari": notlar,
        "notlar": plan.notlar,
    }
    (arg.cikti / f"{ad}.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Kroki {plan.kroki}:")
    for o, v in rapor["odalar"].items():
        print(f"  {o}: {v['kapanma']}")
    print(f"  varsayım: {len(sonuc.varsayimlar)}, uyuşmazlık: {len(sonuc.uyusmazliklar)}")
    yazilan = [dxf, arg.cikti / f"{ad}.json"]
    if not arg.dwgsiz:
        from mimarlik.dwg import KURULUM_NOTU, dwg_yaz
        dwg = dwg_yaz(dxf)
        if dwg:
            yazilan.insert(0, dwg)
        else:
            print(KURULUM_NOTU)
    print("Yazıldı: " + ", ".join(str(y) for y in yazilan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
