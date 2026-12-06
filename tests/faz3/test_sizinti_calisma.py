"""Çalışma zamanı sızıntı denetimi (inceleme bulgusu 11): yöntem akışı çalışırken doğru cevap ve saklı test
dosyalarından hiçbiri açılmamalı."""

import sys

from mimarlik.faz3.asama2.akis import Aşama2
from tests.faz3.test_asama2 import H, _kutu, _yerler

YASAK = ("dogru_iskelet", "dogru_olcu", "mimar_evi", "kahin")


def test_akis_dogru_cevap_dosyasi_acmaz():
    acilan = []

    def kanca(olay, arg):
        if olay == "open" and arg and isinstance(arg[0], str):
            acilan.append(arg[0])

    sys.addaudithook(kanca)
    a = Aşama2(_kutu(), _yerler(), H, {})
    a.akis(lambda q: None)
    assert not [p for p in acilan if any(y in p for y in YASAK)]
