import numpy as np, wave
SR=48000; DUR=46.5; N=int(DUR*SR); rng=np.random.default_rng(5)
def ld(n):
    w=wave.open(n); ch=w.getnchannels(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    a=a.reshape(-1,ch); return a.mean(1) if ch>1 else a[:,0]
def ldst(n):
    w=wave.open(n); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return a.reshape(-1,2)
def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones_like(f)
    if lo: m*=1/(1+(lo/np.maximum(f,1))**4)
    if hi: m*=1/(1+(f/hi)**4)
    return np.fft.irfft(X*m,len(x))
def env(n,att,dec): t=np.arange(n)/SR; return np.minimum(1,t/max(att,1e-4))*np.exp(-t/dec)
def add(buf,s,t,g=1.):
    p=int(t*SR); 
    if p>=len(buf): return
    e=min(len(buf),p+len(s)); buf[p:e]+=s[:e-p]*g
# instruments
def kick():
    n=int(.45*SR); t=np.arange(n)/SR; f=45+110*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(2*np.sin(ph)*np.exp(-t*7))*0.9
def b808(fr,L=0.9):
    n=int(L*SR); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(fr*(1+0.5*np.exp(-t*40)))/SR
    return np.tanh(2.2*np.sin(ph))*np.minimum(1,t/0.005)*np.exp(-t*2.2)*0.6
def clap():
    n=int(.25*SR); s=np.zeros(n)
    for k,d in enumerate([0,0.011,0.022]): add(s,filt(rng.standard_normal(int(.2*SR)),900,6000)*env(int(.2*SR),0.001,0.03 if k<2 else 0.09),d)
    return s*0.5
def hat(op=False):
    n=int((.18 if op else .05)*SR); return filt(rng.standard_normal(n),7000,None)*env(n,0.001,0.06 if op else 0.012)*0.25
def saw(fr,n): t=np.arange(n)/SR; return 2*((t*fr)%1)-1
def pad(freqs,L):
    n=int(L*SR); s=sum(saw(f*d,n) for f in freqs for d in (0.996,1.004)); s=filt(s,120,1800)
    e=np.minimum(1,np.arange(n)/(0.25*SR))*np.minimum(1,(n-np.arange(n))/(0.2*SR)); return s*e*0.035
def pluck(fr):
    n=int(.35*SR); t=np.arange(n)/SR; s=np.sign(np.sin(2*np.pi*fr*t))*0.5+np.sin(2*np.pi*fr*2*t)*0.3
    return filt(s*np.exp(-t*9),200,5000)*0.12
BPM=140; BEAT=60/BPM; BAR=4*BEAT; ST=BAR/16; T0=7.15
CH=[([220,261.6,329.6],55),([174.6,220,261.6],43.65),([261.6,329.6,392],65.4),([196,246.9,293.7],49)]
ARP=[[440,523.3,659.3,523.3],[349.2,440,523.3,440],[523.3,659.3,784,659.3],[392,493.9,587.3,493.9]]
mus=np.zeros(N); drum=np.zeros(N); K=kick(); C=clap()
nb=int((DUR-T0)/BAR)+1
for b in range(nb):
    t0=T0+b*BAR; chord,root=CH[b%4]
    brk = 37.3<=t0<41.1
    if t0<DUR: add(mus,pad(chord,BAR),t0,3.0 if brk else 1)
    for s in range(16):
        ts=t0+s*ST
        if ts>=DUR-0.3: break
        if not brk:
            if s in (0,10) or (s==7 and b%2): add(drum,K,ts,1)
            if s in (0,10): add(mus,b808(root,0.8 if s==0 else 0.6),ts,1)
            if s==8: add(drum,C,ts,1)
            if s%2==0 or (b%2==1 and s>=12): add(drum,hat(s==14 and b%2==0),ts,0.8 if s%4 else 1)
        if brk and s%2==0: add(drum,hat(),ts,0.7)
        if s%2==0: add(mus,pluck(ARP[b%4][(s//2)%4]*(2 if b%8>=4 else 1)),ts,0.9 if not brk else 2.4)
# sidechain
sc=np.ones(N)
for b in range(nb):
    for s in (0,10):
        p=int((T0+b*BAR+s*ST)*SR); L=int(0.25*SR); e=min(N,p+L)
        if p<N: sc[p:e]=np.minimum(sc[p:e],1-0.6*np.exp(-np.arange(e-p)/SR/0.07)[::-1][::-1]*1)
mus=mus*sc+drum
# riser + fade in before drop
n=int(1.0*SR); t=np.arange(n)/SR; riser=filt(rng.standard_normal(n),800,None)*(t/1.0)**2*0.25+np.sin(2*np.pi*np.cumsum(200+600*(t/1)**2)/SR)*(t/1)**2*0.08
fx=np.zeros(N); add(fx,riser,T0-1.0)
# explosion
def boom():
    n=int(2.0*SR); t=np.arange(n)/SR; sub=np.sin(2*np.pi*np.cumsum(28+70*np.exp(-t*5))/SR)*np.exp(-t*2.2)
    ns=filt(rng.standard_normal(n),None,900)*np.exp(-t*3.5)*0.8
    cr=np.zeros(n); idx=rng.integers(int(.05*SR),int(1.4*SR),180); cr[idx]=rng.uniform(-1,1,180)*np.exp(-idx/SR*2.5); cr=filt(cr,1500,None)*3
    s=np.tanh(1.6*(sub*0.9+ns+cr)); s[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR)); return s*0.8
def whoosh(L=0.6,up=True):
    n=int(L*SR); t=np.arange(n)/SR; s=filt(rng.standard_normal(n),400,4000); e=np.sin(np.pi*t/L)**2; return s*e*0.35
GL=ld("../v5/glitch.wav"); POP=ld("../v5/sfx_pop.wav"); DING=ld("../v5/sfx_ding.wav")
for te in [7.15,9.8,13.85,18.45,24.2,29.4,34.6,41.2]: add(fx,boom(),te-0.02,1.0 if te in (7.15,41.2) else 0.75)
for tg in [13.3,22.05,26.8,32.0,37.3,46.2]: add(fx,GL,tg-0.08,0.7)
for tw in [9.0,13.0,18.1,21.7,23.9,28.95,34.3,37.0,40.8]: add(fx,whoosh(0.7),tw,0.9)
for tp in [26.95,32.15]: add(fx,boom()[:int(0.5*SR)]*np.linspace(1,0,int(0.5*SR)),tp,0.5)
add(fx,DING,42.0,0.4)
# hook from reference
hk=ldst("hook.wav"); hn=len(hk); fo=np.ones(hn); a=int(6.75*SR); fo[a:]=np.linspace(1,0,hn-a)
mixL=np.zeros(N); mixR=np.zeros(N); mixL[:hn]+=hk[:,0]*fo*1.9; mixR[:hn]+=hk[:,1]*fo*1.9
mfade=np.minimum(1,np.maximum(0,(np.arange(N)/SR-(T0-0.05))/0.05))*np.minimum(1,(N-np.arange(N))/(1.0*SR))
m=mus*0.55*mfade+fx*0.6
mixL+=m; mixR+=m
st=np.stack([mixL,mixR],1); st=np.tanh(st*1.1)/np.tanh(1.1)
w=wave.open("mix7.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print("ok")
