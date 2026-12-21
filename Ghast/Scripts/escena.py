"""Short del ghast: piezas de ../../Scripts/escena.py + personajes propios (Llorona y Miga, la gata).

    blender -b -P Ghast/Scripts/escena.py          crea Ghast/Ghast.blend
"""
from pathlib import Path
_propio = Path(__file__).resolve()
_base = _propio.parents[2] / "Scripts/escena.py"
_codigo = _base.read_text(encoding="utf-8")
# solo las piezas; __file__ apunta aquí para que tiempos y salidas sean los de Ghast/
exec(_codigo[:_codigo.index("X = [i * 60")].replace("__file__", repr(str(_propio))))

X = [i * 60 for i in range(5)]
TROZOS = [mat("Muro", "5A4636", .9), mat("Teja", "2E2A30", .9), mat("Puerta", "33241B", .8), AMBAR, MORADO]
NUBE, NUBE2 = mat("Nube", "8C7FB0", .8), mat("Nube oscura", "4E4470", .8)
PELO, PELO2 = mat("Gata", "E0842F", .8), mat("Gata raya", "8A4A1E", .8)
LAGRIMA = mat("Lagrima", "46C8FF", .3, 1.2)
ROJO = mat("Rec", "FF2418", .3, 2.5)
LAVA = mat("Lava", "FF7000", .5, .22)                                  # con más brillo AgX la pasa a rosa
CARTEL = mat("Cartel", "FFBF40", .5, .5)


def llorona(nombre, loc):
    """Nube morada que llora. Se abre en dos mitades. Mira hacia -Y."""
    r = vacio(nombre, loc)
    esc, n = (1.45, 1.05, 1.15), (24, 18, 20)
    mitades = []
    for s in (-1, 1):
        h = vacio(f"{nombre} mitad {s}", (0, 0, 0), r)
        celdas = [c for c in rejilla(n, lambda x, y, z: x * x + y * y + z * z <= 1.06) if c[0] * s > 0]
        o = cubos([(x * esc[0], y * esc[1], z * esc[2]) for x, y, z in celdas], [2 * e / m for e, m in zip(esc, n)])
        pon(o, NUBE, h)
        for x, y, z, t_ in ((.5, -1.04, .25, 0), (1.2, -.2, .7, 1), (.45, 0, 1.15, 1)):
            if not t_:                                                  # ojo caído
                bola(BLANCO, h, (s * x, y, z), (.27, .1, .2))
                bola(NEGRO, h, (s * x, y - .1, z - .05), (.11, .06, .11))
                caja(NUBE2, h, (s * x, y - .08, z + .19), (.62, .12, .14), rot=(0, s * .3, 0))
                for q in range(3):
                    bola(LAGRIMA, h, (s * (x + .05), y - .08, z - .3 - q * .2), .06 + q * .012)
            else:
                bola(NUBE2, h, (s * x, y, z), .36)
        bola(NEGRO, h, (s * .13, -1.04, -.35), (.17, .12, .27))        # boca que aúlla
        for q, (x, y) in enumerate(((.35, -.3), (.95, .2))):           # gotas de nube, nada de tentáculos
            for i in range(3):
                bola(NUBE2, h, (s * x, y, -.95 - i * .3), .2 - i * .055)
        mitades.append(h)
    return r, mitades


def abre(r, mitades, claves):
    for f, a in claves:
        for s, h in zip((-1, 1), mitades):
            k(h, f, location=(s * 1.5 * a, .5 * a, 0), rotation_euler=(0, s * .45 * a, s * .5 * a))


def flota(o, f0, f1, amp=.16, paso=15):
    x, y, z = o.location
    for i, f in enumerate(range(f0, f1 + 1, paso)):
        k(o, f, location=(x, y, z + amp * (i % 2)))


def gata(nombre, loc):
    """Miga, hecha un ovillo. Ojos cerrados y abiertos son dos juegos que se alternan."""
    r = vacio(nombre, loc)
    cuerpo = bola(PELO, r, (.15, 0, .42), (.72, .5, .42))
    for x in (.05, .35, .62):
        caja(PELO2, r, (x, 0, .8 - abs(x - .15) * .22), (.1, .62, .1), .02)
    cab = vacio(nombre + " cabeza", (-.55, -.18, .62), r)
    bola(PELO, cab, (0, 0, 0), (.42, .38, .36))
    cerrados, abiertos = vacio(nombre + " cerrados", (0, 0, 0), cab), vacio(nombre + " abiertos", (0, 0, 0), cab)
    for s in (-1, 1):
        cilindro(PELO2, cab, (s * .24, 0, .4), .17, .3, .015, rot=(0, s * .3, 0))
        caja(NEGRO, cerrados, (s * .17, -.4, .06), (.17, .05, .04), .005)
        bola(mat("Ojo gata", "B6FF4A", .3, 1), abiertos, (s * .17, -.38, .08), (.11, .06, .13))
        bola(NEGRO, abiertos, (s * .17, -.44, .08), (.035, .03, .1))
        for q in (-.05, .06):
            caja(BLANCO, cab, (s * .42, -.34, -.08 + q), (.34, .02, .02), .002, rot=(0, -s * q * 3, 0))
    bola(ROSA, cab, (0, -.4, -.06), (.06, .05, .045))
    boca = bola(NEGRO, cab, (0, -.37, -.19), (.1, .06, .1))
    tubo(PELO2, r, [(.75, -.05, .25), (.85, -.45, .14), (.4, -.6, .12), (-.1, -.62, .12)], .1)
    return r, cab, cerrados, abiertos, boca


def ojos(g, cambios, desde=1):
    """cambios = [(fotograma, abiertos?)]"""
    _, _, cerrados, abiertos, boca = g
    for f, ab in [(desde, False), *cambios]:
        for o in [*cerrados.children_recursive]:
            k(o, f, hide_render=ab, hide_viewport=ab)
        for o in [*abiertos.children_recursive, boca]:
            k(o, f, hide_render=not ab, hide_viewport=not ab)


def micro(loc):
    r = vacio("Micro", loc)
    acero = mat("Acero", "6E7C90", .3)
    cilindro(acero, r, (0, 0, .06), .28, .12)
    cilindro(acero, r, (0, 0, .5), .05, .9)
    bola(mat("Rejilla", "9AA2B0", .4), r, (0, 0, 1.08), (.2, .2, .28))
    bola(ROJO, r, (0, -.22, .9), .045)
    return r


def compositor(nombre, loc):
    r, cab, brazos, martillo = nico(nombre, loc)
    for o in [martillo, *martillo.children_recursive]:
        bpy.data.objects.remove(o)
    cascos = mat("Cascos", "C7372F", .4)
    tubo(cascos, cab, [(-.36, -.05, .02), (-.26, -.02, .44), (0, -.02, .53), (.26, -.02, .44), (.36, -.05, .02)], .05)
    for s in (-1, 1):
        bola(cascos, cab, (s * .37, -.08, 0), (.1, .15, .17))
    return r, cab, brazos


def cartel(s, loc, tam, f, hasta=None, m=None):
    o = texto(s, m or CARTEL, None, loc, tam)
    rebota(o, f)
    visible(o, desde=f, hasta=hasta)
    return o


def ondas(loc, f, n=3):
    for i in range(n):
        o = pon(cubos([(math.cos(q * math.tau / 36), 0, math.sin(q * math.tau / 36)) for q in range(36)], (.09,) * 3), CARTEL, None, loc)
        g = f + i * 5
        k(o, g, scale=.2); k(o, g + 14, scale=2.3)
        visible(o, desde=g, hasta=g + 14)


porque, que1, asi, antes1, nunca = t("porque"), t("qué", 1), t("así"), t("antes", 1), t("nunca")

# ---------- 1 y 6: el monstruo se abre y dentro duerme la gata (mismo plató: el final enlaza con el principio) ----------
x = X[0]
plato(x, "14182E")
r, m = llorona("Llorona 1", (x, 0, 2.45))
revela = t("1") - 4
abre(r, m, [(1, 0), (revela, 0), (revela + 5, -.04), (revela + 14, 1.08), (revela + 18, 1), (porque - 1, 1),
            (nunca, 1), (t("1", 1) - 8, 1), (t("1", 1), .0), (FIN, 0)])
g = gata("Gata 1", (x, -.2, 1.85))
caja(mat("Cojin", "7A2E3A", .9), g[0], (.05, -.1, -.08), (1.9, 1.3, .18), .06)
ojos(g, [(t("llora"), True), (porque - 1, False), (t("minecraft", 1), True), (t("1", 1) - 8, False)])
# escala 0 en vez de visible(): visible() pisaría las claves de ojos()
k(g[0], 1, scale=0); k(g[0], revela, scale=0); k(g[0], revela + 10, scale=1); k(g[0], revela + 16, scale=1.2); k(g[0], revela + 24, scale=1.1)
k(g[0], t("1", 1) - 8, scale=1.1); k(g[0], t("1", 1) - 1, scale=.6)
for i, f in enumerate((t("llora") - 30, t("pero"), t("llora"))):
    z = cartel("Z", (x + .5 + i * .35, -1.2, 2.9 + i * .4), .35 + i * .12, max(f, revela + 14), porque)
n1 = compositor("Jugador 1", (x - 1.25, -2.6, -.55))[0]
n1.rotation_euler.z = math.pi
camara(1, [(1, (x, -11.2, 2.6), (x, 0, 1.85)), (revela, (x, -10.4, 2.6), (x, 0, 1.95)), (porque - 1, (x, -9.2, 2.5), (x, 0, 2.0))], 44)

# ---------- 2: el compositor la despierta ----------
x = X[1]
plato(x, "14303A")
despierta, queja = t("despertó"), t("quejó")
mesa = mat("Mesa", "6A4630", .8)
caja(mesa, None, (x + .35, 0, .75), (2.6, 1.3, .18), .04)
for s in (-1, 1):
    caja(mesa, None, (x + .35 + s * 1.15, 0, .35), (.14, 1.1, .7), .02)
g = gata("Gata 2", (x, 0, .84))
ojos(g, [(queja, True)], porque)
for f, loc_, esc in ((porque, (x, 0, .84), 1), (queja - 2, (x, 0, .84), (1.2, 1.2, .75)), (queja + 4, (x, 0, 1.75), (.9, .9, 1.25)),
                     (queja + 11, (x, 0, .84), (1.15, 1.15, .85)), (queja + 16, (x, 0, .84), 1)):
    k(g[0], f, location=loc_, scale=esc)
micro((x + 1.3, -.1, .84))
r, cab, brazos = compositor("Autor 2", (x - 1.4, .1, 0))
r.scale = (1.15,) * 3
for f, gx, gy in ((porque, 0, 0), (despierta - 6, 0, 0), (despierta, -1.5, -.7), (despierta + 5, -1.2, -.7), (despierta + 10, -1.55, -.7), (queja + 4, -.4, -.2), (queja + 12, -2.6, -.2)):
    k(brazos[1], f, rotation_euler=(gx, gy, 0))
cartel("¡MIAU!", (x + .1, -.9, 3.2), .75, queja)
ondas((x + 1.3, -.4, 1.9), t("micrófono"))
camara(porque, [(porque, (x - .2, -9.6, 2.7), (x - .2, 0, 1.6)), (queja, (x - .1, -8.4, 2.5), (x - .1, 0, 1.6)), (queja + 6, (x - .1, -9.2, 2.6), (x - .1, 0, 1.8)), (que1 - 1, (x + .2, -8.2, 2.3), (x + .2, 0, 1.6))], 44)

# ---------- 3: graba la queja ----------
x = X[2]
plato(x, "2A1512")
caja(mesa, None, (x, -.2, .55), (3.6, 1.1, .16), .04)
r, cab, brazos = compositor("Autor 3", (x - .9, .8, 0))
r.scale = (1.25,) * 3
for f in range(que1, asi, 8):
    k(cab, f, rotation_euler=(.1 if (f // 8) % 2 else -.05, 0, .06))
micro((x + .9, -.3, .63))
for i in range(13):                                                      # la onda de la grabación
    o = caja(LAGRIMA, None, (x - 1.5 + i * .25, -.75, 1.0), (.14, .08, .6), .01)
    for f in range(que1, asi, 4):
        k(o, f, scale=(1, 1, .15 + abs(math.sin(i * 1.3 + f * .37)) * (1.3 if f < t("2011") else .5)))
punto = bola(ROJO, None, (x - 1.3, -.6, 3.35), .14)
for i, f in enumerate(range(que1, asi, 9)):
    k(punto, f, scale=.14 if i % 2 == 0 else 0)
cartel("REC", (x - .65, -.6, 3.35), .42, que1 + 3, m=BLANCO)
cartel("C418", (x + .75, -.6, 3.3), .7, t("c418"))
cartel("2011", (x, -1.0, 2.55), .9, t("2011"))
camara(que1, [(que1, (x, -8.8, 2.6), (x, 0, 1.25)), (asi - 1, (x, -8.0, 2.5), (x, 0, 1.4))], 44)    # mira bajo: la onda queda encima de los subtítulos

# ---------- 4: el fantasma del Nether por dentro ----------
x = X[3]
plato(x, "2A0A08")
for i in range(46):
    bola(LAVA, None, (x + random.uniform(-7, 7), random.uniform(-4, 7), .02), (random.uniform(.3, 1.0), random.uniform(.3, .8), .08))
r, m = llorona("Llorona 4", (x, .2, 2.7))
voz = t("voz")
flota(r, asi, voz - 4, .22, 14)
abre(r, m, [(asi, 0), (voz - 4, 0), (voz + 8, 1)])
g = gata("Gata 4", (x, 0, 2.1))
ojos(g, [], asi)
k(g[0], asi, scale=0); k(g[0], voz - 6, scale=0); k(g[0], voz + 4, scale=1)
for f in range(voz + 8, antes1, 12):
    k(g[0], f, scale=1.08 if (f - voz) % 24 < 12 else 1.0)
for i in range(3):
    cartel("Z", (x + .55 + i * .38, -1.3, 3.0 + i * .42), .4 + i * .14, t("sueño") - 12 + i * 6, antes1)
camara(asi, [(asi, (x, -11.5, 3.0), (x, 0, 2.3)), (voz, (x, -10.2, 2.8), (x, 0, 2.3)), (antes1 - 1, (x, -8.6, 2.5), (x, 0, 2.35))], 44)

# ---------- 5: la bola de fuego ----------
x = X[4]
plato(x, "240C0A")
for i in range(30):
    bola(LAVA, None, (x + random.uniform(-7, 7), random.uniform(-4, 7), -.02), (random.uniform(.3, .9), random.uniform(.3, .7), .06))
piedra = mat("Puente", "6E5A52", .9)
tablas = [caja(piedra, None, (x - 2.0 + i * .62, -1.0, .45), (.58, 1.2, .3), .05) for i in range(7)]
r, cab, brazos = compositor("Jugador 5", (x - 1.1, -1.0, .6))
r.scale = (.8,) * 3
ll, m = llorona("Llorona 5", (x + .9, 1.4, 2.45))
ll.scale = (.72,) * 3
flota(ll, antes1, t("otro"), .2, 12)
bolaf, rompe = t("bola"), t("rompa") + 3
fuego = vacio("Bola de fuego", (x + .9, .5, 2.1))
bola(LAVA, fuego, (0, 0, 0), .34)
bola(mat("Fogonazo", "FFB040", .5, 3), fuego, (0, -.12, 0), .24)
k(fuego, bolaf, location=(x + .9, .5, 2.1), scale=.2)
k(fuego, bolaf + 6, location=(x + .8, .2, 2.2), scale=1.2)
k(fuego, rompe, location=(x + .3, -1.0, .7), scale=1.35)
visible(fuego, desde=bolaf, hasta=rompe + 1)
for o in tablas[3:5]:
    visible(o, hasta=rompe + 1)
explosion(x + .3, -.6, rompe, t("tú"), 26)
for f, z in ((rompe, .6), (rompe + 5, 1.7), (rompe + 12, .6)):
    k(r, f, location=(x - 1.1, -1.0, z))
g = gata("Gata 5", (x + .75, -2.0, 0))
siesta = t("siesta")
ojos(g, [(siesta, True)], antes1)
caja(mat("Cojin", "7A2E3A", .9), g[0], (.05, -.1, .02), (1.9, 1.3, .14), .05)
k(g[0], antes1, scale=0); k(g[0], t("tú") - 1, scale=0)
rebota(g[0], t("tú"))
cartel("?", (x - .1, -2.0, 2.4), 1.6, t("otro"))
cam = camara(antes1, [(antes1, (x, -10.6, 3.0), (x, 0, 1.8)), (rompe - 1, (x, -10.2, 3.0), (x, 0, 1.7))], 42)
sacude(cam, rompe, t("tú") - 6)
for f, pos, mira in ((t("tú"), (x + .35, -9.6, 2.4), (x + .35, -1, .5)), (nunca - 1, (x + .35, -8.8, 2.2), (x + .35, -1.5, .55))):   # la gata al centro, sobre los subtítulos
    k(cam, f, location=pos, rotation_euler=(Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler())

# vuelta al plató 1
x = X[0]
vuelta = camara(nunca, [(nunca, (x, -9.2, 2.5), (x, 0, 2.0)), (FIN, (x, -11.2, 2.6), (x, 0, 1.85))], 44)

# ---------- luz, fondo y render ----------
sol = bpy.data.objects.new("Luna", bpy.data.lights.new("Luna", "SUN"))
sol.data.energy, sol.data.angle, sol.data.color = .6, .05, (.6, .75, 1)
sol.rotation_euler = (math.radians(48), math.radians(-18), math.radians(-40))
S.collection.objects.link(sol)
FRIO, FUEGO = (.35, .62, 1), (1, .42, .14)
for x, contra, clave in zip(X, (FUEGO, FRIO, FRIO, FUEGO, FUEGO), ((.86, .9, 1), (1, .9, .8), (1, .86, .76), (.9, .86, 1), (.9, .88, 1))):
    for (lx, ly, lz), mira, e, tam, col in (((-5.5, -5, 5), 1.6, 850, 2.5, clave), ((4.2, 4.2, 4.6), 2, 900, 1.6, contra), ((-4.6, 4, 3.6), 2, 520, 1.6, contra),
                                            ((0, 3, 1.2), None, 420, 5, contra)):
        l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
        l.data.energy, l.data.size, l.data.color = e, tam, col
        l.location = (x + lx, ly, lz)
        destino = Vector((x, 0, mira)) if mira else Vector((x, 11, 4))
        l.rotation_euler = (destino - l.location).to_track_quat("-Z", "Y").to_euler()
        S.collection.objects.link(l)
S.world = bpy.data.worlds.new("Mundo")
S.world.use_nodes = True
fondo = next((n for n in S.world.node_tree.nodes if n.type == "BACKGROUND"), None)
if fondo:
    fondo.inputs[0].default_value, fondo.inputs[1].default_value = (.3, .42, .7, 1), .08
S.frame_start, S.frame_end, S.render.fps = 1, FIN, FPS
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.view_settings.view_transform, S.view_settings.exposure = "AgX", .9
S.view_settings.look = "AgX - High Contrast"
S.eevee.taa_render_samples = 10
S.render.use_motion_blur = False
S.render.image_settings.file_format = "PNG"
S.render.filepath = str(RAIZ / "Render/f_")
S.camera = S.timeline_markers[0].camera
assert [m.frame for m in S.timeline_markers] == sorted(m.frame for m in S.timeline_markers)
assert revela < 3 * FPS, "la gata tiene que verse antes del segundo 3"
bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "Ghast.blend"))
print("OK", FIN, "fotogramas;", [(m.name, m.frame) for m in S.timeline_markers])
