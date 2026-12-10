"""A3: duvar segmentasyonu eğitimi ve sentetik ölçüm (.venv-deney, GTX 1650).

Karışık hassasiyet (`--amp`) bu kartta YAVAŞ (ölçüm 2026-12-08, unet16 toplu 8, 512: fp16 1,67 s/adım, fp32 0,69;
GTX 1650'de tensör çekirdeği yok): varsayılan fp32.

Hedef: maske == 1 (duvar); kapı, pencere, kolon ve arka plan = 0. Kayıp: BCE + Dice. Eğitim 512 × 512 rastgele
kesitle (kayıtlı görüntü uzun kenarı 1024); doğrulama ve test bütün görüntüde (32'nin katına beyaz dolgu).
Ölçütler piksel düzeyinde, kümenin bütün pikselleri üstünden toplanır (mikro): IoU, Dice, kesinlik, duyarlılık;
eşik 0,5 (önceden sabit, ayarlanmaz). Ayrıca görüntü başına IoU ortalaması.

Checkpoint ve günlük: `dataset/modeller/<ad>/` (git dışı): `son.pt`, `en_iyi.pt` (doğrulama IoU), `gunluk.jsonl`.

    PYTHONIOENCODING=utf-8 .venv-deney/Scripts/python -m deneyler.asama1_seg.egit egit unet24 \
        --veri dataset/sentetik_v3_10k --sure-dk 120
    ... -m deneyler.asama1_seg.egit olc unet24 --veri dataset/sentetik_v3_10k --kume test
"""

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

from deneyler.asama1_seg import veri_seti
from deneyler.asama1_seg.model import model_kur, parametre_sayisi

REPO = Path(__file__).resolve().parents[2]
MODELLER = REPO / "dataset" / "modeller"
SONUCLAR = Path(__file__).resolve().parent / "sonuclar"
ESIK = 0.5


def _rgb01(g_bgr):
    return torch.from_numpy(cv2.cvtColor(g_bgr, cv2.COLOR_BGR2RGB)).permute(2, 0, 1).float() / 255


class Kesitler(Dataset):
    """Eğitim: rastgele 512 kesit, yatay/dikey çevirme, 90° döndürme, hafif parlaklık/kontrast."""

    def __init__(self, d, ids, boy=512, tohum=0, cikis=1):
        self.d, self.ids, self.boy, self.tohum, self.cikis = Path(d), ids, boy, tohum, cikis

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        rng = np.random.default_rng()
        g = cv2.imread(str(self.d / "images" / f"{self.ids[i]}.jpg"), cv2.IMREAD_COLOR)
        m = cv2.imread(str(self.d / "masks" / f"{self.ids[i]}.png"), cv2.IMREAD_UNCHANGED)
        H, W = m.shape
        b = self.boy
        if H < b or W < b:
            py, px = max(0, b - H), max(0, b - W)
            g = cv2.copyMakeBorder(g, 0, py, 0, px, cv2.BORDER_REFLECT)
            m = cv2.copyMakeBorder(m, 0, py, 0, px, cv2.BORDER_CONSTANT, value=0)
            H, W = m.shape
        # duvar içeren kesitleri yeğle (%70)
        for _ in range(5):
            y, x = int(rng.integers(0, H - b + 1)), int(rng.integers(0, W - b + 1))
            if (m[y:y + b, x:x + b] == 1).any() or rng.random() > 0.7:
                break
        g, m = g[y:y + b, x:x + b], m[y:y + b, x:x + b]
        if rng.random() < 0.5:
            g, m = g[:, ::-1], m[:, ::-1]
        if rng.random() < 0.5:
            g, m = g[::-1], m[::-1]
        k = int(rng.integers(4))
        g, m = np.rot90(g, k), np.rot90(m, k)
        g = np.ascontiguousarray(g)
        if rng.random() < 0.5:
            g = np.clip(g.astype(np.float32) * rng.uniform(0.85, 1.15) + rng.uniform(-20, 20), 0, 255).astype(np.uint8)
        return _rgb01(g), torch.from_numpy(hedef(np.ascontiguousarray(m), self.cikis))


def hedef(m: np.ndarray, cikis: int = 1) -> np.ndarray:
    """Sınıf maskesi → hedef kanallar (float32, C × H × W): 0 duvar (== 1), 1 ölçü (== 5; yalnız cikis 2)."""
    ks = [m == 1] + ([m == 5] if cikis == 2 else [])
    return np.stack(ks).astype(np.float32)


def lr_sure(lr, oran, isinma=0.03, en_az=0.01):
    """Geçen sürenin toplam süreye oranı → öğrenme oranı. (unet24 ilk eğitiminde adım tahminli OneCycle, ilk 50
    adımın yavaşlığı yüzünden ~%82'de sıfıra inmişti; süreye bağlamak bunu önler.)"""
    oran = min(max(oran, 0.0), 1.0)
    if oran < isinma:
        return lr * max(oran / isinma, 0.05)
    k = (oran - isinma) / (1 - isinma)
    return lr * (en_az + (1 - en_az) * 0.5 * (1 + np.cos(np.pi * k)))


def kayip(logit, hedef):
    bce = F.binary_cross_entropy_with_logits(logit, hedef)
    p = torch.sigmoid(logit)
    kes = (p * hedef).sum((1, 2, 3))
    dice = 1 - (2 * kes + 1) / (p.sum((1, 2, 3)) + hedef.sum((1, 2, 3)) + 1)
    return bce + dice.mean()


OLCU_AGIRLIK = 0.5


def kayip_cok(logit, hedef_, agirlik=(1.0, OLCU_AGIRLIK)):
    """Kanal başına BCE + Dice, ağırlıklı toplam (kanal 0 duvar; v4 ile aynı kayıp)."""
    return sum(w * kayip(logit[:, c:c + 1], hedef_[:, c:c + 1]) for c, w in zip(range(logit.shape[1]), agirlik))


@torch.no_grad()
def tahmin(model, g_bgr, cihaz="cuda", amp=False, kanal=0):
    """BGR görüntü → kanal olasılığı (H × W, float32; kanal 0 duvar, 1 ölçü). 32'nin katına beyaz dolgu."""
    H, W = g_bgr.shape[:2]
    Hp, Wp = (H + 31) // 32 * 32, (W + 31) // 32 * 32
    g = cv2.copyMakeBorder(g_bgr, 0, Hp - H, 0, Wp - W, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    x = _rgb01(g)[None].to(cihaz)
    with torch.autocast("cuda", dtype=torch.float16, enabled=amp and cihaz == "cuda"):
        p = torch.sigmoid(model(x).float())
    return p[0, kanal, :H, :W].cpu().numpy()


def olc(model, d, ids, cihaz="cuda"):
    model.eval()
    tp = fp = fn = 0
    iou_g = []
    for kid in ids:
        o = veri_seti.oku(d, kid)
        y = o["maske"] == 1
        t = tahmin(model, o["goruntu"], cihaz) >= ESIK
        a, b, c = int((t & y).sum()), int((t & ~y).sum()), int((~t & y).sum())
        tp, fp, fn = tp + a, fp + b, fn + c
        iou_g.append(a / max(1, a + b + c))
    return {"ornek": len(ids), "iou": tp / max(1, tp + fp + fn), "dice": 2 * tp / max(1, 2 * tp + fp + fn),
            "kesinlik": tp / max(1, tp + fp), "duyarlilik": tp / max(1, tp + fn),
            "iou_goruntu_ort": float(np.mean(iou_g))}


def egit(ad, veri, sure_dk, toplu=4, lr=1e-3, dogrulama_n=300, adim_tur=1000, isci=4, amp=False, cikis=1):
    torch.backends.cudnn.benchmark = False   # Windows + GTX 1650: algoritma araması CPU yükünde takılıyor
    out = MODELLER / ad
    out.mkdir(parents=True, exist_ok=True)
    veri = Path(veri)
    eg, dg = veri_seti.kimlikler(veri, "egitim"), veri_seti.kimlikler(veri, "dogrulama")
    dg_alt = dg[:: max(1, len(dg) // dogrulama_n)][:dogrulama_n]
    model = model_kur(ad, cikis).cuda()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    olcek = torch.amp.GradScaler("cuda", enabled=amp)
    yukle = DataLoader(Kesitler(veri, eg, cikis=cikis), batch_size=toplu, shuffle=True, num_workers=isci, drop_last=True,
                       persistent_workers=True, pin_memory=True)
    t0 = time.time()
    adim, tur, en_iyi = 0, 0, -1.0
    gunluk = (out / "gunluk.jsonl").open("a", encoding="utf-8")
    bilgi = {"ad": ad, "parametre": parametre_sayisi(model), "egitim": len(eg), "dogrulama": len(dg),
             "dogrulama_alt": len(dg_alt), "toplu": toplu, "lr": lr, "amp": amp, "sure_dk": sure_dk, "veri": str(veri),
             "cikis": cikis, "olcu_agirlik": OLCU_AGIRLIK if cikis == 2 else None}
    gunluk.write(json.dumps({"basla": bilgi}) + "\n")
    print(bilgi, flush=True)
    bitti = False
    while not bitti:
        model.train()
        kayiplar = []
        for x, y in yukle:
            gecen = (time.time() - t0) / 60
            for g in opt.param_groups:                    # süreye bağlı: %3 ısınma, sonra kosinüs (doğrulama dahil)
                g["lr"] = lr_sure(lr, gecen / sure_dk)
            x, y = x.cuda(non_blocking=True), y.cuda(non_blocking=True)
            with torch.autocast("cuda", dtype=torch.float16, enabled=amp):
                L = kayip_cok(model(x).float(), y)
            opt.zero_grad(set_to_none=True)
            olcek.scale(L).backward()
            olcek.step(opt)
            olcek.update()
            kayiplar.append(float(L))
            adim += 1
            if adim % adim_tur == 0 or gecen >= sure_dk:
                bitti = gecen >= sure_dk
                break
        tur += 1
        s = olc(model, veri, dg_alt)
        kayit = {"tur": tur, "adim": adim, "dk": round((time.time() - t0) / 60, 1),
                 "kayip": round(float(np.mean(kayiplar)), 4), "lr": opt.param_groups[0]["lr"],
                 **{k: round(v, 4) for k, v in s.items()}}
        gunluk.write(json.dumps(kayit) + "\n")
        gunluk.flush()
        print(kayit, flush=True)
        torch.save({"model": model.state_dict(), "ad": ad, "kayit": kayit, "cikis": cikis}, out / "son.pt")
        if s["iou"] > en_iyi:
            en_iyi = s["iou"]
            torch.save({"model": model.state_dict(), "ad": ad, "kayit": kayit, "cikis": cikis}, out / "en_iyi.pt")
    gunluk.close()
    return out


def yukle_model(ad, hangi="en_iyi"):
    c = torch.load(MODELLER / ad / f"{hangi}.pt", map_location="cuda", weights_only=False)
    m = model_kur(c["ad"], c.get("cikis", 1))
    m.load_state_dict(c["model"])
    return m.cuda().eval(), c["kayit"]


def olc_kume(ad, veri, kume):
    m, kayit = yukle_model(ad)
    ids = veri_seti.kimlikler(Path(veri), kume)
    t0 = time.time()
    s = olc(m, Path(veri), ids)
    s.update({"model": ad, "veri": Path(veri).name, "kume": kume, "checkpoint_tur": kayit["tur"], "sure_s": round(time.time() - t0, 1)})
    SONUCLAR.mkdir(exist_ok=True)
    f = SONUCLAR / f"a3_{ad}.json"
    tum = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    tum[f"{Path(veri).name}:{kume}"] = s                 # model × veri × küme (eski kayıtlar: yalnız küme adı)
    f.write_text(json.dumps(tum, ensure_ascii=False, indent=1), encoding="utf-8")
    print(s)
    return s


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("is_", choices=["egit", "olc"])
    p.add_argument("ad")
    p.add_argument("--veri", default="dataset/sentetik_v3_10k")
    p.add_argument("--sure-dk", type=float, default=120)
    p.add_argument("--toplu", type=int, default=4)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--amp", action="store_true")
    p.add_argument("--kume", default="dogrulama")
    p.add_argument("--cikis", type=int, default=1, help="2: duvar + ölçü kanalı (maske sınıf 5)")
    a = p.parse_args()
    if a.is_ == "egit":
        egit(a.ad, a.veri, a.sure_dk, a.toplu, a.lr, amp=a.amp, cikis=a.cikis)
    else:
        olc_kume(a.ad, a.veri, a.kume)
