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
