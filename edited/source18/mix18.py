import numpy as np
exec(open("fx_lib.py").read())
src=open("render18.py").read(); exec(src[src.index("SEG=["):src.index("def eo(")])
N=int((DUR+0.3)*SR)
def S(n): return ld(f"src/{n}.w48.wav")
BEAT=0.5; BAR=2.0
P=[([261.6,329.6,392],65.4),([196,246.9,293.7],49),([220,261.6,329.6],55),([174.6,220,261.6],43.65)]
mus=np.zeros(N); K=kick(); C=clap()
def sect(t0,t1,drums,hat16=False,g=1.0):
    t=t0
    while t<t1-0.01:
        b=int(round((t-1.5)/BAR))%4; ch,root=P[b]; L=min(BAR,t1-t)
        add(mus,pad([f/2 for f in ch]+ch,L+0.2)*0.6*g,t)
        seq=[ch[0]*2,ch[2],ch[1]*2,ch[2],ch[0]*2,ch[1],ch[2]*2,ch[1]]
        for k in range(8):
            if k*BEAT/2<L: add(mus,piano(seq[k])*0.7*g,t+k*BEAT/2,0.9 if k%2 else 1)
        if drums:
            add(mus,bass(root,L)*g,t)
            for k in range(4):
                tk=t+k*BEAT
                if tk>=t1: break
                add(mus,K,tk,0.95*g)
                if k in(1,3): add(mus,C,tk,0.8*g)
                for h in range(4 if hat16 else 2): add(mus,hat(),tk+h*BEAT/(4 if hat16 else 2),(0.8 if h%2==0 else 0.5)*g)
        t+=BAR
# intro build
add(mus,pad([130.8,164.8,196,261.6],1.6)*0.5,0.0)
add(mus,riser(1.5)*0.8,0.0)
sect(1.5,22.5,True)
sect(22.5,23.5,False)                      # short breath
add(mus,riser(1.0)*0.6,22.5)
sect(23.5,38.5,True,hat16=True)
add(mus,pad([130.8,164.8,196,261.6,329.6],3.0)*0.9,38.5); add(mus,piano(523.2)*1.0,38.5); add(mus,piano(659.3)*0.8,38.75); add(mus,piano(784)*0.8,39.0)
mus=mus[:N]; fo=np.ones(N); e=int(1.6*SR); fo[-e:]=np.linspace(1,0,e)**1.5; mus*=fo
mus=filt(mus,35,12000); mus*=0.25/(np.sqrt((mus**2).mean())+1e-9)
fx=np.zeros(N)
for t in (0.0,0.5,1.0): add(fx,S("shutter"),max(t-0.3,0)+ (0 if t==0 else 0),0.9)
add(fx,S("riserhit"),1.5-1.71,0.7); add(fx,S("impact"),1.5-0.15,0.5)
for ss in SECTION[1:]: add(fx,S("fastwhoosh"),T0[ss]-0.73,0.6)
add(fx,S("woosh2"),T0[4]-0.3,0.5)                     # name card
add(fx,S("paper").copy(),T0[7]+0.05,0.8); add(fx,S("paper"),T0[11]+0.05,0.8)
for ss in (4,15,19,24): add(fx,S("click"),T0[ss]+0.05,0.7)
add(fx,S("ting"),T0[15]-0.85+0.3,0.4)
add(fx,S("woosh2"),T0[27]-0.3,0.7); add(fx,S("chime"),T0[27]+0.05,0.8)
out=np.tanh((mus+fx*0.7)*1.1)/1.1
sv("mix18.wav",out); print("ok",DUR)
