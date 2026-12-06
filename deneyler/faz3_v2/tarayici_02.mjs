// Görev 7 düzeltmesi: ekranı başsız Edge'de gerçekten tıklayarak 02 alıştırmasını baştan sona dener (CDP; node 22+).
//   node deneyler/faz3_v2/tarayici_02.mjs <sunucu_portu> <ekran_goruntusu_klasoru>
// Sunucu önceden başlatılmış olmalı (02 + rehber). Fare ve klavye olayları Input.dispatch* ile (gerçek tıklama).
import { spawn } from 'node:child_process';
import { writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const PORT = process.argv[2] || '8011', KLASOR = process.argv[3] || '.';
const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const CDP = 9333;
const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', `--remote-debugging-port=${CDP}`, '--window-size=1500,950',
  `--user-data-dir=${mkdtempSync(join(tmpdir(), 'edge-'))}`, 'about:blank'], { stdio: 'ignore' });
const bekle = ms => new Promise(r => setTimeout(r, ms));
let ws, sira = 0; const cevap = new Map();
async function baglan() {
  for (let i = 0; i < 50; i++) {
    try { const l = await (await fetch(`http://127.0.0.1:${CDP}/json/list`)).json();
      const s = l.find(x => x.type === 'page'); if (s) return s.webSocketDebuggerUrl; } catch (_) {}
    await bekle(200);
  }
  throw new Error('Edge açılmadı');
}
function cmd(method, params = {}) {
  const id = ++sira; ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => cevap.set(id, m => m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result)));
}
async function js(ifade) {
  const r = await cmd('Runtime.evaluate', { expression: ifade, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error('JS: ' + JSON.stringify(r.exceptionDetails).slice(0, 300));
  return r.result.value;
}
async function ekranXY(x, y) {   // fotoğraf pikseli → sayfa koordinatı
  return js(`(() => { const m = document.getElementById('kat').getScreenCTM(); return [m.a*${x}+m.c*${y}+m.e, m.b*${x}+m.d*${y}+m.f]; })()`);
}
async function fareTik(cx, cy) {
  await cmd('Input.dispatchMouseEvent', { type: 'mouseMoved', x: cx, y: cy });
  await cmd('Input.dispatchMouseEvent', { type: 'mousePressed', x: cx, y: cy, button: 'left', clickCount: 1 });
  await cmd('Input.dispatchMouseEvent', { type: 'mouseReleased', x: cx, y: cy, button: 'left', clickCount: 1 });
  await bekle(350);
}
async function tikla(x, y) { const [cx, cy] = await ekranXY(x, y); await fareTik(cx, cy); }
async function surukle(x0, y0, x1, y1) {
  const [a, b] = await ekranXY(x0, y0), [c, d] = await ekranXY(x1, y1);
  await cmd('Input.dispatchMouseEvent', { type: 'mouseMoved', x: a, y: b });
  await cmd('Input.dispatchMouseEvent', { type: 'mousePressed', x: a, y: b, button: 'left', clickCount: 1 });
  for (let i = 1; i <= 8; i++) await cmd('Input.dispatchMouseEvent', { type: 'mouseMoved', x: a + (c - a) * i / 8, y: b + (d - b) * i / 8, button: 'left', buttons: 1 });
  await cmd('Input.dispatchMouseEvent', { type: 'mouseReleased', x: c, y: d, button: 'left', clickCount: 1 });
  await bekle(400);
}
async function dugme(secici) {   // panel düğmesine gerçek tık
  const r = await js(`(() => { const b = ${secici}; if (!b) return null; const r = b.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; })()`);
  if (!r) return false; await fareTik(r[0], r[1]); return true;
}
async function tus(key, code, vk) {
  await cmd('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: vk });
  await cmd('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: vk });
  await bekle(350);
}
async function yaz(metin) { for (const ch of metin) await cmd('Input.dispatchKeyEvent', { type: 'char', text: ch }); await bekle(100); }
async function foto(ad) { const r = await cmd('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(KLASOR, ad), Buffer.from(r.data, 'base64')); }
const durum = () => js(`({duvar: D.duvarlar.length, atama: D.atamalar.length, aciklik: D.acikliklar.length, acik: D.acik_uclar.length, asama: D.asama, oda: D.odalar.length, ri, hata, soru: D.soru && D.soru.tur, oneri_kalan: D.oneri_duvarlar.length})`);
const kayit = [];
async function adim(ad) { const s = await durum(); kayit.push({ ad, ...s }); console.log(ad.padEnd(34), JSON.stringify(s)); return s; }

// sayının onayı: ilk öneri beklenense Enter, değilse beklenen düğme, yoksa yaz; null: ölçü yok
let turDuzeltme = 0;
async function turDuzelt() {   // yeni duvar tek çizgi değilse (02'de hepsi tek) tür düğmesiyle düzelt
  const c = await js(`(() => { const w = hedef && hedef.w && D.duvarlar.find(x => x.id === hedef.w); return w ? w.cizgi : null; })()`);
  if (c && c !== 'tek') { turDuzeltme++; await dugme(`document.querySelector('button.yeniTur[data-c="tek"]')`); }
}
async function olcu(beklenen) {
  await turDuzelt();
  if (beklenen === null) { await dugme(`document.getElementById('yok')`); return 'yok'; }
  const ilk = await js(`(() => { const b = document.querySelector('button.kabul.ana'); return b ? +b.dataset.v : null; })()`);
  if (ilk === beklenen) { await tus('Enter', 'Enter', 13); return 'kabul'; }
  if (await dugme(`[...document.querySelectorAll('button.kabul')].find(b => +b.dataset.v === ${beklenen})`)) return 'sec';
  await dugme(`document.getElementById('deger')`); await yaz(String(beklenen)); await tus('Enter', 'Enter', 13); return 'yaz';
}

try {
  ws = new WebSocket(await baglan());
  await new Promise(r => ws.onopen = r);
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && cevap.has(d.id)) { cevap.get(d.id)(d); cevap.delete(d.id); } };
  await cmd('Page.enable'); await cmd('Runtime.enable');
  await cmd('Page.navigate', { url: `http://127.0.0.1:${PORT}/` });
  for (let i = 0; i < 60 && !(await js('typeof D !== "undefined" && D !== null && !!R').catch(() => false)); i++) await bekle(250);
  await adim('açılış'); await foto('t0_acilis.png');
  await dugme(`document.getElementById('rileri')`); await adim('rehber: İleri');
  await tikla(863, 543); await adim('öneriye tıkla (D3)'); await foto('t1_oneri.png');
  const yontem = { D3: await olcu(45) }; await adim('Enter ile 45');
  await tikla(907, 537); await tikla(961, 1003); await adim('köşe köşe D4'); yontem.D4 = await olcu(240);
  await tikla(604, 1012); await adim('D5'); yontem.D5 = await olcu(200); await adim('200 seçildi');
  // odanın geri kalanı: köşeler ve beklenen ölçüler (doğru ölçü 02; D12 parçalı → ölçü yok, kapı sonra)
  const kalan = [[[593, 917], 40, 'D6'], [[415, 928], 40, 'D7'], [[432, 1043], 40, 'D8'], [[238, 1049], 102, 'D9'],
                 [[222, 712], 200, 'D10'], [[368, 695], 45, 'D11'], [[346, 505], null, 'D12'], [[808, 461], 300, 'D1']];
  for (const [[x, y], v, ad] of kalan) { await tikla(x, y); yontem[ad] = await olcu(v); }
  await adim('D1 sonrası (D2 eksik)'); await foto('t2_acik_kose.png');
  // bağlı olmayan köşe denemesi: önce Çizim tamam (reddedilmeli), sonra D2'yi çiz
  await tus('Escape', 'Escape', 27);
  await dugme(`document.getElementById('tamam')`); const red = await adim('Çizim tamam (açık köşe → red)');
  await tikla(808, 461); await tikla(826, 548); yontem.D2 = await olcu(45); await adim('D2: oda kapandı');
  // uç sürükleme: D11'in ucunu (368,695) biraz kaydırıp geri bırak (köşeye yapışmalı)
  await surukle(368, 695, 390, 700); const sur = await adim('uç sürüklendi (yapışık köşe dışına)');
  await surukle(390, 700, 370, 697); await adim('uç geri sürüklendi');
  await tus('k', 'KeyK', 75); await tikla(348.6, 530.1); await tikla(359.8, 627.1); await adim('kapı eklendi');
  // kapılı duvarın parçaları: Seç kipi, duvara tık, parça düğmesi, yaz
  await tus('s', 'KeyS', 83); await tikla(357, 600);
  for (const [i, v] of [[0, 40], [1, 90], [2, 15]]) {
    await dugme(`document.querySelector('button.hd[data-i="${i}"]')`);
    await dugme(`document.getElementById('deger')`); await yaz(String(v)); await tus('Enter', 'Enter', 13);
  }
  await adim('D12 parçaları girildi');
  await foto('t3_cizim_bitti.png');
  await dugme(`document.getElementById('tamam')`); await adim('Çizim tamam');
  for (let i = 0; i < 15; i++) {
    const s = await durum(); if (s.asama !== 'denetim') break;
    if (s.soru === 'kapanma') await dugme(`document.querySelector('button.c[data-v="kroki"]')`);
    else if (s.soru === 'aci') await dugme(`document.querySelector('button.c[data-v="true"]')`);
    else await dugme(`document.getElementById('gonder')`);
    await adim(`soru ${i + 1} (${s.soru}) cevaplandı`);
  }
  await bekle(800); await foto('t4_bitti.png'); const son = await adim('son');
  const dxf = await (await fetch(`http://127.0.0.1:${PORT}/dosya/dxf`)).status;
  const sonuc = { yontem, kayit, red_mesaji: red.hata, dxf_indir: dxf, surukle: sur, tur_duzeltme: turDuzeltme };
  writeFileSync(join(KLASOR, 'tarayici_02.json'), JSON.stringify(sonuc, null, 1));
  console.log('ölçü yolları:', JSON.stringify(yontem), 'tür düzeltme', turDuzeltme, 'DXF', dxf);
} finally { try { ws && ws.close(); } catch (_) {} edge.kill(); }
