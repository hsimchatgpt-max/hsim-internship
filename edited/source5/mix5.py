import numpy as np, wave
SR=48000
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
SRC=33.90; HOLD=1.8
v=ld("voice5.wav")[:int(SRC*SR)]; N=int((SRC+HOLD)*SR); v=np.pad(v,(0,N-len(v)))
S={k:ld(f"sfx_{k}.wav") for k in "whoosh whoosh_s whoosh_d pop tick ding coin typing boom riser".split()}
S["glitch"]=ld("glitch.wav"); S["music"]=ld("music5.wav")
cuts=[8.267,13.367,18.367,23.5,28.333,29.6,31.567]
C=[(0.0,"boom",1.0),(0.0,"glitch",.7),(0.02,"whoosh",.6),(0.25,"whoosh_s",.45),(0.38,"pop",.4),(2.93,"pop",.45),(2.95,"whoosh_s",.35),
(4.55,"pop",.5),(4.6,"ding",.35),(6.3,"riser",.35),(6.85,"boom",.8),(6.9,"pop",.5),(7.3,"ding",.5),(8.65,"pop",.4),
(11.25,"boom",.6),(11.6,"pop",.45),(12.0,"coin",.45),(13.37,"whoosh",.6),(13.37,"glitch",.4),
(23.5,"whoosh",.55),(23.55,"whoosh_s",.4),(23.82,"pop",.4),(25.67,"pop",.4),(28.6,"tick",.5),(28.85,"tick",.5),(29.1,"tick",.5),
(29.65,"whoosh_s",.4),(29.7,"pop",.55),(31.4,"pop",.45),(31.5,"ding",.4),(SRC,"whoosh",.5),(SRC+0.1,"boom",.5),(SRC+0.12,"pop",.45),(SRC+0.4,"ding",.5),(SRC+0.6,"pop",.45)]
C+=[(c,"whoosh_s",.4) for c in cuts]
for st in [13.52,16.14,18.51,20.10,22.06]: C+=[(st,"pop",.5),(st+0.5,"tick",.55)]
for k in range(4): C+=[(30.3+k*1.2,"tick",.35)]
fx=np.zeros(N)
for t,k,g in C:
    s=S[k]; p=int(t*SR); e=min(N,p+len(s)); fx[p:e]+=s[:e-p]*g
m=S["music"]; m=np.pad(m,(0,max(0,N-len(m))))[:N]
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.02,0.09,0.22)
duck=np.convolve(duck,np.ones(9600)/9600,"same")
fade=np.minimum(1,np.arange(N)/(0.05*SR))*np.minimum(1,(N-np.arange(N))/(0.8*SR))
mix=v*1.0+fx*0.42+m*duck*fade
mix=np.tanh(mix*1.05)/np.tanh(1.05)
w=wave.open("mix5.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(N/SR)
