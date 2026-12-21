"""Miniatura del ghast: blender -b -P Ghast/Scripts/miniatura.py  &&  python Ghast/Scripts/miniatura.py  ->  Ghast/Entrega/Miniatura.png"""
import math, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
FONDO = RAIZ / "Render/miniatura_fondo.png"
TXT = "¿MIAU?"
try:
    import bpy
except ImportError:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    im = Image.open(FONDO).convert("RGB")
    brillo = im.resize((270, 480)).point(lambda v: max(0, v - 160) * 2).filter(ImageFilter.GaussianBlur(12)).resize(im.size)
    im = ImageChops.screen(im, brillo)
    d, tam = ImageDraw.Draw(im), 420
    while (fu := ImageFont.truetype("C:/Windows/Fonts/impact.ttf", tam)).getlength(TXT) > 960: tam -= 4
    for dy in (16, 0): d.text((540, 1560 + dy), TXT, font=fu, anchor="mm", fill="#1a0d12", stroke_width=20, stroke_fill="#1a0d12")
    d.text((540, 1560), TXT, font=fu, anchor="mm", fill="#ffbf40")
    (RAIZ / "Entrega").mkdir(exist_ok=True)
    im.save(RAIZ / "Entrega/Miniatura.png")
    sys.exit()

propio = RAIZ / "Scripts/escena.py"
codigo = propio.read_text(encoding="utf-8")
exec(codigo[:codigo.index("porque, que1")].replace("__file__", repr(str(propio))))   # piezas, Llorona y la gata
plato(0, "14182E")
r, m = llorona("Llorona", (0, 0, 2.45))
abre(r, m, [(1, .62)])
g = gata("Gata", (0, -.4, 1.85))
g[0].scale = (1.35,) * 3
caja(mat("Cojin", "7A2E3A", .9), g[0], (.05, -.1, -.08), (1.9, 1.3, .18), .06)
ojos(g, [(1, True)])
FRIO, FUEGO = (.35, .62, 1), (1, .42, .14)
for pos, mira, e, tam, col in (((-3, -7, 4.5), (0, -.4, 2), 700, 2, (1, .9, .8)), ((4.2, 4.2, 4.6), (0, 0, 2), 1200, 1.6, FUEGO),
                               ((-4.6, 4, 3.6), (0, 0, 2), 900, 1.6, FRIO), ((0, 3, 1.2), (0, 11, 4), 500, 5, FUEGO)):
    l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
    l.data.energy, l.data.size, l.data.color, l.location = e, tam, col, pos
    l.rotation_euler = (Vector(mira) - l.location).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(l)
S.camera = camara(1, [(1, (0, -10.5, 2.5), (0, 0, 1.7))], 38)
S.frame_set(1)
S.world = bpy.data.worlds.new("Mundo")
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.view_settings.view_transform, S.view_settings.exposure = "AgX", .9
S.view_settings.look = "AgX - High Contrast"
S.eevee.taa_render_samples = 64
S.render.image_settings.file_format, S.render.filepath = "PNG", str(FONDO)
bpy.ops.render.render(write_still=True)
