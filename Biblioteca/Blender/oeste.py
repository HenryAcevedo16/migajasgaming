import bpy as b, math as m, random, json
from mathutils import Vector
from pathlib import Path

SOLO_CPU = False
HORA = 17.4                 # 6 a 18
PLANO = 1                   # 1 a 8
VOZ = ""                    # Carpeta voz opcional
CORTES = []                 # Siete posiciones desde 0 en palabras.json
D = b.data
s = D.scenes.new("Migajas | Paso del Cobre")
b.context.window.scene = s
r = s.render
r.engine = "CYCLES" if SOLO_CPU else ("BLENDER_EEVEE_NEXT" if b.app.version < (5,0,0) else "BLENDER_EEVEE")
if SOLO_CPU:
    s.cycles.device = "CPU"
    s.cycles.samples = 4
    s.cycles.max_bounces = 1
    s.cycles.use_denoising = True
elif hasattr(s, "eevee") and hasattr(s.eevee, "taa_render_samples"):
    s.eevee.taa_render_samples = 16
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080,1920,100
r.fps = 30
s.view_settings.view_transform = "Standard"
r.use_freestyle = True
lineas = s.view_layers[0].freestyle_settings.linesets
trazo = (lineas[0] if len(lineas) else lineas.new("Tinta")).linestyle
trazo.color, trazo.thickness = (.039,.012,.023), 1.65
azar = random.Random(17)
pi = m.pi
V = Vector

def grupo(nombre):
    global g
    g = D.collections.new(nombre)
    s.collection.children.link(g)

def color(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)

def nodo(arbol,tipo):
    return arbol.nodes.new("ShaderNode"+tipo)

tarde = abs(HORA-12)/6
def mezcla(a,c):
    return tuple(x+(y-x)*tarde for x,y in zip(color(a),color(c)))

s.world = D.worlds.new("Cielo del desierto")
s.world.use_nodes = True
w = s.world.node_tree
fondo = next(n for n in w.nodes if n.type=="BACKGROUND")
coord = nodo(w,"TexCoord")
sep = nodo(w,"SeparateXYZ")
grad = nodo(w,"ValToRGB")
w.links.new(coord.outputs["Normal"],sep.inputs[0])
inv = nodo(w,"Math")
inv.operation = "MULTIPLY"
inv.inputs[1].default_value = -1
w.links.new(sep.outputs["Z"],inv.inputs[0])
w.links.new(inv.outputs[0],grad.inputs[0])
w.links.new(grad.outputs[0],fondo.inputs[0])
a,c = grad.color_ramp.elements
a.color = mezcla("fff4d0","ffb34f")
c.position = .69
c.color = mezcla("489fd9","93477c")
grad.color_ramp.elements.new(.23).color = mezcla("8cd9ee","ff7978")

def objeto(nombre,dato,p):
    o = D.objects.new(nombre,dato)
    g.objects.link(o)
    o.location = p
    return o

grupo("Luz")
def sol(nombre,dir,potencia,tono):
    l = D.lights.new(nombre,"SUN")
    l.energy,l.color,l.angle = potencia,tono[:3],.18
    o = objeto(nombre,l,(0,0,12))
    o.rotation_euler = V(dir).to_track_quat("Z","Y").to_euler()

sol("Sol",((HORA-12)/10,.8,1.9-1.57*tarde),3.6,mezcla("fffafa","ffbd82"))
sol("Relleno",(-.5,-.7,1),1.35,color("ffe9ff"))

tinta, madera, miel, crema, hierro = "342132","955034","d08749","ffe2a1","46313c"
cache = {}
def material(h):
    if h not in cache:
        mat = D.materials.new("Pigmento "+h)
        mat.diffuse_color = color(h)
        mat.use_nodes = True
        t = mat.node_tree
        t.nodes.clear()
        luz = h in ("fff1ab","ffb447")
        n = nodo(t,"Emission" if luz else "BsdfDiffuse")
        n.inputs[0].default_value = color(h)
        t.links.new(n.outputs[0],nodo(t,"OutputMaterial").inputs[0])
        cache[h] = mat
    return cache[h]

# Prismas y conos de caras planas, con mallas compartidas.
formas = {}
def pieza(nombre,p,d,h,n=4,k=1,rot=(0,0,0)):
    clave = n,k,h
    if clave not in formas:
        radio = .5 if n!=4 else 2**-.5
        base = [(radio*m.cos((2*i+1)*pi/n),radio*m.sin((2*i+1)*pi/n)) for i in range(n)]
        pts = [(x,y,-.5) for x,y in base]+[(k*x,k*y,.5) for x,y in base]
        caras = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        for i in range(n):
            j = (i+1)%n
            caras.append((i,j,j+n,i+n))
        mesh = D.meshes.new(nombre)
        mesh.from_pydata(pts,[],caras)
        mesh.materials.append(material(h))
        mesh.update()
        formas[clave] = mesh
    o = objeto(nombre,formas[clave],p)
    o.scale,o.rotation_euler = d,rot
    return o

def viga(nombre,a,c,grosor,h,n=4):
    v = V(c)-V(a)
    return pieza(nombre,(V(a)+V(c))/2,(grosor,grosor,v.length),h,n,1,v.to_track_quat("Z","Y").to_euler())

grupo("Camino")
pieza("Tierra",(0,15,-.16),(180,180,.32),"d99559")
for x in (-1,1):
    for i in range(22):
        y = -7+i*2
        for dx,z,ancho,h in [(0,.003,.14,"ae673e"),(.087,.004,.035,"f2b36b")]:
            viga("Surco de rueda",(x+dx+.19*m.sin(y/6),y,z-ancho/2),
                 (x+dx+.19*m.sin((y+2)/6),y+2,z-ancho/2),ancho,h)
for i in range(95):
    x = azar.choice([-1,1])*azar.uniform(1.6,4.5)
    pieza("Grava",(x,azar.uniform(-3,30),.014),(azar.uniform(.06,.27),.12,.075),"ba754c",6,.6)

def casa(lado,y,nombre,h,alto):
    grupo(nombre)
    def tabla(n,x,u,z,dx,du,dz,tono):
        return pieza(n,(lado*x,y+u,z),(dx,du,dz),tono)
    tabla("Fachada",8,0,alto/2,5,7,alto,h)
    tabla("Cornisa",8,0,alto,5.3,7.4,.22,tinta)
    tabla("Frente alto",5.48,0,alto+.36,.22,5.7,.85,h)
    tabla("Remate",5.48,0,alto+.81,.36,6,.15,crema)
    tabla("Porche",4.51,0,.18,2,7.35,.36,madera)
    tabla("Peldaño",3.34,0,.09,.36,2,.18,miel)
    tabla("Tejadillo",4.5,0,3,2.42,7.45,.19,hierro)
    tabla("Alero",3.29,0,2.91,.14,7.46,.24,miel)
    for u in (-3.36,-1.28,1.28,3.36):
        tabla("Poste",3.68,u,1.64,.17,.17,2.64,miel)
        tabla("Base",3.68,u,.57,.26,.26,.45,tinta)
        viga("Riostra",(lado*3.68,y+u,2.35),(lado*3.68,y+u-m.copysign(.52,u),2.93),.12,miel)
    tabla("Marco",5.42,0,1.55,.2,1.65,2.42,crema)
    tabla("Puerta",5.29,0,1.49,.1,1.38,2.26,madera)
    tabla("Junta",5.23,0,1.49,.04,.05,2.26,tinta)
    for u in (-2.18,2.18,0):
        for z in ([1.72,4.18] if u else [4.18]):
            if z>alto-.42: continue
            tabla("Ventana",5.41,u,z,.18,1.46,1.42,tinta)
            tabla("Cristal",5.3,u,z,.07,1.24,1.23,"ffb447")
            tabla("Parteluz",5.24,u,z,.08,.075,1.26,madera)
            tabla("Travesaño",5.24,u,z,.08,1.3,.08,madera)
            tabla("Alféizar",5.24,u,z-.73,.35,1.59,.12,crema)
    # Cartel perpendicular a la fachada, visible desde la calle.
    tabla("Soporte",4.33,-2.94,4.75,2.65,.15,.15,madera)
    for x in (3.45,5.05):
        tabla("Tirante",x,-2.94,4.47,.05,.05,.55,hierro)
    tabla("Borde del rótulo",4.22,-2.94,3.92,2.53,.18,1.04,crema)
    tabla("Rótulo",4.22,-3.05,3.92,2.39,.08,.9,tinta)
    f = D.curves.new(nombre,"FONT")
    f.body,f.align_x,f.align_y,f.size,f.extrude = nombre,"CENTER","CENTER",.47,.012
    f.materials.append(material("fff1ab"))
    objeto("Letras "+nombre,f,(lado*4.22,y-3.11,3.92)).rotation_euler.x = pi/2
    for i in range(1,int(alto*2)):
        tabla("Tablón lateral",8,-3.51,i*.5,5,.035,.035,madera)

casa(-1,11,"SALOON","ad4933",5.4)
casa(1,12,"BANCO","498787",4.8)
casa(-1,19,"TIENDA","dfa74c",4.4)
casa(1,20,"HOTEL","b95b45",6.15)

grupo("Mercancía")
for x,y in [(-3,7.5),(-2.7,8.4),(3,9),(3,17),(-3,21)]:
    pieza("Barril",(x,y,.53),(.81,.81,1.06),miel,12)
    for z in (.1,.53,.96):
        pieza("Aro",(x,y,z),(.85,.85,.088),hierro,12)
for x,y,z in [(2.9,7.2,0),(2.9,8.04,0),(2.9,7.62,.82),(-3,14,0)]:
    pieza("Caja",(x,y,z+.41),(.82,)*3,madera)
    for j in (-1,1):
        viga("Refuerzo",(x-.42,y-.35*j,z+.06),(x-.42,y+.35*j,z+.76),.075,miel)
        viga("Listón",(x-.35*j,y-.42,z+.06),(x+.35*j,y-.42,z+.76),.075,miel)

grupo("Carreta")
X,Y = -2.41,4.5
pieza("Plataforma",(X,Y,.72),(1.23,2.45,.16),madera)
for j in (-1,1):
    for i in range(3):
        pieza("Costado",(X+j*.58,Y,.9+i*.21),(.11,2.45,.18),miel)
        pieza("Testero",(X,Y+j*1.17,.9+i*.21),(1.13,.11,.18),madera)
    viga("Vara",(X+j*.44,Y-1,.68),(X+j*.44,Y-3,.16),.1,madera)
    y = Y+j*.81
    viga("Eje",(X-.89,y,.59),(X+.89,y,.59),.18,hierro,10)
    for x in (X-.76,X+.76):
        def punto(i):
            return (x,y+.54*m.cos(i*pi/8),.59+.54*m.sin(i*pi/8))
        for i in range(16):
            viga("Llanta",punto(i),punto(i+1),.105,tinta)
            if i%2==0: viga("Radio",(x,y,.59),punto(i),.062,miel)

grupo("Torre de agua")
for j in (-1,1):
    for k in (-1,1):
        x,y = 3.9+j*1.32,29+k*1.32
        viga("Pilar",(x,y,0),(x,y,6),.26,madera)
        viga("Cruz",(x,y,.4),(7.8-x,y,5.8),.15,madera)
        viga("Cruz",(x,y,.4),(x,58-y,5.8),.15,madera)
pieza("Tarima",(3.9,29,6),(4.35,4.35,.25),tinta)
pieza("Depósito",(3.9,29,7.75),(4,4,3.3),miel,16)
for z in (6.4,7.75,9.1):
    pieza("Cincho",(3.9,29,z),(4.09,4.09,.15),hierro,16)
pieza("Cubierta",(3.9,29,10),(4.8,4.8,1.3),"a43e31",16,.04)

grupo("Desierto")
for x,y,h in [(2.75,4,2.3),(-2.9,16,2),(-3.3,25,3.8),(6,25,3),(-7,32,4),(1.6,34,1.8)]:
    def rama(a,c,d):
        viga("Cactus",a,c,d,"478065",8)
    rama((x,y,0),(x,y,h),.16*h)
    for j in (-1,1):
        z = h*(.48+j*.1)
        u = x+j*.26*h
        rama((x,y,z),(u,y,z),.11*h)
        rama((u,y,z-.05*h),(u,y,z+.24*h),.11*h)

for fila in range(2):
    for i in range(-6,7):
        h = azar.uniform(6,13)+fila*5
        pieza("Meseta",(i*12,52+fila*21,h/2-.3),(24,20,h),
              ("b35243","a25762")[fila],7,azar.uniform(.14,.56))
pieza("Disco solar",(-6,46,16),(7,7,.18),"fff1ab",48,1,(pi/2,0,0))

grupo("Cámaras")
# El vaquero irá en (0,0,0).
planos = [
    ("Calle principal",(0,-3.3,1.1),(0,0,1.28),20),
    ("Contrapicado",(.42,-2.35,.36),(0,0,1.05),27),
    ("Hacia el saloon",(2.3,-4,1.5),(-3.8,9,2.6),39),
    ("Hacia el banco",(-2.3,-4,1.5),(3.8,10,2.6),39),
    ("Rueda a ras de suelo",(-.55,2.1,.4),(-1.65,3.7,.76),26),
    ("Desde el porche",(-3.1,10,1.65),(4,18,2.8),32),
    ("Torre entre tejados",(0,13,1.3),(3.9,29,5.3),44),
    ("Picado de despedida",(1,-6,6.8),(0,3,.4),32)]
cams = []
for i,(nombre,p,q,mm) in enumerate(planos,1):
    lente = D.cameras.new(nombre)
    lente.lens,lente.sensor_fit,lente.sensor_height = mm,"VERTICAL",36
    cam = objeto(f"{i:02} · {nombre}",lente,p)
    cam.rotation_euler = (V(q)-V(p)).to_track_quat("-Z","Y").to_euler()
    cams.append(cam)
s.camera = cams[PLANO-1]
s.frame_start = 1
s.frame_end = 1200
if VOZ:
    ruta = Path(b.path.abspath(VOZ))
    palabras = json.loads((ruta/"palabras.json").read_text(encoding="utf8"))
    s.frame_end = m.ceil((palabras[-1]["fin"]+.35)*r.fps)
    if CORTES:
        assert len(CORTES)==7 and 0<min(CORTES) and max(CORTES)<len(palabras)
        frames = [1]+[1+round(palabras[i]["ini"]*r.fps) for i in CORTES]
        assert frames == sorted(set(frames))
        for cam,frame in zip(cams,frames):
            s.timeline_markers.new(cam.name,frame=frame).camera = cam
        s.camera = cams[0]
s.frame_set(1)
for area in b.context.screen.areas:
    if area.type=="VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"



# Control de hora editable en Propiedades de escena.
s["Hora"] = float(HORA)
s.id_properties_ui("Hora").update(min=6.0,max=18.0,description="Hora solar del pueblo")
def horario(obj,prop,i,formula):
    d = obj.driver_add(prop,i).driver
    v = d.variables.new()
    v.name = "hora"
    v.targets[0].id_type = "SCENE"
    v.targets[0].id = s
    v.targets[0].data_path = '["Hora"]'
    d.expression = formula

for punto,claro,oscuro in zip(grad.color_ramp.elements,
    ("fff4d0","8cd9ee","489fd9"),("ffb34f","ff7978","93477c")):
    for i in range(3):
        base = color(claro)[i]
        delta = color(oscuro)[i]-base
        horario(punto,"color",i,f"{base}+({delta})*abs(hora-12)/6")
principal = next(o for o in s.objects if o.type=="LIGHT" and o.name.startswith("Sol"))
horario(principal,"rotation_euler",0,"-0.42-0.85*abs(hora-12)/6")
horario(principal,"rotation_euler",2,"(12-hora)*0.095")
horario(next(o for o in s.objects if o.name.startswith("Disco solar")),"location",2,"44-28*abs(hora-12)/6")
for i in range(3):
    base = color("fffafa")[i]
    delta = color("ffbd82")[i]-base
    horario(principal.data,"color",i,f"{base}+({delta})*abs(hora-12)/6")
for area in b.context.screen.areas:
    if area.type=="VIEW_3D":
        sp = area.spaces.active
        sp.camera = s.camera
        sp.overlay.show_overlays = False
        sp.shading.color_type = "MATERIAL"
        sp.region_3d.view_camera_zoom = 9
b.context.view_layer.update()

