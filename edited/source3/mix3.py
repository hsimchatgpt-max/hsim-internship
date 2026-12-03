import numpy as np, wave, sys
sys.path.insert(0,"../edit")
SR=48000
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
CUTS=[(5.05,5.52),(24.70,25.06)]
SRC=30.55; HOLD=1.2
segs=[];s=0
for a,b in CUTS: segs.append((s,a)); s=b
segs.append((s,SRC))
def out_time(ts):
    acc=0
    for a,b in segs:
        if ts<=b: return acc+max(0,ts-a)
        acc+=b-a
    return acc
v=ld("voice3.wav"); parts=[]; F=int(0.012*SR)
for a,b in segs:
    p=v[int(a*SR):int(b*SR)].copy(); r=np.linspace(0,1,F); p[:F]*=r; p[-F:]*=r[::-1]; parts.append(p)
v=np.concatenate(parts); N=len(v)+int(HOLD*SR); v=np.pad(v,(0,N-len(v)))
D="../edit/"
S={k:ld(f"{D}sfx_{k}.wav") for k in "whoosh whoosh_s whoosh_d pop tick ding coin typing boom riser".split()}
S["music"]=ld("music3.wav")
C=[(0.0,"boom",.6),(0.0,"whoosh",.45),(0.1,"pop",.3),(0.4,"whoosh_s",.4),(1.4,"pop",.4),(2.9,"whoosh_s",.3),(3.95,"tick",.6),(3.95,"pop",.3),
(4.1,"pop",.4),(4.3,"typing",.25),(5.62,"boom",.6),(5.62,"pop",.5),(6.5,"riser",.3),
(6.9,"whoosh",.65),(8.3,"whoosh_d",.4),(8.25,"pop",.3),(9.6,"whoosh_s",.3)]
C+=[(t,"tick",.55) for t in [9.85,10.45,11.05,11.65,12.9,14.82,16.3]]
C+=[(12.9,"ding",.3),(14.82,"pop",.35),(16.3,"coin",.35),
(18.5,"whoosh",.55),(18.65,"pop",.45),(20.15,"boom",.45),(20.15,"pop",.45),(21.6,"ding",.5),(22.9,"pop",.45),(25.14,"pop",.45),(25.3,"whoosh_s",.25),
(26.6,"tick",.5),(26.85,"tick",.5),(26.9,"ding",.35),(27.35,"whoosh",.5),(27.55,"pop",.4),(28.2,"pop",.45),(28.45,"pop",.45),(29.3,"whoosh_s",.35),(30.5,"ding",.4)]
fx=np.zeros(N)
for ts,k,g in C:
    s=S[k]; p=int(out_time(ts)*SR); e=min(N,p+len(s)); fx[p:e]+=s[:e-p]*g
m=S["music"]; m=np.pad(m,(0,max(0,N-len(m))))[:N]
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.02,0.11,0.24)
duck=np.convolve(duck,np.ones(9600)/9600,"same")
fade=np.minimum(1,np.arange(N)/(0.2*SR))*np.minimum(1,(N-np.arange(N))/(0.8*SR))
mix=v+fx*0.5+m*duck*fade
mix=np.tanh(mix*1.1)/np.tanh(1.1)
w=wave.open("mix3.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(N/SR)
