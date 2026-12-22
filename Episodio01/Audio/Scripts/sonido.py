from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
import numpy as np,wave,json,math
from pathlib import Path
p=Path("Audio/palabras.json")
w=json.loads(p.read_text(encoding="utf8"))
R=44100
rng=np.random.default_rng(19)
with wave.open('Audio/voz.wav') as f:
    voz=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')/32768.
T=len(voz)/R+.35
F=round(T*30)
w[-1]['fin']=round(len(voz)/R,4)
c=[dict(text=' '+v['texto'],startMs=round(v['ini']*1000),endMs=round(v["fin"]*1000),timestampMs=round(v['ini']*1000),confidence=None) for v in w]
Path('Remotion/tiempo.json').write_text(json.dumps(dict(frames=F,captions=c),ensure_ascii=False),encoding='utf8')
def t(i):return w[i]['ini']
y=np.zeros(F*1470)
def tone(start,d,hz,end,amp,noise=0,decay=4):
    i=round(start*R)
    n=min(round(R*d),len(y)-i)
    if n<=0:return
    a=np.arange(n)/R
    ph=2*np.pi*a*(hz+(end-hz)*a/(2*d))
    v=np.sin(ph)*.75+.2*np.sin(ph*2.01)+.1*np.sin(ph*3)
    if noise:
        v=v*(1-noise)+noise*rng.normal(size=n)
    y[i:i+n]+=v*amp*np.minimum(a*450,1)*np.exp(-decay*a/d)*np.minimum((n/R-a)*90,1)
for k in range(64):
    a=.49*k
    if t(56)<a<t(61) or t(84)<a<t(102):continue
    f=[110,164.81,220,261.63,98,146.83,196,246.94,87.31,130.81,174.61,220,82.41,123.47,164.81,207.65][k%16]
    tone(a,.52,f,f,.062 if k%2==0 else .033)
    tone(a+.012,.49,2*f,2*f-.8,.016)
    if k%2==1:tone(a,.09,230,125,.03,.55)
    if k%4==0:tone(a,.21,87,46,.08)
for i in [0,9,20,34,42,53,61,76,93,102,108]:
    tone(t(i),.24,147,37,.134,.22)
for i in [23,29,40,53,55,70,96,105]:
    for a in range(2):tone(t(i)+a*.073,.35,750+a*245,750+a*245,.068)
for i in range(17):tone(t(63)+i*(t(68)-t(63))/17,.067,320+i*28,548+i*29,.057)
tone(t(40)+.27,.5,189,70,.13)
tone(t(56),.65,1380,260,.085)
tone(t(84),.26,190,32,.48,.71,6)
for i in [85,90]:
    tone(t(i),1.18,100,25,.38)
    tone(t(i),.9,176,53,.23,.83)
    tone(t(i)+.14,.92,73,31,.24)
tone(t(88),.74,560,150,.09)
for k in range(3):tone(t(106)+k*.21,.54,220-k*32,206-k*32,.109)
tone(t(117)+.41,.39,156,700,.055,.44)
a=np.pad(voz,(0,len(y)-len(voz)))
print(T,F,abs(a).max(),np.sqrt(np.mean(a*a)))
mix=np.tanh(a*(.15/np.sqrt(np.mean(a*a)))+y*.82)*.953
for path,samples in [('Audio/mezcla.wav',mix),('Audio/efectos.wav',y)]:
    with wave.open(path,'wb') as f:
        f.setparams((1,2,R,0,'NONE','NONE'))
        f.writeframes((samples.clip(-1,1)*32767).astype('<i2').tobytes())

