"""mimarlik.ekran.canli: 01–02 canlı akış (ürünün coz çıktısı -> ekran; düzeltmelerle yeniden plan)."""

import json
from pathlib import Path

import cv2
import pytest
from fastapi.testclient import TestClient

from mimarlik.ekran.canli import ISINMA, canli_verisi, duzeltme_kur, hazirla, kapanma_metni, yeniden_coz
from mimarlik.ekran.sunucu import uygulama
from mimarlik.ekran.veri import yukle
from mimarlik.kroki import coz
from tests.sentetik import sentetik_kroki
from tests.test_kroki import _qwen1_cevabi, _sahte_sor

REPO = Path(__file__).resolve().parents[1]


def _sentetik():
    bgr, beklenen = sentetik_kroki()
    return bgr, _sahte_sor(_qwen1_cevabi(beklenen), "{}")


def test_canli_verisi_duvar_koordinati():
    bgr, sor = _sentetik()
    rapor = coz(bgr, sor)
    v = canli_verisi(rapor, "ornekler/99.jpg", "99")
    assert v.kaynak == "canli" and v.plan_kurulabilir
    assert [y.id for y in v.yerler] == ["o0", "o1", "o2", "o3"]
    y180 = next(y for y in v.yerler if y.deger == "180")
    assert y180.emin and y180.adaylar == ["180"] and y180.tur == "olcu"
    assert y180.duvar == rapor["parcalar_px"]["K1.1"]
    assert len(v.kapi_sorulari) == 1 and v.kapi_sorulari[0].id == "k0"


def test_duzeltme_kur():
    bgr, sor = _sentetik()
    v = canli_verisi(coz(bgr, sor), "ornekler/99.jpg", "99")
    k = {y.deger: tuple(y.kutu) for y in v.yerler}
    olaylar = [{"yer": "o0", "tur": "emin_duzeltme", "yeni_deger": "240"},
               {"yer": "o2", "tur": "aday_secimi", "yeni_deger": "60"},
               {"yer": "o3", "tur": "sayi_yok", "yeni_deger": None},
               {"yer": "e1", "tur": "ekleme", "yeni_deger": "47", "kutu": [1, 2, 3, 4]},
               {"yer": "e2", "tur": "ekleme", "yeni_deger": "50", "kutu": [5, 6, 7, 8]},
               {"yer": "e2", "tur": "emin_duzeltme", "yeni_deger": None},
               {"yer": "o1", "tur": "baglama_yanlis", "yeni_deger": None},
               {"yer": "k0", "tur": "kapi_cevabi", "yeni_deger": "evet"}]
    d, eklenen = duzeltme_kur(v, olaylar)
    ids = [y.id for y in v.yerler]
    assert d.degerler == {k[v.yerler[ids.index("o0")].deger]: 240, k[v.yerler[ids.index("o2")].deger]: 60,
                          k[v.yerler[ids.index("o3")].deger]: None}
    assert d.eklenenler == [(47, (1, 2, 3, 4))] and list(eklenen) == ["e1"]


def test_baglanamayan_ekleme_bildirilir():
    bgr, sor = _sentetik()
    v = canli_verisi(coz(bgr, sor), "ornekler/99.jpg", "99")
    olaylar = [{"yer": "e1", "tur": "ekleme", "yeni_deger": "77", "kutu": [930.0, 860.0, 960.0, 890.0]}]
    rapor, baglanamayan = yeniden_coz(bgr, v, olaylar, None, sor)
    assert baglanamayan == ["e1"]
    assert 77 not in [o["deger"] for o in rapor["olculer"]]


def test_02_162_102():
    foto = REPO / "ornekler" / f"{ISINMA['02']}.jpg"
    okuma_json = REPO / "output" / f"{ISINMA['02']}.json"
    if not foto.exists() or not okuma_json.exists():
        pytest.skip("02 fotoğrafı ya da kayıtlı okuması yok (ornekler/, output/ yerel)")

    def qwen_yok(istem, gorsel):
        pytest.skip("02'nin kayıtlı Y2 cevabı bu parçalarla geçersiz; canlı Qwen gerekir")

    bgr = cv2.imread(str(foto))
    ham = json.loads(okuma_json.read_text(encoding="utf-8"))["ham"]
    rapor = coz(bgr, qwen_yok, ham)
    v = canli_verisi(rapor, f"ornekler/{ISINMA['02']}.jpg", "02")
    y162 = next(y for y in v.yerler if y.deger == "162")
    sonra, _ = yeniden_coz(bgr, v, [{"yer": y162.id, "tur": "emin_duzeltme", "yeni_deger": "102"}], ham,
                           qwen_yok)
    farklar = {e: sonra["kapanma"][e]["fark_cm"] - rapor["kapanma"][e]["fark_cm"] for e in ("yatay", "dikey")
               if rapor["kapanma"][e]["fark_cm"] is not None and sonra["kapanma"][e]["fark_cm"] is not None}
    assert any(abs(abs(f) - 60) <= 1 for f in farklar.values()), farklar


@pytest.fixture
def canli_kurulum(tmp_path):
    bgr, sor = _sentetik()
    (tmp_path / "foto" / "ornekler").mkdir(parents=True)
    cv2.imwrite(str(tmp_path / "foto" / "ornekler" / "02.jpg"), bgr)
    ayar = tmp_path / "olcum.json"
    ayar.write_text(json.dumps({"yedek_klasoru": "yedek", "kisiler": {
        "pilot": {"isinma": "02", "sira": ["99"], "kaynak": {"99": "A"}, "olcume_girmez": True}}}), encoding="utf-8")
    v = hazirla("02", tmp_path / "foto", "ornekler/02.jpg", None, tmp_path / "veri", sor)
    app = uygulama(tmp_path / "veri", tmp_path / "kayit", tmp_path / "foto", ayar,
                   cikti_kok=tmp_path / "cikti", sor=sor, dwg_yazici=lambda dxf: None)
    return TestClient(app), v, tmp_path


def test_hazirla_dosyalari(canli_kurulum):
    _, v, tmp = canli_kurulum
    assert yukle(tmp / "veri" / "02_canli.json") == v
    assert "sayilar" in json.loads((tmp / "veri" / "02_canli_ham.json").read_text(encoding="utf-8"))


def test_bitti_canli_plan_ve_indirme(canli_kurulum):
    istemci, v, tmp = canli_kurulum
    o180 = next(y for y in v.yerler if y.deger == "180")
    assert istemci.get("/api/oturum/pilot").json()[0]["hazir"] is True
    istemci.post("/api/acilis", json={"kisi": "pilot", "kroki": "02"})
    istemci.post("/api/olay", json={"kisi": "pilot", "kroki": "02", "yer": o180.id, "tur": "emin_duzeltme",
                                    "sure_ms": 900, "eski": "180", "yeni": "240"})
    istemci.post("/api/olay", json={"kisi": "pilot", "kroki": "02", "yer": "e1", "tur": "ekleme", "sure_ms": 500,
                                    "eski": None, "yeni": "77", "kutu": [930.0, 860.0, 960.0, 890.0]})
    r = istemci.post("/api/bitti", json={"kisi": "pilot", "kroki": "02", "son_sayilar": [], "hazir_onayi": True})
    assert r.status_code == 200
    j = r.json()
    assert j["plan_mesaji"] is None and j["baglanamayan"] == ["e1"]
    assert set(j["kapanma"]) == {"yatay", "dikey"} and "kapali" in j
    assert j["indir"]["dxf"] and j["indir"]["png"] and j["indir"]["dwg"] is None
    assert (tmp / "cikti" / "pilot_02.dxf").exists()
    d = istemci.get(j["indir"]["dxf"])
    assert d.status_code == 200 and b"SECTION" in d.content
    assert istemci.get(j["indir"]["png"]).headers["content-type"] == "image/png"
    assert istemci.get("/indir/..%2F..%2Fayar.json").status_code == 404


def test_kapanma_metni():
    k = {"yatay": {"fark_cm": -48.2, "tutuyor": False, "durum": "kapanmiyor"},
         "dikey": {"fark_cm": 0.0, "tutuyor": True, "durum": "tutuyor"}}
    assert kapanma_metni(k) == ["yatayda 48 cm fark (kapanmıyor)", "dikey: kapanıyor"]
    k["dikey"] = {"fark_cm": 57, "tutuyor": False, "durum": "kapanmiyor"}
    assert kapanma_metni(k)[1] == "dikeyde 57 cm fark (kapanmıyor)"


def test_plan_kurulamazsa_bitti_yine_200(tmp_path):
    bgr, sor = _sentetik()
    (tmp_path / "foto" / "ornekler").mkdir(parents=True)
    cv2.imwrite(str(tmp_path / "foto" / "ornekler" / "02.jpg"), bgr)
    ayar = tmp_path / "olcum.json"
    ayar.write_text(json.dumps({"yedek_klasoru": "yedek", "kisiler": {
        "pilot": {"isinma": "02", "sira": ["99"], "kaynak": {"99": "A"}, "olcume_girmez": True}}}), encoding="utf-8")
    hazirla("02", tmp_path / "foto", "ornekler/02.jpg", None, tmp_path / "veri", sor)

    def bozuk(dxf):
        raise RuntimeError("ODA çöktü")

    istemci = TestClient(uygulama(tmp_path / "veri", tmp_path / "kayit", tmp_path / "foto", ayar,
                                  cikti_kok=tmp_path / "cikti", sor=sor, dwg_yazici=bozuk))
    istemci.post("/api/acilis", json={"kisi": "pilot", "kroki": "02"})
    r = istemci.post("/api/bitti", json={"kisi": "pilot", "kroki": "02", "son_sayilar": [], "hazir_onayi": True})
    assert r.status_code == 200 and r.json()["plan_mesaji"].startswith("Plan kurulamadı")
    assert "ODA çöktü" in r.json()["plan_mesaji"]
