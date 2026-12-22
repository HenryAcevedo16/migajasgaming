from pathlib import Path
import sys
src=Path(__file__).with_name("movimiento.py").read_text(encoding="utf-8-sig")
src=src[:src.index("def save(")]+"""
datos={}
bones=rig.pose.bones
def save(name,f):
    if name=='b':return
    objs=[root,horse,necks,cola,*[p[0] for p in legs],*enemies,*arms,*bones]
    objs.extend([o for o in D.collections['Vaquero'].objects if o.name.startswith(('Ojo','Iris','Destello','Ceja','Punta del pañuelo','Bigote'))])
    datos[f]=(cam,cam.location.copy(),cam.rotation_euler.copy(),cam.data.lens,[(o,o.location.copy(),o.rotation_euler.copy(),o.scale.copy()) for o in objs])
""" +src[src.index("def band("):]
# Capture the animation before inserting any keys.
src=src.replace("if 'vuelo' in args:","if 'vuelo' in args:")
exec(src)
s.frame_start=1
s.frame_end=970
s.render.fps=30
s.render.film_transparent=False
s.render.resolution_x,s.render.resolution_y=1080,1920
s.render.filepath='//previa/'
for col in s.collection.children:col.hide_render=False
for name in ('Forajidos','Vaquero','Caballo','Barril de dinamita','Carreta'):
    for o in D.collections[name].objects:
        if o.type not in ('MESH','FONT'):continue
        gun=name=='Vaquero' and o.name.startswith(('Empuñadura','Armazón','Tambor','Cañón','Boca del cañón','Mira'))
        prev=None
        for f in [0,64,133,190,237,265,315,333,470,591,650,667,743,873,960]:
            show={'Vaquero':f<64 or 133<=f<190 or 237<=f<265 or 315<=f<591 or 650<=f<667 or f>=743,'Caballo':237<=f<315 or 667<=f<743,'Barril de dinamita':591<=f<650,'Forajidos':591<=f<650 or 667<=f<743,'Carreta':f>=64}[name] and not(gun and 333<=f<470)
            if prev!=show:
                for field in ['hide_render','hide_viewport']:
                    setattr(o,field,not show)
                    o.keyframe_insert(data_path=field,frame=f+1)
            prev=show
for f in range(190,237):datos[f]=datos[130-(f-190)]
for f in range(436,470):datos[f]=datos[435]
for f in range(960,970):datos[f]=datos[959]
ordered=sorted(datos)
for frame in [0,64,133,190,237,265,315,470,591,650,667,743,873]:
    cam=datos[frame][0]
    s.timeline_markers.new(cam.name,frame=frame+1).camera=cam
for f in ordered:
    cam,xyz,rot,lens,objects=datos[f]
    cam.location,cam.rotation_euler,cam.data.lens=xyz,rot,lens
    cam.keyframe_insert(data_path='location',frame=f+1)
    cam.keyframe_insert(data_path='rotation_euler',frame=f+1)
    cam.data.keyframe_insert(data_path='lens',frame=f+1)
    for o,p,q,z in objects:
        o.location,o.rotation_euler,o.scale=p,q,z
        for field in ['location','rotation_euler','scale']:
            o.keyframe_insert(data_path=field,frame=f+1)
rig.animation_data.action.name="Episodio 1 | Movimiento 30 fps"
s.camera=datos[0][0]
s.frame_set(1)
s['Nota']='Animación base 3D. Rótulos, sonido, composición del inicio y efectos en index.jsx.'
b.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parents[1]/'Paso_del_Cobre_Fluido.blend'),compress=True)



