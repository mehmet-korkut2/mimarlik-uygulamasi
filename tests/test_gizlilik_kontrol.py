"""araclar.gizlilik_kontrol + .githooks/pre-commit: fotoğraf, kayıt ve dışa aktarılmış okuma commit'e girmesin."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from araclar.gizlilik_kontrol import yasakli

REPO = Path(__file__).resolve().parents[1]


def test_yasak_yollar():
    yasak = ["kayitlar/mimar/04.jsonl", "veri/ekran/04_A.json", "yuklenen/a.jpg", "x/foto.JPG",
             "deneyler/a/gorseller/k.png"]
    serbest = ["docs/gorseller/demo_oda.png", "mimarlik/ekran/sunucu.py"]
    assert yasakli(yasak + serbest) == yasak


def test_pdf_dwg_dxf():
    yasak = ["belgeler/kroki.pdf", "a/B.PDF", "cizim/plan.dwg", "x/oda.DXF", "output/02.dxf", "docs/rapor.pdf"]
    serbest = ["docs/gorseller/demo_oda.dxf", "docs/gorseller/demo_oda.dwg", "docs/gorseller/demo.pdf",
               "mimarlik/dxf_yazici.py"]
    assert yasakli(yasak + serbest) == yasak


def _git(kok, *arg):
    return subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arg],
                          cwd=kok, capture_output=True, text=True, encoding="utf-8")


def test_zorla_eklenen_dosya_yakalanir(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".githooks").mkdir()
    shutil.copy(REPO / ".githooks" / "pre-commit", tmp_path / ".githooks" / "pre-commit")
    (tmp_path / "araclar").mkdir()
    shutil.copy(REPO / "araclar" / "gizlilik_kontrol.py", tmp_path / "araclar" / "gizlilik_kontrol.py")
    _git(tmp_path, "config", "core.hooksPath", ".githooks")
    (tmp_path / ".gitignore").write_text("kayitlar/\n", encoding="utf-8")
    (tmp_path / "kayitlar").mkdir()
    (tmp_path / "kayitlar" / "x.jsonl").write_text("{}\n", encoding="utf-8")
    _git(tmp_path, "add", "-f", "kayitlar/x.jsonl")
    os.environ["GIZLILIK_PYTHON"] = sys.executable
    try:
        sonuc = _git(tmp_path, "commit", "-m", "deneme")
    finally:
        del os.environ["GIZLILIK_PYTHON"]
    assert sonuc.returncode != 0
    assert "kayitlar/x.jsonl" in sonuc.stdout + sonuc.stderr
    assert _git(tmp_path, "log", "--oneline").stdout == ""


def test_turkce_karakterli_yollar_yakalanir(tmp_path):
    # İnceleme bulgusu 1: core.quotePath=true iken git "kayitlar/i\303\247 mimar/..." gibi tırnaklı yazar
    _git(tmp_path, "init", "-q")
    (tmp_path / ".githooks").mkdir()
    shutil.copy(REPO / ".githooks" / "pre-commit", tmp_path / ".githooks" / "pre-commit")
    (tmp_path / "araclar").mkdir()
    shutil.copy(REPO / "araclar" / "gizlilik_kontrol.py", tmp_path / "araclar" / "gizlilik_kontrol.py")
    _git(tmp_path, "config", "core.hooksPath", ".githooks")
    (tmp_path / "kayitlar" / "iç mimar").mkdir(parents=True)
    (tmp_path / "kayitlar" / "iç mimar" / "04.jsonl").write_text("{}\n", encoding="utf-8")
    (tmp_path / "kroki_ölçü.jpg").write_bytes(b"x")
    _git(tmp_path, "add", "-f", "kayitlar/iç mimar/04.jsonl", "kroki_ölçü.jpg")
    os.environ["GIZLILIK_PYTHON"] = sys.executable
    try:
        sonuc = _git(tmp_path, "commit", "-m", "deneme")
    finally:
        del os.environ["GIZLILIK_PYTHON"]
    assert sonuc.returncode != 0
    cikti = sonuc.stdout + sonuc.stderr   # git hook çıktısını stderr'e aktarır
    assert "kayitlar/iç mimar/04.jsonl" in cikti and "kroki_ölçü.jpg" in cikti
    assert _git(tmp_path, "log", "--oneline").stdout == ""
