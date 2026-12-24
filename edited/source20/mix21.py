import numpy as np
exec(open("fx_lib.py").read())
src=open("render20.py").read(); BLUE=BLUE2=MAG=PURP=(0,0,0); exec(src[src.index("SPEND=46.6"):src.index("def eo(")])
N=int((DUR+0.2)*SR); S=lambda n: ld(f"../v18/src/{n}.w48.wav")
v=ld("voice.wav"); voice=np.zeros(N); voice[:len(v)]=v
B=0.6
def bell(f,L=1.2):
    n=int(L*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+0.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*10))*np.exp(-t*3)*0.12
def shaker():
    n=int(0.08*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),7000)*np.exp(-t*50)*0.06
PROG=[([261.6,329.6,392],65.4),([220,261.6,329.6],55),([174.6,220,261.6],43.65),([196,246.9,293.7],49)]
mus=np.zeros(N); K=kick(); C=clap()
def section(t0,t1,drums=0,bells=1,g=1.0):
    t=t0; b=0
    while t<t1-0.01:
        bar=int(round((t)/(4*B)))%4; ch,root=PROG[bar]; L=min(4*B,t1-t)
        add(mus,pad(ch+[c*2 for c in ch],L+0.3)*0.5*g,t)
        arp=[ch[0]*2,ch[1]*2,ch[2]*2,ch[1]*2,ch[0]*4,ch[2]*2,ch[1]*2,ch[2]*2]
        for k in range(8):
            tk=t+k*B/2
            if tk>=t1: break
            add(mus,(bell(arp[k]) if bells else piano(arp[k])*0.6)*g,tk)
        for k in range(4):
            tk=t+k*B
            if tk>=t1: break
            for h in range(2): add(mus,shaker(),tk+h*B/2,g*(1 if h else 0.6))
            if drums:
                add(mus,K,tk,0.8*g)
                if k in (1,3): add(mus,C,tk,0.6*g)
                if drums>1:
                    for h in range(4): add(mus,hat(),tk+h*B/4,0.5*g)
        if drums: add(mus,bass(root,L)*g,t)
        t+=4*B
section(0,15.93,0,1,0.8)
add(mus,riser(1.6)*0.7,15.93-1.6)
add(mus,pad([261.6,329.6,392,523.3,659.3],3.2)*0.9,15.93)
for i,f in enumerate([1046.5,1318.5,1568,2093]): add(mus,bell(f,1.6)*1.2,15.93+i*0.12)
add(mus,shimmer()*1.5,15.93); add(mus,shimmer()*1.2,17.0)
section(18.78,29.7,1,1,0.9)
section(29.7,33.98,0,0,0.6)
add(mus,riser(1.2)*0.6,33.98-1.2)
section(33.98,VEND,2,1,1.0)
add(mus,pad([261.6,329.6,392,523.3],2.6)*0.9,VEND); add(mus,K,VEND,1.0)
for i,f in enumerate([523.3,659.3,784,1046.5]): add(mus,bell(f,1.6)*1.4,VEND+0.15+i*0.15)
mus=mus[:N]; fo=np.ones(N); e=int(1.2*SR); fo[-e:]=np.linspace(1,0,e)**1.5; mus*=fo
mus=filt(mus,40,12000); mus*=0.12/(np.sqrt((mus**2).mean())+1e-9)
# duck under voice
env=np.convolve(np.abs(voice),np.ones(2400)/2400,'same'); env=np.convolve((env>0.02).astype(float),np.ones(9600)/9600,'same')
mus*=1-0.5*np.clip(env*1.5,0,1)
fx=np.zeros(N)
add(fx,S("woosh2"),0.0,0.5); add(fx,ding(1568),0.3,0.6)
add(fx,S("lowboom"),15.93-6.42,0.5); add(fx,S("chime"),15.93-0.3,0.7)
for ch in CAP:
    add(fx,S("woosh1"),ch[0][0]-0.38,0.25)
    for st,w_,hl in ch:
        if hl: add(fx,pop(),st,0.6)
        else: add(fx,click(),st,0.15)
for (a,b,pre,l1,l2,cols,kt) in ROLES:
    add(fx,S("fastwhoosh"),a-0.73+0.05,0.4); add(fx,S("impact"),kt-0.15,0.55)
    if l2: add(fx,S("click"),kt+0.25,0.6)
add(fx,S("riserhit"),HSIM_FLASH[0]-1.71,0.6); add(fx,S("shutter"),HSIM_FLASH[0]-0.33,0.9); add(fx,S("impact"),HSIM_FLASH[0]-0.15,0.6)
add(fx,S("lowboom"),ACTION[0]-6.42,0.6); add(fx,pop(),JOIN[0],0.8); add(fx,S("ting"),JOIN[0]-0.85+0.1,0.4)
add(fx,S("woosh2"),VEND-0.3,0.6); add(fx,S("chime"),VEND+0.1,0.6)
fx=fx[:N]
vo=voice*(0.5/ (np.percentile(np.abs(voice[voice!=0]),99.5)+1e-9))
out=np.tanh((vo+mus+fx*0.5)*1.1)/1.1
# magical rise: rising twinkles + whoosh-up into the cut
for k in range(18):
    tk=14.6+k*(15.93-14.6)/18; f=880*2**(k/12*1.0)
    add(fx,ding(f)*0.5,tk,0.35+0.03*k)
add(fx,riser(1.4)*1.2,15.93-1.4); add(fx,shimmer()*2.0,14.9); add(fx,shimmer()*2.0,15.6)
out=np.tanh((vo+mus+fx*0.5)*1.1)/1.1
sv("mix20.wav",out); print("ok",DUR)
