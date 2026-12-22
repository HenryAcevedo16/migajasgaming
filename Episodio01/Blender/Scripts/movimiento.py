from pathlib import Path
import sys
from mathutils import Matrix,Euler
from math import sin,cos,pi,radians as rad,exp
import bpy as b,math as m
from mathutils import Vector as V
from pathlib import Path
s=b.context.scene
D=b.data
r=s.render
r.engine='BLENDER_EEVEE'
r.resolution_percentage=100
dest=Path(__file__).resolve().parents[2]/'Remotion/public'
rig=D.objects['Vaquero_Rig']
root=D.objects['Vaquero_Raiz']
horse=D.objects['Caballo raíz']
tnt=D.objects['Dinamita raíz']
enemies=[D.objects['Pistolero %02d'%i] for i in range(1,7)]
def escena(num,vis,solo=False):
    global cam
    cam=next(o for o in D.collections["Cámaras"].objects if o.name.startswith('%02d'%num))
    s.camera=cam
    r.film_transparent=solo
    for col in s.collection.children:
        if col.name in ['Vaquero','Forajidos','Caballo','Barril de dinamita']:
            col.hide_render=col.name not in vis
        else: col.hide_render=solo and col.name not in ['Luz','Cámaras']
dest=dest/'planos'
dest.mkdir(exist_ok=True)
r.resolution_x=900
r.resolution_y=1600
r.image_settings.compression=45
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=8
def ease(a,b,x):
    t=min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)
def pulse(a,b,c,d,x):return ease(a,b,x)-ease(c,d,x)
def piv(name,parent,p,kids):
    o=D.objects.new(name,None)
    parent.users_collection[0].objects.link(o)
    o.parent=parent
    o.location=p
    for child in kids:
        orig=child.matrix_local.copy()
        child.parent=o
        child.matrix_parent_inverse=Matrix.Identity(4)
        child.matrix_basis=Matrix.Translation(-V(p))@orig
    b.context.view_layer.update()
    return o
def parts(parent,keys):return [o for o in parent.children if any(key in o.name for key in keys)]
necks=piv('Cuello móvil',horse,(.53,0,1.23),parts(horse,['Ojo','Ollar','Brida','Crin','Hocico','Cabeza','Oreja','Cuello','Brillo']))
cola=piv('Cola móvil',horse,(-.71,0,1.12),parts(horse,['Cola']))
legs=[]
for j in (-1,1):
    for k in (-1,1):
        ls=[o for o in parts(horse,['Muslo','Pata','Calcetín','Casco']) if o.location.x*j>0 and o.location.y*k>0]
        legs.append((piv('Paso',horse,(.48*j,.19*k,1.03),ls),j,k))
arms=[]
for o in enemies:
    arms.append(piv('Desenfunde',o,(-.282,0,1.174),parts(o,['Manga D','Antebrazo D','Codo D','Brazal D','Ribete D','Guante D','Pulgar D','Dedo D','Empuñadura','Armazón','Tambor','Cañón','Boca del cañón','Mira'])))
def view(pos,q,l):
    cam.location=pos
    cam.rotation_euler=(V(q)-V(pos)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=l
def save(name,f):
    path=dest/(name+str(f)+'.png')
    if path.exists():return
    r.filepath=str(path)
    b.context.view_layer.update()
    b.ops.render.render(write_still=True,scene=s.name)
def band(f,aim=False):
    for i,o in enumerate(enemies):
        x=i-2.5
        a=ease(i*4,25+i*4,f)
        o.location=(x*.947+(0 if not aim else (.32 if i>=3 else -.32)),4.6-.33*abs(x)-.22*a,0)
        o.rotation_euler.z=-x*.136+.07*sin(.1*f+i)
        arms[i].rotation_euler.x=-a*(1.37+.11*cos(f*.12+i))
args=sys.argv[sys.argv.index('--')+1:]
if 'banda' in args:
    escena(1,['Forajidos'])
    D.collections['Carreta'].hide_render=True
    for f in range(0,64):
        t=f/64
        band(f)
        view((.15*sin(t*4),-3.3-.24*t,1.38+.33*t),(0,0,.353+.16*t),24)
        save('b',f)
    escena(5,['Forajidos','Barril de dinamita'])
    tnt.location=(0,5.4,0)
    for f in range(591,650):
        t=(f-591)/60
        band(f-530,True)
        view((-.14+.32*t,.52+1.23*t,.81+.18*t),(0,5.4,.97-.22*t),27+t*11)
        save('v',f)
    escena(1,[])
    for f in range(64,133):
        t=(f-64)/69
        view((-1.2+2.2*t,-2.3+4.9*t,1.12+.65*t),(0,12,2.4),20+6*t)
        save('v',f)
    escena(3,['Caballo'])
    for f in range(265,315):
        t=(f-265)/50
        horse.location=(-1.77+.67*t,6.65,.032*abs(sin(t*2*pi)))
        necks.rotation_euler.y=.18*sin(t*8)-.31*pulse(280,293,297,312,f)
        cola.rotation_euler.x=.65*sin(t*13)
        for o,j,k in legs:o.rotation_euler.y=.22*sin(t*2*pi)*j*k
        view((-.21-1.11*t,1.92+.54*t,1.09+.38*t),(-1.48+.53*t,6.65,1.24),28)
        save('v',f)

rig.animation_data_clear()
bones=rig.pose.bones
def rotate(n,x=0,y=0,z=0):
    bones[n].rotation_mode='XYZ'
    bones[n].rotation_euler=Euler((rad(x),rad(y),rad(z)))
def point(l,end,pole,grip):
    start=V((-.282 if l=='D' else .282,0,1.174))
    v=V(end)-start
    axis=v.normalized()
    dist=max(.06,min(.453,v.length))
    mid=(.239**2-.215**2+dist**2)/(2*dist)
    a=axis*mid+(V(pole)-axis*axis.dot(V(pole))).normalized()*max(0,.239**2-mid**2)**.5
    down=V((0,0,-1))
    q=down.rotation_difference(a)
    u=down.rotation_difference(axis*dist-a)
    bones['Brazo'+l].rotation_euler=q.to_euler()
    bones['Antebrazo'+l].rotation_euler=(q.inverted()@u).to_euler()
    bones['Mano'+l].rotation_euler=(u.inverted()@Euler(tuple(rad(a) for a in grip)).to_quaternion()).to_euler()
def mix(a,b,t):return V(a).lerp(V(b),t)
def pose(f):
    for p in bones:p.matrix_basis=Matrix.Identity(4)
    wave=sin(f*.19)
    breath=sin(f*.113)
    root.location=(0,0,0)
    root.rotation_euler.z=0
    tilt=0
    yaw=4*wave
    nod=4+3*breath
    twist=5*breath
    pitch=1.8*wave
    rd=V((-.402,-.121,.78+.031*breath))
    li=V((.278,-.245,.893+.018*wave))
    rg=(-9,5,0)
    lg=(0,0,0)
    squat=0
    walking=237<=f<265
    if f<64:
        t=pulse(0,13,26,46,f)
        yaw=23*t-19*pulse(24,36,43,54,f)
        nod=7+12*t-12*pulse(40,51,56,66,f)
        twist=12*sin(f*.114)
        rd=mix(rd,(-.306,-.362,1.08),ease(27,57,f))
        rg=(-9-48*ease(31,55,f),6,0)
        li=mix(li,(.255,-.26,1.55),t)
        lg=(0,48*t,0)
    elif f<237:
        t=pulse(133,151,158,177,f)
        twist=12-13*t
        nod=10+15*t
        yaw=-27*t+35*ease(160,183,f)
        rd=mix(rd,(-.29,-.325,1.23),t)
        rg=(-6-119*t,9,0)
        li=mix(li,(.205,-.326,1.22),ease(158,177,f))
        lg=(-80*ease(158,177,f),0,0)
    elif walking:
        t=(f-237)/28
        ph=t*4*pi
        root.rotation_euler.z=.36
        root.location=(.12+.534*t,5.88-1.43*t,0)
        pitch=11+2.6*cos(ph*2)
        yaw=-20+11*sin(ph)
        twist=10*sin(ph)
        rd=V((-.363,.205*sin(ph),.84+.09*cos(ph)))
        li=V((.36,-.26*sin(ph),.914+.076*sin(ph)))
        nod=-4+2.4*cos(2*ph)
    elif f<470:
        root.location=(0,13.4,0)
        root.rotation_euler.z=-.82
        up=ease(338,362,f)
        recoil=pulse(362,366,366,376,f)
        nod=23*pulse(315,334,338,352,f)-12*up+18*ease(386,415,f)
        yaw=22*sin((f-315)*.1)
        squat=.06*pulse(322,338,338,354,f)
        for k in [-1,1]:
            a=ease(338+k*3,362+k*3,f)
            loc=mix(rd if k<0 else li,(k*(.472+.035*breath),-.126,1.509+.07*recoil+.04*wave*k),a)
            loc.x+=k*.19*sin(pi*a)
            if k<0:rd=loc
            else:li=loc
        rg=(-5-167*up,0,0)
        lg=(-165*up,0,0)
        if f>=386:
            pick=pulse(386,402,407,433,f)
            li=mix(li,(.085,-.38,1.08),pick)
            lg=(-165+85*pick,0,0)
    elif f<667:
        root.rotation_euler.z=-.43
        chew=(.5-.5*cos((f-470)*pi/8))*pulse(469,475,516,521,f)
        aim=ease(549,584,f)
        kick=pulse(649,653,654,666,f)
        nod=13-36*chew-10*pulse(516,533,535,550,f)+7*aim
        twist=5*wave+17*aim
        pitch=6-13*chew-12*kick
        yaw=11-13*chew+19*aim
        li=mix(li,(.068,-.315,1.326),chew)
        lg=(-64*chew,56*chew,0)
        rd=mix(rd,(-.11,-.411,1.284+.13*kick),aim)
        rg=(-5-86*aim-33*kick,-4,5*aim)
    elif f>=743:
        lose=pulse(757,783,849,874,f)
        nod=12+27*lose-26*pulse(799,819,820,844,f)
        pitch=17*lose
        yaw=28*sin(f*.16)*lose
        squat=.139*lose
        li=mix(li,(.17,-.266,1.537),lose)
        lg=(-42*lose,55*lose,0)
        if f>=873:
            nod=8+11*sin(f*.22)
            yaw=11*sin(f*.107)
            twist=12*wave
            gesture=pulse(873,891,903,920,f)+pulse(921,935,939,957,f)
            li=mix(li,(.141,-.424,1.31),gesture)
            lg=(-115*gesture,20*gesture,0)
            rd=mix(rd,(-.415,-.152,1.01),.5+.5*breath)
    rotate('Torso',pitch,2*breath,twist)
    rotate('Cabeza',nod,4*wave,yaw)
    point('D',rd,(-1,.2,-.46),rg)
    point('I',li,(1,.2,-.46),lg)
    for l,k in [('D',-1),('I',1)]:
        a=rad(14)*(-k)
        bend=m.acos(min(1,(.565-squat)/(.59*cos(a))))
        x,y=-bend,bend
        if walking:
            # El pie de apoyo avanza hacia atrás a la misma velocidad que la raíz.
            a=0
            phase=(f-240.5-(7 if k>0 else 0))%14
            travel=m.hypot(.534,1.43)/4
            h=.531+.031*sin(pi*phase/7)**2
            length=travel*(phase/7-.5)
            if phase>=7:
                u=(phase-7)/7
                length-=2*travel*(3*u*u-2*u*u*u)
                h-=.126*sin(pi*u)**2
            dist=m.hypot(length,h)
            ang=m.atan2(length,h)
            x=ang-m.acos(min(1,(dist**2+.296**2-.294**2)/(2*.296*dist)))
            y=ang+m.acos(min(1,(dist**2+.294**2-.296**2)/(2*.294*dist)))
        bones['Muslo'+l].rotation_euler=Euler((x,a,0))
        bones['Pierna'+l].rotation_euler=Euler((y-x,0,0))
        u=bones['Muslo'+l].rotation_euler.to_matrix()@bones['Pierna'+l].rotation_euler.to_matrix()
        bones['Bota'+l].rotation_euler=(u.transposed()@Matrix.Rotation(rad(k*9),3,'Z')).to_euler()
    b.context.view_layer.update()
    bones['Cadera'].location.z=.117-min(bones['Bota'+l].head.z for l in 'DI')
    blink=min(abs(f-i) for i in [17,45,143,174,256,335,380,426,492,516,533,561,653,765,801,833,890,919,941])
    for o in D.collections['Vaquero'].objects:
        if o.name.startswith(('Iris','Ojo','Destello')):o.scale.z=.09+.91*ease(0,3,blink)
        if o.name.startswith('Ceja'):o.location.z=.086+.014*wave
        if o.name.startswith('Bigote'):o.location.z=-.088+.009*sin(f*.76)
        if o.name.startswith('Punta del pañuelo'):o.rotation_euler.y=.16*wave
        if o.name.startswith(('Empuñadura','Armazón','Tambor','Cañón','Boca del cañón','Mira')):o.hide_render=333<=f<470
def shoot(f):
    pose(f)
    if f<64:
        escena(2,['Vaquero'],True)
        view((0,-3.3,1.12),(0,0,1.01),51)
    elif f<237:
        escena(2,['Vaquero'])
        t=(f-133)/57
        view((.33-.98*t,-2.34,.62+.74*t),(0,0,1.03+.17*t),30+8*t)
    elif f<265:
        escena(3,['Vaquero','Caballo'])
        horse.location=(-1.42,6.65,0)
        t=(f-237)/28
        view((2.32-.7*t,2.05-.78*t,1.25),(.03,5.1,1.09),36)
    elif f<470:
        escena(6,['Vaquero'])
        t=(f-315)/120
        view((-2.53+.95*t,11.82-.84*t,1.48-.62*t),(0,13.4,1.04+.13*t),39+3*t)
    elif f<667:
        escena(4,['Vaquero'])
        t=ease(470,546,f)
        aim=ease(547,591,f)
        view((-1.71+.84*t+.79*aim,-2.86-.23*t,1.4-.52*aim),(0,0,1.24),48+5*t-8*aim)
    elif f<873:
        escena(8,['Vaquero'])
        t=(f-743)/130
        view((1.63-2.32*t,-2.33,3.66-2.39*t),(0,0,1.32),37)
    else:
        escena(2,['Vaquero'])
        t=(f-873)/87
        view((-.46+.9*t,-2.68+.37*t,1.13),(0,0,1.26),35+5*t)
    save('v',f)
if 'test' in args:
    for f in [152,180,366,577,750,856,*range(237,265)]:shoot(f)
if 'actor' in args:
    for a,z,step in [(0,64,2),(133,190,2),(237,265,1),(315,437,2),(470,591,2),(650,667,1),(743,960,2)]:
        for f in range(a,z):shoot(f)

if 'vuelo' in args:
    escena(7,['Forajidos','Caballo'])
    for f in range(667,743):
        t=(f-667)/30
        view((0,10.2+t*.6,1.23),(2.2,22,3.45+1.52*sin(t*1.18)),31)
        for i,o in enumerate(enemies):
            a=max(0,t-(i%3)*.035)
            g=1 if i%2 else -1
            h=1.07+(.38*(i//2))
            angle=g*(2.9+i*.47)*a
            o.rotation_euler=(a*(2+i*.28),angle,.17+g*a*1.4)
            center=V((1.65+g*(.42+(i//2)*.63+a*(.28+.76*(2-i//2))),20.5-3.4*a,.9+7.9*a*(h-a)))
            o.location=center-o.rotation_euler.to_matrix()@V((0,0,.91))
            arms[i].rotation_euler.x=-2+1.1*cos(12*a+i)
        a=max(0,(f-699)/30)
        horse.rotation_euler=(.13*sin(a*7),-.53*a-2.1*max(0,a-.55),.27*sin(5*a))
        horse.location=V((-4.2+6.22*a,19.8-1.24*a,1.23+4.4*a*(1.49-a)))-horse.rotation_euler.to_matrix()@V((0,0,1))
        necks.rotation_euler.y=-.28*sin(a*9)
        cola.rotation_euler.x=.82*cos(a*11)
        for o,j,k in legs:o.rotation_euler.y=.63*sin(19*a)*j*k
        save('v',f)


