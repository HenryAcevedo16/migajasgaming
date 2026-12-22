from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
from pathlib import Path
import numpy as np,wave
R=44100
def read(file):
    with wave.open(file,'rb') as w:return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')/32768.
original=read("Audio/mezcla.wav")
y=np.zeros_like(original)
rng=np.random.default_rng(2026)
def fx(frame,hz,hz2,duration,gain,noise=.2,decay=4):
    start=round(frame*1470)
    n=min(len(y)-start,round(R*duration))
    a=np.arange(n)/R
    phase=2*np.pi*a*(hz+(hz2-hz)*a/(2*duration))
    v=(1-noise)*np.sin(phase)+noise*rng.normal(size=n)
    env=np.minimum(1,a*620)*np.exp(-decay*a/duration)*np.minimum(1,(duration-a)*120)
    y[start:start+n]+=gain*v*env
for f in (7,17,26,39,51,142,332,551,567):
    fx(f,2600,581,.046,.08,.67)
    fx(f+1.48,1340,470,.086,.076,.34)
    fx(f+1.5,3188,3105,.16,.025,0)
for f in [239,246,253,260,268,278,294,309]:
    fx(f,143,49,.126,.144,.18)
    fx(f+.15,335,75,.185,.049,.96)
    fx(f+1.1,2870,2630,.135,.017,.03)
    if f>266:fx(f+2.95,570,186,.129,.08,.05)
for f in [63,124,188,236,340,361,405,474,490,506,553,589,655,673,703,745,773,873,895,943]:
    fx(f,488,90,.26,.056,.65,2.2)
for f in [478,494,510]:
    fx(f,700,205,.102,.082,.16)
    fx(f+2,141,240,.11,.094,.13)
for f in [679,682,692,698,715,729]:
    fx(f,1250,306,.36,.042,0)
for f in [288,291,294,301,307]:
    fx(f,440+(f-288)*9,498,.165,.04,.16)
mix=np.clip(original+y,-.925,.925)
with wave.open('Audio/mezcla_mov.wav','wb') as out:
    out.setparams((1,2,R,0,'NONE','NONE'))
    out.writeframes((mix*32767).astype('<i2').tobytes())
