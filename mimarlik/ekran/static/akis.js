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

  // --- Ölçüm v2: iş üç aşama (1 programın soruları, 2 eksik sayılar, 3 son kontrol) ------------------------
  const ASAMALAR = ["Programın soruları", "Eksik sayılar", "Son kontrol"];

  // Kaldığın yerden devam: son aşama geçişi (v1 kayıtlarında geçiş yok: 1. aşama)
  function asamaGecmisten(olaylar) {
    let a = 1;
    for (const o of olaylar) if (o.tur === "asama") a = o.yeni;
    return a;
  }

  // 1→2 yalnız bütün sorular cevaplıyken (v1'de erken geçiş tamamlanmamış plan bıraktı); 2→3 ve 3→2 serbest
  function gecisGecerli(eski, yeni, cevapsiz) {
    if (eski === 1 && yeni === 2) return cevapsiz === 0;
    return (eski === 2 && yeni === 3) || (eski === 3 && yeni === 2);
  }

  function bitirilebilir(asama, onay) {
    return asama === 3 && onay === true;
  }

  // Tanıtım: ısınma krokisinin ilk açılışında (henüz hiç olay yokken); süreye girmez
  function tanitimGerekli(rol, gecmis) {
    return rol === "isinma" && gecmis.length === 0;
  }

  // İki parmakla yakınlaştırma: önceki → şimdiki (orta nokta mx,my; parmak aralığı d). Önceki orta noktanın
  // altındaki fotoğraf noktası şimdiki orta noktaya gider; ölçek [enAz, enCok] aralığında.
  function parmakDonusumu(g, onceki, simdi, enAz, enCok) {
    const kat = onceki.d > 0 ? simdi.d / onceki.d : 1;
    const s = Math.min(Math.max(g.s * kat, enAz), enCok);
    const fx = (onceki.mx - g.tx) / g.s, fy = (onceki.my - g.ty) / g.s;
    return { s, tx: simdi.mx - fx * s, ty: simdi.my - fy * s };
  }

  // Okunan değer etiketleri (pilot sonrası, c): her etiket kutunun dışına, sırayla üst / alt / sağ / sol denenir;
  // hiçbir işaretin (ve köşesindeki rozetin) ve önce konmuş etiketin üstüne binmez. Yer yoksa null (gizli):
  // yakınlaştırınca (s büyür, etiket fotoğrafta küçülür) yer açılır. boyut(metin) → {w, h} ekran pikseli;
  // dönen x, y fotoğraf koordinatı.
  function etiketYerlestir(isaretler, boyut, s, bosluk = 3, rozet = 16) {
    const kes = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
    const engel = [];
    for (const i of isaretler) {
      const [x0, y0, x1, y1] = i.kutu;
      engel.push([x0, y0, x1, y1], [x1, y0 - rozet / s, x1 + rozet / s, y0]);
    }
    const konan = [];
    const out = {};
    const sirali = [...isaretler].sort((a, b) => (a.kutu[1] - b.kutu[1]) || (a.kutu[0] - b.kutu[0]));
    for (const i of sirali) {
      const { w, h } = boyut(i.metin);
      const W = w / s, H = h / s, g = bosluk / s;
      const [x0, y0, x1, y1] = i.kutu;
      out[i.id] = null;
      for (const [x, y] of [[x0, y0 - g - H], [x0, y1 + g], [x1 + g, y0], [x0 - g - W, y0]]) {
        const r = [x, y, x + W, y + H];
        if (engel.some((e) => kes(r, e)) || konan.some((k) => kes(r, k))) continue;
        konan.push(r);
        out[i.id] = { x, y };
        break;
      }
    }
    return out;
  }

  const Akis = { siradaki, sayac, Saat, degisti, duzenlenebilir, gecmisiUygula, sonSayilar,
                 ASAMALAR, asamaGecmisten, gecisGecerli, bitirilebilir, tanitimGerekli, parmakDonusumu,
                 etiketYerlestir };
  if (typeof module !== "undefined" && module.exports) module.exports = Akis;
  else kok.Akis = Akis;
})(typeof window !== "undefined" ? window : globalThis);
