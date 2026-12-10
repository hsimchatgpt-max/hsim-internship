import numpy as np, wave
SR=48000; DUR=88.9; N=int(DUR*SR); rng=np.random.default_rng(21)
def ld(n):
    w=wave.open(n); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return a.reshape(-1,w.getnchannels()).mean(1)
def sv(n,a):
    w=wave.open(n,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones_like(f)
    if lo: m*=1/(1+(lo/np.maximum(f,1))**4)
    if hi: m*=1/(1+(f/hi)**4)
    return np.fft.irfft(X*m,len(x))
def add(buf,s,t,g=1.):
    p=int(t*SR)
    if p>=len(buf) or p<0: return
    e=min(len(buf),p+len(s)); buf[p:e]+=s[:e-p]*g
# ---- voices ----
dlg=ld("dlg.wav")[:N]; dlg=np.pad(dlg,(0,N-len(dlg)))
fo=np.ones(N); e=int(86.64*SR); fo[e:]=0; fo[e-int(0.2*SR):e]=np.linspace(1,0,int(0.2*SR)); dlg*=fo
vo=np.zeros(N); VS=[34.15,39.78,42.39,45.25,49.01,52.94]
for i,t in enumerate(VS):
    v=ld(f"vo48_{i}.wav"); add(vo,v,t)
vo=filt(vo,90,11000)
# loudness match vo to dialogue (rms of active parts)
def arms(x): a=x[np.abs(x)>0.02]; return np.sqrt((a**2).mean()) if len(a) else 1
vo*=arms(dlg)/arms(vo)*1.05
# duck base audio under VO
venv=np.convolve(np.abs(vo),np.ones(4800)/4800,"same"); dd=np.where(venv>0.01,0.3,1.0); dd=np.convolve(dd,np.ones(9600)/9600,"same"); dlg*=dd
voice=dlg+vo
# ---- music ----
def piano(fr,L=1.4):
    n=int(L*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*fr*h*t)*a*np.exp(-t*(2.8+h*1.3)) for h,a in [(1,1),(2,.4),(3,.18)])
    return s*np.minimum(1,t/0.004)*0.11
def pad(freqs,L):
    n=int(L*SR); t=np.arange(n)/SR; s=sum(2*((t*f*d)%1)-1 for f in freqs for d in (0.995,1.005)); s=filt(s,150,1400)
    e=np.minimum(1,t/0.4)*np.minimum(1,np.maximum(0,(L-t))/0.3); return s*e*0.018
def kick():
    n=int(.4*SR); t=np.arange(n)/SR; return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(48+90*np.exp(-t*30))/SR)*np.exp(-t*8))*0.55
def clap():
    n=int(.25*SR); s=np.zeros(n)
    for d in (0,.01,.02): add(s,filt(rng.standard_normal(int(.2*SR)),1000,7000)*np.exp(-np.arange(int(.2*SR))/SR/0.05),d)
    return s*0.2
def hat(): n=int(.05*SR); return filt(rng.standard_normal(n),6500)*np.exp(-np.arange(n)/SR/0.015)*0.07
def bass(fr,L): n=int(L*SR); t=np.arange(n)/SR; return np.tanh(1.5*np.sin(2*np.pi*fr*t))*np.minimum(1,t/0.01)*np.exp(-t*1.2)*0.17
BEAT=0.6; BAR=2.4
MIN=[([220,261.6,329.6],55),([174.6,220,261.6],43.65),([196,246.9,293.7],49),([164.8,207.7,246.9],41.2)]   # Am F G E (tense)
MAJ=[([261.6,329.6,392],65.4),([196,246.9,293.7],49),([220,261.6,329.6],55),([174.6,220,261.6],43.65)]  # C G Am F (uplifting)
mus=np.zeros(N); K=kick(); C=clap()
def section(t0,t1,prog_,drums,arp=True,g=1.0):
    b=0; t=t0
    while t<t1-0.05:
        ch,root=prog_[b%4]; L=min(BAR,t1-t)
        add(mus,pad([f/2 for f in ch]+ch,L+0.3)*g,t)
        if arp:
            seq=ch+[ch[1]*2,ch[2],ch[0]*2,ch[1],ch[2]]
            for k in range(8):
                if k*BEAT/2<L: add(mus,piano(seq[k%len(seq)]*(2 if k%4==3 else 1))*g,t+k*BEAT/2,0.9 if k%2 else 1)
        if drums:
            add(mus,bass(root,L)*g,t)
            for k in range(4):
                tk=t+k*BEAT
                if tk>=t1: break
                if k in (0,2) or (drums>1 and k==3 and b%2): add(mus,K*g,tk)
                if k in (1,3): add(mus,C*g,tk)
                for h in range(2 if drums==1 else 4): add(mus,hat()*g,tk+h*BEAT/(2 if drums==1 else 4))
        b+=1; t+=BAR
section(0.5,29.78,MIN,1,True,0.85)
# door: drone
n=int(6.2*SR); tt=np.arange(n)/SR; drone=(np.sin(2*np.pi*55*tt)+0.5*np.sin(2*np.pi*82.4*tt)+0.3*np.sin(2*np.pi*110*tt*(1+0.002*np.sin(tt))))*np.minimum(1,tt/1.0)*0.12
add(mus,filt(drone,40,800),29.78)
section(35.95,57.84,MAJ,1,True,1.0)
section(57.84,71.69,MAJ,2,True,1.0)
section(71.69,DUR,MAJ,2,True,1.1)
# ---- sfx ----
fx=np.zeros(N)
def whoosh(L=0.5): n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),500,5000)*np.sin(np.pi*t/L)**2*0.32
def pop(): n=int(.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(900-500*t/.12)/SR)*np.exp(-t*40)*0.5
def click(): n=int(.05*SR); t=np.arange(n)/SR; return (filt(rng.standard_normal(n),2000)*np.exp(-t*150)+np.sin(2*np.pi*1800*t)*np.exp(-t*120))*0.5
def ding(f=1320): n=int(1.2*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*3.5)*0.25
def shimmer(): n=int(1.6*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*(0.5+0.5*np.sin(2*np.pi*(3+i)*t)) for i,f in enumerate([2093,2637,3136,4186]))*np.minimum(1,t/0.05)*np.exp(-t*1.4)*0.06
def riser(L=1.2): n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),900)*(t/L)**2.5*0.25+np.sin(2*np.pi*np.cumsum(220+880*(t/L)**2)/SR)*(t/L)**2*0.05
def impact(): n=int(1.8*SR); t=np.arange(n)/SR; return np.tanh(1.5*(np.sin(2*np.pi*np.cumsum(30+80*np.exp(-t*6))/SR)*np.exp(-t*2.5)+filt(rng.standard_normal(n),None,1200)*np.exp(-t*5)*0.6))*0.6
def glitch(L=0.35):
    n=int(L*SR); t=np.arange(n)/SR; s=np.zeros(n); k=0
    while k<n:
        seg=int(rng.uniform(0.01,0.04)*SR); f=rng.choice([180,440,880,1600,3200]); typ=rng.integers(0,3)
        tt=np.arange(min(seg,n-k))/SR
        s[k:k+len(tt)]= (np.sign(np.sin(2*np.pi*f*tt)) if typ==0 else (rng.standard_normal(len(tt)) if typ==1 else np.sin(2*np.pi*f*tt)*np.sign(np.sin(2*np.pi*37*tt))))*rng.uniform(0.3,0.9)
        k+=seg
    s=np.round(s*6)/6; return filt(s,100,9000)*0.32*np.minimum(1,(L-t)/0.05)
def tick(): n=int(.03*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*2400*t)*np.exp(-t*200)*0.22
def buzz(): n=int(.45*SR); t=np.arange(n)/SR; return np.sign(np.sin(2*np.pi*110*t))*0.25*np.exp(-t*3)*(t<0.18)+np.sign(np.sin(2*np.pi*100*t))*0.25*np.exp(-(t-0.22)*3)*(t>0.22)
def boing(): n=int(.5*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(300+250*np.sin(2*np.pi*7*t)*np.exp(-t*3)+200*np.exp(-t*6))/SR)*np.exp(-t*5)*0.3
def wobble(L=1.0): n=int(L*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(500+300*np.sin(2*np.pi*(3+6*t)*t))/SR)*np.sin(np.pi*t/L)*0.12
# hook
add(fx,impact(),0.0,1.0); add(fx,glitch(0.45),0.0,1.0); add(fx,whoosh(0.4),0.02,0.6); add(fx,whoosh(0.35),0.45,0.6); add(fx,pop(),0.55,0.5)
add(fx,pop(),2.85,0.8); add(fx,boing(),2.9,0.7)
for i,t in enumerate([6.1,6.25,6.4]): add(fx,pop(),t,0.6)
add(fx,wobble(1.1),6.1,0.8)
CUTS=[7.55,15.72,29.78,35.95,57.84,71.69]
for c in CUTS: add(fx,glitch(0.22),c-0.08,0.75); add(fx,whoosh(0.45),c-0.25,0.8)
add(fx,pop(),7.68,0.8)
for k in range(10): add(fx,tick(),10.5+k*0.38,0.5)
add(fx,pop(),15.82,0.8); add(fx,buzz(),18.95,0.7)
for t in [21.65,25.57,27.65]: add(fx,pop(),t,0.8)
add(fx,wobble(1.0),28.9,1.0)
add(fx,shimmer(),30.2,1.0); add(fx,riser(2.6),33.35,0.9); add(fx,impact(),35.95,0.6); add(fx,shimmer(),35.95,0.8)
VS=[34.15,39.78,42.39,45.25,49.01,52.94]
for i in range(1,5): add(fx,pop(),VS[i] if i<4 else VS[4],0.7); add(fx,ding(1568),(VS[i] if i<4 else VS[4])+1.0,0.35)
add(fx,ding(2093),VS[5]+0.2,0.45); add(fx,shimmer(),VS[5]+0.2,0.7)
for c in [43.23,50.5]: add(fx,whoosh(0.4),c-0.2,0.5)
add(fx,pop(),57.95,0.8)
for t in [61.69,63.15,64.05]: add(fx,pop(),t,0.8); add(fx,ding(1760),t+0.05,0.3)
add(fx,ding(2093),65.1,0.45); add(fx,shimmer(),65.1,0.6); add(fx,pop(),67.45,0.8)
add(fx,pop(),72.1,0.7); add(fx,pop(),73.9,0.7)
for k in range(3): add(fx,impact()*0.4,79.5+k*0.28,0.7)
add(fx,pop(),80.4,0.8); add(fx,pop(),83.3,0.8); add(fx,ding(1568),83.4,0.3); add(fx,pop(),84.0,0.7); add(fx,click(),85.9,1.0); add(fx,ding(2093),85.95,0.4)
add(fx,whoosh(0.5),86.4,0.8); add(fx,impact(),86.64,0.7); add(fx,shimmer(),86.9,0.9)
# ---- mix ----
env=np.convolve(np.abs(voice),np.ones(4800)/4800,"same"); duck=np.where(env>0.015,0.28,0.8); duck=np.convolve(duck,np.ones(12000)/12000,"same")
mf=np.minimum(1,np.arange(N)/(0.3*SR))*np.minimum(1,(N-np.arange(N))/(0.6*SR))
mix=voice+fx*0.5+mus*duck*mf*0.6
mix=np.tanh(mix*1.05)/np.tanh(1.05)
sv("mix10.wav",mix)
for s in range(0,88,6): print(s, round(20*np.log10(np.sqrt((voice[s*SR:(s+6)*SR]**2).mean())+1e-9)), round(20*np.log10(np.sqrt(((mus*duck*0.6)[s*SR:(s+6)*SR]**2).mean())+1e-9)))
