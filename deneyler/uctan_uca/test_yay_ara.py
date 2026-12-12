"""RAPOR 6.3 a: yay kuralının ayrı tanısı, seçim (önceden yazılan ölçüt + ızgara uzatması)."""

from deneyler.uctan_uca.yay_ara import IZ_ANA, IZ_UZATMA, yay_sec


def _r(seviye, kararlar):
    """kararlar: {C: [(doğru tür, karar), ...]}"""
    return {"seviye": seviye, "yay": {str(c): x for c, x in kararlar.items()}}


def test_olcutu_gecen_en_cok_dogru_kapi_secilir_uzatma_isaretlenir():
    iz = IZ_ANA + IZ_UZATMA
    k = {c: [("kapi", "kapi")] * 9 + [("pencere", "kapi")] for c in iz}          # kesinlik 0,9 → geçmez
    k[0.8] = [("kapi", "kapi")] * 19 + [(None, "kapi")]                          # 0,95 → geçer, 19 doğru
    k[0.9] = [("kapi", "kapi")] * 10                                             # 1,0 → geçer, 10 doğru
    S = yay_sec([_r("gercekci", k)])
    assert S["secilen"] == 0.8 and S["uzatmayla"] is True
    t = S["tablo"]["0.8"]
    assert t["emin_kapi"] == 20 and t["emin_kapi_dogru"] == 19 and t["yanlis"] == {"aciklik_degil": 1}
    assert S["seviye"]["gercekci"]["0.9"]["kesinlik"] == 1.0


def test_hicbiri_gecmezse_kapali():
    k = {c: [("kapi", "kapi"), ("pencere", "kapi")] for c in IZ_ANA + IZ_UZATMA}
    S = yay_sec([_r("el", k)])
    assert S["secilen"] is None and S["uzatmayla"] is False


def test_pencere_kurali_secilen_c_ile_degerlendirilir():
    """RAPOR 6.3 a-ek: pencere kesinliği seçilen C'deki tam kararlardan; < 0,90 → kapalı."""
    from deneyler.uctan_uca.yay_ara import pencere_sec
    R = [{"seviye": "el", "tam": {"0.9": [("pencere", "pencere")] * 8 + [("kapi", "pencere")] * 2 + [("kapi", "kapi")]}}]
    p = pencere_sec(R, 0.9)
    assert p["emin_pencere"] == 10 and p["emin_pencere_dogru"] == 8 and p["acik"] is False
    R[0]["tam"]["0.9"] = [("pencere", "pencere")] * 9 + [(None, "pencere")]
    assert pencere_sec(R, 0.9)["acik"] is True
