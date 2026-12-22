import bpy as b
import math as m
from mathutils import Matrix, Vector, Euler

ESCALA = 1.0        # 1.0 = 1.83 m | 1.85 = primer plano en la cámara 01
POSE = "Duelo"      # Duelo, Caminando, Manos arriba

D = b.data
s = b.context.scene
pi = m.pi
if D.objects.get("Vaquero_Raiz") or D.collections.get("Vaquero"):
    raise RuntimeError("El vaquero ya existe. Cambia la acción en Vaquero_Rig.")
if b.context.mode != "OBJECT":
    b.ops.object.mode_set(mode="OBJECT")

c = D.collections.new("Vaquero")
s.collection.children.link(c)
def nuevo(nombre, datos=None):
    o = D.objects.new(nombre, datos)
    c.objects.link(o)
    return o

raiz = nuevo("Vaquero_Raiz")
raiz.empty_display_type = "CIRCLE"
raiz.empty_display_size = .43
rig = nuevo("Vaquero_Rig", D.armatures.new("Esqueleto del vaquero"))
rig.parent = raiz
rig.data.display_type = "STICK"
rig.show_in_front = False
vista = b.context.view_layer
for o in b.context.selected_objects:
    o.select_set(False)
vista.objects.active = rig
rig.select_set(True)
b.ops.object.mode_set(mode="EDIT")

# Todos los huesos comparten ejes locales para facilitar la animación.
def hueso(n,p,padre=None):
    h = rig.data.edit_bones.new(n)
    h.head = p
    h.tail = Vector(p) + Vector((0,.08,0))
    if padre:
        h.parent = rig.data.edit_bones[padre]

hueso("Cadera",(0,0,.73))
hueso("Torso",(0,0,.8),"Cadera")
hueso("Cabeza",(0,-.015,1.48),"Torso")
for l,k in [("D",-1),("I",1)]:
    hueso("Muslo"+l,(k*.114,0,.71),"Cadera")
    hueso("Pierna"+l,(k*.114,0,.414),"Muslo"+l)
    hueso("Bota"+l,(k*.114,0,.12),"Pierna"+l)
    hueso("Brazo"+l,(k*.282,0,1.174),"Torso")
    hueso("Antebrazo"+l,(k*.282,0,.935),"Brazo"+l)
    hueso("Mano"+l,(k*.282,0,.72),"Antebrazo"+l)
b.ops.object.mode_set(mode="OBJECT")

negro,cuero,miel,oro = "342132","75382a","ba6835","ffc45a"
pelo,piel,rojo,marfil = "48232a","dc8652","ab392e","ffe2a1"
azul,verde,acero = "344056","228982","647180"
materiales = {}
def pintura(h):
    if h not in materiales:
        mat = D.materials.new("Vaquero · "+h)
        rgb = tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        mat.diffuse_color = rgb
        mat.use_nodes = True
        t = mat.node_tree
        t.nodes.clear()
        dif = t.nodes.new("ShaderNodeBsdfDiffuse")
        dif.inputs[0].default_value = rgb
        t.links.new(dif.outputs[0],t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
        materiales[h] = mat
    return materiales[h]

# Perfiles de anillos. Cada sección contiene altura y radios X e Y.
def forma(n,p,h,perfil,N=12,r=(0,0,0),ala=False):
    pts,caras = [],[]
    for j,(z,x,y) in enumerate(perfil):
        for i in range(N):
            a = (2*i+1)*pi/N
            u,v = m.cos(a),m.sin(a)
            pts.append((x*u,y*v,z+(.083*u**4 if ala else 0)))
            if j:
                q = (j-1)*N+i
                w = (j-1)*N+(i+1)%N
                caras.append((q,w,w+N,q+N))
    fin = len(pts)
    caras.extend([tuple(reversed(range(N))),tuple(range(fin-N,fin))])
    mesh = D.meshes.new(n)
    mesh.from_pydata(pts,[],caras)
    mesh.materials.append(pintura(h))
    mesh.update()
    o = nuevo(n,mesh)
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = H
    o.matrix_parent_inverse = Matrix.Translation((0,-.08,0))
    o.location = p
    o.rotation_euler = r
    return o

def cilindro(n,p,d,h,r=(0,0,0),N=12,k=1):
    x,y,z = (a/2 for a in d)
    if N==4:
        x,y = x*2**.5,y*2**.5
    return forma(n,p,h,[(-z,x,y),(z,x*k,y*k)],N,r)

def caja(n,p,d,h,r=(0,0,0)):
    return cilindro(n,p,d,h,r,4)

def ovalo(n,p,d,h,r=(0,0,0)):
    x,y,z = (v/2 for v in d)
    return forma(n,p,h,[(z*a,x*f,y*f) for a,f in
        [(-1,.28),(-.68,.78),(-.2,1),(.35,.97),(.8,.68),(1,.23)]],12,r)

def barra(n,a,bp,d,h):
    v = Vector(bp)-Vector(a)
    cilindro(n,(Vector(a)+Vector(bp))/2,(d,d,v.length),h,
             v.to_track_quat("Z","Y").to_euler(),8)

H = "Cadera"
ovalo("Pantalón",(0,0,.005),(.4,.274,.232),azul)
cilindro("Cinturón",(0,0,.044),(.461,.338,.104),cuero,N=16)
caja("Hebilla de latón",(0,-.169,.044),(.139,.032,.09),oro)
caja("Centro de la hebilla",(0,-.19,.044),(.097,.013,.055),cuero)
caja("Rombo de latón",(0,-.2,.044),(.036,.012,.036),oro,(0,pi/4,0))
for i in range(4):
    cilindro("Cartucho",(-.093-i*.025,-.162+i*.014,.045),(.02,.02,.066),oro,N=8)
cilindro("Funda vacía",(-.227,0,-.075),(.094,.135,.234),cuero,(0,.13,0),8,1.48)

H = "Torso"
cilindro("Camisa",(0,0,.225),(.397,.28,.46),marfil,k=1.29)
forma("Poncho granate",(0,0,0),rojo,[
    (.042,.354,.218),(.32,.351,.211),(.414,.29,.17),(.48,.133,.128)],16)
for z,h,a in [(.064,negro,.026),(.099,oro,.032),(.129,marfil,.012)]:
    cilindro("Cenefa del poncho",(0,0,z),(.716,.445,a),h,N=16)
for i in range(-2,3):
    caja("Bordado",(i*.104,-.217+.011*i*i,.176),(.051,.014,.051),
         oro if i==0 else marfil,(0,pi/4,0))
cilindro("Cuello",(0,0,.477),(.235,.228,.183),piel)
ovalo("Pañuelo turquesa",(0,-.028,.456),(.44,.396,.142),verde)
cilindro("Punta del pañuelo",(0,-.208,.359),(.031,.034,.185),verde,N=8,k=7)
ovalo("Broche",(0,-.254,.408),(.075,.038,.072),oro)

H = "Cabeza"
ovalo("Cabello",(0,.043,.019),(.512,.456,.478),pelo)
ovalo("Rostro",(0,-.04,.012),(.48,.434,.466),piel)
ovalo("Barba",(0,-.093,-.119),(.465,.393,.286),pelo)
for j in (-1,1):
    ovalo("Oreja",(j*.241,-.034,-.019),(.09,.083,.139),piel)
    ovalo("Patilla",(j*.209,-.135,-.05),(.054,.083,.193),pelo)
    ovalo("Ojo",(j*.093,-.238,.035),(.133,.054,.087),marfil)
    ovalo("Iris",(j*.084,-.265,.033),(.058,.024,.072),negro)
    ovalo("Destello",(j*.084-.009,-.278,.047),(.015,.009,.018),"fff9e7")
    ovalo("Ceja",(j*.093,-.256,.086),(.171,.046,.045),pelo,(0,-j*.25,0))
    ovalo("Bigote",(j*.075,-.293,-.088),(.184,.076,.068),negro,(0,j*.27,0))
ovalo("Nariz",(0,-.264,-.021),(.098,.106,.102),"cd693c")
barra("Sonrisa",(-.052,-.295,-.137),(.057,-.295,-.127),.014,marfil)
forma("Ala curvada",(0,0,.13),miel,[(-.019,.426,.356),(.016,.426,.356)],32,ala=True)
forma("Copa del sombrero",(0,0,.13),cuero,[
    (.01,.274,.257),(.174,.233,.218),(.21,.2,.196),(.18,.129,.129)],20)
cilindro("Cinta del sombrero",(0,0,.207),(.555,.516,.056),negro,N=20,k=.96)
caja("Insignia",(0,-.259,.208),(.06,.015,.06),oro,(0,pi/4,0))

for l,k in [("D",-1),("I",1)]:
    H = "Muslo"+l
    cilindro("Muslo "+l,(0,0,-.145),(.173,.205,.35),azul,k=1.17)
    H = "Pierna"+l
    cilindro("Pernera "+l,(0,0,-.1),(.157,.165,.257),azul,k=1.14)
    cilindro("Caña de bota "+l,(0,0,-.206),(.174,.185,.246),cuero,k=1.12)
    cilindro("Borde de bota "+l,(0,0,-.096),(.202,.216,.045),miel)
    H = "Bota"+l
    ovalo("Bota "+l,(0,-.063,-.025),(.203,.358,.15),cuero)
    cilindro("Suela "+l,(0,-.063,-.092),(.212,.37,.042),negro)
    caja("Tacón "+l,(0,.05,-.093),(.146,.116,.048),negro)
    barra("Soporte de espuela",(0,.074,-.005),(0,.168,-.015),.024,acero)
    for i in range(4):
        caja("Espuela "+l,(0,.168,-.015),(.024,.103,.016),oro,(i*pi/4,0,0))
    H = "Brazo"+l
    cilindro("Manga "+l,(0,0,-.12),(.153,.161,.276),rojo,k=1.14)
    H = "Antebrazo"+l
    ovalo("Codo "+l,(0,0,0),(.153,.151,.139),rojo)
    cilindro("Antebrazo "+l,(0,0,-.099),(.12,.13,.237),marfil,k=1.16)
    cilindro("Brazal "+l,(0,0,-.177),(.147,.157,.089),cuero)
    cilindro("Ribete "+l,(0,0,-.148),(.153,.163,.019),oro)
    H = "Mano"+l
    ovalo("Guante "+l,(0,0,-.061),(.143,.143,.165),miel)
    ovalo("Pulgar "+l,(-k*.048,-.051,-.05),(.069,.073,.102),miel)
    for i in range(3):
        ovalo("Dedo "+l,(k*.024,-.049,-.056-i*.027),(.087,.065,.034),miel)

H = "ManoD"
caja("Empuñadura",(0,-.035,-.066),(.062,.18,.069),cuero,(.26,0,0))
caja("Armazón del revólver",(0,-.11,-.103),(.074,.099,.148),acero)
cilindro("Tambor",(0,-.121,-.153),(.108,.102,.108),negro)
cilindro("Cañón",(0,-.132,-.273),(.057,.057,.205),acero)
cilindro("Boca del cañón",(0,-.132,-.375),(.042,.042,.005),negro)
caja("Mira",(0,-.165,-.354),(.019,.024,.029),oro)

# Acciones estáticas en el esqueleto, independientes de la raíz.
rig.animation_data_create()
acciones = {}
for nombre in ("Duelo","Caminando","Manos arriba"):
    act = D.actions.new("Vaquero | "+nombre)
    act.use_fake_user = True
    acciones[nombre] = act
    rig.animation_data.action = act
    for p in rig.pose.bones:
        p.rotation_mode = "XYZ"
        p.matrix_basis = Matrix.Identity(4)

    def giro(n,x=0,y=0,z=0):
        rig.pose.bones[n].rotation_euler = Euler(tuple(map(m.radians,(x,y,z))))

    def nivelar(n,padres,z=0):
        q = Matrix.Identity(3)
        for padre in padres:
            q = q @ rig.pose.bones[padre].rotation_euler.to_matrix()
        rig.pose.bones[n].rotation_euler = (q.transposed() @ Matrix.Rotation(m.radians(z),3,"Z")).to_euler()

    for l,k in [("D",-1),("I",1)]:
        paso = nombre=="Caminando"
        giro("Muslo"+l,21*k if paso else -6,-k*(5 if paso else 14))
        giro("Pierna"+l,-10 if paso and k<0 else 0)
        nivelar("Bota"+l,["Muslo"+l,"Pierna"+l],k*10)
        if nombre=="Duelo":
            giro("Brazo"+l,-5 if k<0 else -14,-k*(24 if k<0 else 39))
            giro("Antebrazo"+l,-14 if k<0 else -53,-11 if k<0 else 85)
        elif paso:
            giro("Brazo"+l,24*k,-k*18)
            giro("Antebrazo"+l,-19,k*7)
        else:
            giro("Brazo"+l,-12,-k*106)
            giro("Antebrazo"+l,0,-k*65)
        if nombre!="Manos arriba":
            nivelar("Mano"+l,["Brazo"+l,"Antebrazo"+l])
    giro("Cabeza",4,0,-2 if nombre=="Duelo" else 0)
    vista.update()
    tobillos = [rig.pose.bones["Bota"+l].head.z for l in "DI"]
    rig.pose.bones["Cadera"].location.z = .117-min(tobillos)
    for p in rig.pose.bones:
        p.keyframe_insert(data_path="rotation_euler",frame=1,group=p.name)
        p.keyframe_insert(data_path="location",frame=1,group=p.name)

rig.animation_data.action = acciones[POSE]
raiz.scale = (ESCALA,)*3
rig.select_set(False)
raiz.select_set(True)
vista.objects.active = raiz
vista.update()
