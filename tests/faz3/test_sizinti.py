"""Yöntem kodu doğru cevaba ve saklı teste dokunmuyor, krokiye özel sabit taşımıyor (Review Focus 1)."""

import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[2] / "mimarlik" / "faz3"
YASAK = ["dogru_iskelet", "dogru_olcu", "kahin", "mimar_evi", "faz3_prototip"]
KROKI_SABITI = re.compile(r"""["'](0[1-7]|i0\d)["']""")


def test_yontem_kodu_dogru_cevabi_okumaz():
    for p in KOK.rglob("*.py"):
        s = p.read_text(encoding="utf-8")
        for y in YASAK:
            assert y not in s, f"{p.name}: '{y}'"
        assert not KROKI_SABITI.search(s), f"{p.name}: kroki koduna özel sabit"
