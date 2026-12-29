import numpy as np, subprocess, sys
exec(open("../v17/fx_lib.py").read())
sys.argv=["x","none"]
src=open("render27.py").read()
ns={}; exec(src.split("# ---------- frame source")[0].replace('os.chdir(os.path.dirname(os.path.abspath(__file__)))',''),ns)
T=ns["T"]; MODES=ns["MODES"]; DUR=ns["DUR_RAW"]; ENDL=ns["ENDL"]
N=int((DUR+ENDL+0.1)*SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","raw/raw.mp4","-vn","-ac","1","-ar",str(SR),"-af",
 "highpass=f=80,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3,alimiter=limit=0.9","v.wav"],check=True)
voice=np.zeros(N); v=ld("v.wav"); add(voice,v,0)
def arms(x): q=x[np.abs(x)>0.02]; return np.sqrt((q**2).mean()) if len(q) else 1
voice*=0.2/arms(voice)
def S(n): return ld(f"../v18/src/{n}.w48.wav")
# music: 118 bpm bright, original
BPM=118; BEAT=60/BPM; BAR=4*BEAT
P=[([293.7,370,440],73.4),([246.9,293.7,370],61.7),([196,246.9,293.7],49),([220,277.2,329.6],55)]
mus=np.zeros(N); K=kick(); C=clap(); t=0; b=0
while t<DUR+ENDL:
    ch,root=P[b%4]
    add(mus,pad([f/2 for f in ch]+ch,BAR+0.3)*0.6,t)
    seq=[ch[0]*2,ch[2],ch[1]*2,ch[2],ch[0]*2,ch[1],ch[2]*2,ch[1]]
    for k in range(8): add(mus,piano(seq[k])*0.7,t+k*BEAT/2,0.9 if k%2 else 1)
    add(mus,bass(root,BAR),t); add(mus,bass(root,BEAT),t+2.5*BEAT,0.7)
    for k in range(4):
        tk=t+k*BEAT; add(mus,K,tk,0.95)
        if k in(1,3): add(mus,C,tk,0.75)
        for h in range(2): add(mus,hat(),tk+h*BEAT/2,0.9 if h else 0.5)
    b+=1; t+=BAR
mus=mus[:N]
# drop the beat under BIG moments (stop/start feel) and fade at end
env=np.ones(N)
for a,m in MODES:
    if m=="BIG": i=int(a*SR); env[i:i+int(0.25*SR)]=np.linspace(0.25,1,int(0.25*SR))
e0=int((DUR+0.6)*SR); env[e0:]=np.linspace(1,0,N-e0)**1.5
mus*=env; mus=filt(mus,40,11000)
venv=np.convolve(np.abs(voice),np.ones(2400)/2400,"same"); dd=np.where(venv>0.02,0.5,1.0); dd=np.convolve(dd,np.ones(7200)/7200,"same")
mus*=dd/(np.sqrt((mus**2).mean())+1e-9)*0.04
fx=np.zeros(N)
add(fx,S("impact"),0.0,0.8); add(fx,S("fastwhoosh"),0.0,0.6); add(fx,S("woosh2"),0.25,0.6); add(fx,pop(),0.35,0.6); add(fx,S("woosh1"),1.15,0.5)
for a,m in MODES[1:]:
    if m=="BIG": add(fx,S("riserhit"),max(a-0.9,0),0.5); add(fx,S("lowboom"),a-0.03,0.8)
    else: add(fx,S("fastwhoosh"),a-0.08,0.5)
for w,n,g in [("Digital",1,.6),("Video",1,.6),("HSIM",1,.0),("dono",1,.5),("8",1,.5),("AI",1,.5),("UGC",1,.5),("AI",2,.5),("Professional",2,.5),("Advanced",1,.5),
              ("HeyGen",1,.6),("Google",1,.6),("Adobe",1,.6),("practical",1,.5)]:
    if g: add(fx,pop(),T(w,n)-0.07,g); add(fx,S("click"),T(w,n)-0.02,g*0.5)
add(fx,S("shutter"),T("HSIM",1)-0.05,0.7); add(fx,shimmer(),T("HSIM",1),1.0)
for j in range(40): add(fx,tick(),T("seekhne")+0.15+j*0.033,0.55)          # search typing
for j in range(8): add(fx,tick(),T("8")+j*0.075,0.9)                        # counter
add(fx,S("ting"),T("8")+0.6,0.5); add(fx,S("ting"),T("introduce"),0.5)
add(fx,S("chime"),T("free"),0.5); add(fx,click(),T("book")+0.65,1.0); add(fx,S("ting"),T("book")+0.7,0.5)
add(fx,S("woosh2"),DUR-0.1,0.6); add(fx,shimmer(),DUR+0.1,1.0)
add(fx,S("fastwhoosh"),31.85,0.5); add(fx,pop(),31.97,0.7); add(fx,S("ting"),32.05,0.4)
fx=filt(fx,60,None)*0.6
out=np.tanh((voice+mus+fx)*1.1)/1.1
sv("mix27.wav",out); print("ok",DUR)
