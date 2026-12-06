"""Veri seti yapısı (sentetik ve ileride gerçek): `dataset/<ad>/{images,masks,annotations,cad}/<id>.*`.

- images/<id>.jpg   fotoğraf (BGR, JPEG; sentetikte üretimin son JPEG'i aynen)
- masks/<id>.png    sınıf maskesi, uint8, piksel = sınıf (`sentetik.SINIFLAR`: 0 arka, 1 duvar, 2 kapı, 3 pencere, 4 kolon)
- annotations/<id>.json  etiket (sentetik: üretim ayarları, duvar orta çizgileri, açıklıklar, sayılar)
- cad/<id>.dxf      (ileride, gerçek veri: mimarın AutoCAD çizimi; sentetikte boş)

`dataset/` git dışında (`.gitignore`) ve gizlilik kancasında: gerçek veri müşteri işidir. Açıklama:
`deneyler/asama1_seg/VERI_SETI.md`.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.asama1_seg.veri_seti sentetik_v1 200 --tohum 0
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
KOK = REPO / "dataset"
ALT = ("images", "masks", "annotations", "cad")


def klasor_hazirla(ad: str, kok: Path = KOK) -> Path:
    d = Path(kok) / ad
    for a in ALT:
        (d / a).mkdir(parents=True, exist_ok=True)
    return d


def yaz(d: Path, kimlik: str, goruntu, maske, etiket: dict) -> None:
    if goruntu.shape[:2] != maske.shape:
        raise ValueError(f"{kimlik}: görüntü {goruntu.shape[:2]} ≠ maske {maske.shape}")
    cv2.imwrite(str(d / "images" / f"{kimlik}.jpg"), goruntu, [cv2.IMWRITE_JPEG_QUALITY, 100])
    cv2.imwrite(str(d / "masks" / f"{kimlik}.png"), maske)
    (d / "annotations" / f"{kimlik}.json").write_text(json.dumps(etiket, ensure_ascii=False), encoding="utf-8")


def oku(d: Path, kimlik: str) -> dict:
    g = cv2.imread(str(d / "images" / f"{kimlik}.jpg"), cv2.IMREAD_COLOR)
    m = cv2.imread(str(d / "masks" / f"{kimlik}.png"), cv2.IMREAD_UNCHANGED)
    if g is None or m is None:
        raise FileNotFoundError(f"{d}: {kimlik} eksik")
    e = d / "annotations" / f"{kimlik}.json"
    return {"goruntu": g, "maske": m, "etiket": json.loads(e.read_text(encoding="utf-8")) if e.exists() else {}}


def kimlikler(d: Path) -> list[str]:
    """Görüntüsü ve maskesi olan örnekler (sıralı)."""
    return sorted(p.stem for p in (Path(d) / "images").glob("*.jpg") if (Path(d) / "masks" / f"{p.stem}.png").exists())


def sentetik_uret(ad: str, n: int, tohum: int = 0, kok: Path = KOK) -> Path:
    from deneyler.asama1_seg.sentetik import uret
    d = klasor_hazirla(ad, kok)
    for i in range(n):
        o = uret(tohum + i)
        yaz(d, f"s{tohum + i:06d}", o["goruntu"], o["maske"], o["etiket"])
    return d


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ad")
    p.add_argument("n", type=int)
    p.add_argument("--tohum", type=int, default=0)
    a = p.parse_args()
    d = sentetik_uret(a.ad, a.n, a.tohum)
    print(d, len(kimlikler(d)), "örnek")
