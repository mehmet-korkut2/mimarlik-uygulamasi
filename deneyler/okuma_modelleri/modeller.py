"""Yerel okuma modelleri (yalnız bu bilgisayarda; görsel hiçbir yere gönderilmez). Ağırlıklar Hugging Face'ten indirilir.

GLM-OCR (zai-org/GLM-OCR, ~0,9B) ve PaddleOCR-VL-1.6 (PaddlePaddle/PaddleOCR-VL-1.6, ~0,9B), transformers 5 ile.
Ekran kartı GTX 1650 (4 GB, bf16 yok): fp16 denenir. Arayüz Florence ile aynı: oku(bgr) → [{"metin", "kutu" | None}].
GLM-OCR konum vermez (kutu None); Paddle "Spotting:" konum verirse kutu ayrıştırılır.
"""

import re

import cv2

GLM = "zai-org/GLM-OCR"
PADDLE = "PaddlePaddle/PaddleOCR-VL-1.6"


def _pil(bgr):
    from PIL import Image
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


class Glm:
    def __init__(self, dtype="float16", sinir=512, ceza=None):
        import torch
        from transformers import AutoModelForMultimodalLM, AutoProcessor
        self.torch, self.sinir = torch, sinir
        self.ek = {"repetition_penalty": ceza} if ceza else {}
        self.islemci = AutoProcessor.from_pretrained(GLM)
        self.model = AutoModelForMultimodalLM.from_pretrained(GLM, dtype=getattr(torch, dtype)).to("cuda").eval()

    def oku(self, bgr, gorev="Text Recognition:"):
        mesaj = [{"role": "user", "content": [{"type": "image", "image": _pil(bgr)}, {"type": "text", "text": gorev}]}]
        girdi = self.islemci.apply_chat_template(mesaj, add_generation_prompt=True, tokenize=True, return_dict=True,
                                                 return_tensors="pt").to("cuda")
        if "pixel_values" in girdi:
            girdi["pixel_values"] = girdi["pixel_values"].to(self.model.dtype)
        with self.torch.no_grad():
            cikti = self.model.generate(**girdi, max_new_tokens=self.sinir, do_sample=False, **self.ek)
        metin = self.islemci.decode(cikti[0][girdi["input_ids"].shape[-1]:], skip_special_tokens=True)
        return [{"metin": s.strip(), "kutu": None} for s in metin.splitlines() if s.strip()]


# Paddle "Spotting:" çıktısında konum belirteçleri (biçim kartta yazmıyor; denemede görülen biçime göre ayrıştırılır)
_LOC = re.compile(r"<\|LOC_(\d+)\|>")


class Paddle:
    def __init__(self, dtype="float16", sinir=512, ceza=None):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        self.torch, self.sinir = torch, sinir
        self.ek = {"repetition_penalty": ceza} if ceza else {}
        self.islemci = AutoProcessor.from_pretrained(PADDLE)
        self.model = AutoModelForImageTextToText.from_pretrained(PADDLE, dtype=getattr(torch, dtype)).to("cuda").eval()

    def ham(self, bgr, gorev="OCR:"):
        mesaj = [{"role": "user", "content": [{"type": "image", "image": _pil(bgr)}, {"type": "text", "text": gorev}]}]
        girdi = self.islemci.apply_chat_template(mesaj, add_generation_prompt=True, tokenize=True, return_dict=True,
                                                 return_tensors="pt").to("cuda")
        if "pixel_values" in girdi:
            girdi["pixel_values"] = girdi["pixel_values"].to(self.model.dtype)
        with self.torch.no_grad():
            cikti = self.model.generate(**girdi, max_new_tokens=self.sinir, do_sample=False, **self.ek)
        return self.islemci.decode(cikti[0][girdi["input_ids"].shape[-1]:], skip_special_tokens=False)

    def oku(self, bgr, gorev="OCR:"):
        metin = self.ham(bgr, gorev)
        metin = re.sub(r"<\|end_of_sentence\|>|</s>|<\|endoftext\|>", "", metin)
        return [{"metin": _LOC.sub("", s).strip(), "kutu": None} for s in metin.splitlines() if _LOC.sub("", s).strip()]
