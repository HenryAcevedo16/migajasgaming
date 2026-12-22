import bpy as b, math as m
from mathutils import Vector as V
from pathlib import Path
base=Path(__file__).resolve().parent
s=b.context.scene
D=b.data
r=s.render
r.resolution_percentage=100
r.image_settings.color_mode='RGBA'
def grupo(nombre):
    global g
    g=D.collections.new(nombre)
    s.collection.children.link(g)
def objeto(nombre,dato,p):
    o=D.objects.new(nombre,dato)
    g.objects.link(o)
    o.location=p
    return o
pi=m.pi
def material(h):
    return D.materials.get("Vaquero · "+h) or D.materials["Pigmento "+h]
src=(base/'oeste.py').read_text(encoding='utf-8-sig')
exec(src[src.index('formas = {}'):src.index('grupo("Camino")')])
negro,cuero,miel,oro,rojo,marfil,azul,verde,acero='342132','75382a','ba6835','ffc45a','ab392e','ffe2a1','344056','228982','647180'
grupo('Forajidos')
# Variantes con pañuelos, sombreros y chaquetas de la paleta existente.
for i,(col,sombrero,mascara) in enumerate([(azul,negro,rojo),(cuero,cuero,azul),(verde,negro,negro),(azul,miel,rojo),(negro,cuero,verde),(cuero,negro,rojo)]):
    padre=objeto('Pistolero %02d'%(i+1),None,(0,0,0))
    padre.empty_display_size=.2
    for o in D.collections['Vaquero'].objects:
        if o.type!='MESH' or o.name.startswith(('Bordado','Insignia','Punta','Broche','Bigote','Sonrisa','Barba','Cenefa','Pañuelo')): continue
        u=o.copy()
        g.objects.link(u)
        mat=o.matrix_world.copy()
        u.parent=padre
        u.parent_type='OBJECT'
        u.matrix_world=mat
        u.name='Bandido %d · '%(i+1)+o.name
        h=o.active_material.name[-6:]
        tono={rojo:col,marfil:col}.get(h)
        if 'sombrero' in o.name: tono=oro if 'Cinta' in o.name else sombrero
        if 'Ojo' in o.name: tono=marfil
        if tono:
            u.material_slots[0].link='OBJECT'
            u.material_slots[0].material=material(tono)
    for nombre,p,d,tono,k in [('Máscara',(0,-.097,1.406),(.508,.424,.2),mascara,1.03),('Pico',(0,-.214,1.261),(.04,.036,.213),mascara,6),('Cuello',(0,0,1.27),(.44,.39,.122),mascara,1),('Faja',(0,0,.894),(.714,.449,.056),negro,1)]:
        u=pieza(nombre,p,d,tono,12,k)
        u.parent=padre
    x=i-2.5
    padre.location=(x*.947,4.6-.33*abs(x),0)
    padre.rotation_euler.z=-x*.136
    padre.scale=(.95,)*2+([1.04,.96,1.02,.98,1.05,1][i],)
grupo('Cámara de prueba')
cam=objeto('Prueba del gancho',s.camera.data.copy(),(0,-3.3,1.38))
s.camera=cam
def toma(p,q,l,n):
    cam.location=p
    cam.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=l
    r.filepath=str(base/(n+'.png'))
    b.ops.render.render(write_still=True,scene=s.name)
D.collections['Vaquero'].hide_render=True
D.collections['Carreta'].hide_render=True
for o in D.collections['Desierto'].objects:
    if o.name.startswith("Cactus") and o.location.y<6:o.hide_render=True
cam.data.lens=24
cam.rotation_euler=(V((0,0,.353))-cam.location).to_track_quat('-Z','Y').to_euler()
exec((base/"utileria.py").read_text(encoding="utf-8-sig"))
b.ops.wm.save_as_mainfile(filepath=str(base/'Forajidos.blend'),compress=True)
toma((0,-3.3,1.38),(0,0,.353),24,'Banda')
for col in s.collection.children:
    col.hide_render=col.name not in ('Vaquero','Luz','Cámara de prueba')
r.film_transparent=True
r.line_thickness=1.9
toma((0,-3.3,1.12),(0,0,1.01),55,'Heroe')

