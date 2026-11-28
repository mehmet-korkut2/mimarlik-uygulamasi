"""Ön yüzün sayfadan bağımsız mantığı (mimarlik/ekran/static/akis.js), Node'un test aracıyla. Node yoksa atlanır."""

import shutil
import subprocess
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("node") is None, reason="node yok")
def test_akis_js():
    r = subprocess.run(["node", "--test", str(KOK / "tests" / "js" / "akis.test.cjs")], cwd=KOK,
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
