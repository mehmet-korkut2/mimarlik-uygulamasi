// Düzeltme ekranı, en küçük hali (Görev 2): tek kroki, ilk soru, olay kaydı.
// Adres: /?kroki=04&kaynak=A&kisi=deneme  (kaynak Görev 3'te ayardan gelecek, adresten kalkacak)

const p = new URLSearchParams(location.search);
const KROKI = p.get("kroki") || "04";
const KAYNAK = p.get("kaynak") || "A";
const KISI = p.get("kisi") || "deneme";

const $ = (id) => document.getElementById(id);
let veri = null;
let soru = null;
let soruBaslangic = 0;

function durum(metin, hata = false) {
  $("durum").textContent = metin;
  $("durum").className = hata ? "hata" : "";
}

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

function soruGoster(y) {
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
  durum(`Kroki ${KROKI}: ${sorular().length} soru. İlk soru:`);
  isaretleriCiz();
  soruBaslangic = performance.now();
}

async function cevapla(tur, yeni) {
  const sure_ms = Math.round(performance.now() - soruBaslangic);
  for (const b of document.querySelectorAll("#soru button")) b.disabled = true;
  const olay = { kisi: KISI, kroki: KROKI, kaynak: KAYNAK, rol: "pilot", yer: soru.id, tur,
                 sure_ms, eski: soru.deger, yeni };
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

async function baslat() {
  $("baslik-bilgi").textContent = `Kroki ${KROKI}`;
  const r = await fetch(`/api/kroki/${encodeURIComponent(KROKI)}?kaynak=${encodeURIComponent(KAYNAK)}`);
  const j = await r.json();
  if (!r.ok) { durum(j.hata || "Kroki açılamadı.", true); return; }
  veri = j;
  const img = $("foto");
  img.onerror = async () => {
    const h = await fetch(`/foto/${encodeURIComponent(KROKI)}`).then((x) => x.json()).catch(() => ({}));
    durum(h.hata || "Fotoğraf açılamadı.", true);
  };
  img.onload = () => {
    const ilk = sorular()[0];
    if (ilk) soruGoster(ilk); else { isaretleriCiz(); durum("Bu krokide soru yok."); }
  };
  img.src = `/foto/${encodeURIComponent(KROKI)}`;
}

baslat();
