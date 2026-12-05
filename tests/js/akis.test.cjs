// mimarlik/ekran/static/akis.js: soru akışı ve süre kuralı (inceleme bulguları 2, 5, 6, 7). node --test ile.
const test = require("node:test");
const assert = require("node:assert/strict");
const { siradaki, sayac, Saat, degisti, duzenlenebilir } = require("../../mimarlik/ekran/static/akis.js");

const sorular = (n) => Array.from({ length: n }, (_, i) => ({ id: "y" + i, cevap: null }));

test("sırasız cevapta önceki sorular atlanmaz (bulgu 2)", () => {
  const s = sorular(10);
  for (let i = 5; i < 10; i++) s[i].cevap = "onay";    // kullanıcı 6. soruya atladı, 6–10'u cevapladı
  assert.equal(siradaki(s), 0);                          // 1–5 hâlâ cevapsız: "bitti" değil
  assert.equal(sayac(s), "Soru 6 / 10");                 // sayaç cevaplanan sayısına göre
  for (const q of s) q.cevap = "onay";
  assert.equal(siradaki(s), -1);
  assert.equal(sayac(s), "Soru 10 / 10 ✓");
  assert.equal(sayac([]), "Soru yok");
});

test("süre: her olay bir öncekinden bu yana geçen etkin süre; çift sayım ve kayıp yok (bulgu 5)", () => {
  const saat = new Saat(1000);
  assert.equal(saat.olay(4000), 3000);    // ilk soru
  assert.equal(saat.olay(6500), 2500);    // açılan düzeltme kutusu: kendi süresi
  assert.equal(saat.olay(9000), 2500);    // sonraki cevap: kutu süresi tekrar sayılmaz
  saat.dur(10000); saat.devam(70000);     // "Ara ver" (Görev 5): 60 s düşülür
  assert.equal(saat.olay(72000), 3000);
  saat.dur(80000); saat.dur(81000); saat.devam(90000);   // çift "dur" zararsız
  assert.equal(saat.olay(90000), 8000);
});

test("değişmeyen düzeltme olay değildir (bulgu 7)", () => {
  assert.equal(degisti("85", "85"), false);
  assert.equal(degisti(null, null), false);
  assert.equal(degisti("85", "58"), true);
  assert.equal(degisti("85", null), true);
});

test("cevaplanmış soru da düzeltilebilir (bulgu 6)", () => {
  assert.equal(duzenlenebilir({ emin: true }), true);
  assert.equal(duzenlenebilir({ emin: false, eklenen: true }), true);
  assert.equal(duzenlenebilir({ emin: false, cevap: "aday_secimi" }), true);
  assert.equal(duzenlenebilir({ emin: false, cevap: null }), false);
});

// --- Görev 5: kaldığın yerden devam ve son sayılar ----------------------------------------------------------
const { gecmisiUygula, sonSayilar } = require("../../mimarlik/ekran/static/akis.js");

function ornekYerler() {
  return [
    { id: "y0", kutu: [0, 0, 1, 1], deger: "120", emin: true, tur: "olcu" },
    { id: "y1", kutu: [2, 0, 3, 1], deger: "65", emin: false, tur: "olcu" },
    { id: "y2", kutu: [4, 0, 5, 1], deger: "9", emin: false, tur: "olcu" },
    { id: "y3", kutu: [6, 0, 7, 1], deger: "248", emin: true, tur: "yukseklik" },
    { id: "y4", kutu: [8, 0, 9, 1], deger: "33", emin: false, tur: "olcu" },
  ];
}

test("geçmiş olaylar ekrana uygulanır: cevaplar, düzeltmeler, eklemeler", () => {
  const yerler = ornekYerler();
  gecmisiUygula(yerler, [
    { yer: "y1", tur: "aday_secimi", yeni: "85" },
    { yer: "y2", tur: "sayi_yok", yeni: null },
    { yer: "y0", tur: "emin_duzeltme", yeni: "126" },
    { yer: "e5", tur: "ekleme", yeni: "45+2", kutu: [10, 10, 20, 20] },
    { yer: "e5", tur: "emin_duzeltme", yeni: "47" },
    { yer: "y3", tur: "baglama_yanlis", yeni: null },
    { yer: "yok", tur: "onay", yeni: "1" },             // bilinmeyen yer: yok sayılır
  ]);
  const y = Object.fromEntries(yerler.map((t) => [t.id, t]));
  assert.equal(y.y1.cevap, "aday_secimi"); assert.equal(y.y1.deger, "85"); assert.equal(y.y1.ilk, "65");
  assert.equal(y.y2.cevap, "sayi_yok"); assert.equal(y.y2.deger, null);
  assert.equal(y.y0.deger, "126"); assert.equal(y.y0.ilk, "120");
  assert.equal(y.e5.eklenen, true); assert.equal(y.e5.deger, "47"); assert.deepEqual(y.e5.kutu, [10, 10, 20, 20]);
  assert.equal(y.y3.deger, "248");
  assert.equal(y.y4.cevap, undefined);
});

test("son sayılar: bilinen ve silinmemiş yerler (Faz 3 doğru cevabı)", () => {
  const yerler = ornekYerler();
  gecmisiUygula(yerler, [{ yer: "y1", tur: "onay", yeni: "65" }, { yer: "y2", tur: "sayi_yok", yeni: null },
                         { yer: "e1", tur: "ekleme", yeni: "90", kutu: [1, 1, 2, 2] }]);
  assert.deepEqual(sonSayilar(yerler).map((s) => [s.yer, s.deger, s.tur]),
                   [["y0", "120", "olcu"], ["y1", "65", "olcu"], ["y3", "248", "yukseklik"], ["e1", "90", "olcu"]]);
});

test("kapı soruları: cevap kaydı uygulanır, düzeltme kutusu açılmaz, son sayılara girmez (Görev 7)", () => {
  const yerler = [{ id: "o0", kutu: [0, 0, 1, 1], deger: "300", emin: true, tur: "olcu" },
                  { id: "k0", kutu: [5, 5, 9, 9], deger: null, adaylar: [], emin: false, kapi: true }];
  gecmisiUygula(yerler, [{ yer: "k0", tur: "kapi_cevabi", yeni: "evet" }]);
  assert.equal(yerler[1].cevap, "kapi_cevabi");
  assert.equal(yerler[1].deger, null);
  assert.equal(duzenlenebilir(yerler[1]), false);
  assert.deepEqual(sonSayilar(yerler).map((s) => s.yer), ["o0"]);
});

// --- Ölçüm v2: aşamalar (1 programın soruları, 2 eksik sayılar, 3 son kontrol), tanıtım, iki parmakla yakınlaştırma
const Akis = require("../../mimarlik/ekran/static/akis.js");

test("aşama geçmişten geri kurulur (kaldığın yerden devam); v1 kaydı = 1. aşama", () => {
  assert.equal(Akis.asamaGecmisten([]), 1);
  assert.equal(Akis.asamaGecmisten([{ tur: "onay", yer: "y1" }]), 1);
  const g = [{ tur: "asama", eski: 1, yeni: 2 }, { tur: "ekleme" }, { tur: "asama", eski: 2, yeni: 3 },
             { tur: "asama", eski: 3, yeni: 2 }];
  assert.equal(Akis.asamaGecmisten(g), 2);
});

test("geçişler: 1→2 yalnız bütün sorular cevaplıyken; 2→3, 3→2; başkası yok", () => {
  assert.equal(Akis.gecisGecerli(1, 2, 0), true);
  assert.equal(Akis.gecisGecerli(1, 2, 3), false);     // soru varken erken geçiş yok (v1'in sorunu)
  assert.equal(Akis.gecisGecerli(2, 3, 0), true);
  assert.equal(Akis.gecisGecerli(3, 2, 0), true);
  for (const [a, b] of [[1, 3], [2, 1], [3, 1], [2, 2], [3, 4], [0, 1]]) assert.equal(Akis.gecisGecerli(a, b, 0), false);
});

test("Bitti yalnız 3. aşamada ve onay kutusu işaretliyken", () => {
  assert.equal(Akis.bitirilebilir(3, true), true);
  assert.equal(Akis.bitirilebilir(3, false), false);
  assert.equal(Akis.bitirilebilir(2, true), false);
  assert.equal(Akis.bitirilebilir(3, "true"), false);
});

test("tanıtım yalnız ısınmanın ilk açılışında (henüz olay yokken)", () => {
  assert.equal(Akis.tanitimGerekli("isinma", []), true);
  assert.equal(Akis.tanitimGerekli("isinma", [{ tur: "onay" }]), false);
  assert.equal(Akis.tanitimGerekli("olcum", []), false);
  assert.equal(Akis.tanitimGerekli("pilot", []), false);
});

test("iki parmak: parmakların altındaki nokta parmaklarla gider; ölçek sınırlanır", () => {
  const g = { s: 1, tx: 0, ty: 0 };
  // 100 px aralık 200 px'e açıldı, orta nokta (50,50)'de kaldı: ölçek 2, (50,50) noktası yerinde
  const y = Akis.parmakDonusumu(g, { mx: 50, my: 50, d: 100 }, { mx: 50, my: 50, d: 200 }, 0.2, 6);
  assert.deepEqual(y, { s: 2, tx: -50, ty: -50 });
  // yalnız kaydırma: aralık aynı, orta nokta 30 px sağa
  assert.deepEqual(Akis.parmakDonusumu(g, { mx: 50, my: 50, d: 100 }, { mx: 80, my: 50, d: 100 }, 0.2, 6),
                   { s: 1, tx: 30, ty: 0 });
  // üst sınır
  assert.equal(Akis.parmakDonusumu(g, { mx: 0, my: 0, d: 10 }, { mx: 0, my: 0, d: 1000 }, 0.2, 6).s, 6);
  // sıfır aralık (iki parmak aynı nokta): ölçek değişmez
  assert.equal(Akis.parmakDonusumu(g, { mx: 0, my: 0, d: 0 }, { mx: 0, my: 0, d: 50 }, 0.2, 6).s, 1);
});

// --- Pilot sonrası (c): okunan değer etiketleri üst üste binmez; sığmayan gizlenir, yakınlaştırınca görünür ------
const sabitBoyut = () => ({ w: 30, h: 16 });   // ekran pikseli

test("etiket: tek işaret, kutunun üstüne (rozet payı bırakılmış)", () => {
  const y = Akis.etiketYerlestir([{ id: "a", kutu: [100, 100, 200, 130], metin: "40" }], sabitBoyut, 1);
  assert.deepEqual(y.a, { x: 100, y: 100 - 3 - 16 });
});

test("etiket: alttaki işaretin üst yeri doluysa başka yere geçer, hiçbir işaretin ve etiketin üstüne binmez", () => {
  const isaretler = [{ id: "a", kutu: [100, 100, 140, 120], metin: "90" },
                     { id: "b", kutu: [100, 125, 140, 145], metin: "40" }];
  const y = Akis.etiketYerlestir(isaretler, sabitBoyut, 1);
  const kes = (p, q) => p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3];
  const kutu = (k) => [y[k].x, y[k].y, y[k].x + 30, y[k].y + 16];
  assert.ok(y.a && y.b);
  assert.ok(!kes(kutu("a"), kutu("b")));
  for (const k of ["a", "b"]) for (const i of isaretler) assert.ok(!kes(kutu(k), i.kutu), `${k} işaret ${i.id} üstünde`);
});

test("etiket: kalabalıkta yer yoksa gizlenir (null); yakınlaştırınca (ölçek büyüyünce) yer bulur", () => {
  // 3×3 sıkışık işaret: ortadakinin dört yanı dolu
  const isaretler = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++)
    isaretler.push({ id: `m${r}${c}`, kutu: [c * 32, r * 20, c * 32 + 30, r * 20 + 18], metin: "45" });
  assert.equal(Akis.etiketYerlestir(isaretler, sabitBoyut, 1).m11, null);
  assert.notEqual(Akis.etiketYerlestir(isaretler, sabitBoyut, 20).m11, null);
});
