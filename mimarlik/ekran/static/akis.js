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
    return !!(yer.emin || yer.eklenen || yer.cevap);
  }

  const Akis = { siradaki, sayac, Saat, degisti, duzenlenebilir };
  if (typeof module !== "undefined" && module.exports) module.exports = Akis;
  else kok.Akis = Akis;
})(typeof window !== "undefined" ? window : globalThis);
