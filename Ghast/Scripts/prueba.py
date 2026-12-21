"""Fotogramas sueltos para revisar: blender -b Ghast/Ghast.blend -P Ghast/Scripts/prueba.py -- 35 1,70,200"""
import sys, time
import bpy
from pathlib import Path
pct, cuadros = sys.argv[sys.argv.index("--") + 1:]
S = bpy.context.scene
S.render.resolution_percentage = int(pct)
for f in map(int, cuadros.split(",")):
    S.frame_set(f)
    S.camera = max((m for m in S.timeline_markers if m.frame <= f), key=lambda m: m.frame).camera
    S.render.filepath = str(Path(bpy.data.filepath).parent / f"Render/prueba_{f:04d}.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("TIEMPO", f, round(time.time() - t, 1), "s")
