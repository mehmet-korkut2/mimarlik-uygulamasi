"""Commit öncesi gizlilik kontrolü: fotoğraf, kayıt ve dışa aktarılmış okumalar depoya girmesin.

`.githooks/pre-commit` bu dosyayı doğrudan çalıştırır (kurulum: `git config core.hooksPath .githooks`).
`git add -f` ile zorla eklenen dosyaları da yakalar, çünkü `.gitignore`'a değil commit'e giren dosyalara bakar.
Tek başına da çalışır (paket içe aktarmaz).
"""

import subprocess
import sys

GORSEL = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp", ".heic", ".gif",
          ".pdf",            # bazı PDF'lerde kroki fotoğrafı var
          ".dwg", ".dxf")    # çizimler (müşteri işi olabilir); output/ zaten tamamen yasak
KLASORLER = ("kayitlar/", "veri/ekran/", "veri/okuma_v3/", "yuklenen/", "ornekler/", "output/", "dataset/")
SERBEST_GORSEL = ("docs/gorseller/",)   # yalnız programın ürettiği sentetik demo dosyaları


def yasakli(yollar: list[str]) -> list[str]:
    """Commit'e girmemesi gereken yollar (verilen sırayla)."""
    out = []
    for y in yollar:
        y2 = y.replace("\\", "/")
        if any(y2.startswith(k) for k in KLASORLER):
            out.append(y)
        elif y2.lower().endswith(GORSEL) and not any(y2.startswith(k) for k in SERBEST_GORSEL):
            out.append(y)
    return out


def main() -> int:
    # core.quotePath=false + -z: Türkçe karakterli yollar ("kayitlar/iç mimar/...") olduğu gibi gelir. Varsayılan
    # (true) iken git onları sekizlik kaçışlı ve tırnak içinde yazar; önek ve uzantı kontrolü kaçırır.
    cikti = subprocess.run(["git", "-c", "core.quotePath=false", "diff", "--cached", "--name-only", "-z",
                            "--diff-filter=ACMR"],
                           capture_output=True, text=True, encoding="utf-8", check=True).stdout
    yasak = yasakli([s for s in cikti.split(chr(0)) if s.strip()])
    if yasak:
        print("Commit durduruldu: bu dosyalar depoya girmemeli (fotoğraf, kayıt ya da okuma verisi):")
        for y in yasak:
            print(f"  {y}")
        print("Geri almak için: git reset -- <dosya>")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
