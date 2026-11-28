// Düzeltme ekranı (Görev 3): kişi seçimi → oturumdaki ilk bitmemiş ve hazır kroki → ilk soru → olay kaydı.
// Adres: /  ya da  /?kisi=mimar . Okuma kaynağı (A/B) ekrana gelmez; sunucu kayda kendisi ekler.

const $ = (id) => document.getElementById(id);
const p = new URLSearchParams(location.search);
let KISI = p.get("kisi");
let KROKI = null;
let veri = null;
let soru = null;
let soruBaslangic = 0;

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

// --- Kişi seçimi -------------------------------------------------------------------------------------

async function girisGoster() {
  $("giris").hidden = false;
  $("calisma").hidden = true;
  $("baslik-bilgi").textContent = "";
  const kap = $("kisiler");
  kap.innerHTML = "";
  for (const ad of await json("/api/kisiler")) {
    const b = document.createElement("button");
    b.textContent = ad;
    b.onclick = () => { location.search = "?kisi=" + encodeURIComponent(ad); };
    kap.appendChild(b);
  }
}

// --- Oturum: sıradaki kroki --------------------------------------------------------------------------

async function oturumBaslat() {
  $("giris").hidden = true;
  $("calisma").hidden = false;
  let liste;
  try { liste = await json(`/api/oturum/${encodeURIComponent(KISI)}`); }
  catch (e) { durum(e.message, true); return; }
  const atlanan = liste.filter((k) => !k.bitti && !k.hazir).map((k) => k.kod);
  const sira = liste.findIndex((k) => !k.bitti && k.hazir);
  if (sira < 0) {
    durum(atlanan.length ? `Hazır kroki kalmadı (henüz hazır değil: ${atlanan.join(", ")}).`
                         : "Bütün krokiler bitti. Teşekkürler!");
    return;
  }
  KROKI = liste[sira].kod;
  $("baslik-bilgi").textContent = `${KISI} · Kroki ${sira + 1}/${liste.length}`;
  const atlananOnce = liste.slice(0, sira).filter((k) => !k.hazir && !k.bitti).map((k) => k.kod);
  await krokiAc(atlananOnce.length ? `Kroki ${atlananOnce.join(", ")} henüz hazır değil, atlandı. ` : "");
}

// --- Kroki ve soru -----------------------------------------------------------------------------------

function isaretleriCiz() {
  const img = $("foto");
  const W = img.naturalWidth, H = img.naturalHeight;
  const kap = $("isaretler");
  kap.innerHTML = "";
  for (const y of veri.yerler) {
    const [x0, y0, x1, y1] = y.kutu;
    const d = document.createElement("div");
    d.className = "isaret " + (y.emin ? "emin" : "soru") + (soru && y.id === soru.id ? " etkin" : "");
    d.style.left = (100 * x0 / W) + "%";
    d.style.top = (100 * y0 / H) + "%";
    d.style.width = (100 * (x1 - x0) / W) + "%";
    d.style.height = (100 * (y1 - y0) / H) + "%";
    kap.appendChild(d);
  }
}

function sorular() {
  // Fotoğrafta yukarıdan aşağı, soldan sağa
  return veri.yerler.filter((y) => !y.emin)
    .sort((a, b) => (a.kutu[1] - b.kutu[1]) || (a.kutu[0] - b.kutu[0]));
}

function soruGoster(y, onEk) {
  soru = y;
  $("adaylar").innerHTML = "";
  y.adaylar.forEach((a, i) => {
    const b = document.createElement("button");
    b.textContent = a;
    b.onclick = () => cevapla(i === 0 ? "onay" : "aday_secimi", a);
    $("adaylar").appendChild(b);
  });
  $("yaz").value = "";
  $("soru").hidden = false;
  durum(`${onEk}${sorular().length} soru. İlk soru:`);
  isaretleriCiz();
  soruBaslangic = performance.now();
}

async function cevapla(tur, yeni) {
  const sure_ms = Math.round(performance.now() - soruBaslangic);
  for (const b of document.querySelectorAll("#soru button")) b.disabled = true;
  const olay = { kisi: KISI, kroki: KROKI, yer: soru.id, tur, sure_ms, eski: soru.deger, yeni };
  const r = await fetch("/api/olay", { method: "POST", headers: { "Content-Type": "application/json" },
                                       body: JSON.stringify(olay) });
  if (r.ok) {
    $("soru").hidden = true;
    durum("Kaydedildi. (Bu sürümde yalnız ilk soru soruluyor.)");
  } else {
    const j = await r.json().catch(() => ({}));
    durum("Kaydedilemedi: " + (j.hata || r.status), true);
    for (const b of document.querySelectorAll("#soru button")) b.disabled = false;
  }
}

$("yaz-form").onsubmit = (e) => {
  e.preventDefault();
  const v = $("yaz").value.trim();
  if (v) cevapla("yazma", v);
};
$("sayi-yok").onclick = () => cevapla("sayi_yok", null);

async function krokiAc(onEk) {
  try { veri = await json(`/api/kroki/${encodeURIComponent(KROKI)}?kisi=${encodeURIComponent(KISI)}`); }
  catch (e) { durum(e.message, true); return; }
  const img = $("foto");
  img.onerror = async () => {
    const h = await fetch(`/foto/${encodeURIComponent(KROKI)}`).then((x) => x.json()).catch(() => ({}));
    durum(h.hata || "Fotoğraf açılamadı.", true);
  };
  img.onload = () => {
    const ilk = sorular()[0];
    if (ilk) soruGoster(ilk, onEk); else { isaretleriCiz(); durum(onEk + "Bu krokide soru yok."); }
  };
  img.src = `/foto/${encodeURIComponent(KROKI)}`;
}

(KISI ? oturumBaslat() : girisGoster()).catch((e) => { $("calisma").hidden = false; durum(e.message, true); });
