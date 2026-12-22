"""Miniatura: blender -b -P Scripts/miniatura.py  &&  python Scripts/miniatura.py  ->  Entrega/Miniatura.png"""
import sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
FONDO = RAIZ / "Render/miniatura_fondo.png"
try:
    import bpy
except ImportError:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    im = Image.open(FONDO).convert("RGB")
    im = ImageChops.screen(im, im.resize((270, 480)).point(lambda v: max(0, v - 170) * 2).filter(ImageFilter.GaussianBlur(12)).resize(im.size))
    d, tam = ImageDraw.Draw(im), 400
    while (fu := ImageFont.truetype("C:/Windows/Fonts/impact.ttf", tam)).getlength("NUNCA EXISTIÓ") > 960: tam -= 4
    for dy in (16, 0): d.text((540, 1500 + dy), "NUNCA EXISTIÓ", font=fu, anchor="mm", fill="#1a0d12", stroke_width=20, stroke_fill="#1a0d12")
    x = 540 - fu.getlength("NUNCA EXISTIÓ") / 2
    d.text((x, 1500), "NUNCA ", font=fu, anchor="lm", fill="#fff9e8")
    d.text((x + fu.getlength("NUNCA "), 1500), "EXISTIÓ", font=fu, anchor="lm", fill="#ffbf40")
    im.save(RAIZ / "Entrega/Miniatura.png")
    sys.exit()
codigo = (RAIZ / "Scripts/escena.py").read_text(encoding="utf-8")
exec(codigo[:codigo.index("# ---------- 1. ")])
plato(0, "141A2A")
r, cab, torso, piernas, brazos, ojos = sombra("Sombra", (.25, 1.6, 0), 1.5)
cab.rotation_euler = (.12, .16, 0)
for b in brazos: b.rotation_euler = (-2.55, 0, 0)
n, ncab, brz = persona("Jugador", (-.75, -2.1, 0), cascos=True, esc=.62)
n.rotation_euler.z = .35
caja(NEGRO, ncab, (0, -.48, .17), (.3, .04, .26))
for s, b in zip((1, -1), brz): b.rotation_euler = (0, s * 2.5, 0)
for pos, mira, e, tam, col in (((-2.5, -7.5, 4), (-.7, -2, 1.6), 420, 2, (1, .88, .8)), ((3.5, -4, 6.5), (.2, 1.5, 4.6), 700, 2, (.7, .82, 1)),
                               ((4.5, 5, 5), (.2, 1.6, 4), 2200, 1.5, (1, .25, .1)), ((-4.5, 5, 5), (.2, 1.6, 4), 2200, 1.5, (1, .25, .1)), ((0, 4, 1.5), (0, 11, 4), 1100, 5, (1, .16, .06))):
    l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
    l.data.energy, l.data.size, l.data.color, l.location = e, tam, col, pos
    l.rotation_euler = (Vector(mira) - l.location).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(l)
S.camera = camara(1, [(1, (0, -9.6, 1.7), (.05, 0, 2.35))], 44)
S.world = bpy.data.worlds.new("Mundo")
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.view_settings.view_transform, S.view_settings.exposure = "AgX", .9
S.view_settings.look = "AgX - High Contrast"
S.eevee.taa_render_samples = 96
S.render.image_settings.file_format, S.render.filepath = "PNG", str(FONDO)
bpy.ops.render.render(write_still=True)
