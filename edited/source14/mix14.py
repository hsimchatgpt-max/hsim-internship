import numpy as np, subprocess
exec(open("fx_lib.py").read())
DUR=22.95; N=int(DUR*SR)
SEG=[("01",0.95,4.10),("02",0.70,5.25),("03",0.50,5.50),(None,0,1.50),("04",0.85,5.40),("05",1.15,2.75),("END",0,2.60)]
T0=[];t=0
for c,a,b in SEG: T0.append(t); t+=b-a
# ---- voice ----
voice=np.zeros(N)
for (c,a,b),t0 in zip(SEG,T0):
    if c in (None,"END"): continue
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i",f"voc_{c}.wav","-ac","1","-ar",str(SR),
        "-af","highpass=f=85,afftdn=nr=6:nf=-50,agate=threshold=0.015:ratio=4:range=0.08:attack=3:release=120,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=4,alimiter=limit=0.9",
        f"v_{c}.wav"],check=True)
    v=ld(f"v_{c}.wav"); n=len(v); f=int(0.03*SR); v[:f]*=np.linspace(0,1,f); v[-f:]*=np.linspace(1,0,f)
    add(voice,v,t0)
def arms(x): q=x[np.abs(x)>0.02]; return np.sqrt((q**2).mean()) if len(q) else 1
voice*=0.2/arms(voice)
# ---- music: 120 bpm, uplifting, soft ----
BEAT=0.5; BAR=2.0
MAJ=[([261.6,329.6,392],65.4),([196,246.9,293.7],49),([220,261.6,329.6],55),([174.6,220,261.6],43.65)]
MIN=[([220,261.6,329.6],55),([174.6,220,261.6],43.65),([196,246.9,293.7],49),([164.8,207.7,246.9],41.2)]
mus=np.zeros(N); K=kick(); C=clap()
def section(t0,t1,prog,drums,g=1.0):
    b=0;t=t0
    while t<t1-0.05:
        ch,root=prog[b%4]; L=min(BAR,t1-t)
        add(mus,pad([f/2 for f in ch]+ch,L+0.3)*g,t)
        seq=ch+[ch[1]*2,ch[2],ch[0]*2,ch[1],ch[2]]
        for k in range(8):
            if k*BEAT/2<L: add(mus,piano(seq[k%len(seq)]*(2 if k%4==3 else 1))*g,t+k*BEAT/2,0.9 if k%2 else 1)
        if drums:
            add(mus,bass(root,L)*g,t)
            for k in range(4):
                tk=t+k*BEAT
                if tk>=t1: break
                if k in (0,2): add(mus,K*g,tk)
                if k in (1,3) and drums>1: add(mus,C*g,tk)
                for h in range(2): add(mus,hat()*g,tk+h*BEAT/2)
        b+=1;t+=BAR
section(0.0,T0[2],MIN,1,0.9)          # problem: tense
section(T0[2],T0[6],MAJ,2,1.0)        # solution: uplifting
section(T0[6],DUR,MAJ,1,0.9)
fo=np.ones(N); e=int(0.8*SR); fo[-e:]=np.linspace(1,0,e)**1.5; mus*=fo
mus=filt(mus,40,12000)
venv=np.convolve(np.abs(voice),np.ones(2400)/2400,"same"); dd=np.where(venv>0.02,0.45,1.0); dd=np.convolve(dd,np.ones(7200)/7200,"same")
mus*=dd*0.22/ (np.sqrt((mus**2).mean())+1e-9)*0.25
# ---- sfx ----
fx=np.zeros(N)
add(fx,impact(),0.0,0.8); add(fx,glitch(0.3),0.0,0.9)
add(fx,glitch(0.15),2.42,0.5); add(fx,whoosh(0.35),1.45,0.7); add(fx,riser(0.45),1.55,0.5); add(fx,impact(),2.0,0.45); add(fx,riser(0.4),2.05,0.45); add(fx,impact(),2.45,0.85); add(fx,glitch(0.15),17.68,0.5); add(fx,impact(),17.71,0.45)
for c in [T0[1],4.95,T0[2],10.30,T0[4],T0[5]]: add(fx,whoosh(0.5),c-0.25,0.8)
add(fx,riser(1.0),T0[3]-1.0,0.6); add(fx,impact(),T0[3],0.55)
add(fx,riser(0.8),T0[6]-0.8,0.5); add(fx,impact(),T0[6],0.5); add(fx,shimmer(),T0[6]+0.15,1.0)
for t in [1.62,3.25,5.0,5.25,6.75,7.80,10.35,16.5,17.68]: add(fx,pop(),t,0.5)
for t in [8.50,8.95,9.35,9.70]: add(fx,click(),t,0.6)
for t in [T0[3]+0.15+k*0.07 for k in range(5)]: add(fx,tick(),t,0.8)
for t in [T0[3]+0.7,T0[3]+0.95]: add(fx,ding(1568),t,0.4)
add(fx,pop(),T0[6]+0.7,0.6); add(fx,ding(1760),T0[6]+1.2,0.35)
fx=filt(fx,40,None)*0.8
out=voice+mus+fx
out=np.tanh(out*1.1)/1.1
sv("mix14.wav",out)
print("rms voice",20*np.log10(arms(voice)),"music",20*np.log10(np.sqrt((mus**2).mean())))
