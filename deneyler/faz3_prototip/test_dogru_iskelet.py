"""Doğru iskeletler dondurulmuş mu? Değişiklik ancak dondurma.json'a sebebiyle yazılırsa geçer."""

import hashlib
import json
from pathlib import Path

D = Path(__file__).resolve().parent / "dogru_iskelet"
KROKILER = ["01", "02", "03", "04", "05", "06", "07", "i03", "i04", "i05"]


def _ozet(yol: Path) -> str:
    """sha256, satır sonu LF'ye çevrilerek (Windows CRLF dönüşümünden etkilenmesin)."""
    return hashlib.sha256(yol.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def test_ozetler_degismedi():
    don = json.loads((D / "dondurma.json").read_text(encoding="utf-8"))
    for ad, oz in don["dosyalar"].items():
        assert _ozet(D / ad) == oz, f"{ad} değişmiş: dondurma.json'a yeni özet + degisiklikler'e tarih/sebep yazılmalı"


def test_butun_krokiler_var_ve_tutarli():
    for kod in KROKILER:
        d = json.loads((D / f"{kod}.json").read_text(encoding="utf-8"))
        ids = {w["id"] for w in d["duvarlar"]}
        assert len(ids) == len(d["duvarlar"]), f"{kod}: tekrarlı duvar adı"
        for a in d.get("acikliklar", []):
            assert a["duvar"] in ids, f"{kod}: {a['id']} bilinmeyen duvar"
        for r in d["odalar"]:
            assert set(r["duvarlar"]) <= ids and len(r["duvarlar"]) >= 3, f"{kod}: {r['ad']}"
    assert json.loads((D / "07.json").read_text(encoding="utf-8")).get("basari_olcutune_girmez") is True


def test_dogru_olculer_degismedi():
    don = json.loads((D / "dondurma.json").read_text(encoding="utf-8"))
    o = D.parent / "dogru_olcu"
    for ad, oz in don["olcu_dosyalari"].items():
        assert _ozet(o / ad) == oz, f"dogru_olcu/{ad} değişmiş: dondurma.json + sebep"
