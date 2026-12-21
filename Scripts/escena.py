"""Escena 3D del Short. Personajes propios (Trufa, Pum y Nico), tiempos tomados de Audio/palabras.json.

    blender -b -P Scripts/escena.py                 crea Pum.blend
    blender -b Pum.blend -a                         renderiza Render/f_####.png
"""
import bpy, json, math, random
from pathlib import Path
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
PAL = json.loads((RAIZ / "Audio/palabras.json").read_text(encoding="utf-8"))
FPS = 30
FIN = 30 * FPS                           # 30 segundos justos
assert FIN / FPS - 1.2 < PAL[-1]["fin"] < FIN / FPS - .4, PAL[-1]["fin"]


def t(palabra, n=0):
    """Fotograma en el que empieza la aparición n de una palabra del guion."""
    limpia = lambda s: s.lower().strip(".,:¿?¡!")
    return round([p["ini"] for p in PAL if limpia(p["texto"]) == palabra][n] * FPS) + 1


bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
random.seed(7)


# ---------- piezas ----------
def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)


def mat(nombre, color, rug=.45, luz=0):
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = rgb(color)
    b.inputs["Roughness"].default_value = rug
    if luz:
        b.inputs["Emission Color"].default_value = rgb(color)
        b.inputs["Emission Strength"].default_value = luz
    else:                                # cada cubo, un tono
        nt = m.node_tree
        geo, mz = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMix")
        geo.attribute_name = "azar"
        mz.data_type = "RGBA"
        cs = [q for q in mz.inputs if q.type == "RGBA"]
        cs[0].default_value, cs[1].default_value = [x * .5 for x in rgb(color)[:3]] + [1], [min(1, x * 1.35) for x in rgb(color)[:3]] + [1]
        nt.links.new(geo.outputs["Fac"], mz.inputs["Factor"])
        nt.links.new(next(q for q in mz.outputs if q.type == "RGBA"), b.inputs["Base Color"])
    return m


def brasa(m, fuerza=.55):
    """Cubos incandescentes sueltos. Devuelve (brillo de las brasas, destello de toda la piel), ambos animables."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    geo, men, suma = (nt.nodes.new(x) for x in ("ShaderNodeAttribute", "ShaderNodeMath", "ShaderNodeMath"))
    geo.attribute_name = "azar"
    men.operation, suma.operation = "GREATER_THAN", "MULTIPLY_ADD"
    men.inputs[1].default_value = .87
    suma.inputs[1].default_value, suma.inputs[2].default_value = fuerza, 0
    nt.links.new(geo.outputs["Fac"], men.inputs[0])
    nt.links.new(men.outputs[0], suma.inputs[0])
    nt.links.new(suma.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = rgb("FF2200")
    return suma.inputs[1], suma.inputs[2]


V = .115                                 # lado del cubo


def cubos(celdas, lado, nombre="Cubos", aire=.93):
    """Malla de cubos sueltos: centros y lado por eje. El hueco entre ellos dibuja la cuadrícula."""
    vs, fs = [], []
    h = [q * aire / 2 for q in lado]
    for x, y, z in celdas:
        n = len(vs)
        vs += [(x + a * h[0], y + b * h[1], z + d * h[2]) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        fs += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(vs, [], fs)
    azar = [q for _ in celdas for q in [random.random()] * 6]
    me.attributes.new("azar", "FLOAT", "FACE").data.foreach_set("value", azar)
    o = bpy.data.objects.new(nombre, me)
    S.collection.objects.link(o)
    return o


def rejilla(n, dentro):
    """Celdas de una rejilla n=(nx,ny,nz) en [-1,1] que cumplen `dentro`; solo la cáscara."""
    ll = {(i, j, l) for i in range(n[0]) for j in range(n[1]) for l in range(n[2])
          if dentro(*[(2 * q + 1) / m - 1 for q, m in zip((i, j, l), n)])}
    vec = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    return [[(2 * q + 1) / m - 1 for q, m in zip(t3, n)] for t3 in sorted(ll) if any((t3[0] + a, t3[1] + b, t3[2] + d) not in ll for a, b, d in vec)]


def mat_barrido(nombre, color, arcilla="8E8A86"):
    """Arcilla por encima del corte y color por debajo; el corte (altura en el mundo) se anima."""
    m = mat(nombre, color)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    geo, sep, men, mez, corte = (nt.nodes.new(x) for x in (
        "ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMix", "ShaderNodeValue"))
    men.operation = "LESS_THAN"
    mez.data_type = "RGBA"
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], men.inputs[0])
    nt.links.new(corte.outputs[0], men.inputs[1])
    nt.links.new(men.outputs[0], mez.inputs["Factor"])
    colores = [s for s in mez.inputs if s.type == "RGBA"]
    colores[0].default_value, colores[1].default_value = rgb(arcilla), rgb(color)
    nt.links.new(next(s for s in mez.outputs if s.type == "RGBA"), b.inputs["Base Color"])
    return m, corte.outputs[0]


def pon(o, m, padre=None, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0), nombre=None):
    if o.data and m:
        o.data.materials.clear()
        o.data.materials.append(m)
    o.parent, o.location, o.scale, o.rotation_euler = padre, loc, esc, rot
    if nombre:
        o.name = nombre
    if o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = False
    return o


def bola(m, padre, loc, esc, **k):
    e = list(esc) if hasattr(esc, "__len__") else [esc] * 3
    n = [max(1, round(2 * q / V)) if q else 5 for q in e]
    o = cubos(rejilla(n, lambda x, y, z: x * x + y * y + z * z <= 1.08 or max(n) < 3), [2 / q for q in n])
    return pon(o, m, padre, loc, e, **k)


def caja(m, padre, loc, medidas, bisel=.12, **k):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale = medidas
    bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
    o.data.attributes.new("azar", "FLOAT", "FACE").data.foreach_set("value", [.5] * len(o.data.polygons))
    b = o.modifiers.new("Bisel", "BEVEL")
    b.width, b.segments = .02, 1
    return pon(o, m, padre, loc, **k)


def cilindro(m, padre, loc, r, alto, r2=None, **k):
    r2 = r if r2 is None else r2
    g, lados = max(r, r2), max(1, round(2 * max(r, r2) / V))
    n = (lados, lados, max(1, round(alto / V)))
    o = cubos(rejilla(n, lambda x, y, z: lados < 3 or math.hypot(x, y) * g <= max(r + (r2 - r) * (z + 1) / 2, g / lados) * 1.06), [2 / q for q in n])
    return pon(o, m, padre, loc, (g, g, alto / 2), **k)


def tubo(m, padre, puntos, grosor, nombre=None):
    c = bpy.data.curves.new(nombre or "Tubo", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", grosor, 6, True
    s = c.splines.new("NURBS")
    s.points.add(len(puntos) - 1)
    for p, q in zip(s.points, puntos):
        p.co = (*q, 1)
    s.use_endpoint_u, s.order_u = True, 3
    o = bpy.data.objects.new(nombre or "Tubo", c)
    S.collection.objects.link(o)
    return pon(o, m, padre)


def torno(m, padre, perfil, nombre):
    """Cuerpo de cubos a partir de (radio, altura)."""
    def radio(z):
        for (r0, z0), (r1, z1) in zip(perfil, perfil[1:]):
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 0
    z0, z1, g = perfil[0][1], perfil[-1][1], max(r for r, _ in perfil)
    n = (round(2 * g / V), round(2 * g / V), round((z1 - z0) / V))
    cs = rejilla(n, lambda x, y, z: (abs(x * g) ** 4 + abs(y * g) ** 4) ** .25 <= radio(z0 + (z + 1) / 2 * (z1 - z0)))
    o = cubos([(x * g, y * g, z0 + (z + 1) / 2 * (z1 - z0)) for x, y, z in cs], (2 * g / n[0], 2 * g / n[1], (z1 - z0) / n[2]), nombre)
    return pon(o, m, padre, nombre=nombre)


def vacio(nombre, loc=(0, 0, 0), padre=None):
    o = bpy.data.objects.new(nombre, None)
    S.collection.objects.link(o)
    o.location, o.parent = loc, padre
    return o


def texto(s, m, padre, loc, tam, rot=(math.pi / 2, 0, 0)):
    c = bpy.data.curves.new(s, "FONT")
    c.body, c.size, c.extrude, c.bevel_depth = s, tam, .05, .012
    c.align_x = c.align_y = "CENTER"
    c.font = bpy.data.fonts.load("C:/Windows/Fonts/ariblk.ttf", check_existing=True)
    o = bpy.data.objects.new(s, c)
    S.collection.objects.link(o)
    return pon(o, m, padre, loc, rot=rot)


def k(o, f, **props):
    for p, v in props.items():
        setattr(o, p, (v,) * 3 if p == "scale" and not hasattr(v, "__len__") else v)
        o.keyframe_insert(p, frame=f)


def visible(raiz, desde=None, hasta=None):
    """Enciende una pieza y sus hijas solo entre dos fotogramas."""
    for o in [raiz, *raiz.children_recursive]:
        if desde:
            k(o, 1, hide_render=True, hide_viewport=True)
            k(o, desde, hide_render=False, hide_viewport=False)
        if hasta:
            if not desde:
                k(o, 1, hide_render=False, hide_viewport=False)
            k(o, hasta, hide_render=True, hide_viewport=True)


NEGRO, BLANCO = mat("Tinta", "0B090C", .2), mat("Hueso", "CFC0A0", .5)
ROSA, ROSA2 = mat("Trufa", "F09A88", .75), mat("Trufa oscuro", "A2574E", .7)
MORADO, AMBAR = mat("Ceniza", "3A3234", .8), mat("Cuerno", "4A3C33", .6)
brasa(MORADO)
CHISPA = mat("Chispa", "FF4A00", .4, .8)


# ---------- personajes ----------
def trufa(nombre, loc):
    """El cerdo. Mira hacia -X; el cuerpo, las patas y la cabeza van sueltos para poder estirarlos."""
    r = vacio(nombre, loc)
    cuerpo = bola(ROSA, r, (0, 0, 1.0), (1.2, .78, .74), nombre=nombre + " cuerpo")
    cab = vacio(nombre + " cabeza", (-1.05, 0, 1.3), r)
    bola(ROSA, cab, (0, 0, 0), (.62, .62, .58))
    cilindro(ROSA2, cab, (-.6, 0, -.08), .27, .28, rot=(0, math.pi / 2, 0))
    for s in (-1, 1):
        bola(NEGRO, cab, (-.75, s * .1, -.08), (.03, .045, .075))
        bola(NEGRO, cab, (-.5, s * .3, .16), .075)
        bola(ROSA, cab, (-.47, s * .3, .25), (.13, .12, .06), rot=(0, -.35, 0))
        bola(ROSA2, cab, (.05, s * .42, .48), (.12, .2, .27), rot=(s * -.5, 0, 0))
    patas = [cilindro(ROSA2, r, (x, y, .26), .2, .52) for x in (-.62, .62) for y in (-.38, .38)]
    cola = tubo(ROSA2, r, [(1.13 + i * .028, .13 * math.cos(i), 1.12 + .13 * math.sin(i)) for i in range(13)], .05)
    return r, cuerpo, cab, patas, cola


def pum(nombre, loc, piel=None, manchas=None):
    """Cenizo: piedra quemada, sin brazos, un ojo de brasa, fauces y cuernos en la espalda. Mira hacia -Y."""
    piel, manchas = piel or MORADO, manchas or AMBAR
    r = vacio(nombre, loc)
    c = vacio(nombre + " cuerpo", (0, 0, 0), r)
    torno(piel, c, [(.01, .25), (.4, .25), (.5, .5), (.45, .85), (.55, 1.2), (.74, 1.55), (.73, 1.85),
                         (.57, 2.1), (.5, 2.35), (.34, 2.62), (.01, 2.72)], nombre + " piel")
    for a, z, rr, g in ((1.0, 2.1, .5, .5), (1.57, 2.3, .4, .5), (2.14, 2.1, .5, .5), (1.57, 1.85, .66, .6), (1.1, 1.45, .66, .5),
                        (2.05, 1.45, .66, .5), (.1, 1.75, .7, .24), (3.04, 1.75, .7, .24)):
        v = Vector((math.cos(a), math.sin(a), .75)).normalized()
        o = cilindro(manchas, c, (rr * math.cos(a) + v.x * g * .4, rr * math.sin(a) + v.y * g * .4, z + v.z * g * .4), .13, g, .008)
        o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    for a in (-1.57, .52, 2.62):
        bola(piel, r, (.42 * math.cos(a), .42 * math.sin(a), .16), (.24, .3, .2))
        for q in (-.35, 0, .35):
            v = Vector((math.cos(a + q), math.sin(a + q), -.25))
            o = cilindro(manchas, r, (.42 * math.cos(a) + .33 * v.x, .42 * math.sin(a) + .33 * v.y, .08), .06, .28, .008)
            o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    ojo = vacio(nombre + " ojo", (0, -.43, 2.2), c)
    caja(mat("Ojo", "FF4A00", .2, .6), ojo, (0, -.12, 0), (.5, .16, .24))
    pup = vacio(nombre + " pupila", (0, -.2, 0), ojo)
    caja(NEGRO, pup, (0, -.01, 0), (.1, .06, .24))
    bola(piel, c, (0, -.5, 2.41), (.4, .2, .07))            # ceja pesada
    
    bola(NEGRO, c, (0, -.62, 1.62), (.5, .24, .2))                             # fauces
    for arriba, dientes in ((1, (-.36, -.12, .12, .36)), (-1, (-.24, 0, .24))):
        for x0 in dientes:
            caja(BLANCO, c, (x0, -.86, 1.62 + arriba * .1), (.11, .09, .2), .01)
            caja(BLANCO, c, (x0, -.86, 1.62 - arriba * .03), (.055, .07, .1), .01)
    for q in ((0, 0, 2.78), (.06, 0, 2.9), (.06, 0, 3.02), (.18, 0, 3.02), (.3, 0, 3.02), (.3, 0, 3.14), (.42, 0, 3.14)):
        bola(manchas, c, q, .058)
    chispa = bola(CHISPA, c, (.42, 0, 3.26), .07)
    return r, c, ojo, pup, chispa


def nico(nombre, loc, tiznado=False):
    """El constructor: casco de obra y peto. Mira hacia -Y."""
    r = vacio(nombre, loc)
    piel, peto, casco = mat("Nico piel", "8A5A3E", .7), mat("Nico abrigo", "2F3B3C", .9), mat("Nico capucha", "3E4A42", .9)
    if tiznado:
        piel, peto, casco = mat("Tizne piel", "1C1618", .95), mat("Tizne abrigo", "15161A", .95), mat("Tizne capucha", "1A181A", .95)
    cilindro(peto, r, (0, 0, .85), .46, 1.5, .24)
    cab = vacio(nombre + " cabeza", (0, 0, 1.78), r)
    bola(casco, cab, (0, .05, .04), (.33, .36, .37))
    bola(piel, cab, (0, -.14, -.02), (.22, .24, .27))
    for s in (-1, 1):
        if tiznado:
            bola(BLANCO, cab, (s * .09, -.36, .03), (.05, .03, .035))
        bola(NEGRO, cab, (s * .09, -.37, .03), (.028, .03, .028))
        bola(NEGRO, r, (s * .2, -.08, .1), (.15, .26, .11))
    brazos = []
    for s in (-1, 1):
        b = vacio(nombre + " brazo", (s * .3, 0, 1.38), r)
        bola(peto, b, (s * .1, -.03, -.26), (.12, .13, .36))
        bola(piel, b, (s * .14, -.06, -.6), .1)
        brazos.append(b)
    m = vacio(nombre + " martillo", (.14, -.1, -.6), brazos[1])
    cilindro(mat("Madera", "6A4630", .8), m, (0, -.28, 0), .05, .7, rot=(math.pi / 2, 0, 0))
    caja(mat("Acero", "6E7C90", .3), m, (0, -.62, 0), (.2, .2, .42), .05)
    return r, cab, brazos, m


def casa(nombre, loc):
    r = vacio(nombre, loc)
    muro, teja, puerta = mat("Muro", "5A4636", .9), mat("Teja", "2E2A30", .9), mat("Puerta", "33241B", .8)
    caja(muro, r, (0, 0, .95), (2.1, 1.7, 1.9), .18)
    cilindro(teja, r, (0, 0, 2.5), 1.75, 1.35, .12)
    caja(puerta, r, (-.4, -.86, .6), (.6, .12, 1.1), .06)
    bola(AMBAR, r, (-.22, -.95, .6), .05)
    caja(puerta, r, (.5, -.86, 1.15), (.56, .1, .56), .06)
    caja(mat("Ventana", "FFB454", .5, 4), r, (.5, -.9, 1.15), (.4, .08, .4), .02)
    caja(teja, r, (.75, .2, 2.9), (.34, .34, .9), .05)
    return r


def plato(x, color):
    """Suelo de losas, cerros escalonados y fondo liso."""
    m = mat("Fondo " + color, color, .9)
    caja(m, None, (x, 12, 12), (46, .2, 30))
    losa = .8
    suelo = cubos([(x + i * losa, j * losa, -.4 - random.choice((0, 0, .03, .06))) for i in range(-16, 17) for j in range(-12, 14)], (losa, losa, .8), "Suelo", .985)
    pon(suelo, m)
    cerros = [(x + i * losa, 7.6 + (f * losa), l * losa + .4) for f in range(3) for i in range(-9, 10)
              for l in range(max(0, round(1.4 + f + 1.5 * math.sin(i * .9 + x) + random.random())))]
    pon(cubos(cerros, (losa,) * 3, "Cerros", .985), m)


def camara(desde, claves, lente=46):
    """Cámara de un plano: claves = [(fotograma, posición, punto al que mira)]."""
    c = bpy.data.cameras.new(f"Cam {desde}")
    c.lens = lente
    o = bpy.data.objects.new(c.name, c)
    S.collection.objects.link(o)
    for f, pos, mira in claves:
        k(o, f, location=pos, rotation_euler=(Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler())
    S.timeline_markers.new(c.name, frame=desde).camera = o
    return o


def rebota(o, f, base=1, golpe=.22, prop="scale"):
    """Aparición con rebote: aplasta, estira y asienta."""
    b = Vector(base if hasattr(base, "__len__") else (base,) * 3)
    for df, xy, z in ((0, .25, .1), (4, 1 - golpe, 1 + golpe), (8, 1 + golpe * .5, 1 - golpe * .5), (12, 1, 1)):
        k(o, f + df, **{prop: (b.x * xy, b.y * xy, b.z * z)})


def humo(x, y, z, f, n, radio, color="3A3436", dura=16, tam=.55):
    m = mat("Humo " + color, color, 1, .7 if color == "FF7A1F" else 0)
    for i in range(n):
        a = i * math.tau / n + random.random() * .5
        o = bola(m, None, (x, y, z), 0)
        lejos = radio * random.uniform(.6, 1.1)
        k(o, f - 1, scale=0, location=(x, y, z))
        k(o, f + 4, scale=tam * random.uniform(.7, 1.3), location=(x + math.cos(a) * lejos * .7, y + math.sin(a) * lejos * .5, z + random.uniform(.1, .8)))
        k(o, f + dura, scale=0, location=(x + math.cos(a) * lejos, y + math.sin(a) * lejos * .7, z + random.uniform(.6, 1.8)))


def explosion(x, y, f, hasta, n=46):
    """Fogonazo, cascotes en parábola y humo, desde el fotograma f."""
    bola_f = bola(mat("Fogonazo", "FFB040", .5, 3), None, (x, y - .4, 1.2), 0)
    for q, s in ((f - 1, 0), (f + 2, 2.3), (f + 5, 3.0), (f + 9, 0)):
        k(bola_f, q, scale=s)
    for i in range(n):
        an, v, sube = random.uniform(0, math.tau), random.uniform(1.8, 5.2), random.uniform(5, 10.5)
        g = random.uniform(.16, .42)
        o = caja(TROZOS[i % 5], None, (x, y, 1), (g, g * random.uniform(.6, 1), g), .06)
        k(o, f, location=(x, y, 1), scale=0, rotation_euler=(0, 0, 0))
        k(o, f + 2, scale=1)
        for d in range(3, hasta - f + 4, 3):
            s = d / FPS
            k(o, f + d, location=(x + math.cos(an) * v * s, y + math.sin(an) * v * s * .8, max(g / 2, 1 + sube * s - 11 * s * s)),
              rotation_euler=(an * s * 5, v * s * 3, sube * s))
    humo(x, y - .4, .9, f + 3, 14, 3.4, "FF7A1F", 18, .8)
    humo(x, y - .4, 1.4, f + 5, 10, 2.2, "2A2426", 24, .9)


def sacude(cam, f, hasta):
    base = cam.location.copy()
    for d in range(1, hasta - f, 2):
        z = .42 * (1 - d / (hasta - f)) ** 2
        k(cam, f + d, location=base + Vector((random.uniform(-z, z), -.8 * min(1, d / 5), random.uniform(-z, z))))


def a_punto(c, chispa, f, hasta, s0, s1):
    """Parpadea y se hincha. Nunca más de 3 destellos por segundo: es rojo y puede molestar a personas fotosensibles."""
    f0, i = f, 0
    while f < hasta:
        p = (f - f0) / (hasta - f0)
        em.default_value = .9 if i % 2 else 0
        em.keyframe_insert("default_value", frame=f)
        s = s0 + (s1 - s0) * p + (.06 if i % 2 else 0)
        k(c, f, scale=(s * 1.06, s * 1.06, s))
        k(chispa, f, scale=.08 * (2.2 if i % 2 else 1.2))
        f, i = f + round(8 - 3 * p), i + 1


X = [i * 60 for i in range(9)]       # cada plano tiene su plató, lejos de los demás
A_PUNTO = mat("Pum a punto", "2B2628", .8)
_, em = brasa(A_PUNTO)
TROZOS = [mat("Muro", "5A4636", .9), mat("Teja", "2E2A30", .9), mat("Puerta", "33241B", .8), AMBAR, MORADO]

# ---------- 1. «Perdiste tu casa de Minecraft por un cerdo» ----------
x, sig, f_cerdo = X[0], t("2009"), t("cerdo")
plato(x, "2A1512")
h = casa("Casa 1", (x - .55, 3.0, 0))
r, c, ojo, pup, chispa = pum("Pum 1", (x + .55, -.6, 0), A_PUNTO)
a_punto(c, chispa, 1, f_cerdo, .92, 1.1)
for f, px in ((1, 0), (12, 0), (15, -.12), (26, -.12), (29, 0)):
    k(pup, f, location=(px, -.2, 0))
visible(r, hasta=f_cerdo + 1)
visible(h, hasta=f_cerdo + 1)
explosion(x, 1.2, f_cerdo, sig)
r, *_ = trufa("Trufa 1", (x, -1.0, 0))
r.rotation_euler.z = math.radians(58)
foco = bpy.data.objects.new("Foco cerdo", bpy.data.lights.new("Foco cerdo", "AREA"))
foco.data.energy, foco.data.size, foco.data.color, foco.location = 420, 2.5, (1, .8, .7), (x + .5, -6.5, 3.2)
foco.rotation_euler = (Vector((x, -1, 1)) - foco.location).to_track_quat("-Z", "Y").to_euler()
S.collection.objects.link(foco)
visible(foco, desde=f_cerdo + 1)
rebota(r, f_cerdo + 2)
visible(r, desde=f_cerdo + 2)
cam = camara(1, [(1, (x, -8.2, 2.3), (x, 0, 1.75)), (f_cerdo - 1, (x, -9.0, 2.3), (x, 0, 1.5)), (f_cerdo, (x, -9.6, 2.3), (x, -1, 1.3))], 41)
sacude(cam, f_cerdo, sig)


def regla(m, rotulo, largo_r, vertical):
    e = vacio("Regla " + rotulo)
    eje = (0, 0, 0) if vertical else (0, math.pi / 2, 0)
    cilindro(m, e, (0, 0, 0), .06, largo_r - .4, rot=eje)
    for s in (-1, 1):
        for q, ancho in enumerate((.42, .28, .13)):
            d = s * (largo_r / 2 - .25 + q * .1)
            caja(m, e, (0, 0, d) if vertical else (d, 0, 0), (ancho, .1, .1) if vertical else (.1, .1, ancho), .01)
    texto(rotulo, m, e, (.0, -.25, largo_r / 2 + .32) if vertical else (0, -.25, -.42), .46)
    return e


# ---------- 2. «En 2009, Notch cruzó 2 medidas, pero nunca borró el error. ¿Qué pasó?» ----------
x, a, sig = X[1], t("2009"), t("iba")
plato(x, "14182E")
rojo, azul, signo = mat("Regla alto", "FF2418", .3, .4), mat("Regla largo", "1E90FF", .3, .4), mat("Caja signo", "FF4A00", .4, .6)
cruz, borra, error, que = t("cruzó"), t("nunca"), t("error"), t("qué")
anio = texto("2009", signo, None, (x, 0, 3.75), 1.35)
rebota(anio, a)
ra, rl = regla(rojo, "ALTO", 1.9, True), regla(azul, "LARGO", 2.5, False)
for e, p, q, f in ((ra, (x - 1.15, -.3, 1.3), (x, -.5, 1.55), a + 9), (rl, (x + .6, -.3, 1.2), (x, -.2, 1.55), a + 13)):
    rebota(e, f)
    visible(e, desde=f)
    k(e, cruz, location=p, rotation_euler=(0, 0, 0))
    k(e, cruz + 8, location=q, rotation_euler=(0, math.radians(58), 0))
    k(e, cruz + 12, rotation_euler=(0, math.radians(45), 0))
    for i, f in enumerate(range(error, que - 2, 3)):
        k(e, f, location=(q[0] + .07 * (-1) ** i, q[1], q[2]))
humo(x, -.4, 1.5, cruz + 7, 8, 1.3)
goma = vacio("Goma")
caja(mat("Haz de borrado", "FF1000", .4, .7), goma, (0, 0, 0), (3.4, .05, .05), .02)
for i, f in enumerate(range(borra - 5, error + 4, 9)):
    k(goma, f, location=(x, -1.2, (6.6 if i == 0 else 3.0) if i % 2 == 0 else .35))
k(goma, error + 8, location=(x, -1.2, 6.6))
duda = texto("?", signo, None, (x, -.5, 1.75), 3.2)
rebota(duda, que)
visible(duda, desde=que)
for e in (ra, rl, anio):
    k(e, que - 3, scale=1)
    k(e, que + 1, scale=0)
camara(a, [(a, (x, -10.5, 2.3), (x, 0, 2.2)), (borra, (x, -9.6, 2.3), (x, 0, 2.2)), (que, (x, -9.2, 2.2), (x, 0, 2.0)), (sig, (x, -7.6, 2.0), (x, 0, 1.8))], 41)

# ---------- 3. «Iba a ser un cerdo, pero puso el alto donde iba el largo» ----------
x, a, sig = X[2], t("iba"), t("y")
plato(x, "14303A")
r, cuerpo, cab, patas, cola = trufa("Trufa 2", (x, 0, 0))
cruz, alto, largo = t("cerdo", 1) + 2, t("alto"), t("largo")
ra, rl = regla(rojo, "ALTO", 1.9, True), regla(azul, "LARGO", 2.7, False)
pa, pl = (x + 1.75, -.4, 1.15), (x - .1, -1.1, 3.0)
for e, p, f in ((ra, pa, a + 1), (rl, pl, a + 4)):
    e.location = p
    rebota(e, f)
    visible(e, desde=f)
# se cruzan: cada regla viaja al sitio de la otra dando media vuelta
for e, p, q, g in ((ra, pa, pl, math.pi / 2), (rl, pl, pa, math.pi / 2)):
    m = ((p[0] + q[0]) / 2, -1.6, (p[2] + q[2]) / 2 + (.7 if e is ra else -.7))
    k(e, cruz, location=p, rotation_euler=(0, 0, 0))
    k(e, cruz + 8, location=m, rotation_euler=(0, g * .6, 0))
    k(e, cruz + 15, location=q, rotation_euler=(0, g, 0))
    k(e, alto - 2, location=q)
k(ra, alto + 7, location=(x - .1, -1.1, 3.9))
k(rl, alto + 7, location=(x + 1.75, -.4, 1.7))
# y el cerdo obedece: se aplasta a lo largo y se estira a lo alto
for f, s, z, cz, cx in ((alto - 3, (1.2, .78, .74), 1, 1.3, -1.05), (alto + 2, (1.45, .85, .55), .85, 1.1, -1.2),
                        (alto + 8, (.62, .7, 1.6), 1.95, 3.35, -.25), (alto + 13, (.78, .78, 1.3), 1.65, 2.85, -.3),
                        (alto + 18, (.72, .74, 1.42), 1.78, 3.02, -.28)):
    k(cuerpo, f, scale=s, location=(0, 0, z))
    k(cab, f, location=(cx, 0, cz))
for p in patas:
    s = 1 if p.location.x > 0 else -1
    k(p, alto + 2, location=p.location[:])
    k(p, alto + 8, location=(s * .3, p.location.y, .26))
k(cola, alto + 2, location=(0, 0, 0))
k(cola, alto + 8, location=(-.55, 0, .2))
for i, f in enumerate(range(largo - 2, sig - 1, 3)):       # tiembla: algo va a salir mal
    k(r, f, rotation_euler=(0, math.radians(4 * (-1) ** i), 0))
camara(a, [(a, (x - .6, -10.5, 2.4), (x + .2, 0, 1.4)), (alto, (x, -10, 2.4), (x + .2, 0, 1.5)), (alto + 10, (x, -11.4, 2.5), (x + .2, 0, 1.75)),
           (sig - 1, (x, -10.6, 2.4), (x + .1, 0, 1.75))], 41)

# ---------- 4. «Y apareció un bicho rarísimo: el creeper. Le cambió la piel y lo soltó en tu mundo» ----------
x, a, sig = X[3], t("y"), t("pero", 2)
plato(x, "20222A")
piel, corte1 = mat_barrido("Piel barrida", "2B2628")
manchas, corte2 = mat_barrido("Manchas barridas", "4A3C33")
grietas, _ = brasa(piel)
r, c, ojo, pup, chispa = pum("Pum 2", (x, 0, 0), piel, manchas)
aparece, pinta, fin_piel, suelta = t("bicho"), t("cambió"), t("piel") + 6, t("soltó")
caja_luz = pon(cubos([(a0 * 1.1, b0 * 1.1, d0 * 1.1) for a0, b0, d0 in rejilla((7, 7, 7), lambda *_: True)], (2.2 / 7,) * 3), mat("Caja", "6B4A33", .9), None, (x, 0, 1.2), nombre="Caja sorpresa")
texto("?", signo, caja_luz, (0, -1.2, 0), 1.9)
for i, f in enumerate(range(a, aparece, 2)):
    k(caja_luz, f, rotation_euler=(0, math.radians(5 * (-1) ** i), math.radians(8 * (-1) ** i)))
k(caja_luz, aparece - 3, scale=1)
k(caja_luz, aparece, scale=1.25)
visible(caja_luz, hasta=aparece + 1)
humo(x, -.3, .9, aparece, 14, 2.4)
visible(r, desde=aparece)
rebota(c, aparece)
k(r, aparece, rotation_euler=(0, 0, math.tau))
k(r, aparece + 22, rotation_euler=(0, 0, 0))
for f, px in ((aparece + 22, 0), (aparece + 25, -.12), (aparece + 33, -.12), (aparece + 36, .12), (pinta - 4, .12), (pinta, 0)):
    k(pup, f, location=(px, -.2, 0))
for f, g in ((1, 0), (pinta, 0), (fin_piel, .55), (fin_piel + 4, 2), (fin_piel + 9, .55)):
    grietas.default_value = g
    grietas.keyframe_insert("default_value", frame=f)
for v in (corte1, corte2):
    for f, z in ((pinta - 3, 0), (fin_piel, 3.5), (fin_piel + 1, 99)):
        v.default_value = z
        v.keyframe_insert("default_value", frame=f)
aro = pon(cubos([(1.2 * math.cos(q * math.tau / 40), 1.2 * math.sin(q * math.tau / 40), 0) for q in range(40)], (.14,) * 3), mat("Aro", "FF2E00", .4, .6), None, (x, 0, 0), nombre="Aro de color")
k(aro, pinta - 3, location=(x, 0, 0))
k(aro, fin_piel, location=(x, 0, 3.5))
visible(aro, desde=pinta - 3, hasta=fin_piel)
for f, y, z, s in ((suelta - 4, 0, 0, (1, 1, 1)), (suelta, 0, 0, (1.15, 1.15, .8)), (suelta + 6, -1.2, 1.3, (.9, .9, 1.12)), (suelta + 12, -2.4, 0, (1.2, 1.2, .78)), (suelta + 17, -2.4, 0, (1, 1, 1))):
    k(r, f, location=(x, y, z))
    k(c, f, scale=s)
humo(x, -2.6, .1, suelta + 12, 10, 1.8, dura=14, tam=.35)
camara(a, [(a, (x, -9.0, 2.3), (x, 0, 1.1)), (aparece, (x, -8.6, 2.3), (x, 0, 1.2)), (aparece + 8, (x, -9.6, 2.3), (x, 0, 1.3)),
           (suelta, (x, -9.0, 2.2), (x, 0, 1.4)), (suelta + 12, (x, -9.6, 2.2), (x, -1, 1.4)), (sig, (x, -9.2, 2.2), (x, -1, 1.5))])

# ---------- 5. «Pero casi no daba miedo: corría hacia ti como un zombi, y solo explotaba si lo matabas» ----------
x, a, sig = X[4], t("pero", 2), t("notch", 1) - 3
plato(x, "1E2A1E")
n5, cab, brazos, martillo = nico("Nico 5", (x + .85, -1.7, 0))
n5.rotation_euler.z = math.pi                              # de espaldas: lo vemos por encima de su hombro
r, c, ojo, pup, _ = pum("Pum 5", (x - .9, 6, 0))
corre, llega, mata = t("corría"), t("zombi") + 4, t("matabas")
for i, f in enumerate(range(a, corre, 7)):                 # lejos y torpe, balanceándose
    k(r, f, location=(x - .9, 6, 0), rotation_euler=(0, math.radians(13 * (-1) ** i), 0))
for i, f in enumerate(range(corre, llega, 4)):
    p = (f - corre) / (llega - corre)
    k(r, f, location=(x - .9 + .3 * p, 6 - 6.1 * p, .35 if i % 2 else 0), rotation_euler=(-.16, math.radians(15 * (-1) ** (i // 2)), 0))
    k(c, f, scale=(.95, .95, 1.07) if i % 2 else (1.07, 1.07, .92))
k(r, llega, location=(x - .6, -.1, 0), rotation_euler=(-.2, 0, 0))
k(r, llega + 5, location=(x - .6, .7, 0), rotation_euler=(.1, 0, 0))     # topa y rebota
k(r, mata, location=(x - .6, .2, 0), rotation_euler=(0, 0, 0))
k(c, llega + 5, scale=1)
for f, y in ((a, -1.7), (llega, -1.7), (llega + 4, -2.0)):
    k(n5, f, location=(x + .85, y, 0))
for f, g in ((a, -.3), (llega + 4, -.3), (mata - 6, -2.7), (mata - 1, -2.7), (mata + 3, -.7)):
    k(brazos[1], f, rotation_euler=(g, 0, 0))
k(c, mata + 2, scale=1)
k(c, mata + 5, scale=(1.35, 1.35, .5))
visible(r, hasta=mata + 6)
humo(x - .6, .1, .9, mata + 6, 14, 2.0, "FF7A1F", 12, .5)
humo(x - .6, .1, 1.0, mata + 8, 10, 1.8, dura=22, tam=.7)
camara(a, [(a, (x, -9.6, 2.9), (x, 2, 1.2)), (corre, (x, -9.2, 2.9), (x, 2, 1.2)), (llega, (x, -9.0, 2.7), (x, 0, 1.3)), (sig, (x, -8.4, 2.6), (x, 0, 1.3))])

# ---------- 6. «A Notch le pareció poco. Así que le dio la vuelta» ----------
x, a, sig, gira = X[5], t("notch", 1) - 3, t("ahora"), t("dio")
plato(x, "2A1010")
gris, cambio = mat("Piedra fría", "8E8A86", .9), gira + 9
for nombre, pl, mn, ventana in (("Pum manso", gris, gris, dict(hasta=cambio)), ("Pum malo", MORADO, AMBAR, dict(desde=cambio))):
    r, c, ojo, pup, _ = pum(nombre, (x, 0, 0), pl, mn)
    for f, px, pz in ((a, 0, 0), (a + 8, .12, -.05), (t("poco"), .12, -.05), (t("así"), -.12, -.05), (gira, 0, 0)):
        k(pup, f, location=(px, -.2, pz))
    for f, s in ((a, 1), (t("pareció"), 1), (t("poco") + 4, (1.1, 1.1, .8)), (gira, (1.1, 1.1, .8)), (cambio, (.85, .85, 1.15)), (cambio + 7, 1.14), (cambio + 12, 1.08)):
        k(c, f, scale=s)
    k(r, gira, rotation_euler=(0, 0, 0))
    k(r, cambio + 7, rotation_euler=(0, 0, math.tau))
    visible(r, **ventana)
humo(x, .2, 1.2, cambio - 2, 12, 2.2, "FF7A1F", 14, .45)
camara(a, [(a, (x, -8.2, 2.2), (x, 0, 1.4)), (gira, (x, -7.6, 2.2), (x, 0, 1.4)), (cambio + 8, (x, -6.6, 1.9), (x, 0, 1.75)), (sig, (x, -5.4, 2.0), (x, 0, 1.95))])

# ---------- 7. «ahora se acerca sin hacer ruido, espera a tenerte al lado» ----------
x, a, sig = X[6], t("ahora"), t("y", 3)
plato(x, "14203A")
r, cab, brazos, martillo = nico("Nico 7", (x - .75, -1.6, 0))
casa("Casa 7", (x + 2.1, 2.2, 0))
k(brazos[0], a, rotation_euler=(-.3, .2, 0))
for i, f in enumerate(range(a, sig + 4, 6)):
    k(brazos[1], f, rotation_euler=(-.5 if i % 2 else -1.7, 0, 0))
    k(cab, f, rotation_euler=(.05 if i % 2 else -.05, 0, .08 * (-1) ** i))
caja(mat("Madera", "6A4630", .8), None, (x - .3, -2.6, .35), (1.3, .5, .7), .08)
r, c, ojo, pup, _ = pum("Pum 7", (x - 2.2, 5.5, 0))
pasos, y0, y1, b = 5, 5.5, -.15, t("espera") + 3
for i in range(pasos + 1):
    f = a + round(i * (b - a) / pasos)
    p = i / pasos
    k(r, f, location=(x - 2.2 + 3.0 * p, y0 + (y1 - y0) * p, 0), rotation_euler=(0, math.radians(9 * (-1) ** i if i < pasos else 0), math.radians(-18 * p)))
    k(c, f, scale=(1.1, 1.1, .86))
    if i < pasos:
        g = f + round((b - a) / pasos / 2)
        q = p + .5 / pasos
        k(r, g, location=(x - 2.2 + 3.0 * q, y0 + (y1 - y0) * q, .32))
        k(c, g, scale=(.94, .94, 1.1))
k(c, b + 6, scale=1)                                       # quieto; solo lo delata el ojo
k(r, sig, rotation_euler=(0, math.radians(-12), math.radians(-18)))
for f, px in ((a, 0), (b + 4, 0), (b + 8, -.13)):
    k(pup, f, location=(px, -.2, 0))
camara(a, [(a, (x, -9.2, 2.6), (x, 0, 1.0)), (b, (x, -8.2, 2.4), (x, 0, 1.2)), (sig - 1, (x, -6.9, 2.3), (x + .1, 0, 1.5))])

# ---------- 8. «y explota justo cuando terminas tu casa» ----------
x, a, pumba, sig = X[7], t("y", 3), t("casa", 1), t("y", 4)
plato(x, "1A2036")
r, cab, brazos, martillo = nico("Nico 8", (x - 1.35, -.9, 0))
h = casa("Casa 8", (x + .95, 1.3, 0))
fest = t("cuando")
for i, f in enumerate(range(a, pumba, 5)):
    if f >= fest - 4:
        k(r, f, location=(x - 1.35, -.9, .38 if i % 2 else 0))
        for s, br in zip((1, -1), brazos):
            k(br, f, rotation_euler=(0, s * (2.5 if i % 2 else 2.1), 0))
    else:
        k(r, f, location=(x - 1.35, -.9, 0))
        for br in brazos:
            k(br, f, rotation_euler=(-.4, 0, 0))
rp, c, ojo, pup, chispa = pum("Pum 8", (x + .6, -1.1, 0), A_PUNTO)
a_punto(c, chispa, a, pumba, .86, 1.1)
visible(rp, hasta=pumba + 2)
visible(h, hasta=pumba + 2)
visible(r, hasta=pumba + 3)
r2, *_ = nico("Nico tiznado", (x - 1.35, -.9, 0), tiznado=True)
visible(r2, desde=pumba + 3)
rebota(r2, pumba + 3)
explosion(x + .9, .6, pumba, sig)
cam = camara(a, [(a, (x, -10.2, 2.5), (x, 0, 1.05)), (fest, (x, -9.6, 2.5), (x, 0, 1.1)), (pumba, (x, -9.0, 2.4), (x, 0, 1.15))], 41)
sacude(cam, pumba, sig)

# ---------- 9. «¿Y sabes qué es lo peor? Que no la voló un monstruo. La voló un cerdo que salió mal» ----------
x, a, cerdo = X[8], sig, t("cerdo", 2)
plato(x, "2E1A12")
quemado = mat("Quemado", "4A3048", .95)
cilindro(quemado, None, (x, .3, .02), 2.1, .06)
for i in range(16):
    an = i * math.tau / 16
    bola(quemado, None, (x + 2.1 * math.cos(an), .3 + 2.0 * math.sin(an), .03), (random.uniform(.3, .5), .34, random.uniform(.12, .25)))
for i in range(14):
    an = random.uniform(0, math.tau)
    g = random.uniform(.16, .36)
    caja(TROZOS[i % 4], None, (x + random.uniform(1.0, 2.4) * math.cos(an), .9 + 1.6 * math.sin(an), .14), (g, g, g), .05, rot=(an, an * 2, 0))
for i in range(3):
    o = bola(mat("Humo gris", "B9A6B8", 1), None, (x, 0, 0), 0)
    for f, s, z in ((a, .75 - i * .13, .5 + i * .75), (FIN, .3 - i * .06, 2.3 + i * .6)):
        k(o, f, scale=s, location=(x + 1.1 - i * .25, 1.9, z))
r, c, ojo, pup, _ = pum("Pum 9", (x, -.3, 0))
k(r, a, location=(x, -.3, -3.4))                           # sale del cráter
k(r, a + 14, location=(x, -.3, .15))
k(r, a + 18, location=(x, -.3, 0))
no = t("no", 1)
for i, f in enumerate(range(no, no + 25, 5)):              # dice que no
    k(r, f, rotation_euler=(0, 0, 0 if i in (0, 4) else .45 * (-1) ** i))
for f, s in ((cerdo - 6, 1), (cerdo - 2, (1.25, 1.25, .7)), (cerdo + 1, .05)):
    k(c, f, scale=s)
visible(r, hasta=cerdo + 1)
humo(x, -.5, .8, cerdo, 12, 2.1)
r, *_ = trufa("Trufa 9", (x, -.3, 0))
visible(r, desde=cerdo)
rebota(r, cerdo, 1.1)
for f, g in ((cerdo, 58), (t("mal"), 58), (t("mal") + 6, 66), (FIN - 8, 66)):
    k(r, f, rotation_euler=(0, 0, math.radians(g)))
m = t("mal")
for f, s in ((m, 1.1), (m + 3, (1.22, 1.22, .94)), (m + 7, (1.03, 1.03, 1.2)), (m + 11, 1.1)):
    k(r, f, scale=s)
camara(a, [(a, (x, -9.8, 2.4), (x, 0, 1.2)), (cerdo - 1, (x, -8.4, 2.3), (x, 0, 1.4)), (cerdo + 6, (x, -9.2, 2.3), (x, 0, 1.0)), (FIN, (x, -7.2, 2.2), (x, 0, .95))])

# ---------- luz, fondo y render ----------
sol = bpy.data.objects.new("Luna", bpy.data.lights.new("Luna", "SUN"))
sol.data.energy, sol.data.angle, sol.data.color = .5, .05, (.6, .75, 1)
sol.rotation_euler = (math.radians(48), math.radians(-18), math.radians(-40))
S.collection.objects.link(sol)
FRIO, FUEGO = (.35, .62, 1), (1, .42, .14)
for x, contra, clave in zip(X, (FUEGO, FRIO, FRIO, FUEGO, FRIO, FUEGO, FRIO, FRIO, FUEGO),
                          ((1, .86, .78), (1, .9, .8), (1, .9, .8), (.8, .88, 1), FUEGO, (.8, .88, 1), FUEGO, FUEGO, (.8, .88, 1))):
    for (lx, ly, lz), mira, e, tam, col in (((-5.5, -5, 5), 1.2, 780, 2.5, clave), ((4.2, 4.2, 4.6), 1.5, 900, 1.6, contra), ((-4.6, 4, 3.6), 1.6, 520, 1.6, contra),
                                            ((0, 3, 1.2), None, 420, 5, contra)):
        l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
        l.data.energy, l.data.size, l.data.color = e, tam, col
        l.location = (x + lx, ly, lz)
        destino = Vector((x, 0, mira)) if mira else Vector((x, 11, 4))          # el último ilumina el fondo: silueta
        l.rotation_euler = (destino - l.location).to_track_quat("-Z", "Y").to_euler()
        S.collection.objects.link(l)
w = bpy.data.worlds.new("Mundo")
S.world = w
w.use_nodes = True
fondo = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
if fondo:
    fondo.inputs[0].default_value, fondo.inputs[1].default_value = (.3, .42, .7, 1), .08
S.frame_start, S.frame_end, S.render.fps = 1, FIN, FPS
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.view_settings.view_transform = "AgX"
S.view_settings.exposure = .9
S.view_settings.look = "AgX - High Contrast"
S.eevee.taa_render_samples = 24
S.render.use_motion_blur = False
S.render.image_settings.file_format = "PNG"
S.render.filepath = str(RAIZ / "Render/f_")
S.camera = S.timeline_markers[0].camera
assert len(S.timeline_markers) == 9 and all(m.camera for m in S.timeline_markers)
bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "Pum.blend"))
print("OK", FIN, "fotogramas;", [(m.name, m.frame) for m in S.timeline_markers])
