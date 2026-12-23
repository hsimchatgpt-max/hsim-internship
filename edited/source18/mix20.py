import numpy as np
exec(open("fx_lib.py").read())
src=open("render19.py").read(); exec(src[src.index("B=60/128"):src.index("def eo(")])
N=int((DUR+0.3)*SR); S=lambda n: ld(f"src/{n}.w48.wav")
def boom(f0=55,L=0.9):   # 808 bass hit with pitch drop
    n=int(L*SR); t=np.arange(n)/SR; fr=f0*(1+1.8*np.exp(-t*30))
    return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(fr)/SR))*np.exp(-t*3.2)*np.minimum(1,t/0.003)*0.55
def pluck(f,L=0.35):
    n=int(L*SR); t=np.arange(n)/SR
    return (np.sign(np.sin(2*np.pi*f*t))*0.3+np.sin(2*np.pi*f*t))*np.exp(-t*9)*0.12
# Am - F - C - G (A minor, energetic)
PROG=[(220,[440,523.3,659.3],55),(174.6,[349.2,440,523.3],43.65),(261.6,[392,523.3,659.3],65.4),(196,[392,493.9,587.3],49)]
mus=np.zeros(N); K=kick(); C=clap()
cuts=sorted(set(T0[1:I_END+1]))
nb=int(round(T0[I_END]/B))
for b in range(nb):
    t=b*B; bar=b//4; rootp,ch,bf=PROG[bar%4]
    intro=b<4; brk=(T0[I_ST]-0.01<=t<T0[I_STU]-0.01)
    if b%4==0: add(mus,pad(ch+[c/2 for c in ch],4*B+0.3)*(0.45 if intro else 0.35),t)
    # tone arpeggio on 16ths
    arp=[ch[0],ch[2],ch[1]*2,ch[2],ch[0]*2,ch[2],ch[1],ch[2]]
    for k in range(2): add(mus,pluck(arp[(b*2+k)%8]),t+k*B/2,1.0)
    if intro or brk: add(mus,hat(),t+B/2,0.5); continue
    add(mus,K,t,0.8)
    if b%2==1: add(mus,C,t,0.75)
    for h in range(4): add(mus,hat(),t+h*B/4,0.9 if h%2==0 else 0.45)
# bass on every cut (the "base" the clips land on)
for c in cuts:
    if c>=T0[I_END]-0.01: continue
    bar=int(c/B)//4; add(mus,boom(PROG[bar%4][2]),c,1.0)
# risers into sections
add(mus,riser(4*B)*0.9,T0[4]-4*B+0.01) if False else None
add(mus,riser(1.0)*0.7,T0[I_STU]-1.0)
# end
add(mus,pad([220,261.6,329.6,440,523.3],3.2)*0.8,T0[I_END]); add(mus,boom(55,1.6),T0[I_END],1.1)
for i,f in enumerate([523.3,659.3,880]): add(mus,piano(f),T0[I_END]+0.2+i*B/2,0.8)
mus=mus[:N]; fo=np.ones(N); e=int(1.8*SR); fo[-e:]=np.linspace(1,0,e)**1.5; mus*=fo
mus=filt(mus,28,13000); mus*=0.26/(np.sqrt((mus**2).mean())+1e-9)
fx=np.zeros(N)
def thump():
    n=int(0.35*SR); t=np.arange(n)/SR
    return np.tanh(2*np.sin(2*np.pi*np.cumsum(70*(1+2*np.exp(-t*40)))/SR))*np.exp(-t*12)*0.5
def swish(L=0.22):
    n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),1500,9000)*(t/L)**2*np.exp(-(t/L-1)**2*0)*0.35
for i in range(4): add(fx,S("shutter"),max(T0[i]-0.33,0),0.8)
add(fx,S("riserhit"),T0[4]-1.71,0.8); add(fx,S("impact"),T0[4]-0.15,0.6)
for ss in SECTION[1:]: add(fx,S("fastwhoosh"),T0[ss]-0.73,0.6)
add(fx,S("woosh2"),T0[I_V]-0.3,0.6); add(fx,S("ting"),T0[I_V]+0.15-0.85,0.35)
add(fx,S("paper"),T0[I_BMC]-0.1,1.0); add(fx,S("paper"),T0[I_EMC]-0.1,1.0)
add(fx,S("click"),T0[I_STU]+0.05,0.8); add(fx,S("click"),T0[I_DIS]+0.05,0.8)
add(fx,S("chime"),T0[I_END]+0.05,0.9); add(fx,S("woosh1"),T0[I_END]-0.38,0.7)
wn=0
for i,x in enumerate(SB):
    wd,sty=x[3],x[4]
    if not wd: continue
    t=T0[i]
    if sty=="s": add(fx,S("paper"),t-0.2,1.0); add(fx,S("ting"),t+0.1-0.85,0.35); continue
    if sty=="w":
        add(fx,swish(),t-0.22,1.0); add(fx,thump(),t,0.9)
        add(fx,S("woosh1") if wn%2 else S("woosh2"),t-(0.38 if wn%2 else 0.3),0.35); wn+=1
    elif sty=="m":
        add(fx,pop(),t,1.0); add(fx,thump(),t,0.7); add(fx,S("ting"),t-0.75,0.3)
    else:
        add(fx,S("click"),t-0.05,1.0); add(fx,S("shutter"),t-0.33,0.45); add(fx,thump(),t,0.6)
fx=fx[:N]
sv("sfx_only.wav",np.tanh(fx*1.2)/1.2)
out=np.tanh((mus+fx*0.6)*1.15)/1.15
sv("mix20.wav",out); print("ok")
