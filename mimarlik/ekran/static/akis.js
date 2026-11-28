// Ekranın sayfadan bağımsız mantığı: soru sırası, sayaç, süre kuralı. Tarayıcıda `window.Akis`, Node'da
// `require` ile (tests/js/akis.test.cjs).
//
// Süre kuralı (inceleme bulgusu 5): her olayın sure_ms'i bir önceki olaydan (ya da kroki açılışından) bu yana
// geçen ETKİN süredir; "Ara ver" süresi düşülür. Böylece olay sürelerinin toplamı = krokide geçen etkin süre:
// açık bir düzeltme kutusunun süresi sonraki cevaba tekrar eklenmez, soru değiştirince süre kaybolmaz.
(function (kok) {
  function siradaki(sorular) {
    return sorular.findIndex((q) => !q.cevap);
  }

  function sayac(sorular) {
    if (!sorular.length) return "Soru yok";
    const cevaplanan = sorular.filter((q) => q.cevap).length;
    return cevaplanan === sorular.length
      ? `Soru ${sorular.length} / ${sorular.length} ✓`
      : `Soru ${cevaplanan + 1} / ${sorular.length}`;
  }

  class Saat {
    constructor(simdi) { this.son = simdi; this.durdu = null; this.ara = 0; }
    dur(simdi) { if (this.durdu === null) this.durdu = simdi; }
    devam(simdi) {
      if (this.durdu !== null) { this.ara += simdi - this.durdu; this.durdu = null; }
    }
    olay(simdi) {
      const ms = Math.max(0, Math.round(simdi - this.son - this.ara));
      this.son = simdi; this.ara = 0;
      return ms;
    }
  }

  function degisti(eski, yeni) {
    return (eski ?? null) !== (yeni ?? null);
  }

  function duzenlenebilir(yer) {
    return !yer.kapi && !!(yer.emin || yer.eklenen || yer.cevap);   // kapı sorusu sayı değil
  }

  const CEVAPLAR = ["onay", "aday_secimi", "yazma", "sayi_yok"];

  // Kaldığın yerden devam: kayıttaki olayları sırayla ekrandaki yerlere uygular (yerinde değiştirir)
  function gecmisiUygula(yerler, olaylar) {
    const yer = new Map(yerler.map((t) => [t.id, t]));
    for (const o of olaylar) {
      if (o.tur === "ekleme") {
        if (!yer.has(o.yer)) {
          const t = { id: o.yer, kutu: o.kutu, yon: 0, deger: o.yeni, adaylar: [o.yeni], emin: true,
                      eklenen: true, tur: "olcu" };
          yerler.push(t);
          yer.set(o.yer, t);
        }
        continue;
      }
      const t = yer.get(o.yer);
      if (!t) continue;
      if (o.tur === "kapi_cevabi") {
        t.cevap = "kapi_cevabi";
        t.kapiCevabi = o.yeni;
      } else if (CEVAPLAR.includes(o.tur)) {
        if (t.ilk === undefined) t.ilk = t.deger;
        t.cevap = o.tur;
        t.deger = o.yeni;
      } else if (o.tur === "emin_duzeltme") {
        if (t.ilk === undefined) t.ilk = t.deger;
        t.deger = o.yeni;
      }
    }
    return yerler;
  }

  // "Bitti"de gönderilen son sayılar: değeri bilinen (emin, cevaplanmış, eklenen) ve silinmemiş yerler
  function sonSayilar(yerler) {
    return yerler.filter((t) => duzenlenebilir(t) && t.deger !== null && t.deger !== undefined)
      .map((t) => ({ yer: t.id, kutu: t.kutu, deger: t.deger, tur: t.tur || "olcu" }));
  }

  const Akis = { siradaki, sayac, Saat, degisti, duzenlenebilir, gecmisiUygula, sonSayilar };
  if (typeof module !== "undefined" && module.exports) module.exports = Akis;
  else kok.Akis = Akis;
})(typeof window !== "undefined" ? window : globalThis);
