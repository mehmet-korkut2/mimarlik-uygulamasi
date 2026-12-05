// Düzeltme ekranı: kişi seçimi → sıradaki kroki → üç aşama (ölçüm v2): (1) programın soruları sırayla (kesitli),
// (2) eksik sayılar ("Eksik sayı ekle" → fotoğrafa tıkla), (3) son kontrol (onaysız "Bitti" yok). Okunan bir sayı
// her aşamada üzerine tıklanıp düzeltilebilir. Fotoğraf ekrana sığar; tekerlekle ya da iki parmakla yakınlaşır.
// Okuma kaynağı (A/B) ekrana gelmez; sunucu kayda kendisi ekler.

const $ = (id) => document.getElementById(id);
const p = new URLSearchParams(location.search);
const KISI = p.get("kisi");
const DEGER = /^\d+(,\d+)?(\s*\+\s*\d+(,\d+)?)*( \d+(,\d+)?(\s*\+\s*\d+(,\d+)?)*)*$/;   // kayit.py ile aynı
const BICIM_UYARI = "Yalnız sayı yazın: 120, 1,5 ya da 45+2";

let KROKI = null;
let veri = null;          // {kroki, fotograf, plan_kurulabilir, yerler: [...]}
let sorular = [];         // emin olmayan yerler, yukarıdan aşağı, soldan sağa
let sira = 0;             // şu anki soru (-1: hepsi cevaplı)
let saat = null;          // süre kuralı: akis.js (her olay = önceki olaydan bu yana etkin süre)
let mesgul = false;       // istek sürerken ikinci tıklama yok sayılır
let bitti = false;        // "Bitti"den sonra kroki salt okunur (sunucu da reddeder)
let kutucuk = null;       // açık düzenleme/ekleme kutusu: {tur, yer?, nokta?}
let ROL = null;           // krokinin rolü (isinma / olcum / pilot): tanıtım için
let asama = 1;            // 1 programın soruları, 2 eksik sayılar, 3 son kontrol
let ekleModu = false;     // "Eksik sayı ekle"ye basıldı: bir sonraki fotoğraf tıklaması ekleme kutusunu açar
let soldur = false;       // (a) okunan yerler soluk (2. aşamada varsayılan açık)
let etiketGoster = false; // (c) okunan değerler fotoğrafta (3. aşamada varsayılan açık)
let etiketOlcek = null;   // etiketlerin en son yerleştirildiği ölçek (değişince yeniden yerleşir)
// (b) Isınma krokisine özel alıştırma ipucu: doğru cevabı bildiğimiz için doğru (02'de program 15'i okumuyor)
const ISINMA_IPUCU = { "02": "Alıştırma: Bu krokide program en az bir sayıyı okumadı. Bulup ekleyin." };
const g = { s: 1, tx: 0, ty: 0 };   // sahne dönüşümü: ekran = t + s · fotoğraf

// --- Yardımcılar -------------------------------------------------------------------------------------

function durum(metin, hata = false) {
  $("durum").textContent = metin;
  $("durum").className = hata ? "hata" : "";
}

async function json(url) {
  const r = await fetch(url);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.hata || `Sunucu hatası (${r.status})`);
  return j;
}

async function olayGonder(olay) {
  // Ağ hatası da bir sonuç döner (durum 0): ekran kilitlenmez, kullanıcı kaydın olmadığını görür
  try {
    const r = await fetch("/api/olay", { method: "POST", headers: { "Content-Type": "application/json" },
                                         body: JSON.stringify({ kisi: KISI, kroki: KROKI, asama, ...olay }) });
    const j = await r.json().catch(() => ({}));
    return { durum: r.status, hata: j.hata };
  } catch (e) {
    return { durum: 0, hata: "sunucuya ulaşılamadı (sunucu kapalı olabilir). Kaydedilmedi, tekrar deneyin." };
  }
}

// Süreyi ölç; istek başarısız olursa saati geri al (o süre bir sonraki denemeye kalsın)
function sureAl() {
  const once = { son: saat.son, ara: saat.ara };
  return { ms: saat.olay(performance.now()), geriAl: () => Object.assign(saat, once) };
}

const img = () => $("foto");
const alan = () => $("foto-alani");

// --- Kişi seçimi ve oturum ---------------------------------------------------------------------------

async function girisGoster() {
  $("giris").hidden = false;
  const kap = $("kisiler");
  kap.innerHTML = "";
  for (const ad of await json("/api/kisiler")) {
    const b = document.createElement("button");
    b.textContent = ad;
    b.onclick = () => { location.search = "?kisi=" + encodeURIComponent(ad); };
    kap.appendChild(b);
  }
}

async function oturumBaslat() {
  $("calisma").hidden = false;
  let liste;
  try { liste = await json(`/api/oturum/${encodeURIComponent(KISI)}`); }
  catch (e) { durum(e.message, true); return; }
  const i = liste.findIndex((k) => !k.bitti && k.hazir);
  const atlanan = liste.slice(0, i < 0 ? liste.length : i).filter((k) => !k.hazir && !k.bitti).map((k) => k.kod);
  const atlamaNotu = atlanan.length ? `Kroki ${atlanan.join(", ")} henüz hazır değil, atlandı. ` : "";
  if (i < 0) { durum(atlamaNotu + "Açılacak kroki kalmadı. Teşekkürler!"); return; }
  KROKI = liste[i].kod;
  ROL = liste[i].rol;
  $("baslik-bilgi").textContent = `${KISI} · Kroki ${i + 1}/${liste.length}`;
  await krokiAc(atlamaNotu);
}

async function post(url, govde) {
  const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" },
                               body: JSON.stringify({ kisi: KISI, kroki: KROKI, ...govde }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.hata || `Sunucu hatası (${r.status})`);
  return j;
}

async function krokiAc(onEk) {
  const q = `${encodeURIComponent(KROKI)}?kisi=${encodeURIComponent(KISI)}`;
  let gecmis;
  try {
    veri = await json(`/api/kroki/${q}`);
    gecmis = await json(`/api/gecmis/${q}`);
    asama = Akis.asamaGecmisten(gecmis);
    if (Akis.tanitimGerekli(ROL, gecmis)) await tanitimGoster();   // açılıştan önce: süreye girmez
    const a = await post("/api/acilis", {});
    if (a.acilislar > 1 && gecmis.length) onEk += "Kaldığınız yerden devam ediliyor. ";
  } catch (e) { durum(e.message, true); return; }
  const kb = Math.max(karakterBoyu() * 2, 40);
  for (const k of veri.kapi_sorulari || []) {
    const [x, y] = k.nokta;
    veri.yerler.push({ id: k.id, kutu: [x - kb, y - kb, x + kb, y + kb], yon: 0, deger: null, adaylar: [],
                       emin: false, kapi: true, tur: "kapi" });
  }
  Akis.gecmisiUygula(veri.yerler, gecmis);
  $("ara-ver").hidden = false;
  $("asamalar").hidden = false;
  img().onerror = async () => {
    const h = await fetch(`/foto/${encodeURIComponent(KROKI)}`).then((x) => x.json()).catch(() => ({}));
    durum(h.hata || "Fotoğraf açılamadı.", true);
  };
  img().onload = () => {
    sorular = veri.yerler.filter((y) => !y.emin)
      .sort((a, b) => (a.kutu[1] - b.kutu[1]) || (a.kutu[0] - b.kutu[0]));
    sira = Akis.siradaki(sorular);
    saat = new Akis.Saat(performance.now());
    durum(onEk);
    gorunumVarsayilani();
    sigdir(false);
    sonrakiSoru();
  };
  img().src = `/foto/${encodeURIComponent(KROKI)}`;
}

function tanitimGoster() {
  return new Promise((bitince) => {
    $("tanitim").hidden = false;
    $("tanitim-basla").focus();
    $("tanitim-basla").onclick = () => { $("tanitim").hidden = true; bitince(); };
  });
}

// --- Yakınlaştırma ve kaydırma -----------------------------------------------------------------------

function uygula(akici) {
  const s = $("sahne");
  s.classList.toggle("akici", !!akici);
  s.style.transform = `translate(${g.tx}px, ${g.ty}px) scale(${g.s})`;
  s.style.setProperty("--olcek", g.s);
  kutucukYerlestir();
  if (etiketGoster && g.s !== etiketOlcek) etiketCiz();
}

function sigdirOlcek() {
  const a = alan().getBoundingClientRect();
  return Math.min(a.width / img().naturalWidth, a.height / img().naturalHeight);
}

function sigdir(akici = true) {
  const a = alan().getBoundingClientRect();
  g.s = sigdirOlcek();
  g.tx = (a.width - img().naturalWidth * g.s) / 2;
  g.ty = (a.height - img().naturalHeight * g.s) / 2;
  uygula(akici);
}

function yakinlas(kat, ex, ey) {
  const a = alan().getBoundingClientRect();
  if (ex === undefined) { ex = a.width / 2; ey = a.height / 2; }
  const yeni = Math.min(Math.max(g.s * kat, sigdirOlcek() * 0.5), 6);
  g.tx = ex - (ex - g.tx) * (yeni / g.s);
  g.ty = ey - (ey - g.ty) * (yeni / g.s);
  g.s = yeni;
  uygula(false);
}

function odaklan(y) {
  // Kutunun ~8 katı bir alan (en az 360 px fotoğraf) görünecek kadar yakınlaş, kutuyu ortala
  const a = alan().getBoundingClientRect();
  const [x0, y0, x1, y1] = y.kutu;
  const bolge = Math.max(8 * Math.max(x1 - x0, y1 - y0), 360);
  g.s = Math.min(Math.max(Math.min(a.width, a.height) / bolge, sigdirOlcek()), 4);
  g.tx = a.width / 2 - ((x0 + x1) / 2) * g.s;
  g.ty = a.height / 2 - ((y0 + y1) / 2) * g.s;
  uygula(true);
}

function fotoNoktasi(e) {
  const a = alan().getBoundingClientRect();
  return [(e.clientX - a.left - g.tx) / g.s, (e.clientY - a.top - g.ty) / g.s];
}

function yerBul(x, y) {
  const pay = 4 / g.s;
  return veri.yerler.find((t) => x >= t.kutu[0] - pay && x <= t.kutu[2] + pay
                              && y >= t.kutu[1] - pay && y <= t.kutu[3] + pay);
}

(function surukleKur() {
  let bas = null;
  const parmaklar = new Map();     // pointerId → {x, y} (dokunmatik: iki parmakla yakınlaştırma)
  let iki = null;                  // iki parmağın önceki orta noktası ve aralığı
  let parmakOldu = false;          // iki parmak kullanıldıysa parmaklar kalkınca "tıklama" sayılmaz
  const ikiParmak = () => {
    const [a, b] = [...parmaklar.values()];
    const r = alan().getBoundingClientRect();
    return { mx: (a.x + b.x) / 2 - r.left, my: (a.y + b.y) / 2 - r.top, d: Math.hypot(a.x - b.x, a.y - b.y) };
  };
  alan().addEventListener("wheel", (e) => {
    e.preventDefault();
    const a = alan().getBoundingClientRect();
    yakinlas(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX - a.left, e.clientY - a.top);
  }, { passive: false });
  alan().addEventListener("pointerdown", (e) => {
    if (e.button !== 0 || e.target.closest(".kutucuk")) return;
    parmaklar.set(e.pointerId, { x: e.clientX, y: e.clientY });
    alan().setPointerCapture(e.pointerId);
    if (parmaklar.size === 2) {      // ikinci parmak: sürükleme biter, yakınlaştırma başlar
      bas = null; parmakOldu = true; iki = ikiParmak();
      return;
    }
    if (parmaklar.size === 1) parmakOldu = false;
    bas = { x: e.clientX, y: e.clientY, tx: g.tx, ty: g.ty, kaydi: false };
  });
  alan().addEventListener("pointermove", (e) => {
    if (parmaklar.has(e.pointerId)) parmaklar.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (parmaklar.size === 2 && iki) {
      const simdi = ikiParmak();
      Object.assign(g, Akis.parmakDonusumu(g, iki, simdi, sigdirOlcek() * 0.5, 6));
      iki = simdi;
      uygula(false);
      return;
    }
    if (bas) {
      const dx = e.clientX - bas.x, dy = e.clientY - bas.y;
      if (Math.hypot(dx, dy) > 4) bas.kaydi = true;
      if (bas.kaydi) {
        alan().classList.add("surukle");
        g.tx = bas.tx + dx; g.ty = bas.ty + dy;
        uygula(false);
      }
      return;
    }
    if (!veri || e.target.closest(".kutucuk")) return;
    const y = yerBul(...fotoNoktasi(e));
    alan().classList.toggle("uzerinde", !!y);
    parlat(y ? y.id : null);
  });
  const birak = (e) => {
    parmaklar.delete(e.pointerId);
    if (parmaklar.size < 2) iki = null;
    if (!bas) return;
    const tik = !bas.kaydi && !parmakOldu && e.type === "pointerup";
    bas = null;
    alan().classList.remove("surukle");
    if (tik && veri) fotoTiklandi(e);
  };
  alan().addEventListener("pointerup", birak);
  alan().addEventListener("pointercancel", birak);
  $("yakinlas").onclick = () => yakinlas(1.4);
  $("uzaklas").onclick = () => yakinlas(1 / 1.4);
  $("sigdir").onclick = () => sigdir();
  window.addEventListener("resize", () => veri && sigdir(false));
})();

// --- İşaretler ve okunan sayılar listesi -------------------------------------------------------------

function sinif(y) {
  const c = ["isaret"];
  if (y.kapi) c.push("soru", "kapi", ...(y.cevap ? ["cevaplandi"] : []));
  else if (y.eklenen) c.push("eklenen");
  else if (y.deger === null) c.push("silindi");
  else if (!y.emin) c.push("soru", ...(y.cevap ? ["cevaplandi"] : []));
  else if (y.tur === "yukseklik") c.push("yukseklik");
  else c.push("okundu");
  if (asama === 1 && sira >= 0 && sorular[sira] && sorular[sira].id === y.id) c.push("etkin");
  return c.join(" ");
}

function ciz() {
  const kap = $("isaretler");
  kap.innerHTML = "";
  for (const y of veri.yerler) {
    const [x0, y0, x1, y1] = y.kutu;
    const d = document.createElement("div");
    d.className = sinif(y);
    d.dataset.id = y.id;
    Object.assign(d.style, { left: x0 + "px", top: y0 + "px", width: (x1 - x0) + "px", height: (y1 - y0) + "px" });
    kap.appendChild(d);
  }
  const liste = $("okunanlar");
  liste.innerHTML = "";
  for (const y of veri.yerler.filter(Akis.duzenlenebilir)) {
    const b = document.createElement("button");
    b.textContent = y.deger === null ? (y.ilk ?? "—") : y.deger;
    b.className = y.eklenen ? "eklenen" : y.deger === null ? "silindi" : y.tur === "yukseklik" ? "yukseklik" : "";
    b.title = y.tur === "yukseklik" ? "yükseklik notu" : "";
    b.onmouseenter = () => parlat(y.id);
    b.onmouseleave = () => parlat(null);
    b.onclick = () => duzenleAc(y);
    b.disabled = bitti;
    liste.appendChild(b);
  }
  $("sayac").textContent = Akis.sayac(sorular);
  etiketCiz();
  duvarCiz();
}

// (c) Okunan değer etiketleri: değeri bilinen yerler (okundu, cevaplanmış, eklenen); üst üste binmez, sığmayan
// gizlenir (yakınlaştırınca görünür). Boyut ekran pikseli: 13 px kalın yazı ≈ 8 px/karakter + 10 px pay.
function etiketCiz() {
  const kap = $("etiketler");
  kap.innerHTML = "";
  etiketOlcek = g.s;
  if (!etiketGoster || !veri) return;
  const yerler = veri.yerler.filter((y) => Akis.duzenlenebilir(y) && y.deger !== null && y.deger !== undefined);
  const boyut = (m) => ({ w: 8 * String(m).length + 10, h: 20 });
  const konum = Akis.etiketYerlestir(yerler.map((y) => ({ id: y.id, kutu: y.kutu, metin: y.deger })), boyut, g.s);
  for (const y of yerler) {
    const k = konum[y.id];
    if (!k) continue;
    const { w, h } = boyut(y.deger);
    const d = document.createElement("div");
    d.className = "etiket" + (y.eklenen ? " eklenen" : y.tur === "yukseklik" ? " yukseklik" : "");
    d.textContent = y.deger;
    Object.assign(d.style, { left: k.x + "px", top: k.y + "px", width: w / g.s + "px", height: h / g.s + "px" });
    kap.appendChild(d);
  }
}

function anahtarAyarla(dugme, acik) {
  $(dugme).setAttribute("aria-pressed", acik ? "true" : "false");
}
function soldurAyarla(acik) {
  soldur = acik;
  $("sahne").classList.toggle("soldur", acik);
  anahtarAyarla("soldur-dugme", acik);
}
function etiketAyarla(acik) {
  etiketGoster = acik;
  anahtarAyarla("etiket-dugme", acik);
  etiketCiz();
}
// Aşamaya göre varsayılan: 2'de soldur, 3'te değerler (kullanıcı düğmeyle değiştirebilir)
function gorunumVarsayilani() {
  soldurAyarla(asama === 2);
  etiketAyarla(asama === 3);
  $("soldur-dugme").hidden = asama !== 2;
}
$("soldur-dugme").onclick = () => soldurAyarla(!soldur);
$("etiket-dugme").onclick = () => etiketAyarla(!etiketGoster);

// Bağlı duvar (01–02): şu anki soru ya da açık düzeltme kutusunun yeri
function duvarCiz(id) {
  const svg = $("duvar-katmani");
  svg.setAttribute("width", img().naturalWidth);
  svg.setAttribute("height", img().naturalHeight);
  svg.innerHTML = "";
  const hedef = id ? veri.yerler.find((t) => t.id === id)
    : (kutucuk && kutucuk.yer) || (sira >= 0 ? sorular[sira] : null);
  if (!hedef || !hedef.duvar) return;
  const [[x1, y1], [x2, y2]] = hedef.duvar;
  const l = document.createElementNS("http://www.w3.org/2000/svg", "line");
  Object.entries({ x1, y1, x2, y2 }).forEach(([k, v]) => l.setAttribute(k, v));
  svg.appendChild(l);
}

async function yanlisDuvar(yer) {
  if (mesgul || !yer) return;
  const sure = sureAl();
  mesgul = true;
  let r;
  try { r = await olayGonder({ yer: yer.id, tur: "baglama_yanlis", sure_ms: sure.ms, eski: yer.deger, yeni: null }); }
  finally { mesgul = false; }
  if (r.durum === 200) durum("Kaydedildi: bu sayının duvarı yanlış. (Bu sürümde planı değiştirmez.)");
  else if (r.durum === 409) { sure.geriAl(); durum("Bu sayının duvarı zaten 'yanlış' işaretlenmişti."); }
  else { sure.geriAl(); durum("Kaydedilemedi: " + (r.hata || r.durum), true); }
}

function parlat(id) {
  for (const d of document.querySelectorAll(".isaret.parla")) d.classList.remove("parla");
  if (id) document.querySelector(`.isaret[data-id="${id}"]`)?.classList.add("parla");
}

// --- Sorular -----------------------------------------------------------------------------------------

function sonrakiSoru() {
  // Seçili soru cevaplıysa ilk cevapsız soruya geç (sırasız atlamada önceki sorular unutulmaz)
  if (sira < 0 || !sorular[sira] || sorular[sira].cevap) sira = Akis.siradaki(sorular);
  ciz();
  paneliGoster();
  if (asama !== 1 || sira < 0 || bitti) return;
  const y = sorular[sira];
  $("adaylar").innerHTML = "";
  $("soru-baslik").textContent = y.kapi ? "Burada kapı var mı?" : "Burada hangi sayı yazıyor?";
  $("yaz-form").hidden = !!y.kapi;
  $("sayi-yok").hidden = !!y.kapi;
  $("kapi-notu").hidden = !y.kapi;
  $("yanlis-duvar").hidden = !y.duvar;
  const secenekler = y.kapi ? [["Evet, kapı", "kapi_cevabi", "evet"], ["Hayır", "kapi_cevabi", "hayir"]]
    : y.adaylar.map((a, i) => [a, i === 0 ? "onay" : "aday_secimi", a]);
  for (const [metin, tur, deger] of secenekler) {
    const b = document.createElement("button");
    b.textContent = metin;
    b.onclick = () => cevapla(tur, deger);
    $("adaylar").appendChild(b);
  }
  $("yaz").value = "";
  $("yaz-uyari").textContent = "";
  kesitCiz(y);
  odaklan(y);
}

// Aşama çubuğu ve panel: 1. aşamada soru (sorular bitince "Devam" düğmesi; ortada görünmez), 2. eksik sayılar,
// 3. son kontrol. "Bitti"den sonra hepsi gizli.
function paneliGoster() {
  for (const li of document.querySelectorAll("#asamalar li")) {
    const a = Number(li.dataset.a);
    li.classList.toggle("gecti", bitti || a < asama);
    if (!bitti && a === asama) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
  }
  $("soru").hidden = bitti || asama !== 1 || sira < 0;
  $("asama1-son").hidden = bitti || asama !== 1 || sira >= 0;
  $("asama2").hidden = bitti || asama !== 2;
  const ipucu = ROL === "isinma" ? ISINMA_IPUCU[KROKI] : null;
  $("isinma-ipucu").hidden = !ipucu;
  $("isinma-ipucu").textContent = ipucu || "";
  $("asama3").hidden = bitti || asama !== 3;
  $("bitir").disabled = !Akis.bitirilebilir(asama, $("hazir-onay").checked);
  if (asama === 3 && !bitti) $("okunan-kutu").open = true;
}

async function asamaGec(yeni) {
  const cevapsiz = sorular.filter((q) => !q.cevap).length;
  if (mesgul || bitti || !Akis.gecisGecerli(asama, yeni, cevapsiz)) return;
  kutucukKapat();
  ekleModuKapat();
  const sure = sureAl();   // bırakılan aşamanın son süresi bu olaya (süre toplamı korunur)
  mesgul = true;
  let r;
  try { r = await olayGonder({ yer: "asama", tur: "asama", sure_ms: sure.ms, eski: asama, yeni }); }
  finally { mesgul = false; }
  if (r.durum !== 200) { sure.geriAl(); durum("Kaydedilemedi: " + (r.hata || r.durum), true); return; }
  asama = yeni;
  $("hazir-onay").checked = false;      // son kontrole her girişte onay yeniden verilir
  gorunumVarsayilani();
  durum("");
  sigdir();
  sonrakiSoru();
  window.scrollTo({ top: 0 });
}

$("ilerle-2").onclick = () => asamaGec(2);
$("ilerle-3").onclick = () => asamaGec(3);
$("geri-2").onclick = () => asamaGec(2);
$("hazir-onay").onchange = () => paneliGoster();

function ekleModuAc() {
  if (bitti) return;
  kutucukKapat();
  ekleModu = true;
  alan().classList.add("ekle-modu");
  $("ekle-ipucu").hidden = false;
}
function ekleModuKapat() {
  ekleModu = false;
  alan().classList.remove("ekle-modu");
  $("ekle-ipucu").hidden = true;
}
$("ekle-dugme").onclick = () => { ekleModuAc(); if (matchMedia("(max-width: 900px)").matches) alan().scrollIntoView({ behavior: "smooth" }); };
$("ekle-vazgec").onclick = () => ekleModuKapat();

function kesitCiz(y) {
  // Kutunun 3 katı (en az 192 px) kesit, yazı yönüne döndürülmüş; hedef kutu siyah çerçeveli
  const [x0, y0, x1, y1] = y.kutu;
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  const sw = Math.max(3 * (x1 - x0), 192), sh = Math.max(3 * (y1 - y0), 192);
  const dik = y.yon === 90 || y.yon === 270;
  const cw = dik ? sh : sw, ch = dik ? sw : sh;
  const k = Math.min(320 / cw, 240 / ch, 3);
  const c = $("kesit");
  c.width = Math.round(cw * k); c.height = Math.round(ch * k);
  const ctx = c.getContext("2d");
  ctx.save();
  ctx.translate(c.width / 2, c.height / 2);
  ctx.rotate(y.yon * Math.PI / 180);
  ctx.scale(k, k);
  ctx.drawImage(img(), cx - sw / 2, cy - sh / 2, sw, sh, -sw / 2, -sh / 2, sw, sh);
  ctx.strokeStyle = "#111";   // siyah: mavi mürekkeple karışmaz
  ctx.lineWidth = 3 / k;
  ctx.strokeRect(x0 - cx - 3, y0 - cy - 3, x1 - x0 + 6, y1 - y0 + 6);
  ctx.restore();
}

async function cevapla(tur, yeni) {
  if (mesgul || sira < 0) return;
  const y = sorular[sira];
  const sure = sureAl();
  mesgul = true;
  for (const b of document.querySelectorAll("#soru button")) b.disabled = true;
  let r;
  try {
    r = await olayGonder({ yer: y.id, tur, sure_ms: sure.ms, eski: y.deger, yeni });
  } finally {
    mesgul = false;
    for (const b of document.querySelectorAll("#soru button")) b.disabled = false;
  }
  if (r.durum === 200 || r.durum === 409) {   // 409: bu soru daha önce cevaplanmış
    if (r.durum === 409) sure.geriAl();
    y.cevap = tur;
    if (y.ilk === undefined) y.ilk = y.deger;
    if (r.durum === 200 && !y.kapi) y.deger = yeni;
    durum(r.durum === 409 ? "Bu soru daha önce cevaplanmıştı, sıradakine geçildi." : "");
    sonrakiSoru();
  } else {
    sure.geriAl();
    $("yaz-uyari").textContent = "Kaydedilemedi: " + (r.hata || r.durum);
  }
}

$("yaz-form").onsubmit = (e) => {
  e.preventDefault();
  const v = $("yaz").value.trim();
  if (!DEGER.test(v)) { $("yaz-uyari").textContent = BICIM_UYARI; return; }
  cevapla("yazma", v);
};
$("sayi-yok").onclick = () => cevapla("sayi_yok", null);

// --- Fotoğrafa tıklama: emin yeri düzelt ya da eksik sayı ekle ----------------------------------------

function fotoTiklandi(e) {
  if (mesgul || bitti) return;               // cevap kaydedilirken başka soruya geçilmez
  const [x, y] = fotoNoktasi(e);
  if (ekleModu) { ekleModuKapat(); return eklemeAc(x, y); }
  const yer = yerBul(x, y);
  if (!yer) return eklemeAc(x, y);
  if (Akis.duzenlenebilir(yer)) return duzenleAc(yer);   // emin, eklenen ya da cevaplanmış: düzelt
  const i = sorular.indexOf(yer);   // cevapsız bir soruya tıklandı: o soruya geç (yalnız 1. aşamada var)
  if (i >= 0 && asama === 1) { sira = i; sonrakiSoru(); }
}

function karakterBoyu() {
  const h = veri.yerler.map((t) => Math.min(t.kutu[2] - t.kutu[0], t.kutu[3] - t.kutu[1])).sort((a, b) => a - b);
  return h.length ? h[Math.floor(h.length / 2)] : 40;
}

function kutucukAc(bilgi, baslik, deger, yokDugmesi) {
  kutucuk = { ...bilgi };
  $("kutucuk-baslik").textContent = baslik;
  $("kutucuk-deger").value = deger ?? "";
  $("kutucuk-uyari").textContent = "";
  $("kutucuk-yok").hidden = !yokDugmesi;
  $("kutucuk-duvar").hidden = !(bilgi.yer && bilgi.yer.duvar);
  $("kutucuk").hidden = false;
  kutucukYerlestir();
  duvarCiz();
  $("kutucuk-deger").focus();
  $("kutucuk-deger").select();
}

function kutucukKapat() {
  kutucuk = null;
  $("kutucuk").hidden = true;
  if (veri) duvarCiz();
}

function kutucukYerlestir() {
  if (!kutucuk) return;
  const [x, y] = kutucuk.nokta;
  const a = alan().getBoundingClientRect();
  const k = $("kutucuk");
  const sx = Math.min(Math.max(g.tx + x * g.s + 12, 8), a.width - k.offsetWidth - 8);
  const sy = Math.min(Math.max(g.ty + y * g.s + 12, 8), a.height - k.offsetHeight - 8);
  k.style.left = sx + "px";
  k.style.top = sy + "px";
}

function duzenleAc(yer) {
  if (bitti) return;
  kutucukAc({ tur: "emin_duzeltme", yer, nokta: [yer.kutu[2], yer.kutu[3]] },
            yer.tur === "yukseklik" ? "Yükseklik notunu düzelt" : "Okunan sayıyı düzelt",
            yer.deger, true);
  parlat(yer.id);
}

function eklemeAc(x, y) {
  kutucukAc({ tur: "ekleme", nokta: [x, y] }, "Bu noktaya sayı ekle", "", false);
}

async function kutucukKaydet(yeni) {
  if (mesgul || bitti || !kutucuk) return;
  if (yeni !== null && !DEGER.test(yeni)) { $("kutucuk-uyari").textContent = BICIM_UYARI; return; }
  if (kutucuk.tur === "emin_duzeltme" && !Akis.degisti(kutucuk.yer.deger, yeni)) {
    kutucukKapat(); ciz(); return;   // değişiklik yok: olay değil (düzeltme sayısını şişirmez)
  }
  const sure = sureAl();
  mesgul = true;
  let r;
  try {
    if (kutucuk.tur === "ekleme") {
      const h = karakterBoyu(), [x, y] = kutucuk.nokta;
      const kutu = [x - h / 2, y - h / 2, x + h / 2, y + h / 2].map((v) => Math.round(v * 10) / 10);
      const id = "e" + Date.now();
      r = await olayGonder({ yer: id, tur: "ekleme", sure_ms: sure.ms, eski: null, yeni, kutu });
      if (r.durum === 200) veri.yerler.push({ id, kutu, yon: 0, deger: yeni, adaylar: [yeni], emin: true,
                                              eklenen: true, tur: "olcu" });
    } else {
      const yer = kutucuk.yer;
      r = await olayGonder({ yer: yer.id, tur: "emin_duzeltme", sure_ms: sure.ms, eski: yer.deger, yeni });
      if (r.durum === 200) { if (yer.ilk === undefined) yer.ilk = yer.deger; yer.deger = yeni; }
    }
  } finally {
    mesgul = false;
  }
  if (r.durum === 200) { kutucukKapat(); ciz(); }
  else { sure.geriAl(); $("kutucuk-uyari").textContent = "Kaydedilemedi: " + (r.hata || r.durum); }
}

$("kutucuk").onsubmit = (e) => { e.preventDefault(); kutucukKaydet($("kutucuk-deger").value.trim()); };
$("kutucuk-yok").onclick = () => kutucukKaydet(null);
$("kutucuk-duvar").onclick = () => kutucuk && yanlisDuvar(kutucuk.yer);
$("yanlis-duvar").onclick = () => sira >= 0 && yanlisDuvar(sorular[sira]);
$("kutucuk-vazgec").onclick = () => { kutucukKapat(); parlat(null); };
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (kutucuk) kutucukKapat();
  if (ekleModu) ekleModuKapat();
});

// --- Ara ver ve Bitti ------------------------------------------------------------------------------

let araBaslangic = null;

$("ara-ver").onclick = () => {
  if (!saat || araBaslangic !== null) return;
  araBaslangic = performance.now();
  saat.dur(araBaslangic);
  $("ara-ekrani").hidden = false;
  $("devam").focus();
};

$("devam").onclick = async () => {
  if (araBaslangic === null) return;
  const simdi = performance.now();
  const ms = Math.round(simdi - araBaslangic);
  saat.devam(simdi);
  araBaslangic = null;
  $("ara-ekrani").hidden = true;
  try { await post("/api/ara", { ms }); }
  catch (e) { durum("Ara süresi kaydedilemedi: " + e.message, true); }
};

$("bitir").onclick = async () => {
  if (mesgul || !veri || !Akis.bitirilebilir(asama, $("hazir-onay").checked)) return;
  kutucukKapat();
  ekleModuKapat();
  mesgul = true;
  try {
    durum(veri.plan_kurulabilir ? "Plan kuruluyor…" : "");
    const kalan = sureAl();   // son olaydan "Bitti"ye: son kontrol de etkin süredir
    let r;
    try { r = await post("/api/bitti", { son_sayilar: Akis.sonSayilar(veri.yerler), kalan_ms: kalan.ms,
                                         hazir_onayi: true }); }
    catch (e) { kalan.geriAl(); throw e; }
    bitti = true;
    ciz();
    paneliGoster();
    durum("");
    $("bitti-sonuc").hidden = false;
    $("plan-mesaji").textContent = r.plan_mesaji || "Plan düzeltmelerinizle yeniden kuruldu.";
    $("kapanma-listesi").innerHTML = "";
    for (const m of r.kapanma_metni || []) {
      const li = document.createElement("li");
      li.textContent = m;
      $("kapanma-listesi").appendChild(li);
    }
    $("baglanamayan").textContent = ((r.baglanamayan || []).length
      ? `Eklediğiniz ${r.baglanamayan.length} sayı kaydedildi ama plana bağlanamadı. ` : "")
      + (r.yedek_hatasi ? `Yedek klasörüne yazılamadı (${r.yedek_hatasi}); kayıtlar kayitlar/ içinde.` : "");
    $("indirme").innerHTML = "";
    if (r.indir) {
      $("plan-onizleme").src = r.indir.png + "?t=" + Date.now();
      $("plan-onizleme").hidden = false;
      for (const [ad, url] of [["DWG indir", r.indir.dwg], ["DXF indir", r.indir.dxf]]) {
        if (!url) continue;
        const a = document.createElement("a");
        a.href = url; a.textContent = ad; a.download = "";
        $("indirme").appendChild(a);
      }
    }
    $("ara-ver").hidden = true;
    $("sonraki-kroki").focus();
  } catch (e) {
    durum("Bitirilemedi: " + e.message, true);
  } finally {
    mesgul = false;
  }
};

$("sonraki-kroki").onclick = () => location.reload();

// --- Başlat ------------------------------------------------------------------------------------------

(KISI ? oturumBaslat() : girisGoster()).catch((e) => { $("calisma").hidden = false; durum(e.message, true); });
