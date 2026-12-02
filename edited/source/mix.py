import numpy as np, wave
SR=48000
def ld(n):
    w=wave.open(n); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
v=ld("voice.wav"); N=int(28.14*SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]
S={k:ld(f"sfx_{k}.wav") for k in "whoosh whoosh_s whoosh_d pop tick ding coin typing boom riser music".split()}
cues=[(0,"boom",.7),(0,"whoosh",.5),(.1,"pop",.35),(2.33,"boom",.6),(2.33,"pop",.5),
(3.48,"whoosh",.55),(4.33,"whoosh_d",.35),(4.4,"tick",.4),(4.6,"pop",.4),(4.72,"typing",.45),(5.2,"tick",.35),(5.28,"tick",.35),(5.36,"tick",.35),(5.62,"whoosh_s",.5),(5.85,"ding",.45),
(6.55,"whoosh",.55),(7.76,"whoosh_d",.35),(7.85,"tick",.4),(8.25,"pop",.45),(9.1,"pop",.4),
(10.12,"whoosh",.55),(11.18,"whoosh_d",.35),(11.3,"tick",.4),(11.77,"pop",.5),(12.35,"pop",.5),(12.95,"pop",.35),
(14.15,"whoosh",.55),(15.33,"whoosh_d",.35),(15.45,"tick",.4),(16.05,"pop",.5),(16.6,"pop",.5),(17.35,"ding",.5),
(17.4,"riser",.35),(18.55,"boom",.7),(18.55,"whoosh",.45),(21.2,"pop",.4),(23.45,"riser",.3),(24.65,"ding",.5),(24.65,"boom",.45),(26.95,"whoosh_s",.45)]
cues+=[(8.4+i*.12,"coin",.35) for i in range(4)]+[(12.85+i*.16,"tick",.25) for i in range(6)]
cues+=[(19.85+j*.28,"pop",.45) for j in range(4)]+[(27.1+j*.2,"tick",.45) for j in range(4)]+[(27.1+j*.2,"pop",.25) for j in range(4)]
fx=np.zeros(N)
for t,k,g in cues:
    s=S[k]; p=int(t*SR); e=min(N,p+len(s)); fx[p:e]+=s[:e-p]*g
# music with ducking
m=S["music"][:N]; m=np.pad(m,(0,N-len(m)))
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.02,0.10,0.22)
duck=np.convolve(duck,np.ones(9600)/9600,"same")
fade=np.minimum(1,np.arange(N)/(0.3*SR))*np.minimum(1,(N-np.arange(N))/(0.6*SR))
mix=v*1.0+fx*0.55+m*duck*fade
mix=np.tanh(mix*1.1)/np.tanh(1.1)
w=wave.open("mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
