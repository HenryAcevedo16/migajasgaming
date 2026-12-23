"""Renderiza cargando solo la colección del plano que toca (mucho más rápido que -a).

    blender -b Muro.blend -P Scripts/render.py -- 0 2                 mitad 0 de 2 del vídeo
    blender -b Muro.blend -P Scripts/render.py -- 0 2 54-200          solo esos fotogramas
    blender -b Muro.blend -P Scripts/render.py -- 0 1 36,182 40 dir/m_   muestras al 40 % en otra carpeta
"""
import bpy, sys
S = bpy.context.scene
arg = sys.argv[sys.argv.index("--") + 1:]
parte, partes = int(arg[0]), int(arg[1])
fs = []
for q in (arg[2] if len(arg) > 2 else f"1-{S.frame_end}").split(","):
    a, _, b = q.partition("-")
    fs += range(int(a), int(b or a) + 1)
if len(arg) > 3:
    S.render.resolution_percentage = int(arg[3])
base = arg[4] if len(arg) > 4 else S.render.filepath
marcas = sorted(S.timeline_markers, key=lambda m: m.frame)
capas = bpy.context.view_layer.layer_collection.children
ahora = None
for f in fs[parte::partes]:
    n = max(i for i, m in enumerate(marcas) if m.frame <= f)
    if n != ahora:
        for i, c in enumerate(capas):
            c.exclude = i != n
        ahora = n
    S.frame_set(f)
    S.camera = marcas[n].camera
    S.render.filepath = f"{base}{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("OK", len(fs[parte::partes]))
