import numpy as np, wave
SR=48000
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
SRC=7.70; HOLD=1.9
v=ld("voice6.wav")[:int(SRC*SR)]; N=int((SRC+HOLD)*SR); v=np.pad(v,(0,N-len(v)))
S={k:ld(f"sfx_{k}.wav") for k in "whoosh whoosh_s whoosh_d pop tick ding coin typing boom riser".split()}
S["glitch"]=ld("glitch.wav"); S["music"]=ld("music6.wav")
cuts=[3.267]
C=[(0.0,"boom",1.0),(0.0,"glitch",.75),(0.02,"whoosh",.6),(0.25,"whoosh_s",.45),(0.66,"pop",.45),(0.7,"boom",.5),(0.75,"ding",.35),
(1.55,"whoosh_s",.4),(1.7,"pop",.45),(2.0,"tick",.5),(2.25,"tick",.5),(2.5,"tick",.5),(3.03,"glitch",.35),(3.27,"whoosh",.55),
(4.86,"whoosh_s",.4),(4.9,"boom",.45),(5.6,"pop",.45),(5.85,"pop",.45),(6.1,"pop",.45),(6.35,"pop",.45),(6.3,"riser",.3),(6.92,"boom",.6),(7.1,"pop",.5),(7.2,"ding",.45),
(SRC,"whoosh",.5),(SRC+0.1,"pop",.5),(SRC+0.15,"boom",.45),(SRC+0.4,"ding",.5),(SRC+0.55,"pop",.4)]
C+=[(c,"whoosh_s",.4) for c in cuts]
fx=np.zeros(N)
for t,k,g in C:
    s=S[k]; p=int(t*SR); e=min(N,p+len(s)); fx[p:e]+=s[:e-p]*g
m=S["music"]; m=np.pad(m,(0,max(0,N-len(m))))[:N]
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.02,0.09,0.22)
duck=np.convolve(duck,np.ones(9600)/9600,"same")
fade=np.minimum(1,np.arange(N)/(0.05*SR))*np.minimum(1,(N-np.arange(N))/(0.8*SR))
mix=v*1.0+fx*0.42+m*duck*fade
mix=np.tanh(mix*1.05)/np.tanh(1.05)
w=wave.open("mix6.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(N/SR)
