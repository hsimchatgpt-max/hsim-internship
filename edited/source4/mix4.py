import numpy as np, wave, sys
sys.path.insert(0,"../edit")
SR=48000
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
CUTS=[]
SRC=31.45; HOLD=1.3
segs=[];s=0
for a,b in CUTS: segs.append((s,a)); s=b
segs.append((s,SRC))
def out_time(ts):
    acc=0
    for a,b in segs:
        if ts<=b: return acc+max(0,ts-a)
        acc+=b-a
    return acc
v=ld("voice4.wav"); parts=[]; F=int(0.012*SR)
for a,b in segs:
    p=v[int(a*SR):int(b*SR)].copy(); r=np.linspace(0,1,F); p[:F]*=r; p[-F:]*=r[::-1]; parts.append(p)
v=np.concatenate(parts); N=len(v)+int(HOLD*SR); v=np.pad(v,(0,N-len(v)))
D="../edit/"
S={k:ld(f"{D}sfx_{k}.wav") for k in "whoosh whoosh_s whoosh_d pop tick ding coin typing boom riser".split()}
S["music"]=ld("music4.wav")
C=[(0.0,"whoosh",.6),(0.25,"boom",.5),(0.3,"pop",.3),(1.0,"pop",.4),(1.7,"pop",.4),(2.95,"whoosh_s",.4),(3.05,"pop",.4),(3.95,"boom",.45),(3.95,"tick",.5),
(5.15,"riser",.3),(5.2,"whoosh",.5),(7.25,"boom",.5),(8.86,"pop",.5),(9.43,"pop",.5),(9.89,"pop",.5),(10.61,"pop",.5),
(10.85,"whoosh",.6),(10.95,"ding",.3),(11.0,"pop",.35),(11.05,"typing",.35),(12.4,"typing",.35),(13.3,"typing",.35),(14.2,"typing",.35),(15.5,"typing",.35),(16.8,"typing",.35),(17.7,"typing",.35),(18.6,"typing",.35),
(12.36,"tick",.4),(15.5,"tick",.4),(16.75,"tick",.4),(19.45,"pop",.45),(19.55,"tick",.35),(19.67,"tick",.35),(19.79,"tick",.35),
(20.45,"whoosh_d",.55),(20.45,"boom",.35),(21.55,"boom",.45),(21.7,"pop",.4),(23.0,"whoosh_s",.4),(23.35,"ding",.45),(24.45,"boom",.45),(25.4,"pop",.45),(25.6,"ding",.3),
(28.2,"pop",.4),(28.42,"pop",.4),(28.64,"pop",.4),(28.86,"pop",.4),(30.35,"boom",.55),(30.4,"whoosh",.45),(31.6,"ding",.4)]
fx=np.zeros(N)
for ts,k,g in C:
    s=S[k]; p=int(out_time(ts)*SR); e=min(N,p+len(s)); fx[p:e]+=s[:e-p]*g
m=S["music"]; m=np.pad(m,(0,max(0,N-len(m))))[:N]
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.02,0.11,0.24)
duck=np.convolve(duck,np.ones(9600)/9600,"same")
fade=np.minimum(1,np.arange(N)/(0.2*SR))*np.minimum(1,(N-np.arange(N))/(0.8*SR))
mix=v+fx*0.5+m*duck*fade
mix=np.tanh(mix*1.1)/np.tanh(1.1)
w=wave.open("mix4.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(N/SR)
