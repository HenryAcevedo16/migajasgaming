"""Miniatura: python Scripts/miniatura.py  ->  Entrega/Miniatura.png (sale de un fotograma ya renderizado del plano 20)"""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
RAIZ, FOTO, A, B = Path(__file__).resolve().parents[1], 787, "", "IMPOSIBLE"
im = Image.open(RAIZ / f"Render/f_{FOTO:04d}.png").convert("RGB")
im = ImageChops.screen(im, im.resize((270, 480)).point(lambda v: max(0, v - 170) * 2).filter(ImageFilter.GaussianBlur(12)).resize(im.size))
d, tam = ImageDraw.Draw(im), 400
while (fu := ImageFont.truetype("C:/Windows/Fonts/impact.ttf", tam)).getlength(A + B) > 960: tam -= 4
for dy in (16, 0): d.text((540, 1560 + dy), A + B, font=fu, anchor="mm", fill="#1a0d12", stroke_width=20, stroke_fill="#1a0d12")
x = 540 - fu.getlength(A + B) / 2
d.text((x, 1560), A, font=fu, anchor="lm", fill="#fff9e8")
d.text((x + fu.getlength(A), 1560), B, font=fu, anchor="lm", fill="#ffbf40")
im.save(RAIZ / "Entrega/Miniatura.png")
