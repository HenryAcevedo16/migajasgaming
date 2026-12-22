# Utilería para aprobación de estilo
grupo('Caballo')
def parte(n,p,d,h,rot=0,k=1):
    o=pieza(n,p,d,h,10,k,(0,rot,0))
    o.parent=raiz
    return o
raiz=objeto('Caballo raíz',None,(-2.1,7,0))
def tramo(n,a,z,ancho,h):
    o=viga(n,a,z,ancho,h,9)
    o.parent=raiz
for j in (-1,1):
    for k in (-1,1):
        x=.48*j
        y=.19*k
        dx=.09*j*k
        tramo('Muslo',(x,y,1.03),(x+dx,y,.52),.225,cuero)
        tramo('Pata',(x+dx,y,.55),(x+dx*1.6,y,.12),.137,miel)
        parte('Calcetín',(x+dx*1.6,y,.20),(.168,.16,.15),marfil)
        parte('Casco',(x+dx*1.6+.02,y,.075),(.232,.19,.15),negro,k=.77)
parte('Lomo',(0,0,1.03),(.72,.7,1.14),miel,pi/2)
for j in (-1,1):
    parte('Grupa',(.53*j,0,1.03),(.67,.65,.4),miel,j*pi/2,.68)
    parte('Oreja',(.99,j*.135,2.036),(.13,.151,.256),miel,.19,.22)
    parte('Ojo',(1.095,j*.209,1.852),(.09,.05,.122),negro)
    parte('Brillo',(1.119,j*.234,1.876),(.024,.015,.034),marfil)
    parte('Ollar',(1.463,j*.106,1.578),(.044,.053,.054),negro)
parte('Cuello',(.708,0,1.421),(.574,.532,.947),miel,.494,.712)
parte('Cabeza',(1.109,0,1.745),(.478,.455,.588),miel,2.116,.785)
parte('Hocico',(1.357,0,1.579),(.315,.382,.211),cuero,2.116)
parte('Brida',(1.245,0,1.656),(.422,.431,.068),negro,2.116)
parte('Crin',(.525,0,1.572),(.224,.254,.919),negro,.477)
parte('Cola',(-.846,0,.831),(.205,.209,.684),negro,.425)
parte('Manta',(0,0,1.263),(.838,.79,.326),verde)
parte('Silla',(-.041,0,1.426),(.694,.662,.151),cuero)
for j in (-1,1):
    parte('Estribo',(-.06,j*.358,1.114),(.112,.071,.443),cuero)
    parte('Aro',(-.06,j*.375,.914),(.182,.084,.085),oro)
grupo('Barril de dinamita')
raiz=objeto('Dinamita raíz',None,(0,6,0))
parte('Tonel rojo',(0,0,.541),(.88,.88,1.082),rojo)
for z in (.105,.968):
    parte('Fleje',(0,0,z),(.93,.93,.099),negro)
for j in (-1,0,1):
    parte('Cartucho de dinamita',(j*.148,0,1.167),(.137,.137,.366),rojo,j*.14)
tramo('Mecha',(0,0,1.329),(.092,0,1.53),.038,negro)
f=D.curves.new('Peligro','FONT')
f.body='TNT'
f.align_x=f.align_y='CENTER'
f.size=.29
f.materials.append(material(marfil))
letras=objeto('Letras del barril',f,(0,-.432,.54))
letras.parent=raiz
letras.rotation_euler.x=pi/2
g.hide_render=True
D.collections['Caballo'].hide_render=True
