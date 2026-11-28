"""python -m mimarlik.ekran [--port 8000]: düzeltme ekranını yalnız bu bilgisayarda (127.0.0.1) başlatır."""

import argparse
from pathlib import Path

import uvicorn

from mimarlik.ekran import canli
from mimarlik.ekran.ayar import ayar_yukle
from mimarlik.ekran.sunucu import eksik_veriler, uygulama

REPO = Path(__file__).resolve().parents[2]


def isinma_hazirla(veri: Path, kodlar: set[str]) -> None:
    """Isınma krokisini (01–02) kayıtlı okumayla hazırlar; yoksa. Y2 parçaları değiştiyse Qwen'e sorar."""
    from mimarlik import okuma
    for kod in sorted(kodlar):
        ad = canli.ISINMA.get(kod)
        if ad is None or (veri / f"{kod}_canli.json").exists():
            continue
        foto, kayit = f"ornekler/{ad}.jpg", REPO / "output" / f"{ad}.json"
        if not (REPO / foto).exists():
            print(f"Uyarı: ısınma krokisi {kod} hazırlanamadı (fotoğraf yok: {foto})")
            continue
        print(f"Isınma krokisi {kod} hazırlanıyor (kayıtlı okuma: {'var' if kayit.exists() else 'yok, Qwen'})…")
        try:
            canli.hazirla(kod, REPO, foto, kayit if kayit.exists() else None, veri, okuma.qwen_sor)
        except Exception as e:   # Ollama kapalı vb.: ekran yine açılır, 02 "hazır değil" diye atlanır
            print(f"Uyarı: ısınma krokisi {kod} hazırlanamadı: {e}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="python -m mimarlik.ekran", description="Düzeltme ekranı (yerel)")
    ap.add_argument("--port", type=int, default=8000)
    arg = ap.parse_args(argv)
    ayar = REPO / "ayarlar" / "olcum.json"
    veri = REPO / "veri" / "ekran"
    kisiler, _ = ayar_yukle(ayar)   # ayar bozuksa burada durur, nedenini söyler
    isinma_hazirla(veri, {k.isinma for k in kisiler.values()})
    app = uygulama(veri, REPO / "kayitlar", REPO, ayar)
    eksik = eksik_veriler(veri, kisiler)
    if eksik:
        print("Uyarı: okuma verisi henüz yok (bu krokiler atlanır): " + ", ".join(eksik))
    print(f"Düzeltme ekranı: http://127.0.0.1:{arg.port}  (kapatmak için Ctrl+C)")
    uvicorn.run(app, host="127.0.0.1", port=arg.port, log_level="warning")


if __name__ == "__main__":
    main()
