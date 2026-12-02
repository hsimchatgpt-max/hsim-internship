import numpy as np, wave
SR=48000
rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def lp(x,a):  # one-pole lowpass, a in (0,1)
    y=np.empty_like(x); s=0.
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
def bp_sweep(x,f0,f1):
    # time-varying state-variable bandpass
    n=len(x); f=np.geomspace(f0,f1,n); y=np.zeros(n); low=band=0.;q=0.7
    for i in range(n):
        F=2*np.sin(np.pi*f[i]/SR); high=x[i]-low-q*band; band+=F*high; low+=F*band; y[i]=band
    return y
def norm(x,peak=0.9): return x/ (np.abs(x).max()+1e-9)*peak
def whoosh(d=0.5,up=True):
    n=rng.standard_normal(int(SR*d)); tt=t(d)
    y=bp_sweep(n,300,4000) if up else bp_sweep(n,4000,300)
    env=np.sin(np.pi*np.clip(tt/d,0,1))**1.6
    return norm(y*env,0.7)
def pop():
    tt=t(0.14); f=np.geomspace(1100,260,len(tt)); ph=2*np.pi*np.cumsum(f)/SR
    return norm(np.sin(ph)*np.exp(-tt*38)+0.3*rng.standard_normal(len(tt))*np.exp(-tt*400),0.8)
def tick():
    tt=t(0.05); return norm(np.sin(2*np.pi*2400*tt)*np.exp(-tt*120),0.5)
def ding():
    tt=t(1.2); y=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,a,k in [(1318.5,1,3),(2637,.4,5),(3951,.2,7),(1975.5,.3,4)])
    return norm(y*(1-np.exp(-tt*400)),0.6)
def coin():
    a=t(0.08); b=t(0.35)
    s1=np.sign(np.sin(2*np.pi*988*a))*0.3; s2=np.sign(np.sin(2*np.pi*1319*b))*0.3*np.exp(-b*8)
    return norm(lp(np.concatenate([s1,s2]),0.35),0.45)
def typing(d=0.8,rate=14):
    y=np.zeros(int(SR*d))
    for k in range(int(d*rate)):
        p=int((k/rate+rng.uniform(0,0.02))*SR); c=rng.standard_normal(600)*np.exp(-np.arange(600)/80)
        c=lp(c,0.5); y[p:p+600]+=c[:len(y)-p]*rng.uniform(0.5,1)
    return norm(y,0.5)
def boom():
    tt=t(1.0); f=np.geomspace(120,38,len(tt)); ph=2*np.pi*np.cumsum(f)/SR
    y=np.sin(ph)*np.exp(-tt*4)+0.4*lp(rng.standard_normal(len(tt)),0.05)*np.exp(-tt*20)
    return norm(np.tanh(y*2),0.9)
def riser(d=1.2):
    n=rng.standard_normal(int(SR*d)); tt=t(d)
    y=bp_sweep(n,200,6000)*(tt/d)**2
    tone=np.sin(2*np.pi*np.cumsum(np.geomspace(200,900,len(tt)))/SR)*0.25*(tt/d)**2
    return norm(y+tone,0.6)
def swish_click():
    return norm(np.concatenate([whoosh(0.18)*0.6, pop()*0]),0.5)
def music(d=29.0,bpm=100):
    n=int(SR*d); y=np.zeros(n); beat=60/bpm; tt=t(d)
    chords=[[220,261.6,329.6],[174.6,220,261.6],[130.8,164.8,196],[196,246.9,293.7]]
    bar=beat*4
    for i in range(int(d/bar)+1):
        ch=chords[i%4]; s=int(i*bar*SR); e=min(n,int((i+1)*bar*SR)); seg=tt[:e-s]
        env=np.minimum(1,seg/0.4)*np.minimum(1,(bar-seg)/0.4)
        pad=sum(np.sin(2*np.pi*f*seg)+0.3*np.sin(2*np.pi*2*f*seg+0.5) for f in ch)/3
        y[s:e]+=pad*env*0.22
        y[s:e]+=np.sin(2*np.pi*ch[0]/2*seg)*env*0.18  # bass
    k=boom()[:int(0.35*SR)]*np.exp(-t(0.35)*6)
    h=lp(rng.standard_normal(int(0.05*SR)),0.9)*np.exp(-t(0.05)*90)
    for b in range(int(d/beat)):
        s=int(b*beat*SR)
        if b%2==0 and s+len(k)<n: y[s:s+len(k)]+=k*0.5
        s2=int((b+0.5)*beat*SR)
        if s2+len(h)<n: y[s2:s2+len(h)]+=h*0.12
    return norm(y,0.8)
def save(name,x):
    x=np.clip(x,-1,1); w=wave.open(name+".wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
for nm,fn in [("whoosh",lambda:whoosh(0.5)),("whoosh_s",lambda:whoosh(0.3)),("whoosh_d",lambda:whoosh(0.5,False)),("pop",pop),("tick",tick),("ding",ding),("coin",coin),("typing",typing),("boom",boom),("riser",riser),("music",music)]:
    save("sfx_"+nm,fn())
print("done")
