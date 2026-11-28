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
