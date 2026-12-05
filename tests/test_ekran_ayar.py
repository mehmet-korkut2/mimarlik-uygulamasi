"""mimarlik.ekran.ayar: kişi başına kroki sırası ve A/B eşlemesi, çapraz düzen doğrulaması."""

import json
from pathlib import Path

import pytest

from mimarlik.ekran.ayar import Kisi, ayar_yukle, kaynak, rol

REPO = Path(__file__).resolve().parents[1]


def yaz(tmp_path, kisiler, yedek="~/MimarlikYedek"):
    yol = tmp_path / "olcum.json"
    yol.write_text(json.dumps({"yedek_klasoru": yedek, "kisiler": kisiler}, ensure_ascii=False), encoding="utf-8")
    return yol


def iki_kisi():
    return {"mimar": {"isinma": "02", "sira": ["03", "04"], "kaynak": {"03": "A", "04": "B"}},
            "iç mimar": {"isinma": "02", "sira": ["04", "03"], "kaynak": {"03": "B", "04": "A"}}}


def test_depodaki_ayar_gecerli():
    kisiler, yedek = ayar_yukle(REPO / "ayarlar" / "olcum.json")
    assert set(kisiler) == {"mimar", "iç mimar", "pilot", "pilot2", "pilot3"}
    assert kisiler["mimar"].kaynak == {"03": "A", "05": "A", "07": "A", "04": "B", "06": "B"}
    assert kisiler["iç mimar"].sira == ["07", "06", "05", "04", "03"]
    assert all(k.isinma == "02" for k in kisiler.values())
    assert kisiler["pilot"].olcume_girmez and kisiler["pilot"].sira == ["04"]
    # pilot2: projeyi bilmeyen biri, yalnız 02 (ısınma) açıklamasız; ölçüme girmez
    for ad in ("pilot2", "pilot3"):       # pilot3: pilot sonrası düzeltmelerle (soldur, değer etiketi) yeni biri
        p2 = kisiler[ad]
        assert p2.olcume_girmez and p2.krokiler() == ["02"] and rol(p2, "02") == "isinma"
    assert yedek == Path.home() / "MimarlikYedek"


def test_capraz_duzen_bozuksa_hata(tmp_path):
    k = iki_kisi()
    k["iç mimar"]["kaynak"]["03"] = "A"
    with pytest.raises(ValueError, match="03"):
        ayar_yukle(yaz(tmp_path, k))


def test_bir_kiside_eksik_kroki_hata(tmp_path):
    k = iki_kisi()
    k["iç mimar"] = {"isinma": "02", "sira": ["04"], "kaynak": {"04": "A"}}
    with pytest.raises(ValueError, match="03"):
        ayar_yukle(yaz(tmp_path, k))


def test_sira_kaynakla_ayni_kume(tmp_path):
    k = iki_kisi()
    k["mimar"]["sira"] = ["03"]
    with pytest.raises(ValueError, match="sıra"):
        ayar_yukle(yaz(tmp_path, k))


def test_bilinmeyen_kaynak_hata(tmp_path):
    k = iki_kisi()
    k["mimar"]["kaynak"]["03"] = "C"
    with pytest.raises(ValueError):
        ayar_yukle(yaz(tmp_path, k))


def test_pilot_capraza_katilmaz(tmp_path):
    k = iki_kisi()
    k["pilot"] = {"isinma": "02", "sira": ["04"], "kaynak": {"04": "A"}, "olcume_girmez": True}
    kisiler, _ = ayar_yukle(yaz(tmp_path, k))
    assert kisiler["pilot"].olcume_girmez


def test_rol_ve_kaynak():
    mimar = Kisi("mimar", "02", ["05"], {"05": "A"})
    pilot = Kisi("pilot", "02", ["04"], {"04": "A"}, olcume_girmez=True)
    assert rol(mimar, "02") == "isinma" and rol(pilot, "02") == "isinma"
    assert rol(pilot, "04") == "pilot"
    assert rol(mimar, "05") == "olcum"
    assert kaynak(mimar, "02") == "canli" and kaynak(mimar, "05") == "A"
    with pytest.raises(KeyError):
        kaynak(mimar, "06")
