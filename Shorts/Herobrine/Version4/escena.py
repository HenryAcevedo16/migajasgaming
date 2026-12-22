"""Escena 3D del Short de Herobrine. Piezas y utilidades: Shorts/Creeper/Scripts/escena.py; personaje propio, tiempos de Audio/palabras.json.

    blender -b -P Scripts/escena.py                 crea Sombra.blend
    blender -b Sombra.blend -a                      renderiza Render/f_####.png
"""
from pathlib import Path
AQUI = Path(__file__).resolve()
codigo = (AQUI.parents[2] / "Creeper/Scripts/escena.py").read_text(encoding="utf-8")
codigo = codigo[:codigo.index("X = [i * 60")].replace('".,:¿?¡!"', '".,:¿?¡!«»"')
exec(compile(codigo, "piezas", "exec"))          # usa __file__ de este archivo: RAIZ y PAL son los de Herobrine

X = [i * 60 for i in range(11)]
TROZOS = [mat("Muro", "5A4636", .9), mat("Teja", "2E2A30", .9), mat("Puerta", "33241B", .8), AMBAR, MORADO]
CENIZA, TUNICA, OSCURO = mat("Sombra piel", "6B6468", .9), mat("Sombra tunica", "2C3038", .9), mat("Sombra piernas", "1D1B22", .9)
LUZ = mat("Ojos blancos", "FFFFFF", .3, 5)
ROJO, PAPEL = mat("Rotulo", "F01808", .4, .2), mat("Papel", "CDBE9C", .9)


def bloque(m, padre, loc, medidas, nombre="Bloque"):
    n = [max(1, round(q / V)) for q in medidas]
    o = cubos(rejilla(n, lambda *_: True), [2 / q for q in n], nombre)
    return pon(o, m, padre, loc, [q / 2 for q in medidas])


def sombra(nombre, loc, esc=.8):
    """El de los ojos blancos: túnica con capucha y brazos demasiado largos. Mira hacia -Y."""
    r = vacio(nombre, loc)
    r.scale = (esc,) * 3
    piernas, torso, cab = vacio(nombre + " piernas", padre=r), vacio(nombre + " torso", (0, 0, 1.38), r), vacio(nombre + " cabeza", (0, 0, 2.76), r)
    for s in (-1, 1):
        cadera = vacio(nombre + " cadera", (s * .235, 0, 1.38), piernas)
        bloque(OSCURO, cadera, (0, 0, -.69), (.45, .46, 1.38))
    bloque(TUNICA, torso, (0, 0, .69), (.92, .5, 1.38))
    bloque(TUNICA, torso, (0, -.02, -.2), (1.04, .6, .46))              # faldón roto
    brazos = []
    for s in (-1, 1):
        b = vacio(nombre + " brazo", (s * .7, 0, 1.3), torso)
        bloque(TUNICA, b, (0, 0, -.5), (.44, .46, 1.15))
        bloque(CENIZA, b, (0, 0, -1.35), (.4, .42, .58))
        brazos.append(b)
    bloque(CENIZA, cab, (0, 0, .46), (.92, .9, .92))
    bloque(TUNICA, cab, (0, .06, .97), (1.06, 1.0, .23))                # capucha
    for s in (-1, 1):
        bloque(TUNICA, cab, (s * .52, .08, .5), (.115, .92, .92))
    ojos = vacio(nombre + " ojos", (0, -.47, .46), cab)
    for s in (-1, 1):
        caja(LUZ, ojos, (s * .22, 0, 0), (.24, .06, .13))
    caja(NEGRO, cab, (0, -.46, .17), (.36, .04, .08))
    return r, cab, torso, piernas, brazos, ojos


def persona(nombre, loc, ropa="3F6B4E", pelo="3A2618", cascos=False, esc=.62):
    """Jugador de bloques. Mira hacia -Y. Devuelve (raíz, cabeza, brazos)."""
    r = vacio(nombre, loc)
    r.scale = (esc,) * 3
    piel, tela, cab_m, pant = mat("Piel", "B98362", .8), mat("Ropa " + ropa, ropa, .9), mat("Pelo " + pelo, pelo, .9), mat("Pantalon", "4A4038", .9)
    for s in (-1, 1):
        bloque(pant, r, (s * .235, 0, .69), (.45, .46, 1.38))
    bloque(tela, r, (0, 0, 2.07), (.92, .5, 1.38))
    cab = vacio(nombre + " cabeza", (0, 0, 2.76), r)
    bloque(piel, cab, (0, 0, .46), (.92, .92, .92))
    bloque(cab_m, cab, (0, .05, .9), (1.03, 1.03, .3))
    bloque(cab_m, cab, (0, .47, .5), (1.03, .23, .92))
    for s in (-1, 1):
        caja(BLANCO, cab, (s * .23, -.47, .45), (.24, .04, .14))
        caja(NEGRO, cab, (s * .18, -.49, .45), (.12, .04, .14))
    if cascos:
        bloque(NEGRO, cab, (0, 0, 1.12), (1.3, .3, .14))
        for s in (-1, 1):
            bloque(NEGRO, cab, (s * .6, 0, .8), (.12, .25, .7))
            bloque(ROJO, cab, (s * .62, 0, .42), (.25, .5, .5))
    brazos = []
    for s in (-1, 1):
        b = vacio(nombre + " brazo", (s * .7, 0, 2.6), r)
        bloque(tela, b, (0, 0, -.25), (.44, .46, .8))
        bloque(piel, b, (0, 0, -.92), (.42, .44, .55))
        brazos.append(b)
    return r, cab, brazos


def camina(fig, f0, f1, de, a, brazo=(0, 0), paso=6):
    """Pasos pesados de un punto a otro; brazo = ángulo al empezar y al acabar (negativo: hacia delante y arriba)."""
    r, cab, torso, piernas, brazos, ojos = fig
    for i, f in enumerate([*range(f0, f1, paso), f1]):
        u, s = (f - f0) / (f1 - f0), (-1) ** i if f < f1 else 0
        k(r, f, location=Vector(de).lerp(Vector(a), u) + Vector((0, 0, .06 * (i % 2))))
        k(torso, f, rotation_euler=(.1, 0, .07 * s))
        k(cab, f, rotation_euler=(.08, .06 * s, 0))
        for q, pierna, b in zip((1, -1), piernas.children, brazos):
            k(pierna, f, rotation_euler=(.55 * s * q, 0, 0))
            k(b, f, rotation_euler=(brazo[0] + (brazo[1] - brazo[0]) * u - .16 * s * q, 0, 0))


def mano(cam, f0, f1, g=1.0, pasos=0):
    """Cámara en mano: balanceo suave encima de la trayectoria; pasos = altura del bote al andar."""
    for f in range(f0, f1 + 1, 2):
        u, q = f / FPS, f0 * 1.7
        k(cam, f, delta_location=(.05 * g * math.sin(5.1 * u + q), 0, .04 * g * math.sin(7.3 * u + q) - pasos * abs(math.sin(math.pi * 3 * u))),
          delta_rotation_euler=(.009 * g * math.sin(6.1 * u + q), .02 * g * math.sin(4.3 * u + q), .009 * g * math.sin(3.7 * u + q)))


def alza(brazos, f, g, dura=4):
    """Levanta los dos brazos de golpe hasta el ángulo g."""
    for b in brazos:
        k(b, f, rotation_euler=b.rotation_euler.copy())
        k(b, f + dura, rotation_euler=(g, 0, 0))


def pixeles(filas, colores, padre, lado, fondo=0.0):
    """Dibujo de cubos planos: una letra por color; el punto queda vacío."""
    ancho, alto = len(filas[0]), len(filas)
    for letra, m in colores.items():
        cs = [((i - ancho / 2 + .5) * lado, fondo, (alto / 2 - j - .5) * lado) for j, f in enumerate(filas) for i, q in enumerate(f) if q == letra]
        if cs:
            pon(cubos(cs, (lado, .1, lado), "Pixel " + letra, .96), m, padre)


PAISAJE = ["aaaaaaaaaaaa", "aaaaaaaassaa", "aaaaaaaassaa", "aaaaaaaaaaaa", "aaavvaaaaaaa", "aavvvvaaaaaa", "aaavvaaaavva", "aaammaaavvvv",
           "vvvmmvvvvvvv", "vvvvvvvvvvvv", "tttvvvvvtttt", "tttttttttttt"]
CARA = ["nnnnnnnnnnnn", "nnccccccccnn", "nnccccccccnn", "nncggggggcnn", "nncggggggcnn", "nncoogggoocn", "nncoogggoocn", "nncggggggcnn",
        "nncgnnnngcnn", "nnccggggccnn", "ncccccccccnn", "cccccccccccc"]
CARA[5] = CARA[6] = "nncooggoocnn"
PINTURA = {"a": mat("P cielo", "4F86B8", .9), "s": mat("P sol", "F2C14E", .9), "v": mat("P hoja", "4C7A3A", .9), "m": mat("P tronco", "6A4630", .9),
           "t": mat("P tierra", "7A5636", .9), "n": mat("P noche", "14161F", .9), "c": TUNICA, "g": CENIZA, "o": LUZ}


def cuadro(nombre, loc, lado=.2):
    """Devuelve (raíz, paisaje, cara): los dos dibujos se alternan con visible()."""
    r, g = vacio(nombre, loc), 12 * lado / 2
    madera = mat("Marco", "6A4630", .8)
    for s in (-1, 1):
        bloque(madera, r, (s * (g + .1), 0, 0), (.22, .24, 2 * g + .42))
        bloque(madera, r, (0, 0, s * (g + .1)), (2 * g, .24, .22))
    a, b = vacio(nombre + " paisaje", padre=r), vacio(nombre + " cara", padre=r)
    pixeles(PAISAJE, PINTURA, a, lado)
    pixeles(CARA, PINTURA, b, lado)
    return r, a, b


def cuarto(x, color="3A2A20"):
    plato(x, color)
    muro = cubos([(x + (i - 9) * .46, 1.6, (j + .5) * .46) for i in range(19) for j in range(14)], (.46, .3, .46), "Pared", .97)
    pon(muro, mat("Tablones", "5C4330", .9))
    l = bpy.data.objects.new("Antorcha", bpy.data.lights.new("Antorcha", "AREA"))
    l.data.energy, l.data.size, l.data.color, l.location = 260, 1.2, (1, .55, .22), (x + 2.2, -3.2, 4.2)
    l.rotation_euler = (Vector((x, 1.4, 2.2)) - l.location).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(l)


def tabla(nombre, loc, numero, lineas=2):
    """Hoja de notas de versión. Devuelve (raíz, rótulo «HEROBRINE», rótulo «ELIMINADO»)."""
    r = vacio(nombre, loc)
    caja(PAPEL, r, (0, 0, 0), (3.1, .16, 3.3))
    texto(numero, NEGRO, r, (0, -.12, 1.2), .62)
    for i in range(lineas):
        for j, w in enumerate((.9, .5, .8)):
            caja(TUNICA, r, (-.85 + j * .85, -.1, .65 - i * .26), (w * .8, .04, .09))
    return r, texto("HEROBRINE", NEGRO, r, (0, -.12, -.3), .43), texto("ELIMINADO", ROJO, r, (0, -.14, -.92), .45)


def tiembla(o, f, hasta, g=.05):
    base = o.location.copy()
    for i, q in enumerate(range(f, hasta, 2)):
        k(o, q, location=base + Vector((g * (-1) ** i, 0, 0)))


# ---------- 1. «Tu Minecraft nunca tuvo a Herobrine, pero» ----------
x, sig = X[0], t("en")
plato(x, "141A2A")
fig = r, cab, torso, piernas, brazos, ojos = sombra("Sombra 1", (x, 0, 0))
her = t("herobrine")
camina(fig, 5, her - 2, (x, 0, 0), (x, -2.6, 0), (0, -.7), 5)
for o in (cab, torso):
    k(o, 1, rotation_euler=(0, 0, 0))                               # de frente: enlaza con el último fotograma
alza(brazos, her - 2, -2.2)
k(r, her + 3, location=(x, -3.7, 0))
k(cab, her + 3, rotation_euler=(0, 0, 0))
for i, f in enumerate(range(her + 6, sig, 3)):
    k(cab, f, rotation_euler=(0, .1 * (-1) ** i, 0))
h = casa("Casa 1", (x - 2.4, 4.4, 0))
cam = camara(1, [(1, (x, -1.73, 2.6), (x, 0, 2.58)), (4, (x, -1.8, 2.6), (x, 0, 2.58)), (12, (x + .5, -7.0, .4), (x, 0, 1.75)), (her - 2, (x + .4, -7.0, .35), (x, -2.6, 1.7)),
                 (her + 4, (x + .1, -7.0, .45), (x, -3.7, 1.95)), (sig, (x, -6.7, .5), (x, -3.7, 2.0))], 41)
mano(cam, 12, sig, 1.3)
l = bpy.data.objects.new("Luz baja", bpy.data.lights.new("Luz baja", "AREA"))        # desde el suelo, como una linterna
l.data.energy, l.data.size, l.data.color, l.location = 95, .7, (.6, .78, 1), (x + 1.3, -7.2, .5)
l.rotation_euler = (Vector((x, -3.7, 2.3)) - l.location).to_track_quat("-Z", "Y").to_euler()
S.collection.objects.link(l)

# ---------- 2. «en 2011 la versión 1.6.6 borró a ese muerto de tu juego. ¿Cómo y por qué?» ----------
x, a, ver, borra, que, sig = X[1], t("en"), t("1.6.6"), t("borró"), t("cómo"), t("la", 1)
plato(x, "1A1430")
anio, num = texto("2011", ROJO, None, (x, .6, 4.55), 1.25), texto("1.6.6", ROJO, None, (x, .6, 4.55), 1.35)
rebota(anio, a)
visible(anio, hasta=ver)
rebota(num, ver)
visible(num, desde=ver, hasta=que)
fig = r, cab, torso, piernas, brazos, ojos = sombra("Sombra 2", (x, 0, 0), .95)
camina(fig, a, ver, (x, 3.2, 0), (x, 0, 0), (-.3, -1.3))
r.location = (x, 0, 0)
alza(brazos, ver + 6, -2.5, 5)
haz = caja(ROJO, None, (x, -.7, 3.6), (3.2, .07, .07))
visible(haz, desde=ver + 6, hasta=t("muerto") + 10)
fin_b = t("muerto") + 6
for f, z in ((ver + 6, 3.95), (borra, 3.75), (fin_b, 0)):
    k(haz, f, location=(x, -.7, z))
for parte, z in ((cab, 3.05), (torso, 1.95), (piernas, .6)):          # el haz baja y se lleva cada parte
    f = round(borra + (3.75 - z) / 3.75 * (fin_b - borra))
    visible(parte, hasta=f)
    humo(x, -.2, z - .3, f, 9, 1.5, "6B6468", 16, .3)
tiembla(r, ver + 8, fin_b, .035)
for i, f in enumerate(range(ver, borra, 6)):
    k(cab, f, rotation_euler=(0, 0, .12 * (-1) ** i))
duda = texto("?", ROJO, None, (x, -.4, 1.95), 3.2)
rebota(duda, que)
visible(duda, desde=que)
# «¿Cómo y por qué?»: no lo borraron del todo; se alza detrás de la interrogación y la tumba
otra = r2, cab2, torso2, piernas2, brazos2, ojos2 = sombra("Sombra 2b", (x, 2.6, -6.5), 1.45)
visible(r2, desde=que + 2)
alza(brazos2, que + 2, -2.7, 4)
for f, loc in ((que + 3, (x, 2.6, -6.5)), (que + 10, (x, 2.6, .25)), (que + 13, (x, 2.6, 0)), (que + 15, (x, 2.6, 0)), (sig, (x, .2, 0))):
    k(r2, f, location=loc)
for i, f in enumerate(range(que + 8, sig, 3)):
    k(cab2, f, rotation_euler=(.12, .13 * (-1) ** i, 0))
alza(brazos2, que + 15, -1.5, 4)
for f, g, z in ((que + 17, 0, 1.95), (que + 23, 1.45, .3)):
    k(duda, f, rotation_euler=(math.pi / 2 + g, 0, 0), location=(x, -.4 - g, z))
cam = camara(a, [(a, (x + 2.4, -8.6, .8), (x, 0, 2.5)), (ver, (x + .9, -9.4, 1.6), (x, 0, 2.4)), (borra, (x, -9.0, 2.2), (x, 0, 2.2)), (que, (x, -9.2, 1.7), (x, 0, 2.1)),
                 (que + 12, (x, -9.0, 1.2), (x, 0, 2.9)), (sig, (x, -7.6, 1.0), (x, 0, 3.1))], 41)
mano(cam, a, sig, 1.0)

# ---------- 3. «La leyenda: ojos blancos» ----------
x, a, sig = X[2], t("la", 1), t("y", 1)
plato(x, "0E1016")
r, cab, torso, piernas, brazos, ojos = sombra("Sombra 3", (x, 0, 0))
abre = t("ojos")
piedra3, farol = mat("Columna", "2A3A52", .9), mat("Farol", "FF9A3C", .4, 3)
for i in range(6):                                                   # pasillo: sin fondo, el vértigo no se nota
    for q in (-1, 1):
        bloque(piedra3, None, (x + q * 1.45, 1.6 + i * 1.7, 2.6), (.69, .69, 5.2))
        caja(farol, None, (x + q * 1.05, 1.6 + i * 1.7, 3.1), (.16, .3, .42))
for f, s in ((a, .02), (abre, .02), (abre + 3, 1.35), (abre + 6, 1)):
    k(ojos, f, scale=(1, 1, s))
k(cab, a, rotation_euler=(.3, 0, 0))
k(cab, abre + 4, rotation_euler=(0, 0, 0))
cam = camara(a, [(a, (x + .3, -5.6, 2.45), (x, 0, 2.42)), (abre + 2, (x, -5.4, 2.5), (x, 0, 2.5)), (sig, (x, -1.62, 2.56), (x, 0, 2.55))])
for f in range(a, sig + 1):
    u = max(0, (f - abre - 2) / (sig - abre - 2))
    d = 5.0 + (1.24 - 5.0) * u * u * (3 - 2 * u)                    # distancia a la cara; lente / distancia constante
    if f >= abre + 2:
        k(cam, f, location=(x, -.38 - d, 2.56))
    k(cam.data, f, lens=13 * d)
for i, f in enumerate(range(abre + 7, sig, 4)):
    k(cab, f, rotation_euler=(0, .14 * (-1) ** i, 0))

# ---------- 4. «y era el hermano muerto de Notch. Pero Notch nunca tuvo un hermano muerto» ----------
x, a, sig = X[3], t("y", 1), t("en", 1)
plato(x, "15222A")
piedra = mat("Lapida", "4A4852", .95)
lap = vacio("Lapida", (x, -.6, 0))
bloque(piedra, lap, (0, 0, 1.2), (2.5, .46, 2.4))
bloque(piedra, lap, (0, 0, 2.55), (1.8, .46, .35))
texto("HERMANO", BLANCO, lap, (0, -.27, 1.95), .43)
texto("DE NOTCH", BLANCO, lap, (0, -.27, 1.4), .43)
r, cab, torso, piernas, brazos, ojos = sombra("Sombra 4", (x + .1, 1.6, 0), 1.0)
for i, f in enumerate(range(a, t("nunca", 1), 5)):
    for q, b in zip((1, -1), brazos):
        k(b, f, rotation_euler=(-2.6 + .25 * q * (-1) ** i, 0, 0))
    k(cab, f, rotation_euler=(.1, .1 * (-1) ** i, 0))
niega = t("nunca", 1)
k(r, a, location=(x + .1, 1.6, -3.6))
k(r, t("hermano") + 2, location=(x + .1, 1.6, 0))
k(r, niega, location=(x + .1, 1.6, 0))
k(r, niega + 9, location=(x + .1, 1.6, -4.2))
aspa = vacio("Aspa", (x, -1.1, 1.7))
for s in (-1, 1):
    caja(ROJO, aspa, (0, s * .03, 0), (3.1, .1, .3), rot=(0, s * math.radians(42), 0))
rebota(aspa, niega)
visible(aspa, desde=niega)
caen = t("muerto", 2)
k(lap, caen, rotation_euler=(0, 0, 0))
k(lap, caen + 9, rotation_euler=(math.radians(-80), 0, 0))
k(aspa, caen, scale=1)
k(aspa, caen + 4, scale=0)
humo(x, -1.6, .2, caen + 8, 10, 2, "77747C", 16, .2)
camara(a, [(a, (x, -8.6, 2.0), (x, 0, 1.6)), (niega, (x, -8.0, 2.2), (x, 0, 1.9)), (sig, (x, -8.4, 2.4), (x, 0, 1.6))], 41)

# ---------- 5. «En 2010, el streamer Copeland cambió la textura de un cuadro» ----------
x, a, cambia, sig = X[4], t("en", 1), t("textura"), t("entró")
cuarto(x)
r, paisaje, cara = cuadro("Cuadro 5", (x, 1.3, 2.75))
visible(paisaje, hasta=cambia)
visible(cara, desde=cambia)
for f, s in ((cambia - 6, 1), (cambia - 1, (.05, 1, 1)), (cambia + 4, (1.08, 1, 1.08)), (cambia + 8, 1)):   # gira como un naipe
    k(r, f, scale=s)
anio = texto("2010", ROJO, None, (x, -.6, 4.75), .95)
rebota(anio, t("2010"))
visible(anio, desde=t("2010"), hasta=cambia)
n, ncab, brz = persona("Streamer 5", (x + 1.0, -.7, 0), cascos=True)
n.rotation_euler.z = math.radians(158)                              # de espaldas, mirando el cuadro
for f, g in ((a, 0), (t("cambió") - 2, 0), (cambia - 2, -2.3), (cambia + 6, -2.1), (cambia + 14, -.2)):
    k(brz[1], f, rotation_euler=(g, 0, 0))
cam = camara(a, [(a, (x - 3.4, -6.6, 1.0), (x + .3, 0, 2.5)), (t("cambió"), (x - 1.2, -7.4, 1.9), (x, 0, 2.6)), (cambia + 4, (x, -6.4, 2.7), (x, 0, 2.6)), (sig, (x - .2, -5.4, 2.7), (x, 0, 2.6))], 41)
mano(cam, a, sig, .9)
for i, f in enumerate(range(a, t("cambió") - 4, 5)):
    k(brz[0], f, rotation_euler=(-1.5 + .35 * (-1) ** i, 0, 0))
    k(ncab, f, rotation_euler=(.06 * (-1) ** i, 0, .16 * (-1) ** (i // 2)))
k(brz[0], t("cambió") + 2, rotation_euler=(0, 0, 0))

# ---------- 6. «entró a una habitación y gritó» ----------
x, a, grita, sig = X[5], t("entró"), t("gritó"), t("juraban")
cuarto(x)
r, paisaje, cara = cuadro("Cuadro 6", (x + .55, 1.3, 2.9), .17)
visible(paisaje, desde=FIN + 5)
n, ncab, brz = persona("Streamer 6", (x - 2.6, -1.4, 0), cascos=True)
for q in (-1, 1):
    garra = vacio("Garra", (x + .55 + q * .5, 3.2, 2.75))
    bloque(TUNICA, garra, (0, 0, 0), (.4, 1.3, .4))
    bloque(CENIZA, garra, (0, -.95, 0), (.38, .6, .38))
    k(garra, grita - 4, location=garra.location.copy())
    for i, f in enumerate(range(grita + 1, sig, 4)):
        k(garra, f, location=(x + .55 + q * (.5 + .1 * (i % 2)), .7 - .12 * i, 2.75 + .1 * q * (-1) ** i))
boca = caja(NEGRO, ncab, (0, -.48, .17), (.3, .04, .26))
visible(boca, desde=grita)
for i in range(5):
    k(n, a + i * 5, location=(x - 2.6 + .5 * i, -1.4, .14 * (i % 2)), rotation_euler=(0, 0, math.radians(70)))
k(n, grita - 3, location=(x - .68, -1.4, 0), rotation_euler=(0, 0, math.radians(170)))
k(n, grita + 2, location=(x - .68, -2.0, .55), rotation_euler=(0, 0, math.radians(360 + 12)))
k(n, grita + 6, location=(x - .68, -2.2, 0))
for s, b in zip((1, -1), brz):
    k(b, grita - 2, rotation_euler=(0, 0, 0))
    k(b, grita + 2, rotation_euler=(0, s * 2.6, 0))
corte = grita - 3
puerta = vacio("Puerta", (x, -5.4, 0))
madera, negra = mat("Marco", "6A4630", .8), mat("P noche", "14161F", .9)
for q in (-1, 1):
    caja(negra, puerta, (q * 2.9, 0, 2.5), (4, .3, 5))
    bloque(madera, puerta, (q * .98, -.05, 1.8), (.23, .46, 3.6))
caja(negra, puerta, (0, 0, 4.4), (2, .3, 1.6))
bloque(madera, puerta, (0, -.05, 3.7), (2.18, .46, .23))
visible(puerta, hasta=corte)
visible(n, desde=corte)
ojos_n = camara(a, [(a, (x, -8.2, 2.2), (x - .5, 0, 2.0)), (t("habitación") - 2, (x, -5.6, 2.2), (x - 1.4, 1.3, 1.9)), (t("habitación") + 4, (x + .2, -4.4, 2.3), (x + .55, 1.3, 2.85)),
                    (corte, (x + .5, -1.5, 2.75), (x + .55, 1.3, 2.9))], 30)
mano(ojos_n, a, corte, 1.5, .12)
cam = camara(corte, [(corte, (x, -7.8, 2.3), (x, 0, 2.0)), (grita + 3, (x - .2, -6.6, 2.2), (x - .1, 0, 1.95))], 41)
sacude(cam, grita + 3, sig)

# ---------- 7. «Juraban que era real» ----------
x, a, sig = X[6], t("juraban"), t("pero", 2)
plato(x, "2A1512")
for i, (dx, dy, g) in enumerate(((-1.15, -1.3, 14), (1.15, -1.3, -14), (0, -2.0, 0))):
    n, ncab, brz = persona(f"Testigo {i}", (x + dx, dy, 0), ("7A4A3A", "3A5A7A", "3F6B4E")[i], ("3A2618", "141014", "7A5A30")[i])
    n.rotation_euler.z = math.radians(g)
    for s, b in zip((1, -1), brz):
        k(b, a, rotation_euler=(-.3, s * .3, 0))
        k(b, a + 6 + i * 3, rotation_euler=(-.3, s * 2.4, 0))
    tiembla(n, a, sig, .03)
r, cab, torso, piernas, brazos, ojos = sombra("Sombra 7", (x, 2.4, 0), 1.25)
alza(brazos, a + 6, -2.5, 10)
for i, f in enumerate(range(a + 14, sig, 4)):
    k(cab, f, rotation_euler=(.15, .12 * (-1) ** i, 0))
k(r, a, location=(x, 2.4, -2.4))
k(r, a + 14, location=(x, 2.4, 0))
cam = camara(a, [(a, (x + .6, -9.4, .9), (x, 0, 2.3)), (sig, (x + .2, -8.2, .8), (x, 0, 2.5))], 41)
mano(cam, a, sig, 1.2)

# ---------- 8. «pero en el código del juego nunca existió» ----------
x, a, nada, sig = X[7], t("pero", 2), t("nunca", 2), t("lo")
plato(x, "0C1A16")
verde, gris = mat("Codigo", "37D67A", .5, .5), mat("Codigo gris", "3E5A50", .7)
for i in range(11):
    px = -1.75 + .28 * random.choice((0, 1, 2))
    while px < 1.5:
        w = random.choice((.3, .5, .75))
        b = caja(verde if random.random() < .35 else gris, None, (x + px + w / 2, .4, 4.75 - i * .34), (w, .12, .15))
        k(b, a - 1, scale=(0, 1, 1))
        k(b, a + 2 + i * 2, scale=(0, 1, 1))
        k(b, a + 6 + i * 2, scale=1)
        px += w + .14
r, cab, torso, piernas, brazos, ojos = sombra("Sombra 8", (x, 2.0, 0), 1.25)
for i, f in enumerate(range(a, nada, 5)):
    k(cab, f, rotation_euler=(.1, .1 * (-1) ** i, 0))
visible(r, hasta=nada)
humo(x, 3.2, 2.4, nada, 16, 2.2, "6B6468", 18, .6)
lupa = caja(LUZ, None, (x, 0, 4.9), (3.9, .06, .06))
for f, z in ((a, 5.0), (nada - 2, 1.2), (nada + 2, 1.2)):
    k(lupa, f, location=(x, 0, z))
visible(lupa, hasta=nada)
caja(NEGRO, None, (x, -.55, 3.0), (3.5, .1, 1.7), nombre="Panel")
texto("HEROBRINE", LUZ, None, (x, -.7, 3.4), .47).name = "R1"
texto("0 RESULTADOS", ROJO, None, (x, -.7, 2.7), .37).name = "R2"
for q in ("Panel", "R1", "R2"):
    rebota(bpy.data.objects[q], nada)
    visible(bpy.data.objects[q], desde=nada)
camara(a, [(a, (x, -8.8, 2.6), (x, 0, 2.5)), (sig, (x, -7.9, 2.6), (x, 0, 2.5))], 41)

# ---------- 9. «Lo raro: las notas de la 1.6.6 dijeron «Herobrine eliminado». Fue una broma que repitieron durante años» ----------
x, a, her, eli, broma, sig = X[8], t("lo"), t("herobrine", 1), t("eliminado"), t("fue"), t("si")
plato(x, "2E1A12")
hoja, h1, h2 = tabla("Notas", (x, 0, 2.45), "1.6.6")
k(hoja, a, location=(x, 0, 7.5), rotation_euler=(0, .3, 0))
k(hoja, a + 10, location=(x, 0, 2.3), rotation_euler=(0, -.04, 0))
k(hoja, a + 14, location=(x, 0, 2.45), rotation_euler=(0, 0, 0))
for o, f in ((h1, her), (h2, eli)):
    visible(o, desde=f)
    rebota(o, f)
asoma = t("notas")
r, cab, torso, piernas, brazos, ojos = sombra("Sombra 9", (x, .95, -2.6), .95)
for b in brazos:                                                    # sube con los brazos en alto y luego agarra el borde
    for f, g in ((asoma - 3, -3.1), (asoma + 5, -3.1), (asoma + 9, -1.55)):
        k(b, f, rotation_euler=(g, 0, 0))
for f, z in ((asoma - 3, -2.6), (asoma + 5, 1.9), (asoma + 9, 1.75), (eli, 1.75)):
    k(r, f, location=(x, .95, z))
k(cab, asoma + 8, rotation_euler=(0, 0, 0))
for i, f in enumerate(range(asoma + 14, eli - 4, 7)):                # lee la hoja y te vuelve a mirar
    k(cab, f, rotation_euler=((.22, .2, 0, 0)[i % 4], (.15, -.15)[i % 2], (.25, -.25, 0, 0)[i % 4]))
for i, f in enumerate(range(asoma + 16, eli - 2, 4)):                # tamborilea en el borde
    k(brazos[0], f, rotation_euler=(-1.55 - .4 * (i % 2), 0, 0))
    k(brazos[1], f, rotation_euler=(-1.55 - .4 * ((i + 1) % 2), 0, 0))
visible(r, desde=asoma + 2, hasta=eli + 2)
visible(piernas, desde=FIN + 5)
humo(x, .3, 4.3, eli + 2, 16, 2.4, "6B6468", 20, .5)
VERSIONES = ("1.8", "1.9", "1.12", "1.13", "1.20", "1.21")          # las seis citan a Herobrine en sus notas, según minecraft.wiki
for i, v in enumerate(VERSIONES):
    f = t("repitieron") - 4 + i * 5
    o, *_ = tabla("Notas " + v, (0, 0, 0), v)
    px, pz, g = (-.55, .5, -.4, .6, -.2, .15)[i], (2.75, 2.2, 2.0, 2.8, 2.35, 2.5)[i], (.14, -.12, -.1, .1, .06, -.04)[i]
    k(o, f, location=(x + px, -.3 - i * .3, 7.5), rotation_euler=(0, g * 4, 0))
    k(o, f + 6, location=(x + px, -.3 - i * .3, pz), rotation_euler=(0, g, 0))
    visible(o, desde=f)
cam = camara(a, [(a, (x, -8.8, 2.4), (x, 0, 2.3)), (asoma, (x, -8.6, 2.6), (x, 0, 2.6)), (her, (x, -7.4, 2.9), (x, 0, 2.8)), (eli, (x, -7.2, 2.8), (x, 0, 2.7)),
                 (broma, (x, -7.6, 2.4), (x, 0, 2.3)), (sig, (x, -10.2, 2.4), (x, 0, 2.2))], 41)
cam.location = (x, -7.2, 2.8)
sacude(cam, eli, broma - 2)

# ---------- 10. «Si ves ojos blancos, es solo un cuadro» ----------
x, a, sig = X[9], t("si"), t("quieres")
cuarto(x, "1C1620")
r, paisaje, cara = cuadro("Cuadro 10", (x, 1.3, 2.7), .23)
hueco, huye = vacio("Cuadro vacio", padre=r), t("cuadro", 1) + 4
pixeles([fila.translate(str.maketrans("cgo", "nnn")) for fila in CARA], PINTURA, hueco, .23)
visible(hueco, desde=huye)
visible(cara, hasta=huye)
visible(paisaje, desde=FIN + 5)
cam = camara(a, [(a, (x + .8, -8.4, 2.5), (x, 0, 2.4)), (t("es"), (x + .3, -6.6, 2.6), (x, 0, 2.5)), (sig, (x, -5.2, 2.7), (x, 0, 2.6))], 41)
mano(cam, a, sig, .8)

# ---------- 11. «¿Quieres otra leyenda? Deja tu like y suscríbete» ----------
x, a, like, sus = X[10], t("quieres"), t("like"), t("suscríbete")
plato(x, "141A2A")
fig = r, cab, torso, piernas, brazos, ojos = sombra("Sombra 11", (x, 1.4, 0), 1.05)
deja, fuera = t("deja"), FIN - 12
camina(fig, a, deja, (x, 1.4, 0), (x + .8, .2, 0), (-1.2, 0))
k(cab, deja + 5, rotation_euler=(0, .28, 0))
k(cab, fuera - 6, rotation_euler=(0, .28, 0))
k(cab, FIN - 4, rotation_euler=(0, 0, 0))
k(torso, fuera, rotation_euler=(.1, 0, 0))
k(torso, FIN - 4, rotation_euler=(0, 0, 0))
MANO = ["......bb....", ".....bbb....", ".....bbb....", "....bbb.....", "aa.bbbbbbbbb", "aabbbbbbbbbb", "aabbbbllllll", "aabbbbbbbbbb",
        "aabbbblllll.", "aabbbbbbbbb.", "aabbbbllll..", "aa.bbbbbbb.."]
mano = vacio("Like", (x - .75, -1.0, 3.0))
pixeles(MANO, {"a": mat("Puno", "1E6FE0", .5, .3), "b": mat("Mano", "E8A878", .7), "l": mat("Nudillo", "8A5638", .8)}, mano, .135)
boton = vacio("Boton", (x, -1.3, 1.78))
caja(ROJO, boton, (0, 0, 0), (2.5, .2, .56))
texto("SUSCRÍBETE", mat("Letra boton", "FFFFFF", .5, .5), boton, (0, -.14, 0), .33).data.bevel_depth = .003
for o, f in ((mano, t("deja")), (boton, sus - 14)):
    rebota(o, f)
    visible(o, desde=f, hasta=fuera)
for f, s in ((like, 1), (like + 3, 1.3), (like + 8, 1)):
    k(mano, f, scale=s)
for f, s in ((sus, 1), (sus + 3, .86), (sus + 7, 1.08), (sus + 11, 1)):
    k(boton, f, scale=s)
camara(a, [(a, (x, -1.2, 3.35), (x, 1, 3.35)), (a + 5, (x, -1.5, 3.3), (x, 1, 3.3)), (a + 15, (x, -8.4, 2.4), (x, 0, 2.4)), (fuera, (x, -8.4, 2.5), (x, 0, 2.4)),
           (FIN - 2, (x + .8, -2.1, 3.41), (x + .8, 0, 3.39)), (FIN, (x + .8, -2.06, 3.41), (x + .8, 0, 3.39))], 41)

# ---------- luz, fondo y render ----------
FRIO, FUEGO, TIBIO, LUNA = (.35, .62, 1), (1, .42, .14), (1, .88, .78), (.75, .85, 1)
for x, contra, clave, pot in zip(X, (FRIO, FUEGO, FRIO, FRIO, FUEGO, FUEGO, FUEGO, FRIO, FUEGO, FUEGO, FRIO),
                                 (LUNA, TIBIO, LUNA, TIBIO, TIBIO, TIBIO, TIBIO, TIBIO, TIBIO, LUNA, TIBIO), (.6, 1, .35, 1, .7, .8, 1, .8, .8, .45, .8)):
    for (lx, ly, lz), mira, e, tam, col in (((-5.5, -5, 5), 1.6, 780 * pot, 2.5, clave), ((4.2, 4.2, 4.6), 1.8, 900, 1.6, contra), ((-4.6, 4, 3.6), 1.8, 520, 1.6, contra),
                                            ((0, 3, 1.2), None, 420, 5, contra)):
        l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
        l.data.energy, l.data.size, l.data.color, l.location = e, tam, col, (x + lx, ly, lz)
        destino = Vector((x, 0, mira)) if mira else Vector((x, 11, 4))
        l.rotation_euler = (destino - l.location).to_track_quat("-Z", "Y").to_euler()
        S.collection.objects.link(l)
cola = (AQUI.parents[2] / "Creeper/Scripts/escena.py").read_text(encoding="utf-8")
cola = cola[cola.index("w = bpy.data.worlds.new"):].replace("== 9 and", "== 12 and").replace("Pum.blend", "Sombra.blend")
exec(compile(cola, "ajustes", "exec"))
