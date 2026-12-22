from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
import wave,numpy as np
with wave.open('Audio/mezcla_mov.wav') as w:
    rate=w.getframerate()
    x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
out=np.pad(x,(0,rate//2))
start=round(31.48*rate)
tail=x[start:]
ir=np.random.default_rng(1899).normal(size=int(.68*rate))
t=np.arange(len(ir))/rate
ir=np.convolve(ir,np.ones(6)/6,mode='same')*np.minimum(1,t/.028)*np.exp(-t*10)
ir*=.049/np.linalg.norm(ir)
n=2**int(np.ceil(np.log2(len(ir)+len(tail))))
reverb=np.fft.irfft(np.fft.rfft(tail,n)*np.fft.rfft(ir,n),n)
offset=start+int(.03*rate)
out[offset:]+=reverb[:len(out)-offset]
out[-int(.19*rate):]*=np.linspace(1,0,int(.19*rate))
with wave.open('Remotion/public/mezcla_final.wav','wb') as w:
    w.setparams((1,2,rate,0,'NONE',''))
    w.writeframes(np.round(out).clip(-32767,32767).astype('<i2').tobytes())
