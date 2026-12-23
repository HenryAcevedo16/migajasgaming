"""Escena 3D del Short «fin del mundo», versión 2. Piezas: Shorts/Herobrine/Scripts/escena.py (que a su vez usa las del Creeper); personajes propios, tiempos de Audio/palabras.json.

    blender -b -P Scripts/escena.py                               crea Muro.blend
    blender -b Muro.blend -P Scripts/render.py -- 0 2             renderiza Render/f_####.png (mitad 0 de 2)

Cada plano vive en su colección «Plano NN»; render.py solo carga la que toca.
"""
from pathlib import Path
_piezas = (Path(__file__).resolve().parents[2] / "Herobrine/Scripts/escena.py").read_text(encoding="utf-8")
_piezas = _piezas[:_piezas.index("# ---------- 1. ")].replace("exec(compile(codigo", 'codigo = codigo.replace("FIN / FPS - .4", "FIN / FPS - .1")\nexec(compile(codigo')   # esta voz acaba en 29,75 s
exec(compile(_piezas, "piezas_herobrine", "exec"))   # RAIZ y PAL salen de __file__: los de este Short

def caja(m, padre, loc, medidas, bisel=.12, **kw):
    """La del Creeper sin bpy.ops, que se vuelve lento con tantos objetos."""
    o = cubos([(0, 0, 0)], medidas, "Caja", 1)
    o.data.attributes["azar"].data.foreach_set("value", [.5] * 6)
    b = o.modifiers.new("Bisel", "BEVEL")
    b.width, b.segments = .02, 1
    return pon(o, m, padre, loc, **kw)


PASO = 100                                                            # distancia entre platós
L = 1.2                                                               # lado de un bloque del mundo


def pixela(m, lado=.15, fuerza=.62):
    """Textura propia: cada cara se divide en píxeles cuadrados de tono al azar."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    viejo = b.inputs["Base Color"].links[0].from_socket
    tc, quita, resta, div, suelo, ruido, rampa, mz = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "VectorMath", "VectorMath", "VectorMath", "VectorMath", "TexWhiteNoise", "MapRange", "Mix"))
    quita.operation, resta.operation, div.operation, suelo.operation = "SCALE", "SUBTRACT", "SCALE", "FLOOR"
    quita.inputs["Scale"].default_value, div.inputs["Scale"].default_value = .02, 1 / lado
    nt.links.new(tc.outputs["Normal"], quita.inputs[0])
    nt.links.new(tc.outputs["Object"], resta.inputs[0]), nt.links.new(quita.outputs[0], resta.inputs[1])
    nt.links.new(resta.outputs[0], div.inputs[0]), nt.links.new(div.outputs[0], suelo.inputs[0])
    nt.links.new(suelo.outputs[0], ruido.inputs["Vector"]), nt.links.new(ruido.outputs["Value"], rampa.inputs["Value"])
    rampa.inputs["To Min"].default_value, rampa.inputs["To Max"].default_value = 1 - fuerza, 1.15
    mz.data_type, mz.blend_type = "RGBA", "MULTIPLY"
    mz.inputs["Factor"].default_value = 1
    a, c = [q for q in mz.inputs if q.type == "RGBA"]
    nt.links.new(viejo, a), nt.links.new(rampa.outputs[0], c)
    nt.links.new(next(q for q in mz.outputs if q.type == "RGBA"), b.inputs["Base Color"])
    return m


PIEDRA, HIERBA, TIERRA = pixela(mat("Piedra", "50535C", .95)), pixela(mat("Hierba", "2F4A28", .95)), pixela(mat("Tierra", "432F20", .95))
ARENA, NIEVE, CENIZAS = pixela(mat("Arena", "8C6B3C", .95), fuerza=.3), pixela(mat("Nieve", "8FA0BC", .9), fuerza=.2), pixela(mat("Cenizas", "242022", .95))
TRONCO, CARBON, HOJAS = pixela(mat("Tronco", "3C2A1C", .95)), pixela(mat("Carbon", "141112", .95)), pixela(mat("Hojas", "1C3420", .95))
VACIO = mat("Vacio", "010102", 1)
LLAMA, OJO, ORO = mat("Llama", "FF7A14", .4, 2.2), mat("Ojo", "F00000", .3, .62), pixela(mat("Oro", "E0A412", .35), .085, .35)
AVISO, CLARO = mat("Aviso", "E00802", .4, .6), mat("Claro", "E8DCC0", .4, .55)
ROJA = pixela(mat("Piedra roja", "B01208", .8), .2, .5)
ABRIGO, PIEL, BOTA, MOCHILA = mat("Abrigo", "2C3E5C", .9), mat("Piel viajero", "7E573F", .9), mat("Bota", "2A2320", .9), mat("Mochila", "6B4A2C", .9)
VIEJO, PANTALON = mat("Abrigo viejo", "2B3038", .95), mat("Pantalon viajero", "15161C", .95)
BUFANDAS = [mat("Bufanda", "9A1C12", .85), mat("Bufanda", "9A1C12", .85), mat("Bufanda gastada", "6E2018", .9), mat("Bufanda vieja", "4E211C", .95)]
BARBAS = [None, mat("Barba 1", "2E2018", .95), mat("Barba 2", "5A544E", .95), mat("Barba 3", "8E8A84", .95)]
SOMBRA = mat("Eco", "050507", .55)


# ---------- personajes ----------
def raido(m, padre, loc, medidas, falta=0.0):
    """Bloque al que le faltan cubos: ropa rota."""
    n = [max(1, round(q / V)) for q in medidas]
    cs = [c for c in rejilla(n, lambda *_: True) if random.random() >= falta]
    return pon(cubos(cs, [2 / q for q in n], "Raido"), m, padre, loc, [q / 2 for q in medidas])


def caminante(nombre, loc, esc=.8, giro=0.0, edad=0, viento=None):
    """Viajero con capucha, bufanda al viento, mochila y antorcha. Mira hacia -Y; giro=pi, hacia +Y; giro=pi/2, hacia +X.
    edad 0-3: barba, ropa rota y colores gastados. viento = (f0, f1) anima la bufanda."""
    r = vacio(nombre, loc)
    r.scale, r.rotation_euler.z = (esc,) * 3, giro
    tela, buf, falta = (ABRIGO, ABRIGO, VIEJO, VIEJO)[edad], BUFANDAS[edad], (0, .03, .1, .17)[edad]
    piernas, torso, cab = vacio(nombre + " piernas", padre=r), vacio(nombre + " torso", (0, 0, 1.38), r), vacio(nombre + " cabeza", (0, 0, 2.76), r)
    for s in (-1, 1):
        cadera = vacio(nombre + " cadera", (s * .235, 0, 1.38), piernas)
        raido(PANTALON, cadera, (0, 0, -.45), (.45, .46, .92), falta * .6)
        bloque(BOTA, cadera, (0, -.05, -1.14), (.5, .58, .46))
        caja(NEGRO, cadera, (0, 0, -.45), (.4, .4, .9))
    caja(NEGRO, torso, (0, 0, .62), (.84, .46, 1.42))
    raido(tela, torso, (0, 0, .62), (.92, .55, 1.5), falta)
    for q in range(4):                                                # faldón del abrigo, cada tira de un largo
        raido(tela, torso, (-.345 + .23 * q, .02, -.28 - (.06, .16, 0, .12)[q]), (.21, .6, .42), falta * 2)
    bloque(MOCHILA, torso, (0, .5, .75), (.8, .46, 1.04))
    bloque(BOTA, torso, (0, .5, 1.36), (1.06, .3, .26))              # manta enrollada
    bloque(buf, torso, (0, 0, 1.3), (1.08, .74, .24))
    trozo = vacio(nombre + " bufanda", (-.4, .3, 1.32), torso)
    for i in range((5, 5, 4, 3)[edad]):
        raido(buf, trozo, (0, .23, 0), (.3 - .02 * i, .44, .11), falta * 1.5)
        if viento:
            for f in range(viento[0], viento[1] + 3, 3):
                k(trozo, f, rotation_euler=(-.16 + .3 * math.sin(f * .42 - i * .9), 0, .22 * math.sin(f * .3 - i * .8 + 1)))
        trozo = vacio(nombre + " bufanda", (0, .44, 0), trozo)
    brazos = []
    for s in (-1, 1):
        b = vacio(nombre + " brazo", (s * .68, 0, 1.25), torso)
        raido(tela, b, (0, 0, -.4), (.42, .46, 1.04), falta)
        caja(NEGRO, b, (0, 0, -.4), (.34, .38, .98))
        bloque(PIEL, b, (0, 0, -1.08), (.38, .4, .36))
        brazos.append(b)
    bloque(PIEL, cab, (0, 0, .46), (.86, .86, .86))
    raido(tela, cab, (0, .08, .95), (1.08, 1.04, .24), falta * .5)
    raido(tela, cab, (0, .5, .5), (1.08, .23, .92), falta * .5)
    bloque(tela, cab, (0, -.42, .93), (1.08, .16, .16))               # visera: sombra sobre los ojos
    for s in (-1, 1):
        raido(tela, cab, (s * .5, .1, .45), (.115, .9, .92), falta * .5)
        caja(BLANCO, cab, (s * .2, -.44, .47), (.2, .04, .13))
        caja(NEGRO, cab, (s * .17, -.46, .47), (.1, .04, .13))
        caja(BARBAS[max(1, edad)], cab, (s * .2, -.46, .6), (.26, .06, .06), rot=(0, s * -.14, 0))
    if edad:
        largo = (0, .24, .5, .8)[edad]
        raido(BARBAS[edad], cab, (0, -.45, .24 - largo / 2), (.86, .18, largo), .06)
        for s in (-1, 1):
            bloque(BARBAS[edad], cab, (s * .37, -.45, .32), (.12, .14, .3))
    tea = vacio(nombre + " tea", (0, 0, -1.15), brazos[1])
    tea.rotation_euler.x = 1.35
    caja(MOCHILA, tea, (0, 0, .25), (.13, .13, .9))
    caja(LLAMA, tea, (0, 0, .78), (.24, .24, .26))
    luz = bpy.data.objects.new("Tea", bpy.data.lights.new("Tea", "POINT"))
    luz.data.color, luz.data.shadow_soft_size, luz.parent, luz.location = (1, .5, .18), .25, tea, (0, -.35, 1.0)
    luz.data.energy = 190
    S.collection.objects.link(luz)
    brazos[1].rotation_euler.x = -1.35
    return r, cab, torso, piernas, brazos, luz


def anda(fig, f0, f1, de, a, paso=5, inclina=.12, cabeza=True):
    """Camina con la antorcha al frente."""
    r, cab, torso, piernas, brazos, luz = fig
    for i, f in enumerate([*range(f0, f1, paso), f1]):
        u, s = (f - f0) / (f1 - f0), (-1) ** i if f < f1 else 0
        k(r, f, location=Vector(de).lerp(Vector(a), u) + Vector((0, 0, .07 * (i % 2))))
        k(torso, f, rotation_euler=(inclina, 0, .07 * s))
        if cabeza:
            k(cab, f, rotation_euler=(.04, .05 * s, 0))
        for q, pierna in zip((1, -1), piernas.children):
            k(pierna, f, rotation_euler=(.6 * s * q, 0, 0))
        k(brazos[0], f, rotation_euler=(.6 * s, 0, 0))
        k(brazos[1], f, rotation_euler=(-1.35 + .08 * s, 0, 0))
        luz.data.energy = 190 * random.uniform(.8, 1.2)
        luz.data.keyframe_insert("energy", frame=f)


def eco(nombre, loc, f0, f1, esc=1.2, giro=0.0, g=1.0, abre=None, limpia=False):
    """Lo que lo sigue: una copia rota del viajero, sin luz, hecha de trozos que no encajan. abre = fotograma en que abre los ojos; limpia = esquirlas solo por detrás."""
    r = vacio(nombre, loc)
    r.scale, r.rotation_euler.z = (esc,) * 3, giro
    lado, celdas = .23, []
    def parte(cx, cy, cz, w, d, h, falta=.1):
        for i in range(round(w / lado)):
            for j in range(round(d / lado)):
                for l in range(round(h / lado)):
                    if random.random() > falta:
                        celdas.append((cx - w / 2 + (i + .5) * lado, cy - d / 2 + (j + .5) * lado, cz - h / 2 + (l + .5) * lado))
    parte(-.25, 0, .7, .46, .46, 1.4, .25), parte(.25, 0, .8, .46, .46, 1.15, .3)
    parte(0, 0, 2.05, .92, .46, 1.4), parte(0, .45, 2.1, .7, .46, .92, .3)
    parte(-.7, -.1, 1.7, .4, .46, 2.1, .2), parte(.7, -.1, 1.55, .4, .46, 2.3, .2)
    parte(0, 0, 3.3, .92, .92, .92, .04), parte(0, .1, 3.85, 1.15, 1.0, .23, .1)
    for _ in range(26):                                               # esquirlas alrededor
        a = random.uniform(0, math.tau)
        celdas.append((1.25 * math.cos(a) * random.uniform(.8, 1.3), .7 * (abs(math.sin(a)) if limpia else math.sin(a)), random.uniform(.2, 4.4)))
    grupos = [[] for _ in range(7)]
    for c in celdas:
        grupos[min(6, int(c[2] / .62 + random.random() * .5))].append(c)
    trozos = [pon(cubos(q, (lado,) * 3, nombre + " trozo", 1), SOMBRA, r) for q in grupos if q]
    for n, o in enumerate(trozos):                                    # tiembla a saltos, como una imagen rota
        for f in range(f0, f1 + 1, 3):
            salto = random.random() < .16
            k(o, f, location=(g * random.uniform(-1, 1) * (.42 if salto else .035), 0, g * random.uniform(-.04, .04)))
    cara = vacio(nombre + " cara", (0, -.5, 3.36), r)
    for s in (-1, 1):
        caja(OJO, cara, (s * .24, 0, 0), (.3, .07, .15))
    if abre:
        for f, z in ((1, .02), (abre, .02), (abre + 3, 1.5), (abre + 6, 1)):
            k(cara, f, scale=(1 if f >= abre else .02, 1, z))
    for i, f in enumerate(range(max(f0, (abre or 0) + 7), f1, 4)):
        k(cara, f, rotation_euler=(0, .12 * (-1) ** i, 0))
    return r, cara


# ---------- mundo ----------
def campo(x, j0=-14, j1=14, filas=False, medio=15, arriba=None, abajo=None, plano=False):
    """Suelo de bloques. Con filas=True cada fila es un objeto: [(y, objeto)]."""
    def trozo(js, nombre):
        cs = [((i + .5) * L, j * L, -L / 2 - (0 if plano else random.choice((0, 0, 0, .15, .15))) - (0 if plano or abs(i + .5) < 2 else random.choice((0, 0, -.45)))) for i in range(-medio, medio) for j in js]
        o = pon(cubos(cs, (L,) * 3, nombre, .99), arriba or HIERBA, None, (x, 0, 0))
        pon(cubos([(q[0], q[1], q[2] - L) for q in cs], (L,) * 3, nombre + " tierra", .99), abajo or TIERRA, o)
        return o
    if filas:
        return [(j * L, trozo([j], f"Fila {j}")) for j in range(j0, j1)]
    return trozo(range(j0, j1), "Campo")


def matas(x, n, zona, m, alto=(.15, .5), lado=.13, evita=1.3):
    """Hierbajos de cubos: dan escala y pasan rápido junto a la cámara. zona = (x0, x1, y0, y1)."""
    cs = []
    while n:
        px, py = random.uniform(*zona[:2]), random.uniform(*zona[2:])
        if abs(px) < evita and evita:
            continue
        n -= 1
        for _ in range(4):
            qx, qy, h = px + random.uniform(-.25, .25), py + random.uniform(-.25, .25), random.uniform(*alto)
            cs += [(qx, qy, (i + .5) * lado) for i in range(max(1, round(h / lado)))]
    return pon(cubos(cs, (lado,) * 3, "Matas", 1), m, None, (x, 0, 0))


def arbol(x, y, tipo="vivo", alto=5, q=.6):
    """Árbol de bloques: vivo, pino, seco o quemado."""
    madera = CARBON if tipo == "quemado" else TRONCO
    tr = [(0, 0, (i + .5) * q) for i in range(alto)]
    if tipo in ("seco", "quemado"):
        for l, s in ((alto - 2, 1), (alto - 3, -1), (alto - 1, -1)):
            tr += [(s * q * (i + 1), 0, (l + .5 + .5 * i) * q) for i in range(2)]
    pon(cubos(tr, (q,) * 3, "Tronco", 1), madera, None, (x, y, 0))
    if tipo in ("vivo", "pino"):
        cs = []
        for l in range(5):
            radio = (2, 2, 2, 1, 1)[l] if tipo == "vivo" else (3, 2, 2, 1, 0)[l]
            cs += [(i * q, j * q, (alto - 1 + l + .5) * q) for i in range(-radio, radio + 1) for j in range(-radio, radio + 1) if abs(i) + abs(j) < 2 * radio + (random.random() < .4) or radio == 0]
        pon(cubos(cs, (q,) * 3, "Copa", 1), NIEVE if tipo == "pino" else HOJAS, None, (x, y, 0))
    if tipo == "quemado":
        for _ in range(3):
            caja(LLAMA, None, (x + random.uniform(-.3, .3), y - q / 2 - .02, random.uniform(.4, alto * q)), (.12, .06, .12))


def macizo(i, l):
    """Forma del muro: capas deformadas con túneles. i, l = columna y altura en bloques."""
    if i in (12, 13) and l < 4:
        return False                                                  # túnel de entrada
    return math.sin(l * .95 + 1.3 * math.sin(i * .33)) + .9 * math.sin(i * .62 + l * .37) + .35 * math.sin(i * 1.7 - l) > -.62


COLUMNAS, ALTO = 30, 42
CENTRO = 13                                                           # columna que cae en x = 0
HUECOS = [(i, l) for i in range(COLUMNAS) for l in range(1, ALTO) if not macizo(i, l) and not macizo(i, l - 1) and 5 < i < 20]
RESALTE = {(i, l): random.choice((0, 0, 0, 1)) for i in range(COLUMNAS) for l in range(ALTO)}
_mallas = {}


def muro(x, y=9.0, tramos=1, franjas=1, fondo=True):
    """Muro gigante. Devuelve los trozos: [(tramo, franja, raíz)]."""
    out, ancho, alto = [], COLUMNAS / tramos, ALTO / franjas
    for q in range(tramos):
        for w in range(franjas):
            clave = (tramos, franjas, q, w)
            if clave not in _mallas:
                cs = {(i, l) for i in range(round(q * ancho), round((q + 1) * ancho)) for l in range(round(w * alto), round((w + 1) * alto)) if macizo(i, l)}
                p = lambda ii: [((i - CENTRO + .5) * L, (j + .5 - RESALTE[i, l] * .5) * L, (l + .5) * L) for i, l in sorted(ii) for j in range(4)]
                verde = {(i, l) for i, l in cs if not macizo(i, l + 1)}
                _mallas[clave] = []
                for c, m in ((cs - verde, PIEDRA), (verde, HIERBA)):
                    if c:
                        o = cubos(p(c), (L,) * 3, "Muro", .99)
                        o.data.materials.append(m)
                        _mallas[clave].append(o.data)
                        bpy.data.objects.remove(o)
            r = vacio(f"Muro {q} {w}", (x, y, 0))
            for me in _mallas[clave]:
                o = bpy.data.objects.new("Muro", me)
                S.collection.objects.link(o)
                o.parent = r
            out.append((q, w, r))
    if fondo:
        caja(VACIO, None, (x, y + 4 * L + .3, ALTO * L / 2), (COLUMNAS * L + 6, .2, ALTO * L))
    return out


def ojos(x, y, z, f, tam=.3, parpadea=True, hasta=None):
    r = vacio("Ojos", (x, y, z))
    for s in (-1, 1):
        caja(OJO, r, (s * tam * .85, 0, 0), (tam, .06, tam * .5))
    for q, e in ((1, 0), (f, 0), (f + 3, 1.3), (f + 5, 1)):
        k(r, q, scale=(e and 1, 1, e))
    if parpadea:
        for q, e in ((f + 13, 1), (f + 15, .05), (f + 17, 1)):
            k(r, q, scale=(1, 1, e))
    if hasta:
        visible(r, hasta=hasta)
    return r


def ojos_muro(x, y, f0, cuantos, cada, zmin, zmax, tam=.34):
    sitios, usados = [h for h in HUECOS if zmin < h[1] * L < zmax], []
    random.shuffle(sitios)
    for i, l in sitios:                                               # separados: nunca una fila pegada
        if len(usados) < cuantos and all(abs(i - a) > 2 or abs(l - b) > 1 for a, b in usados):
            ojos(x + (i - CENTRO + .5) * L, y + 1.4, l * L, f0 + round(len(usados) * cada), tam)
            usados.append((i, l))


rayo = bpy.data.objects.new("Rayo", bpy.data.lights.new("Rayo", "SUN"))
rayo.data.color, rayo.data.angle, rayo.data.energy = (.72, .84, 1), .02, 0
rayo.rotation_euler = (math.radians(52), 0, math.radians(-28))
S.collection.objects.link(rayo)


def relampago(f, fuerza=8, hasta=FIN):
    """Dos destellos separados: nunca más de 3 por segundo."""
    for q, e in ((f - 1, 0), (f, fuerza), (f + 4, fuerza * .12), (f + 11, fuerza * .75), (f + 24, 0)):
        if q >= 1:
            q, e = (q, e) if q < hasta else (hasta, 0)                # que no se cuele en el plano siguiente
            rayo.data.energy = e
            rayo.data.keyframe_insert("energy", frame=q)


def lluvia(x, f0, f1, n=700, y0=-20, y1=9, cae=.6, copos=False, ancho=9, libre=None):
    lado = (.05, .05, .05) if copos else (.018, .018, .7)
    gotas = [(random.uniform(-ancho, ancho), random.uniform(y0, y1), random.uniform(0, 14 + cae * (f1 - f0))) for _ in range(n)]
    if libre is not None:                                             # sin gotas pegadas a la cámara hasta la y «libre»: tapan la imagen y parpadean
        gotas = [q for q in gotas if q[1] > libre or not -1.3 < q[0] < 2.6]
    o = cubos(gotas, lado, "Lluvia", 1)
    pon(o, mat("Copo", "C8D4E8", .6, .25) if copos else mat("Gota", "7F98C0", .3, .35), None, (x, 0, 0))
    k(o, f0, location=(x, 0, 0)), k(o, f1, location=(x - 1.2, 0, -cae * (f1 - f0)))


def cartel(cam, s, m, tam, alto, f, hasta=None, d=2.4, salta=True):
    """Rótulo pegado a la cámara: siempre legible y por encima de los subtítulos. tam y alto, como si estuviera a 7 m con lente 30."""
    e = d / 7 * 30 / cam.data.lens
    base = vacio("Cartel", (0, alto * e, -d), cam)
    base.scale = (e,) * 3
    o = texto(s, m, base, (0, 0, 0), tam, rot=(0, 0, 0))
    if salta:
        rebota(o, f)
    visible(o, desde=f, hasta=hasta)
    return o


def tiembla_cam(cam, f0, f1, g0, g1):
    for f in range(f0, f1, 2):
        g = g0 + (g1 - g0) * (f - f0) / (f1 - f0)
        k(cam, f, delta_location=(random.uniform(-g, g), 0, random.uniform(-g, g)), delta_rotation_euler=(random.uniform(-g, g) * .06, random.uniform(-g, g) * .12, 0))
    k(cam, f1, delta_location=(0, 0, 0), delta_rotation_euler=(0, 0, 0))


def camara(desde, claves, lente=46):
    """La del Creeper, pero cada giro parte del anterior: sin vueltas al cruzar 180 grados."""
    c = bpy.data.cameras.new(f"Cam {desde}")
    c.lens = lente
    o = bpy.data.objects.new(c.name, c)
    S.collection.objects.link(o)
    antes = None
    for f, pos, mira in claves:
        g = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y")
        antes = g.to_euler("XYZ", antes) if antes else g.to_euler()
        k(o, f, location=pos, rotation_euler=antes)
    S.timeline_markers.new(c.name, frame=desde).camera = o
    return o


def sigue(desde, hasta, donde, lente):
    """Cámara de velocidad constante: donde(u) devuelve (posición, mira) con u de 0 a 1."""
    return camara(desde, [(f, *donde((f - desde) / (hasta - desde))) for f in range(desde, hasta + 1)], lente)


def enfoca(cam, dist, apertura=1.4):
    cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, dist, apertura


def foco(x, pos, mira, e, tam, col, bruma=.01):
    l = bpy.data.objects.new("Foco", bpy.data.lights.new("Foco", "AREA"))
    l.data.energy, l.data.size, l.data.color, l.location = e, tam, col, (x + pos[0], pos[1], pos[2])
    l.data.volume_factor = bruma                                      # cuánto ilumina la niebla: si es alto, el foco se ve
    l.rotation_euler = (Vector((x + mira[0], mira[1], mira[2])) - l.location).to_track_quat("-Z", "Y").to_euler()
    S.collection.objects.link(l)
    return l


AZUL, LUNA, BRASA = (.42, .6, 1), (.62, .76, 1), (1, .4, .13)
next(q for q in OJO.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.05, 0, 0, 1)
NIEBLA = {}


def niebla(x, densidad=.02, color=(.55, .68, 1)):
    if (densidad, color) not in NIEBLA:
        m = bpy.data.materials.new("Niebla")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        sal, vol = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Density"].default_value, vol.inputs["Color"].default_value, vol.inputs["Anisotropy"].default_value = densidad, (*color, 1), .35
        nt.links.new(vol.outputs[0], sal.inputs["Volume"])
        NIEBLA[densidad, color] = m
    o = cubos([(0, 0, 0)], (70, 76, 60), "Niebla", 1)
    pon(o, NIEBLA[densidad, color], None, (x, 6, 26))
    return o


def noche(x, fig=700, fondo=1500, contra=AZUL, clave=LUNA, bruma=.02, tono=(.55, .68, 1)):
    """Clave lateral baja, dos contras, una luz ancha que apenas descubre el muro, estrellas, nubes y niebla."""
    foco(x, (-6.5, -2.5, 5.5), (0, 0, 1.6), fig * .42, 1.6, clave)
    foco(x, (4.4, 4.4, 5), (0, 0, 1.8), 900, 1.6, contra)
    foco(x, (-4.6, 4.2, 4), (0, 0, 1.8), 520, 1.6, contra)
    foco(x, (7, -5, 15), (0, 9, 8), fondo * .6, 6, contra)
    pon(cubos([(random.uniform(-26, 26), 34 + random.random(), random.uniform(1, 52)) for _ in range(190)], (.14,) * 3, "Estrellas", 1), mat("Estrella", "A9BEE8", .4, 1.6), None, (x, 0, 0))
    nubes = [(cx + i * 1.4, 33, cz + j * 1.0) for cx, cz in ((-12, 13), (1, 19), (9, 11), (-5, 26)) for i in range(7) for j in range(2) if random.random() < .8]
    pon(cubos(nubes, (1.4, .6, 1.0), "Nubes", 1), mat("Nube", "1A2030", 1), None, (x, 0, 0))
    if bruma:
        niebla(x, bruma, tono)


def pila(m, x, y, n, f, z, g=.0, sube=6):
    """Columna de bloques del mundo que revienta el suelo en el fotograma f y queda a la altura z."""
    o = pon(cubos([(0, 0, (i + .5) * L - n * L) for i in range(n)], (L,) * 3, "Pila", .99), m, None, (x, y, 0))
    k(o, f, location=(x, y, -.3), rotation_euler=(0, 0, 0)), k(o, f + sube, location=(x, y, z + .35), rotation_euler=(g * .5, g, 0)), k(o, f + sube + 4, location=(x, y, z))
    return o


def cascotes(x, y, f, n, fuerza=1.0, ancho=2.0, ms=None):
    """Bloques pequeños en parábola."""
    for i in range(n):
        q, px, vx, vz = random.uniform(.14, .42), random.uniform(-ancho, ancho), random.uniform(-2.2, 2.2) * fuerza, random.uniform(4, 8.5) * fuerza
        o = pon(cubos([(0, 0, 0)], (q,) * 3, "Cascote", 1), random.choice(ms or (PIEDRA, TIERRA, HIERBA)))
        k(o, f - 1, scale=0, location=(x + px, y, .1)), k(o, f, scale=1)
        for d in range(0, 40, 4):
            s = d / FPS
            k(o, f + d, location=(x + px + vx * s, y - 2.4 * fuerza * s, max(q / 2, .1 + vz * s - 9 * s * s)), rotation_euler=(vx * s * 3, vz * s, 0))


X = iter(range(0, PASO * 60, PASO))
PLANOS = []                                                           # x de cada plano, en orden


def plano():
    x = next(X)
    PLANOS.append(x)
    return x


# ---------- 1. «Tú nunca viste el final de tu Minecraft» ----------
x, sig, fin = plano(), t("pero"), t("final")
campo(x, -22, 14, medio=17), muro(x), noche(x, 600, 700, bruma=.016), foco(x, (-2.5, -9, 4.5), (0, -2, 1.6), 380, 1, LUNA), foco(x, (0, 3, 9), (0, 9, 8), 1500, 5, AZUL)
matas(x, 90, (-9, 9, -17, 7), HOJAS)
fig, azar = caminante("Viajero 1", (x, 0, 0), giro=math.pi, viento=(1, sig)), random.getstate()
corre = lambda f: -3.6 + 5.0 * (f - 1) / (sig - 1)
anda(fig, 1, sig, (x, corre(1), 0), (x, corre(sig), 0), 3, .3)
perse, _ = eco("Eco 1", (x, -9, 0), 1, fin, 1.85, math.pi, 1.0, limpia=True)        # empieza con la figura casi encima de él
k(perse, 1, location=(x - .72, corre(1) - 3.3, .1)), k(perse, 12, location=(x - .5, corre(12) - 2.2, .1))
visible(perse, hasta=13)                                              # la cámara ya mira al otro lado
foco(x, (2.5, 1.5, 3.5), (0, -3.4, 2.2), 22, .8, LUNA)
random.setstate(azar)
for _ in range(11):                                                   # mismo gasto de azar que antes: los demás planos no cambian
    random.uniform(.8, 1.2)
lluvia(x, 1, sig, 900, ancho=8)
relampago(fin, 9)
ojos_muro(x, 9, fin + 9, 10, 1.2, 5, 28, .5)
def vuelo(f):
    """Cara a cara con él, giro de látigo hasta su espalda y, con el rayo, tirón hacia atrás."""
    suave = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (f - a) / (b - a))))
    an, r, atras = math.radians(14 + 166 * suave(4, 18)), 1.75 + 1.7 * suave(3, 19), suave(fin - 2, fin + 9)
    pos = Vector((x + r * math.sin(an), corre(f) + r * math.cos(an), 1.75 - .6 * suave(4, 18))).lerp(Vector((x, -16.6 - 2.8 * suave(fin + 5, sig + 14), 1.6)), atras)
    return pos, Vector((x, corre(f), 2.35)).lerp(Vector((x, 9, 5.8 + .6 * suave(fin + 5, sig + 14))), atras)
cam = camara(1, [(f, *vuelo(f)) for f in range(1, sig + 1)], 24)
mano(cam, 1, sig, .8)

# ---------- 2 a 5. «pero un hombre caminó 14 años hasta verlo»: el mismo paso, de perfil, en cuatro años distintos ----------
a, roto = t("pero"), t("roto")
cortes = [a, a + 17, a + 33, a + 49, roto]
BIOMAS = (("AÑO 1", HIERBA, TIERRA, "vivo", AZUL, .02), ("AÑO 5", ARENA, ARENA, "seco", (1, .62, .3), .02), ("AÑO 9", NIEVE, TIERRA, "pino", (.6, .75, 1), .035), ("AÑO 14", CENIZAS, CARBON, "quemado", (1, .3, .1), .03))
for n, (rot, arriba, abajo, tipo, col, br) in enumerate(BIOMAS):
    x, f0, f1 = plano(), cortes[n], cortes[n + 1]
    campo(x, -5, 20, arriba=arriba, abajo=abajo, medio=17)
    noche(x, 500, 500, contra=col, bruma=br, tono=tuple(.45 + .5 * q for q in col))
    foco(x, (1, -7, 4.5), (0, 0, 1.6), 260, 1.4, col if n in (1, 3) else LUNA)
    m = (HOJAS, TRONCO, NIEVE, CARBON)[n]
    matas(x, 70, (-14, 14, 1.5, 12), m, evita=0), matas(x, 16, (-8, 8, -4.3, -3.2), m, (.3, .9), evita=0)
    for px, py, al in ((-7, 8, 6), (-1.5, 13, 7), (4.5, 9, 5), (8.5, 14, 8), (-11, 15, 7), (1.6, 6, 4)):
        arbol(x + px + n * .8, py, tipo, al)
    if n == 1:                                                        # dunas
        pon(cubos([(px * L, 18 + j * L, (l + .5) * L) for px in range(-14, 15) for j in range(2) for l in range(round(2.4 + 2 * math.sin(px * .5)))], (L,) * 3, "Dunas", .99), ARENA, None, (x, 0, 0))
    if n in (2, 3):
        lluvia(x, f0, f1, 900, -5, 12, .1, True)
    fig = caminante(f"Viajero perfil {n}", (x, 0, 0), giro=math.pi / 2, edad=n, viento=(f0, f1))
    paso = 1.7
    anda(fig, f0, f1, (x - paso / 2, 0, 0), (x + paso / 2, 0, 0), 4, .16)
    ex, ey, ee = ((-6.2, 15, 1.2), (-4.2, 9.5, 1.15), (-3.1, 5.6, 1.1), (-2.0, 2.0, 1.05))[n]
    e, cara = eco(f"Eco perfil {n}", (x + ex, ey, .1), f0, f1, ee, math.pi / 2 - .75)
    k(e, f0, location=(x + ex - .5, ey, .1)), k(e, f1, location=(x + ex + 1.0, ey, .1))
    foco(x, (ex - 2, ey + 3, 4), (ex, ey, 2), 130, 1, col)
    cam = sigue(f0, f1, lambda u: ((x - paso / 2 + paso * u - .35, -6.6 - .15 * n, 1.5), (x - paso / 2 + paso * u - .35, 0, 1.95)), 30)
    cartel(cam, rot, CLARO, .95, 2.35, f0, salta=n == 0)

# ---------- 6. «roto en 2025» ----------
x, a, sig = plano(), roto, t("qué")
campo(x, -14, 14), noche(x, 700, 500, BRASA, bruma=.03, tono=(1, .55, .35)), foco(x, (-2, -9, 1), (0, -2, 1.8), 200, 1.2, LUNA)
anda(caminante("Viajero 6", (x, 0, 0), edad=3, viento=(a, sig)), a, sig, (x, 4.5, 0), (x, -2.6, 0), 3, .26)
for n in range(20):                                                   # el suelo revienta en columnas a su paso
    s, py = (-1) ** n, 9 - n * .62
    pila(random.choice((PIEDRA, TIERRA, PIEDRA)), x + s * random.uniform(2.3, 5.4), py, 6, a - 2 + n, random.uniform(1.6, 5.6), random.uniform(-.2, .2))
cascotes(x, 1.5, a + 3, 18, 1.1, 3), cascotes(x, -2, a + 14, 16, 1.2, 3)
e, _ = eco("Eco 6", (x, 9, 0), a, sig, 2.0, abre=a + 9)
k(e, a, location=(x, 11, -1)), k(e, sig, location=(x + .4, 3.2, 0))
cam = camara(a, [(a, (x + .9, -4.4, .35), (x, 2, 2.6)), (sig, (x + .3, -7.2, .4), (x, 0, 2.9))], 22)
tiembla_cam(cam, a, sig, .3, .08)
cartel(cam, "2025", AVISO, 1.3, 2.5, t("2025"))

# ---------- 7. «¿Qué había y por qué?» ----------
x, a, sig = plano(), t("qué"), t("a")
campo(x, -4, 14, plano=True), muro(x), foco(x, (-4, -1, 6), (0, 9, 3), 420, 2, LUNA), foco(x, (4, 0, 2), (2, 9, 5), 220, 2, AZUL), niebla(x, .03)
foco(x, (0, 5.2, 4.2), (0, 9.5, 1.6), 90, .6, (1, .25, .15))
e, _ = eco("Eco 7", (x, 12.8, 0), a, sig, .98, g=1.3, abre=a + 3)
k(e, a + 13, location=(x, 12.8, 0)), k(e, a + 20, location=(x, 9.6, 0)), k(e, sig, location=(x, 5.0, -.55))
cam = camara(a, [(a, (x + .7, -.6, 1.6), (x, 9, 3.2)), (a + 13, (x + .2, 2.0, 2.1), (x, 9, 2.7)), (sig, (x, 3.2, 2.7), (x, 9, 2.75))], 25)
mano(cam, a, sig, 1.4)
tiembla_cam(cam, a + 14, sig, .05, .3)

# ---------- 8. «A 12 millones de bloques, tu mundo se rompía» ----------
x, a, sig, rompe = plano(), t("a"), t("un", 1), t("rompía")
cerca, lejos = campo(x, -14, 3), campo(x, 3, 16)
noche(x, 500, 0, bruma=.012), foco(x, (-7, 2, 14), (0, 2, 0), 1700, 3, AZUL)
matas(x, 60, (-9, 9, -12, 3), HOJAS)
for px, py in ((-4.2, -3), (3.8, -6), (5, 1.4), (-5.5, 2.2)):
    arbol(x + px, py, "seco", 4)
anda(caminante("Viajero 8", (x, 0, 0), giro=math.pi, viento=(a, sig)), a, rompe - 3, (x, -7, 0), (x, 1.5, 0))
k(lejos, rompe - 5, location=(x, 0, 0)), k(lejos, rompe + 3, location=(x, 4.4, -.4)), k(lejos, sig, location=(x, 7.4, -1.5), rotation_euler=(-.08, .03, 0))
for n in range(46):                                                   # terrones que caen por la grieta
    px, q = (-1) ** n * random.uniform(3.6, 8.5) if n % 5 else random.uniform(-3, 3), random.choice((.5, .8, L))
    o = pon(cubos([(0, 0, 0)], (q,) * 3, "Terron", 1), random.choice((TIERRA, PIEDRA, HIERBA)))
    f, py = rompe - 4 + n % 11, random.uniform(3.4, 5.4)
    k(o, f - 1, scale=0), k(o, f, scale=1, location=(x + px, py, -.4)), k(o, f + 5, location=(x + px, py + .6, 1.1), rotation_euler=(1, .6, 0)), k(o, f + 24, location=(x + px, py + 1.6, -20), rotation_euler=(4, 2, 1))
mirada = vacio("Mirada", (x, 7.0, -6))
for s in (-1, 1):
    caja(OJO, mirada, (s * 2.1, 0, 0), (2.5, 1.2, .2))
for f, e in ((1, 0), (rompe + 4, 0), (rompe + 8, 1.2), (rompe + 11, 1)):
    k(mirada, f, scale=(1 if e else 0, e, 1))
cam = camara(a, [(a, (x + 1.2, -5.0, 27), (x + .6, -3.4, 0)), (rompe - 4, (x + .2, 2.6, 17), (x, 3.4, 0)), (sig, (x, 3.6, 19), (x, 4.4, 0))], 32)
tiembla_cam(cam, rompe - 5, sig, .4, .06)
pasa = t("bloques") + 6
for n in range(14):                                                   # contador de bloques recorridos
    f = a + round((pasa - a) * n / 14)
    cartel(cam, f"{round(12550821 * (n / 14) ** 2.2):,}".replace(",", "."), CLARO, .72, 2.4, f, a + round((pasa - a) * (n + 1) / 14), salta=False)
cartel(cam, "12.550.821", AVISO, .74, 2.4, pasa)

# ---------- 9. «un muro hasta el cielo, lleno de túneles sin luz» ----------
x, a, sig = plano(), t("un", 1), t("notch")
campo(x, -10, 14), muro(x), noche(x, 300, 1500, bruma=.022), foco(x, (-9, -3, 24), (0, 9, 22), 2600, 5, AZUL), foco(x, (8, 1, 12), (0, 9, 14), 900, 3, LUNA)
relampago(a + 2, 6), lluvia(x, a, sig, 900, -6, 8)
caminante("Viajero 9", (x, 4.6, 0), giro=math.pi, viento=(a, sig))
hi, hl = next((i, l) for l in range(18, 27) for i in range(9, 18) if not any(macizo(p, q) for p in (i, i + 1) for q in (l, l - 1)))
hx, hz, tun, luz_f = x + (hi - CENTRO + 1) * L, hl * L, t("túneles"), t("luz")
ojos_muro(x, 9, a + 20, 14, 1.6, 9, 33, .42)
for dx, dz, f, tm in ((0, .1, 3, .52), (-.75, .75, 6, .2), (.8, -.7, 7, .2), (.7, .8, 9, .16), (-.8, -.6, 10, .18)):
    ojos(hx + dx, 13.6, hz + dz, luz_f - 7 + f, tm, False)
cam = camara(a, [(a, (x + .9, .6, .7), (x, 9, 8.5)), (a + 9, (x + .8, 2.2, 2.4), (x, 9, 13)), (a + 26, (x + .4, 3.6, hz * .62), (hx, 9, hz + 4)), (tun - 6, (hx + .3, 3.4, hz - 1.6), (hx, 9, hz + .4)),
                 (tun - 1, (hx + .1, 4.4, hz - .4), (hx, 12, hz)), (tun + 5, (hx, 6.4, hz), (hx, 14, hz)), (luz_f, (hx, 11.0, hz), (hx, 20, hz)), (sig, (hx, 11.7, hz), (hx, 20, hz))], 21)
mano(cam, a, sig, .5)


# ---------- 10. «Notch dijo que era imposible llegar» ----------
x, a, imp, sig = plano(), t("notch"), t("imposible"), t("en", 1)
campo(x, -14, 14), muro(x), noche(x, 700, 900, bruma=.02), foco(x, (0, -6, 9), (0, 4, 7), 2600, 2.5, (1, .8, .72))
matas(x, 50, (-8, 8, -7, 7), HOJAS)
fig = caminante("Viajero 10", (x, 0, 0), giro=math.pi, viento=(a, sig))
anda(fig, a, imp - 2, (x + .5, -4.4, 0), (x + .5, -2.0, 0))
k(fig[2], imp + 1, rotation_euler=(0, 0, 0)), k(fig[2], imp + 5, rotation_euler=(-.28, 0, 0)), k(fig[1], imp + 5, rotation_euler=(-.35, 0, 0))   # se echa atrás
for s, z, f in (("IMPO", 8.9, imp + 3), ("SIBLE", 6.3, imp)):
    o = texto(s, ROJA, None, (x, 4, z), 2.95)
    o.data.extrude = .55
    k(o, f - 7, location=(x, 4, z + 16)), k(o, f, location=(x, 4, z)), k(o, f + 2, location=(x, 4, z + .22)), k(o, f + 5, location=(x, 4, z))
cascotes(x, 3.4, imp, 34, 1.2, 4.5), humo(x, 3, .3, imp, 16, 5, "3A3D45", 26, .5)
cam = camara(a, [(a, (x + .9, -8.4, 2.4), (x + .3, 0, 2.6)), (imp - 3, (x + .2, -8.6, .9), (x, 2, 4.9)), (sig, (x, -10.2, .8), (x, 2, 5.1))], 24)
mano(cam, a, imp, .8)
tiembla_cam(cam, imp, sig, .42, .03)

# ---------- 11. «En 2011, Kurt empezó a caminar» ----------
x, a, sig = plano(), t("en", 1), t("el", 2)
campo(x, -14, 14, plano=True), noche(x, 700, 600, bruma=.028), foco(x, (-3, -8, 3), (0, -2, 1.5), 240, 1.2, LUNA)
matas(x, 60, (-8, 8, -5, 10), HOJAS), [arbol(x + px, py, "vivo", al) for px, py, al in ((-5, 7, 6), (5.4, 9, 7), (-8, 12, 8), (3.6, 13, 6))]
for s, px, py, g in (("I", -3.2, 1, .4), ("M", 2.7, 2.6, -.5), ("P", -2.6, 4.6, 1.2), ("S", 3.1, -1.6, .8), ("E", -4.3, -2.2, -.3)):   # restos de «IMPOSIBLE»
    o = texto(s, ROJA, None, (x + px, py, .32), 2.3, rot=(random.uniform(-.25, .1), random.uniform(-.2, .2), g))
    o.data.extrude = .35
anda(caminante("Viajero 11", (x, 0, 0), viento=(a, sig)), a, sig, (x - .1, 6.4, 0), (x - .35, -6.0, 0), 5)
eco("Eco 11", (x + 1.7, 13, 0), a, sig, 1.25, abre=t("empezó"))
cam = camara(a, [(a, (x + .75, -6.6, .42), (x, 0, 1.7)), (sig - 10, (x + .6, -6.5, .34), (x - .1, 0, 2.3)), (sig, (x + .55, -6.5, .34), (x - .3, -3, 3.0))], 21)
for q in range(6):                                                    # cada pisada sacude la cámara, más cuanto más cerca
    f = a + 10 * q + 5
    if f < sig - 4:
        k(cam, f, delta_location=(0, 0, 0)), k(cam, f + 1, delta_location=(0, 0, .015 * (q + 1))), k(cam, f + 4, delta_location=(0, 0, 0))
cartel(cam, "2011", CLARO, 1.35, 2.4, t("2011"), sig - 17)

# ---------- 12. «El juego borró ese lugar» ----------
x, a, borra, sig = plano(), t("el", 2), t("borró"), t("pero", 1)
campo(x, -18, 24, medio=20), noche(x, 700, 2600, bruma=.012), foco(x, (-9, -8, 16), (0, 9, 14), 3800, 5, AZUL)
anda(caminante("Viajero 12", (x, 0, 0), giro=math.pi, viento=(a, sig)), a, sig, (x - 2.4, -6.2, 0), (x - 2.4, -4.2, 0))
trozos = [q for q in muro(x, tramos=10, franjas=7, fondo=False) if q[2].children]
for q, w, r in trozos:                                                # se borra a mordiscos, de arriba abajo
    f = borra - 3 + round((6 - w) * 3.0 + random.uniform(0, 6))
    k(r, f - 3, location=(x, 9, 0)), k(r, f - 2, location=(x + random.choice((-1.4, 1.4)), 9 - random.uniform(0, 1.5), 0))
    visible(r, hasta=f)
barrido = caja(AVISO, None, (x, 8.2, 40), (46, .1, .16))
k(barrido, borra - 4, location=(x, 8.2, 44)), k(barrido, borra + 21, location=(x, 8.2, -1))
visible(barrido, desde=borra - 4)
cam = camara(a, [(a, (x - 5.4, -15.4, 2.6), (x + .6, 9, 9.6)), (sig, (x - 4.4, -13.6, 2.2), (x + .4, 9, 7.8))], 24)
mano(cam, a, sig, .8)

# ---------- 13. «pero él nunca abandonó la versión vieja» ----------
x, a, ver, sig = plano(), t("pero", 1), t("versión"), t("cuanto")
noche(x, 900, 0, bruma=.02), foco(x, (-3, -10, 5), (0, -3, 1.5), 200, 1.5, LUNA)
f0, f1, y0, y1 = a, sig, 9.0, -6.5
anda(caminante("Viajero 13", (x, 0, 0), edad=1, viento=(a, sig)), f0, f1, (x, y0, 0), (x, y1, 0), 3, .3)
for y, o in campo(x, -20, 14, filas=True):                            # el suelo se cae justo detrás de él
    f = round(f0 + (y0 - (y - 2.2)) / (y0 - y1) * (f1 - f0))
    if f < f1:
        f = max(f0 - 14, f)
        k(o, max(1, f), location=(x, 0, 0), rotation_euler=(0, 0, 0)), k(o, f + 6, location=(x, .6, random.uniform(.9, 1.9)), rotation_euler=(-.1, random.uniform(-.16, .16), 0)), k(o, f + 24, location=(x, 1.6, -15), rotation_euler=(-.7, random.uniform(-.35, .35), 0))
e, _ = eco("Eco 13", (x, 14, 0), f0, f1, 1.12, g=1.4, abre=a + 8)
k(e, f0, location=(x + .4, y0 + 9, .4)), k(e, f1, location=(x - .5, y1 + 4.4, .6))
foco(x, (0, 12, 9), (0, 2, 2), 1300, 2, (1, .2, .12))
cam = sigue(a, sig, lambda u: ((x + 1.5 - .9 * u, y0 - 6.4 + (y1 - y0) * u, 3.4 - .9 * u), (x, y0 + (y1 - y0) * u, 2.15)), 26)
tiembla_cam(cam, a, sig, .05, .16)
cartel(cam, "BETA 1.7.3", CLARO, .72, 2.95, ver)

# ---------- 14. «Cuanto más lejos iba»: muy cerca de la cara ----------
x, a, sig = plano(), t("cuanto"), t("más", 1)
campo(x, -10, 18, arriba=NIEVE), noche(x, 500, 300, bruma=.04), lluvia(x, a, sig, 1500, -6, 9, .09, True, 5)
foco(x, (-1.8, -4.5, 3.2), (0, 0, 2.4), 70, .8, LUNA)
fig = caminante("Viajero 14", (x, 0, 0), .8, edad=2, viento=(a, sig))
anda(fig, a, sig, (x, 1.6, 0), (x, 0, 0), 6, cabeza=False)
fig[5].data.animation_data_clear()
for f in range(a, sig + 1, 4):                                        # tan cerca, la antorcha a plena luz le quema la cara
    fig[5].data.energy = 55 * random.uniform(.75, 1.2)
    fig[5].data.keyframe_insert("energy", frame=f)
for f, g in ((a, (.1, 0, 0)), (a + 12, (.06, .04, 0)), (a + 17, (.02, 0, .5)), (a + 26, (.02, 0, .55)), (sig, (0, .03, .1))):   # nota algo y mira de reojo
    k(fig[1], f, rotation_euler=g)
for s in (-1, 1):
    p = caja(PIEL, fig[1], (s * .2, -.475, .47), (.24, .05, .17))
    visible(p, desde=a + 8, hasta=a + 11)
e, _ = eco("Eco 14", (x - 1.5, 7, 0), a, sig, 1.25, .1, abre=a + 15)
k(e, a, location=(x - 1.5, 7.5, 0)), k(e, sig, location=(x - 1.2, 4.2, 0))
cam = sigue(a, sig, lambda u: ((x + .45 - .2 * u, -1.0 - 1.75 * u, 2.42), (x - .12, 1.6 - 1.6 * u, 2.5)), 40)
enfoca(cam, 2.3, .35)
mano(cam, a, sig, .5)

# ---------- 15. «más temblaba el mundo» ----------
x, a, sig = plano(), t("más", 1), t("14", 1)
noche(x, 800, 900, BRASA, bruma=.025, tono=(1, .6, .4)), foco(x, (-3, -9, 4), (0, -2, 1.6), 650, 1.4, LUNA), foco(x, (0, -8, 12), (0, 6, 2), 2200, 4, BRASA)
sale = lambda f: .05 + .75 * ((f - a) / (sig - a)) ** 1.6
figs = [caminante(f"Viajero 15 {q}", (x, 0, 0), giro=math.pi, edad=2, viento=(a, sig)) for q in range(3)]
for q, fig in enumerate(figs):                                        # la imagen de él se triplica
    anda(fig, a, sig, (x, -3.4, 0), (x, 1.0, 0), 4)
    if q:
        fig[5].data.energy = 0
        fig[5].data.animation_data_clear()
        for f in range(a, sig + 1, 2):
            k(fig[0], f, delta_location=((-1) ** q * sale(f) * random.uniform(.2, 1.5), .15 * q, random.uniform(-.1, .3) * sale(f)))
for y, o in campo(x, -14, 16, filas=True):
    for f in range(a, sig + 1, 3):
        k(o, f, location=(x + 1.3 * random.uniform(-1, 1) * sale(f), 0, random.uniform(-1, .5) * sale(f)), rotation_euler=(0, .06 * random.uniform(-1, 1) * sale(f), 0))
for n in range(16):
    s = (-1) ** n
    o = pila(random.choice((PIEDRA, TIERRA)), x + s * random.uniform(2.4, 6.5), random.uniform(1, 12), 7, a - 4 + n * 2, random.uniform(1.5, 7), random.uniform(-.25, .25))
    z = o.location.z
    for f in range(a + 7 + n * 2, sig + 1, 3):
        k(o, f, location=(o.location.x + random.uniform(-.2, .2), o.location.y, z + random.uniform(-.4, .4)))
luna = caja(mat("Luna", "DCE8FF", .4, 2), None, (x + 2.2, 31, 25), (5, .2, 5))
for f in range(a, sig + 1, 3):
    k(luna, f, location=(x + 2.2 + 5 * random.uniform(-1, 1) * sale(f), 31, 25 + 5 * random.uniform(-1, 1) * sale(f)))
cam = camara(a, [(a, (x + .5, -8.6, .8), (x, 4, 4.0)), (sig, (x - .3, -6.2, .7), (x, 5, 4.4))], 19)
for f in range(a, sig + 1, 2):                                        # el horizonte se tuerce
    k(cam, f, delta_rotation_euler=(random.uniform(-.02, .02) * sale(f), .55 * (f - a) / (sig - a) * math.sin((f - a) * .16) + random.uniform(-.06, .06) * sale(f), 0), delta_location=(random.uniform(-.2, .2) * sale(f), 0, random.uniform(0, .25) * sale(f)))

# ---------- 16. «14 años después»: con sus ojos ----------
x, a, lle = plano(), t("14", 1), t("llegó") - 4
campo(x, -22, 14), muro(x), noche(x, 500, 3200, bruma=.022), foco(x, (-7, -4, 12), (0, 9, 8), 1800, 3, LUNA), lluvia(x, a, lle, 1300, -22, 8, ancho=7, libre=-4), matas(x, 70, (-8, 8, -19, 7), CARBON)
cam = sigue(a, lle, lambda u: ((x + .1, -16 + 9 * u, 2.3), (x, 9, 5.6 + 1.6 * u)), 22)
for f in range(a, lle + 1, 2):
    k(cam, f, delta_location=(.07 * math.sin((f - a) * .42), 0, -.1 * abs(math.sin((f - a) * .42))), delta_rotation_euler=(0, .012 * math.sin((f - a) * .42), 0))
brazo = vacio("Brazo propio", (.42, -.62, -1.25), cam)
brazo.rotation_euler = (.35, 0, .2)
raido(VIEJO, brazo, (0, -.4, .2), (.24, .9, .24), .22), caja(NEGRO, brazo, (0, -.4, .2), (.19, .85, .19)), bloque(PIEL, brazo, (0, .14, .2), (.21, .24, .21))
caja(MOCHILA, brazo, (0, .42, .16), (.07, .72, .07)), caja(LLAMA, brazo, (0, .84, .16), (.13, .14, .13))
l = bpy.data.objects.new("Tea", bpy.data.lights.new("Tea", "POINT"))
l.data.color, l.data.shadow_soft_size, l.parent, l.location = (1, .5, .18), .2, brazo, (0, .95, .35)
S.collection.objects.link(l)
for f in range(a, lle + 1, 3):
    l.data.energy = 120 * random.uniform(.75, 1.2)
    l.data.keyframe_insert("energy", frame=f)
    k(brazo, f, location=(.42 + .02 * math.sin(f * .4), -.62 + .03 * math.sin(f * .8), -1.25))

# ---------- 17. «llegó»: visto desde dentro del túnel ----------
x, a, sig = plano(), lle, t("y", 1)
campo(x, -22, 14, plano=True), muro(x, fondo=False), noche(x, 300, 0, bruma=.03), lluvia(x, a, sig, 700, -8, 8)
foco(x, (0, -16, 9), (0, 8, 2), 3800, 5, (.5, .66, 1), .2)
relampago(a + 4, 5, sig)
fig = caminante("Viajero 17", (x - .35, 5.2, 0), giro=math.pi, edad=3, viento=(a, sig))
anda(fig, a, a + 6, (x - .35, 4.3, 0), (x - .35, 5.2, 0), 3)
eco("Eco 17", (x + .55, -1.6, 0), a, sig, 1.7, math.pi, abre=a + 6)
poste = vacio("Letrero", (x + .75, 6.4, 0))
caja(MOCHILA, poste, (0, 0, .55), (.16, .16, 1.1)), caja(mat("Tabla", "8A6238", .9), poste, (0, .05, 1.4), (1.25, .14, .7))
rot = texto("4-10-2025", NEGRO, poste, (0, .13, 1.4), .215, rot=(math.pi / 2, 0, math.pi))
rot.data.extrude, rot.data.bevel_depth = .01, 0
k(poste, a + 2, location=(x + .75, 6.4, 5)), k(poste, a + 7, location=(x + .75, 6.4, -.1)), k(poste, a + 9, location=(x + .75, 6.4, 0))
foco(x, (0, 10.5, 3.4), (.3, 6, 1.4), 110, .6, (1, .7, .45))
cam = camara(a, [(a, (x + .1, 13.2, 1.5), (x, 4, 2.2)), (sig, (x + .05, 11.4, 1.6), (x, 4, 2.25))], 25)
mano(cam, a, sig, .5)

# ---------- 18. «Y había reunido más de 500.000 dólares»: el oro lo levanta ----------
x, a, din, ayu = plano(), t("y", 1), t("500.000"), t("para")
campo(x, -14, 14), noche(x, 500, 300, BRASA, bruma=.018, tono=(1, .75, .5))
foco(x, (-5, -8, 9), (0, 0, 5), 800, 2.5, (1, .86, .62)), foco(x, (6, -4, 14), (0, 0, 9), 900, 2, (1, .7, .35))
q, alto = .5, 22
torre = pon(cubos([((i - 2) * q, (j - 2) * q, -(l + .5) * q) for i in range(5) for j in range(5) for l in range(alto) if (i in (0, 4) or j in (0, 4) or l == 0) and random.random() > (.0 if l < 2 else .06)], (q,) * 3, "Torre", .96), ORO, None, (x, 0, 0))
fig = caminante("Viajero 18", (x, 0, 0), edad=3, viento=(a, ayu))
cima = lambda f: .3 + 8.6 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (f - a) / (din + 10 - a))))
for f in range(a, ayu + 1, 2):
    k(torre, f, location=(x, 0, cima(f))), k(fig[0], f, location=(x, 0, cima(f)))
for i, f in enumerate(range(a, ayu, 6)):
    k(fig[1], f, rotation_euler=(.25, .06 * (-1) ** i, .3 * (-1) ** (i // 2))), k(fig[4][0], f, rotation_euler=(-.2, -.7 - .2 * (-1) ** i, 0))
for n in range(130):                                                  # lingotes que llueven y se amontonan
    an, d = random.uniform(0, math.tau), random.uniform(1.7, 5.2)
    px, py, lado = d * math.cos(an), d * math.sin(an), random.choice((.3, .4, .5))
    f = a - 12 + round(n * (ayu - a) / 130)
    o = pon(cubos([(0, 0, 0)], (lado,) * 3, "Lingote", 1), ORO)
    z = lado / 2 + random.choice((0, 0, .4)) * (d < 3)
    k(o, max(1, f), location=(x + px, py, 17), rotation_euler=(an, 0, an)), k(o, f + 17, location=(x + px, py, z), rotation_euler=(0, 0, an)), k(o, f + 19, location=(x + px, py, z + .2)), k(o, f + 22, location=(x + px, py, z))
cam = sigue(a, ayu, lambda u: ((x + 5.4 * math.sin(.9 - 1.3 * u), -8.8 * math.cos(.9 - 1.3 * u), 1.0 + 2.4 * u), (x, 0, 1.7 + .72 * cima(a + u * (ayu - a)))), 25)
mano(cam, a, ayu, .5)
for n in range(12):
    f = a + 4 + round((din - a - 4) * n / 12)
    cartel(cam, f"{round(500000 * (n / 12) ** 1.6):,} $".replace(",", "."), CLARO, .72, 2.5, f, a + 4 + round((din - a - 4) * (n + 1) / 12), .9, False)
cartel(cam, "+500.000 $", mat("Oro rotulo", "F0A810", .4, .8), .8, 2.5, din, d=.9)

# ---------- 19. «para ayudar a otros»: se encienden las antorchas ----------
x, a, sig = plano(), t("para"), t("y", 2)
campo(x, -14, 14, medio=16, plano=True), noche(x, 200, 0, bruma=.014, tono=(1, .75, .5)), foco(x, (-7, -6, 13), (0, 0, 0), 900, 3, AZUL)
monton = [((i - 2) * .5, (j - 2) * .5, (l + .5) * .5) for l in range(3) for i in range(l, 5 - l) for j in range(l, 5 - l)]
pon(cubos(monton, (.5,) * 3, "Monton", .96), ORO, None, (x, 0, 0))
caminante("Viajero 19", (x, 0, 1.5), edad=3, viento=(a, sig))
gente = [(3.3, 9, 0), (5.2, 14, .2), (7.2, 18, .1)]
total, n = sum(q[1] for q in gente), 0
for radio, cuantos, fase in gente:
    for i in range(cuantos):
        an = math.tau * i / cuantos + fase
        ropa, pelo = random.choice(("7A4A3A", "3A5A7A", "5E3A66", "3F6B4E", "6B5A2E", "4A4A52")), random.choice(("3A2618", "141014", "7A5A30", "241A16"))
        p, pcab, brz = persona(f"Otro {n}", (x + radio * math.cos(an), radio * math.sin(an), 0), ropa, pelo, esc=.62)
        p.rotation_euler.z = an - math.pi / 2                        # todos lo miran
        f = a + 1 + round(20 * n / total) + random.randint(0, 2)
        brz[1].rotation_euler = (-2.7, 0, 0)
        k(brz[1], f - 1, rotation_euler=(-.2, 0, 0)), k(brz[1], f + 5, rotation_euler=(-2.75, 0, 0))
        llama = vacio("Llamita", (0, 0, -1.45), brz[1])
        caja(MOCHILA, llama, (0, 0, .1), (.12, .12, .6)), caja(LLAMA, llama, (0, 0, -.3), (.3, .3, .32))
        visible(llama, desde=f + 3)
        if radio < 7 or i % 2:
            l = bpy.data.objects.new("Llamita", bpy.data.lights.new("Llamita", "POINT"))
            l.data.color, l.data.shadow_soft_size, l.location = (1, .5, .18), .2, (x + (radio - .5) * math.cos(an), (radio - .5) * math.sin(an), 2.5)
            S.collection.objects.link(l)
            for g, e in ((f + 2, 0), (f + 5, 90), (f + 9, 55)):
                l.data.energy = e
                l.data.keyframe_insert("energy", frame=g)
        n += 1
cam = sigue(a, sig, lambda u: ((x + 1.6 * math.sin(.6 * u), -6.6 - 5.4 * u, 6.2 + 7.2 * u), (x, .2 - 1.2 * u, 1.6)), 27)

# ---------- 20. «¿Y qué hizo al llegar al final?»: algo se asoma por encima de él ----------
x, a, fin, sig = plano(), t("y", 2), t("final", 1), t("seguir")
campo(x, -22, 14, plano=True), muro(x, fondo=False), noche(x, 300, 0, bruma=.05), lluvia(x, a, sig, 900, -10, 7)
foco(x, (8.5, -10, 9), (0, 4, 2), 3200, 3, (.5, .66, 1), .22), foco(x, (-1.6, 9.4, 3.2), (0, 5, 2.3), 60, .6, LUNA)
fig = caminante("Viajero 20", (x, 5.2, 0), giro=math.pi, edad=3, viento=(a, sig))
for i, f in enumerate(range(a, sig + 6, 9)):
    k(fig[2], f, rotation_euler=(.03 * (-1) ** i, 0, 0)), k(fig[1], f, rotation_euler=(.02 + .03 * (-1) ** i, 0, 0))
    fig[5].data.energy = 60 * random.uniform(.7, 1.15)
    fig[5].data.keyframe_insert("energy", frame=f)
e, cara = eco("Eco 20", (x + .5, 2.2, -2.6), a, sig, 1.55, math.pi, g=.8, abre=fin - 4, limpia=True)
k(e, a + 4, location=(x + .5, 1.6, -7)), k(e, fin - 6, location=(x + .28, 3.2, -1.9)), k(e, sig, location=(x + .16, 3.7, -1.55), rotation_euler=(.12, 0, math.pi))
cam = camara(a, [(a, (x + .3, 10.4, 2.3), (x, 5, 2.6)), (sig, (x + .1, 8.4, 2.45), (x + .05, 5, 2.85))], 33)
enfoca(cam, 4.0, 1.0)
mano(cam, a, sig, .5)

# ---------- 21. «Seguir caminando»: el túnel, y la antorcha se apaga ----------
x, a, sig = plano(), t("seguir"), t("tú", 1)
tunel = [((i + .5) * L, j * L, (l + .5) * L) for j in range(-6, 28) for i in range(-4, 4) for l in range(-1, 6) if not (-2 <= i < 2 and 0 <= l < 4) or (i in (-2, 1) and random.random() < .2)]
pon(cubos(tunel, (L,) * 3, "Tunel", .99), PIEDRA, None, (x, 0, 0))
caja(VACIO, None, (x, 34, 3), (14, .2, 14)), niebla(x, .05)
fig = caminante("Viajero 21", (x, 0, 0), giro=math.pi, edad=3, viento=(a, sig))
apaga = a + 19
anda(fig, a, sig, (x, -.6, 0), (x, 7.5, 0), 5)
fig[5].data.animation_data_clear()
for f, e in ((a, 330), (a + 6, 250), (a + 11, 340), (apaga - 3, 260), (apaga, 60), (apaga + 2, 150), (apaga + 4, 0)):
    fig[5].data.energy = e
    fig[5].data.keyframe_insert("energy", frame=f)
for o in fig[4][1].children_recursive:
    if o.type == "MESH" and LLAMA in list(o.data.materials):
        visible(o, hasta=apaga + 4)
azul = foco(x, (-1.2, -5.6, 4.0), (0, 4, 1.5), 260, 1.0, AZUL)
azul.data.keyframe_insert("energy", frame=apaga)
azul.data.energy = 25
azul.data.keyframe_insert("energy", frame=apaga + 5)
grande = vacio("Mirada final", (x, 16, 3.5))
for s in (-1, 1):
    caja(OJO, grande, (s * 1.15, 0, 0), (1.25, .1, .6))
for f, e in ((1, 0), (apaga + 6, 0), (apaga + 9, 1.25), (apaga + 11, 1)):
    k(grande, f, scale=(1 if e else 0, 1, e))
k(grande, apaga + 10, location=(x, 16, 3.5)), k(grande, sig, location=(x, 9.0, 3.85))
roja = foco(x, (0, 14, 2), (0, 0, 2), 0, 2, (1, .05, .03), .14)
for f, e in ((apaga + 6, 0), (apaga + 10, 500), (sig, 900)):
    roja.data.energy = e
    roja.data.keyframe_insert("energy", frame=f)
cam = camara(a, [(a, (x + .5, -4.6, 1.7), (x, 4, 2.4)), (apaga, (x + .1, -2.4, 2.9), (x, 8, 2.6)), (sig, (x, -.4, 3.25), (x, 10, 2.75))], 24)
mano(cam, a, sig, .9, .06)

# ---------- 22. «¿Tú habrías aguantado? Deja tu like y suscríbete» ----------
x, a, deja, like, sus = plano(), t("tú", 1), t("deja"), t("like"), t("suscríbete")
campo(x), muro(x), noche(x, 900, 1300, bruma=.02)
fig = r, cab, torso, piernas, brazos, luz = caminante("Viajero 22", (x, .4, 0), giro=math.pi, edad=3, viento=(a, FIN))
k(r, a + 3, rotation_euler=(0, 0, math.pi)), k(r, a + 10, rotation_euler=(0, 0, 0))
for i, f in enumerate(range(a + 10, sus + 6, 8)):
    k(cab, f, rotation_euler=(0, .06 * (-1) ** i, 0)), k(torso, f, rotation_euler=(.03 * (-1) ** i, 0, .03 * (-1) ** i))
k(cab, sus + 9, rotation_euler=(.18, .2, 0)), k(cab, FIN, rotation_euler=(.2, .24, 0))      # ladea la cabeza: ya no es él
for s in (-1, 1):
    visible(caja(OJO, cab, (s * .2, -.475, .47), (.25, .05, .15)), desde=sus + 7)
relampago(a + 4, 8)
fin_rojo = foco(x, (0, 4.5, 7), (0, 0, 2), 0, 2.5, (1, .06, .03), .15)
for f, e in ((sus + 5, 0), (sus + 9, 2400), (FIN, 2800)):
    fin_rojo.data.energy = e
    fin_rojo.data.keyframe_insert("energy", frame=f)
ojos_muro(x, 9, a + 12, 22, 1.3, 3, 24, .4)
MANO = ["......bb....", ".....bbb....", ".....bbb....", "....bbb.....", "aa.bbbbbbbbb", "aabbbbbbbbbb", "aabbbbllllll", "aabbbbbbbbbb",
        "aabbbblllll.", "aabbbbbbbbb.", "aabbbbllll..", "aa.bbbbbbb.."]
pulgar = vacio("Like", (x, -1.4, 4.55))
pixeles(MANO, {"a": mat("Puno", "1E6FE0", .5, .3), "b": mat("Mano", "D89868", .7, .3), "l": mat("Nudillo", "7A4428", .8, .2)}, pulgar, .125)
boton = vacio("Boton", (x, -1.5, 1.9))
caja(ROJO, boton, (0, 0, 0), (2.6, .2, .58))
texto("SUSCRÍBETE", mat("Letra boton", "FFFFFF", .5, .5), boton, (0, -.14, 0), .34).data.bevel_depth = .003
for o, f in ((pulgar, deja), (boton, sus - 10)):
    rebota(o, f)
    visible(o, desde=f)
for f, s in ((like + 13, 1), (like + 16, 1.25), (like + 21, 1)):
    k(pulgar, f, scale=s)
for f, s in ((sus + 3, 1), (sus + 6, .86), (sus + 10, 1.08), (sus + 14, 1)):
    k(boton, f, scale=s)
cam = camara(a, [(a, (x, -3.4, 2.2), (x, 1, 2.4)), (a + 9, (x + .2, -5.4, 2.4), (x, 0, 2.6)), (FIN, (x, -7.4, 2.2), (x, 0, 2.7))], 32)
mano(cam, a, FIN, .7)

# ---------- fondo, colecciones y render ----------
cola = (Path(__file__).resolve().parents[1].parent / "Creeper/Scripts/escena.py").read_text(encoding="utf-8")
cola = cola[cola.index("w = bpy.data.worlds.new"):].replace("== 9 and", f"== {len(PLANOS)} and").replace("Pum.blend", "Muro.blend").replace("(.3, .42, .7, 1), .08", "(.16, .24, .5, 1), .03")
S.eevee.volumetric_tile_size, S.eevee.volumetric_samples, S.eevee.volumetric_end, S.eevee.use_volumetric_shadows = "8", 48, 70, True
S.eevee.shadow_pool_size = "2048"                                    # con 512 faltaban sombras en los planos de lluvia y antorchas
bpy.context.view_layer.update()
cols = [bpy.data.collections.new(f"Plano {n + 1:02d}") for n in range(len(PLANOS))]
for c in cols:
    S.collection.children.link(c)
for o in list(S.collection.objects):
    if o is not rayo:
        raiz = o
        while raiz.parent:
            raiz = raiz.parent
        cols[min(len(cols) - 1, max(0, round(raiz.location.x / PASO)))].objects.link(o)
        S.collection.objects.unlink(o)
exec(compile(cola, "ajustes", "exec"))
