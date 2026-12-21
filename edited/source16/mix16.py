import numpy as np, subprocess, wave
exec(open("fx_lib.py").read())
BPM=132; BEAT=60/BPM; BAR=4*BEAT; DUR=16*BAR+0.25; N=int(DUR*SR)
S2,S3,S4,S5,S6,S7=[k*BAR for k in (2,4,6,8,10,12)]; VOICE_T=S7+0.45
mus=np.zeros(N)
nf={'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'A5':880.0}
A=[('E5',1),('E5',1),('E5',2),('E5',1),('E5',1),('E5',2),('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4)]
Bm=[('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('E5',1),('D5',1),('D5',1),('E5',1),('D5',2),('G5',2)]
Cm=[('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('G5',1),('G5',1),('F5',1),('D5',1),('C5',4)]
MEL=A+Bm+A+Cm
def bell(f,L):
    n=int(L*SR); t=np.arange(n)/SR
    s=(np.sin(2*np.pi*f*t)*np.exp(-t*3)+0.5*np.sin(2*np.pi*f*2*t)*np.exp(-t*5)+0.25*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*8)+0.12*np.sin(2*np.pi*f*4.2*t)*np.exp(-t*12))
    return s*np.minimum(1,t/0.003)*0.16
t=0.0
for nm,b in MEL:
    f=nf[nm]; add(mus,bell(f,max(1.2,b*BEAT+0.6)),t); add(mus,bell(f*2,1.0)*0.25,t+0.005); t+=b*BEAT
CH={'C':[130.81,164.81,196.0],'F':[174.61,220.0,261.63],'D7':[146.83,185.0,220.0,261.63],'G7':[196.0,246.94,293.66,349.23],'G':[196.0,246.94,293.66]}
PROG=['C','C','C','C','F','C','D7','G7','C','C','C','C','F','C','G7','C']
ROOT={'C':65.41,'F':87.31,'D7':73.42,'G7':98.0,'G':98.0}
K=kick(); Cl=clap()
def sleigh():
    n=int(.09*SR); tt=np.arange(n)/SR; s=filt(rng.standard_normal(n),5500)*np.exp(-tt*45)
    return s*(1+0.6*np.sin(2*np.pi*31*tt))*0.07
for k,c in enumerate(PROG):
    t0=k*BAR
    add(mus,pad(CH[c]+[x*2 for x in CH[c]],BAR+0.3)*1.3,t0)
    for b in range(4):
        tb=t0+b*BEAT
        if k>=1 and b in (0,2): add(mus,bass(ROOT[c],BEAT*1.9),tb)
        if k>=1 and b in (0,2): add(mus,K*0.8,tb)
        if k>=2 and b in (1,3): add(mus,Cl*0.8,tb)
        for e in range(2): add(mus,sleigh()*(0.6 if e else 1.0),tb+e*BEAT/2)
mus=filt(mus,35,13000)
mus/=np.sqrt((mus**2).mean())+1e-9; mus*=0.09
# ---- voice ----
subprocess.run(["ffmpeg","-v","error","-y","-i","tts/cta_rohan.wav","-ar",str(SR),"-ac","1","-af","highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1.2:g=3,acompressor=threshold=-20dB:ratio=3:makeup=3,alimiter=limit=0.9","tts/cta48.wav"],check=True)
v=ld("tts/cta48.wav"); voice=np.zeros(N); add(voice,v,VOICE_T)
q=voice[np.abs(voice)>0.02]; voice*=0.2/np.sqrt((q**2).mean())
env=np.convolve(np.abs(voice),np.ones(2400)/2400,"same"); dd=np.where(env>0.01,0.4,1.0); dd=np.convolve(dd,np.ones(9600)/9600,"same"); mus*=dd
fo=np.ones(N); e=int(1.0*SR); fo[-e:]=np.linspace(1,0,e); mus*=fo
# ---- sfx ----
fx=np.zeros(N)
add(fx,shimmer(),0.05,0.9); add(fx,riser(0.45),0.0,0.5)
add(fx,whoosh(0.6),0.42,1.0); add(fx,pop(),0.45,0.7)
add(fx,impact(),1.33,0.9)
add(fx,whoosh(0.5),S2+0.05,0.6)
for i in range(0,26,2): add(fx,tick(),S2+0.3+2.2*i/25,0.8)
add(fx,shimmer(),S2+2.4,0.6)
add(fx,whoosh(0.7),S3+0.35,0.8); add(fx,pop(),S3+1.6,0.8); add(fx,ding(1568),S3+1.62,0.35)
add(fx,shimmer(),S4+0.1,1.0); add(fx,shimmer(),S4+0.8,0.6)
add(fx,whoosh(0.8),S5+0.2,1.0); add(fx,impact(),S5+1.6,0.55); add(fx,shimmer(),S5+1.6,1.0)
add(fx,impact(),S6,0.4); add(fx,click(),S6,0.9); add(fx,pop(),S6+0.9,0.8); add(fx,shimmer(),S6+0.95,0.8)
add(fx,whoosh(0.6),S7-0.7,0.9); add(fx,impact(),S7-0.35,0.6)
add(fx,pop(),VOICE_T+1.35,0.9); add(fx,pop(),VOICE_T+0.2,0.6); add(fx,shimmer(),VOICE_T+5.2,0.9); add(fx,ding(2093),VOICE_T+5.3,0.3)
fx=filt(fx,40,None)*0.75
out=np.tanh((mus+voice+fx)*1.1)/1.1
sv("mix16.wav",out); print("dur",DUR)
