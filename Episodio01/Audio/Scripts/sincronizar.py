from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
import os,sys,types,json,wave,math
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent/"Fabrica"))
sys.modules["claves"]=types.SimpleNamespace(clave=lambda k,**kw:os.environ[k])
sys.modules["idiomas"]=types.SimpleNamespace(IDIOMAS={"es-MX":{"pps":3.7}})
import voz as v
v.FISH_MODELO="s2.1-pro-free"
def guardar_toma(audio):
    Path("Audio/fish-original.wav").write_bytes(audio)
    return decodificar(audio)
decodificar=v._pcm
v._pcm=guardar_toma
texto=" ".join(Path("Guion/guion.txt").read_text(encoding="utf-8-sig").split())
print(len(texto.split()),flush=True)
p=Path("Audio")
def guardar(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding="utf8")
raw=p/"toma.wav"
mar=p/"marcas.json"
if not mar.exists():
    pcm=decodificar((p/"fish-original.wav").read_bytes())
    tr=json.loads((p/"local.json").read_text(encoding="utf8"))["transcription"]
    w=v._a_palabras(texto.split(),[dict(text=t["text"],start=t["offsets"]["from"]/1000,end=t["offsets"]["to"]/1000) for t in tr if t["text"].strip()])
    v._wav(raw,pcm)
    guardar(mar,w)
w=json.loads(mar.read_text(encoding="utf8"))
out=Path("Audio/voz.wav")
def ajustar(f):
    return v.aprieta(raw,w,out,f,.16)
a=ajustar(1)
f=min(1.3,max(1,3.7/v._pps(a)))
a=ajustar(f)
if f>1:
    f=min(1.3,max(1,f*3.7/v._pps(a)))
    a=ajustar(f)
print(f,v._pps(a),a[0],a[-1])
assert a[-1]["fin"]+.35<=40
guardar(p/"palabras.json",a)
guardar(p/"voz.json",dict(pps=v._pps(a),factor=f,voz=v.FISH_RICO_NOMBRE))


