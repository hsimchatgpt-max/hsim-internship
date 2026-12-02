import numpy as np, wave, sys
sys.path.insert(0,"../edit")
SR=48000
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
CUTS=[(2.95,3.10),(6.65,7.18),(10.07,10.25),(10.80,10.96),(12.64,12.82),(26.92,27.10),(34.80,35.02),(39.63,40.07)]
SRC=40.867; HOLD=1.1
segs=[];s=0
for a,b in CUTS: segs.append((s,a)); s=b
segs.append((s,SRC))
def out_time(ts):
    acc=0
    for a,b in segs:
        if ts<=b: return acc+max(0,ts-a)
        acc+=b-a
    return acc
v=ld("voice2.wav"); parts=[]; F=int(0.012*SR)
for a,b in segs:
    p=v[int(a*SR):int(b*SR)].copy(); r=np.linspace(0,1,F); p[:F]*=r; p[-F:]*=r[::-1]; parts.append(p)
v=np.concatenate(parts); N=len(v)+int(HOLD*SR); v=np.pad(v,(0,N-len(v)))
D="../edit/"
S={k:ld(f"{D}sfx_{k}.wav") for k in "whoosh whoosh_s whoosh_d pop tick ding coin typing boom riser".split()}
S["music"]=ld("music2.wav")
C=[(0.0,"boom",.55),(0.3,"pop",.3),(0.45,"typing",.4),(1.8,"whoosh_s",.35),(1.95,"typing",.4),
(2.95,"whoosh",.6),(3.35,"boom",.45),(5.0,"whoosh_s",.4),(5.3,"boom",.75),
(6.65,"whoosh",.6),(6.75,"pop",.3),(7.55,"pop",.35),(8.45,"pop",.3),(8.6,"typing",.4),(9.1,"tick",.4),(9.25,"tick",.4),
(10.07,"whoosh_s",.45),(10.35,"pop",.35),(12.64,"whoosh_s",.35),(12.95,"typing",.4),(13.45,"ding",.45),
(14.15,"whoosh",.6),(14.75,"pop",.35),(15.85,"pop",.3),(15.95,"typing",.4),(16.2,"pop",.45),(16.45,"pop",.45),(16.8,"boom",.4),
(18.70,"whoosh_s",.45),(18.8,"pop",.3),(19.55,"boom",.6),(20.85,"pop",.3),(20.95,"typing",.4),(21.7,"coin",.4),(22.0,"pop",.4),
(21.6,"riser",.25),(22.75,"whoosh",.6),(23.75,"pop",.4),(24.55,"whoosh_s",.3),(26.92,"whoosh_s",.35),(27.45,"ding",.4),
(29.22,"whoosh_s",.4),(29.55,"boom",.45),(31.12,"whoosh_s",.35),(33.4,"boom",.5),(33.45,"ding",.3),
(34.80,"whoosh",.6),(35.1,"pop",.4),(35.32,"pop",.4),(35.54,"pop",.4),(35.76,"pop",.4),(36.0,"boom",.35),
(37.30,"whoosh",.55),(37.45,"pop",.35),(37.75,"tick",.4),(37.93,"tick",.4),(38.11,"tick",.4),(38.29,"tick",.4),
(39.63,"whoosh_s",.4),(40.12,"pop",.45),(40.3,"typing",.45),(40.9,"ding",.5)]
fx=np.zeros(N)
for ts,k,g in C:
    s=S[k]; p=int(out_time(ts)*SR); e=min(N,p+len(s)); fx[p:e]+=s[:e-p]*g
m=S["music"]; m=np.pad(m,(0,max(0,N-len(m))))[:N]
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.02,0.11,0.24)
duck=np.convolve(duck,np.ones(9600)/9600,"same")
fade=np.minimum(1,np.arange(N)/(0.2*SR))*np.minimum(1,(N-np.arange(N))/(0.8*SR))
mix=v+fx*0.5+m*duck*fade
mix=np.tanh(mix*1.1)/np.tanh(1.1)
w=wave.open("mix2.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(N/SR)
