import numpy as np, wave, json
SR=48000; DUR=22.95; N=int(DUR*SR); rng=np.random.default_rng(9)
def ld(n):
    w=wave.open(n); ch=w.getnchannels(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return a.reshape(-1,ch).mean(1)
def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones_like(f)
    if lo: m*=1/(1+(lo/np.maximum(f,1))**4)
    if hi: m*=1/(1+(f/hi)**4)
    return np.fft.irfft(X*m,len(x))
def add(buf,s,t,g=1.):
    p=int(t*SR)
    if p>=len(buf) or p<0: return
    e=min(len(buf),p+len(s)); buf[p:e]+=s[:e-p]*g
def piano(fr,L=1.6):
    n=int(L*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*fr*h*t)*a*np.exp(-t*(2.5+h*1.2)) for h,a in [(1,1),(2,.45),(3,.2),(4,.1)])
    return s*np.minimum(1,t/0.004)*0.12
def pad(freqs,L):
    n=int(L*SR); t=np.arange(n)/SR; s=sum(2*((t*f*d)%1)-1 for f in freqs for d in (0.995,1.005)); s=filt(s,150,1500)
    e=np.minimum(1,t/0.5)*np.minimum(1,(L-t)/0.4); return s*e*0.02
def kick():
    n=int(.4*SR); t=np.arange(n)/SR; return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(48+90*np.exp(-t*30))/SR)*np.exp(-t*8))*0.6
def clap():
    n=int(.25*SR); s=np.zeros(n)
    for d in (0,.01,.02): add(s,filt(rng.standard_normal(int(.2*SR)),1000,7000)*np.exp(-np.arange(int(.2*SR))/SR/0.05),d)
    return s*0.22
def shk(): n=int(.06*SR); return filt(rng.standard_normal(n),6000)*np.exp(-np.arange(n)/SR/0.02)*0.08
def bass(fr,L): n=int(L*SR); t=np.arange(n)/SR; return np.tanh(1.5*np.sin(2*np.pi*fr*t))*np.minimum(1,t/0.01)*np.exp(-t*1.2)*0.18
BPM=100; BEAT=0.6; BAR=2.4
CH=[([261.6,329.6,392],65.4),([246.9,293.7,392],49),([220,261.6,329.6],55),([220,261.6,349.2],43.65)]
mus=np.zeros(N); K=kick(); C=clap()
for b in range(int(DUR/BAR)+1):
    t0=b*BAR; ch,root=CH[b%4]; full = t0>=3.2 and not (15.5<=t0<17.3); big=t0>=17.3
    add(mus,pad([f/2 for f in ch]+ch,BAR+0.4),t0,1.4 if big else 1)
    arp=ch+[ch[1]*2,ch[2],ch[0]*2,ch[1],ch[2]]
    for k in range(8): add(mus,piano(arp[k%len(arp)]*(2 if k%4==3 else 1)),t0+k*BEAT/2,0.8 if k%2 else 1)
    if full or big:
        add(mus,bass(root,BAR),t0,1)
        for k in range(4):
            add(mus,K,t0+k*BEAT,1 if k in (0,2) else 0.0)
            if k in (1,3): add(mus,C,t0+k*BEAT,1)
            for h in range(2): add(mus,shk(),t0+k*BEAT+h*BEAT/2,1)
        if big: add(mus,K,t0+2.5*BEAT,0.7)
# ---- sfx ----
fx=np.zeros(N)
def whoosh(L=0.5):
    n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),500,5000)*np.sin(np.pi*t/L)**2*0.3
def pop():
    n=int(.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(900-500*t/.12)/SR)*np.exp(-t*40)*0.5
def click():
    n=int(.05*SR); t=np.arange(n)/SR; return (filt(rng.standard_normal(n),2000)*np.exp(-t*150)+np.sin(2*np.pi*1800*t)*np.exp(-t*120))*0.5
def ding(f=1320):
    n=int(1.2*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*3.5)*0.25
def shimmer():
    n=int(1.5*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-((t-0.1*i)%1.5)*4) for i,f in enumerate([2093,2637,3136,4186]))*np.minimum(1,t/0.05)*np.exp(-t*1.5)*0.06
def riser(L=1.2):
    n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),900)*(t/L)**2.5*0.25+np.sin(2*np.pi*np.cumsum(220+880*(t/L)**2)/SR)*(t/L)**2*0.05
def impact():
    n=int(1.8*SR); t=np.arange(n)/SR; return np.tanh(1.5*(np.sin(2*np.pi*np.cumsum(30+80*np.exp(-t*6))/SR)*np.exp(-t*2.5)+filt(rng.standard_normal(n),None,1200)*np.exp(-t*5)*0.6))*0.6
def tick(): n=int(.03*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*2400*t)*np.exp(-t*200)*0.25
BR=[(0.0,3.25),(3.28,7.8),(9.98,14.15),(14.19,16.12),(17.42,19.1)]
for s_,e in BR:
    if s_>0: add(fx,whoosh(),s_-0.25,0.9)
    add(fx,whoosh(0.4),e-0.1,0.6)
add(fx,impact()*0.7,0.0,0.9); add(fx,impact()*0.6,2.4,0.8); add(fx,pop(),0.05,0.4); add(fx,pop(),0.28,0.9); add(fx,pop(),1.08,0.9); add(fx,impact()*0.6,1.92,0.8); add(fx,whoosh(0.8),1.9,0.6); add(fx,shimmer(),2.1,0.8)
add(fx,riser(1.0),2.3,0.7); add(fx,impact(),3.28,0.8)
for ts in [3.81,4.74,5.99,6.51]: add(fx,pop(),ts,0.9)
add(fx,pop(),7.85,0.8); add(fx,click(),8.95,1); add(fx,ding(1568),9.0,0.6)
for ts in [10.51,11.64,12.87]: add(fx,pop(),ts,0.9)
add(fx,ding(1760),13.3,0.6); add(fx,shimmer(),13.3,0.8)
add(fx,pop(),14.95,0.8)
for k in range(12): add(fx,tick(),14.9+k*0.09,0.7)
add(fx,impact()*0.5,15.61,0.7)
add(fx,pop(),16.15,0.9); add(fx,ding(1175),16.25,0.4)
add(fx,riser(1.1),16.32,1); add(fx,impact(),17.42,1); add(fx,pop(),17.8,0.7); add(fx,shimmer(),18.45,1.2); add(fx,impact()*0.5,18.45,0.6)
add(fx,whoosh(0.6),18.95,0.8); add(fx,pop(),19.25,0.7); add(fx,pop(),19.6,0.8); add(fx,ding(1568),19.65,0.4); add(fx,pop(),20.3,0.7)
add(fx,click(),21.6,1); add(fx,ding(2093),21.65,0.5); add(fx,shimmer(),21.65,0.8)
# words caption pops (subtle)
v=ld("voice.wav")[:N]; v=np.pad(v,(0,N-len(v)))
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same"); duck=np.where(env>0.015,0.30,0.75); duck=np.convolve(duck,np.ones(12000)/12000,"same")
mfade=np.minimum(1,np.arange(N)/(0.3*SR))*np.minimum(1,(N-np.arange(N))/(1.2*SR))
musl=mus*duck*mfade*0.75
mix=v*1.0+fx*0.45+musl
mix=np.tanh(mix*1.05)/np.tanh(1.05)
w=wave.open("mix9.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for s in range(0,22,3):
    seg=musl[s*SR:(s+3)*SR]; sv=v[s*SR:(s+3)*SR]; print(s, round(20*np.log10(np.sqrt((sv**2).mean())+1e-9)), round(20*np.log10(np.sqrt((seg**2).mean())+1e-9)))
