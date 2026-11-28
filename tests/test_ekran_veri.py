"""mimarlik.ekran.veri: ekranın okuduğu ortak biçim (kaynaktan bağımsız)."""

from mimarlik.ekran.veri import KapiSorusu, KrokiVerisi, Yer, kaydet, yukle


def ornek() -> KrokiVerisi:
    return KrokiVerisi(
        kroki="99", kaynak="A", fotograf="ornekler/99.jpg", plan_kurulabilir=False,
        yerler=[Yer("y00", [10.0, 20.0, 50.0, 40.0], 0, "120", ["120", "126"], True),
                Yer("y01", [100.0, 20.0, 130.0, 60.0], 90, "1,5 20", ["1,5 20"], False, [[0.0, 0.0], [5.0, 0.0]]),
                Yer("y02", [200.0, 20.0, 230.0, 60.0], 180, None, [], False)],
        kapi_sorulari=[KapiSorusu("k0", [12.0, 34.0])])


def test_kaydet_yukle_ayni(tmp_path):
    yol = tmp_path / "a" / "99_A.json"
    kaydet(ornek(), yol)
    assert yukle(yol) == ornek()
    assert "1,5 20" in yol.read_text(encoding="utf-8")   # UTF-8, ASCII kaçışsız
