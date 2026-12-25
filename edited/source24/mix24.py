import numpy as np, subprocess
exec(open("fx_lib.py").read())
FPS=24
src=open("render24.py").read()
for l in src.splitlines():
    if l.startswith("SK=") or l.startswith("PT="): exec(l)
exec(src[src.index("# ---------------- timeline"):src.index("# ---------------- helpers")])
ENDL=1.75; N=int((DUR+ENDL+0.05)*SR)
voice=np.zeros(N)
for si,(c,a,b) in enumerate(SEG):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i",f"raw/{c}.mp4","-vn","-ac","1","-ar",str(SR),
      "-af","highpass=f=80,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3,alimiter=limit=0.9",
      f"v{si}.wav"],check=True)
    v=ld(f"v{si}.wav"); f=int(0.02*SR); v[:f]*=np.linspace(0,1,f); v[-f:]*=np.linspace(1,0,f); add(voice,v,T0[si])
def arms(x): q=x[np.abs(x)>0.02]; return np.sqrt((q**2).mean()) if len(q) else 1
voice*=0.2/arms(voice)
# music 112 bpm upbeat major
BPM=112; BEAT=60/BPM; BAR=4*BEAT
P=[([261.6,329.6,392],65.4),([196,246.9,293.7],49),([220,261.6,329.6],55),([174.6,220,261.6],43.65)]
mus=np.zeros(N); K=kick(); C=clap(); t=0; b=0
while t<DUR+ENDL:
    ch,root=P[b%4]; L=BAR
    add(mus,pad([f/2 for f in ch]+ch,L+0.3)*0.7,t)
    seq=[ch[0]*2,ch[2],ch[1]*2,ch[2],ch[0]*2,ch[1],ch[2]*2,ch[1]]
    for k in range(8): add(mus,piano(seq[k])*0.8,t+k*BEAT/2,0.9 if k%2 else 1)
    add(mus,bass(root,L),t)
    for k in range(4):
        tk=t+k*BEAT; add(mus,K,tk,0.9 if k in(0,2) else 0.0)
        if k in(1,3): add(mus,C,tk,0.8)
        for h in range(2): add(mus,hat(),tk+h*BEAT/2,0.8)
    b+=1; t+=BAR
mus=mus[:N]; fo=np.ones(N); e=int(1.0*SR); fo[-e:]=np.linspace(1,0,e)**1.5 if False else fo[-e:]
fo[int((DUR+0.4)*SR):]=np.linspace(1,0,N-int((DUR+0.4)*SR))**1.5; mus*=fo
mus=filt(mus,40,11000)
venv=np.convolve(np.abs(voice),np.ones(2400)/2400,"same"); dd=np.where(venv>0.02,0.5,1.0); dd=np.convolve(dd,np.ones(7200)/7200,"same")
mus*=dd/(np.sqrt((mus**2).mean())+1e-9)*0.035
# sfx
fx=np.zeros(N)
add(fx,impact(),0.13,0.9); add(fx,whoosh(0.3),0.0,0.6)
for st,name,pos in CD[1:-1]: add(fx,whoosh(0.35),max(st-0.20,0),0.45); add(fx,pop(),st+0.05,0.5)
for e in TX[1:]:
    if e[2]: add(fx,pop(),e[0],0.28)
add(fx,click(),G(0,1.06),0.8)                       # camera off
add(fx,click(),G(0,4.36),0.9); add(fx,ding(1568),G(0,4.4),0.25)  # toggle
for k in range(4):
    for j in range(6): add(fx,tick(),G(1,0.43)+0.1+k*0.28+j*0.04,0.6)   # typing
for lab,ic,ts in SK: add(fx,pop(),G(1,ts),0.55)
add(fx,shimmer(),G(1,6.24),1.0)                     # HSIM logo
for k in range(3): add(fx,tick(),G(2,1.40)+0.35+k*0.35,1.0)
for lab,ic,ts in PT: add(fx,pop(),G(2,ts),0.55); add(fx,tick(),G(2,ts)+0.05,0.8)
add(fx,ding(1760),G(3,1.14),0.3)
for k in range(3): add(fx,pop(),G(3,1.94)+0.15+k*0.18,0.5)
for j in range(4): add(fx,tick(),G(3,4.50)+j*0.09,0.9)
add(fx,whoosh(0.25),G(3,4.50)+0.42,0.5); add(fx,pop(),G(3,4.98),0.7)
add(fx,ding(1568),G(3,5.14)-0.08,0.35); add(fx,ding(2093),G(3,5.14)+0.04,0.25)
add(fx,whoosh(0.4),DUR-0.1,0.5); add(fx,shimmer(),DUR+0.05,1.0); add(fx,impact(),DUR+0.0,0.5)
fx=filt(fx,60,None)*0.55
out=np.tanh((voice+mus+fx)*1.1)/1.1
sv("mix24.wav",out); print("ok",DUR)
