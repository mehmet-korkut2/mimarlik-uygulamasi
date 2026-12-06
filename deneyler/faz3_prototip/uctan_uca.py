"""Görev 8: uçtan uca ölçüm (kâhinle), B planı ile (Aşama 1 "zayıf" çıktı: sonuclar/asama1.json `_ozet`).

Kroki başına düzeltme / soru sayısı:
- iskelet düzeltmesi (B planı, ekranda kullanıcı): silinecek fazla duvar (Aşama 1 FP) + eklenecek eksik duvar (FN)
  + açıklık düzeltmesi (FP + FN) + oda onayı (doğru odaların her biri bir onay). Düzeltmeden sonra iskelet doğru
  iskelettir (kâhin doğru cevabı bilir).
- Aşama 2 soruları: doğru iskelet + okuma v3 + kâhin (sonuclar/asama2_okuma.json, Görev 4).
Başarı (tasarım 4, önceden): odalar ve duvarlar doğru planla aynı (B planında düzeltmeyle sağlanır; düzeltme sayısı
sayılır), kroki başına toplam ≤ 20, boy: yazılı/türetilmiş her duvar ≤ 2 cm. 07 ayrı raporlanır.

    PYTHONIOENCODING=utf-8 .venv/Scripts/python -m deneyler.faz3_prototip.uctan_uca
"""

import json

from deneyler.faz3_prototip.olc import BASARI_KUMESI, KLASOR, dogru_iskelet

SORU_SINIRI = 20


def main():
    a1 = json.loads((KLASOR / "sonuclar" / "asama1.json").read_text(encoding="utf-8"))
    a2 = json.loads((KLASOR / "sonuclar" / "asama2_okuma.json").read_text(encoding="utf-8"))
    sonuc = {}
    print(f"{'kroki':<6}{'iskelet düz.':>13}{'A2 soru':>9}{'toplam':>8}{'≤2 cm':>9}{'≤20?':>6}{'boy tam?':>9}{'başarı':>8}")
    for kod in BASARI_KUMESI + ["07"]:
        if kod not in a1 or kod not in a2:
            print(f"{kod:<6} (sonuç yok)")
            continue
        r1, r2 = a1[kod], a2[kod]
        oda = len(dogru_iskelet(kod).odalar)
        duz = ((r1["duvar"]["bulunan"] - r1["duvar"]["eslesen"]) + (r1["duvar"]["dogru"] - r1["duvar"]["eslesen"])
               + (r1["aciklik"]["bulunan"] - r1["aciklik"]["eslesen"]) + (r1["aciklik"]["dogru"] - r1["aciklik"]["eslesen"])
               + oda)
        toplam = duz + r2["soru"]
        boy_tam = r2["sonra"]["ayni"] == r2["sonra"]["duvar"] - r2["sonra"]["eksik"]
        basari = toplam <= SORU_SINIRI and boy_tam
        sonuc[kod] = {"iskelet_duzeltme": duz, "asama2_soru": r2["soru"], "toplam": toplam,
                      "boy_ayni": f"{r2['sonra']['ayni']}/{r2['sonra']['duvar'] - r2['sonra']['eksik']}",
                      "soru_siniri": toplam <= SORU_SINIRI, "boy_tam": boy_tam, "basari": basari,
                      "olcut_disi": kod == "07"}
        print(f"{kod:<6}{duz:>13}{r2['soru']:>9}{toplam:>8}{sonuc[kod]['boy_ayni']:>9}{'evet' if toplam <= SORU_SINIRI else 'hayır':>6}"
              f"{'evet' if boy_tam else 'hayır':>9}{('(07 dışı)' if kod == '07' else 'EVET' if basari else 'hayır'):>8}")
    (KLASOR / "sonuclar" / "uctan_uca.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1),
                                                       encoding="utf-8")


if __name__ == "__main__":
    main()
