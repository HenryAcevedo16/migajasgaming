"""Miniatura: blender -b -P Scripts/miniatura.py  &&  python Scripts/miniatura.py  ->  Entrega/Miniatura.png"""
import math, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
FONDO = RAIZ / "Render/miniatura_fondo.png"
try:
    import bpy
except ImportError:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    im = Image.open(FONDO).convert("RGB")
    brillo = im.resize((270, 480)).point(lambda v: max(0, v - 160) * 2).filter(ImageFilter.GaussianBlur(12)).resize(im.size)
    im = ImageChops.screen(im, brillo)
    d, tam = ImageDraw.Draw(im), 400
    while (fu := ImageFont.truetype("C:/Windows/Fonts/impact.ttf", tam)).getlength("¿UN CERDO?") > 960: tam -= 4
    for dy in (16, 0): d.text((540, 1550 + dy), "¿UN CERDO?", font=fu, anchor="mm", fill="#1a0d12", stroke_width=20, stroke_fill="#1a0d12")
    x = 540 - fu.getlength("¿UN CERDO?") / 2
    d.text((x, 1550), "¿UN ", font=fu, anchor="lm", fill="#fff9e8")
    d.text((x + fu.getlength("¿UN "), 1550), "CERDO?", font=fu, anchor="lm", fill="#ffbf40")
    im.save(RAIZ / "Entrega/Miniatura.png")
    sys.exit()

codigo = (RAIZ / "Scripts/escena.py").read_text(encoding="utf-8")
exec(codigo[:codigo.index("X = [i * 60")].replace("__file__", repr(str(RAIZ / "Scripts/escena.py"))))   # solo las piezas y los personajes
plato(0, "2A1512")
r, c, ojo, pup, _ = pum("Monstruo", (.35, 1.6, 0))
r.scale, r.rotation_euler = (1.5,) * 3, (.1, 0, 0)
brasa_fuerte = next(n for n in MORADO.node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY_ADD")
brasa_fuerte.inputs[1].default_value = .42
next(n for n in bpy.data.materials["Ojo"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .4
pup.location = (-.04, -.2, -.05)                       # mira al cerdo
r, _, cab, *_ = trufa("Cerdo", (-.3, -1.9, 0))
r.rotation_euler.z, r.scale = math.radians(62), (.76,) * 3
for o in cab.children:                                 # ojos más grandes y fuera de la ceja
    if o.data.materials[0] == NEGRO and o.location.z > 0:
        o.location.x, o.location.z, o.scale = -.6, .13, (.09, .1, .13)
fuego = mat("Fuego", "FF7A1F", .6, 1.1)
for i in range(16):
    a = math.pi * i / 15
    bola(fuego if i % 3 else mat("Humo", "3A3436", 1), None, (3.0 * math.cos(a), 4.2, .5 + 1.2 * math.sin(a) + random.random()), random.uniform(.45, .95))
cascote = [mat("Muro", "5A4636", .9), mat("Teja", "2E2A30", .9)]
for i in range(26):
    g = random.uniform(.12, .34)
    caja(cascote[i % 2], None, (random.choice((-1, 1)) * random.uniform(1.35, 2.5), random.uniform(0, 3), random.uniform(.3, 5.4)), (g, g, g), .02,
         rot=[random.random() * 3 for _ in range(3)])
for pos, mira, e, tam, col in (((-2.5, -7.5, 4.5), (0, -2, 1), 560, 2, (1, .86, .8)), ((4.5, 4, 4.5), (.3, 1, 3), 1900, 1.5, (1, .36, .1)), ((-4.5, 4, 4.5), (.3, 1, 3), 1900, 1.5, (1, .36, .1)),
                               ((2.5, -5, 6), (.3, 1.6, 3.4), 150, 2, (.8, .85, 1)), ((0, 4, 1.5), (0, 11, 4), 900, 5, (1, .3, .08))):
    l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
    l.data.energy, l.data.size, l.data.color, l.location = e, tam, col, pos
    l.rotation_euler = (Vector(mira) - l.location).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(l)
S.camera = camara(1, [(1, (0, -9.6, 1.5), (.05, 0, 1.6))], 46)
S.world = bpy.data.worlds.new("Mundo")
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.view_settings.view_transform, S.view_settings.exposure = "AgX", .9
S.view_settings.look = "AgX - High Contrast"
S.eevee.taa_render_samples = 96
S.render.image_settings.file_format, S.render.filepath = "PNG", str(FONDO)
bpy.ops.render.render(write_still=True)
