import numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt
SR=44100; DUR=72.5; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def f(m): return 440*2**((m-69)/12)
def env_curve(t):  # overall arrangement intensity 0..1
    pts=[(0,.25),(17,.3),(19,.7),(44,.75),(47,1.0),(57,1.0),(62,.9),(66,.45),(72.5,0)]
    xs,ys=zip(*pts); return np.interp(t,xs,ys)
def piano(m,t0,dur,vel,pan=0.):
    n=int(SR*min(dur+3.5,DUR-t0)); 
    if n<=0: return
    t=np.arange(n)/SR; fr=f(m); s=np.zeros(n)
    for h in range(1,8):
        fh=fr*h*np.sqrt(1+0.0004*h*h)
        if fh>SR/2.2: break
        s+=np.sin(2*np.pi*fh*t+rng.random()*6)*(0.6**(h-1))*np.exp(-t*(0.9+0.55*h)*(fr/260)**0.35)
    att=np.minimum(1,t/0.006); rel=np.where(t>dur, np.exp(-(t-dur)*3),1)
    s*=att*rel*vel*0.18
    i=int(t0*SR); e=min(N,i+n); s=s[:e-i]
    L[i:e]+=s*(1-pan)*0.8; R[i:e]+=s*(1+pan)*0.8
sos_lp=butter(2,1800,'low',fs=SR,output='sos')
def pad(ms,t0,dur,amp,bright=1800):
    n=int(SR*(dur+1.5)); i=int(t0*SR); e=min(N,i+n); n=e-i
    if n<=0: return
    t=np.arange(n)/SR; s=np.zeros(n)
    for m in ms:
        for d in (-0.07,0,0.07):
            ph=2*np.pi*f(m)*(1+d/100*3)*t+rng.random()*6
            saw=sum(np.sin(k*ph)/k for k in range(1,7))
            s+=saw*(1+0.15*np.sin(2*np.pi*5.2*t+rng.random()*6))
    s=sosfilt(butter(2,bright,'low',fs=SR,output='sos'),s)
    a=np.minimum(1,t/1.6)*np.where(t>dur,np.exp(-(t-dur)*2.2),1)
    s*=a*amp/len(ms)/3
    L[i:e]+=s*1.0; R[i:e]+=np.roll(s,300)*1.0
# A minor emotional progression, 4s per chord, aligned so a chord starts at 18.9
prog=[('Am',[57,60,64],45),('F',[57,60,65],41),('C',[55,60,64],48),('G',[55,59,62],43),
      ('Am',[57,60,64],45),('F',[57,60,65],41),('Dm',[57,62,65],38),('E',[56,59,64],40)]
T0=18.9-4*5; bar=4.0
melody={ # simple sad melody notes per chord (offset beats, midi)
 0:[(0,76),(2,74),(3,72)],1:[(0,72),(1.5,74),(3,76)],2:[(0,79),(2,76)],3:[(0,74),(2,71),(3,72)],
 4:[(0,76),(1,77),(2,76),(3,74)],5:[(0,72),(2,69)],6:[(0,74),(1.5,72),(3,71)],7:[(0,68),(2,71),(3,76)]}
k=0; t=T0
while t<70:
    name,ch,bass=prog[k%8]; it=env_curve(max(t,0))
    if t+bar>0:
        pad(ch+[ch[0]+12],max(t,0),bar if t>=0 else bar+t,0.10+0.10*it, 1200+1500*it)
        pad([bass-12],max(t,0),bar if t>=0 else bar+t,0.10*it+0.04,500)  # cello/low
        if t>=0:
            # arpeggio (gentle) starts at shayari entrance
            arp=[bass,ch[0],ch[1],ch[2],ch[1]+12,ch[2],ch[1],ch[0]] 
            if t>=18.8:
                for j,m in enumerate(arp):
                    piano(m,t+j*0.5,0.9,(0.35+0.25*it)*(1.0 if j==0 else 0.7),pan=np.sin(j)*0.3)
            else:
                piano(bass,t,3,0.45); piano(ch[2]+12,t+2,2,0.25,0.3)
            if 44<=t<66:
                for b,m in melody[k%8]: piano(m,t+b,1.2,0.55,-0.1)
    k+=1; t+=bar
# ending single notes
piano(57,66.9,4,0.5); piano(64+12,68.9,3,0.3,0.3); pad([57,60,64],66.9,3.5,0.08,900)
# reverb
ir_n=int(SR*3.2); tt=np.arange(ir_n)/SR
irL=rng.standard_normal(ir_n)*np.exp(-tt*2.0); irR=rng.standard_normal(ir_n)*np.exp(-tt*2.0)
irL=sosfilt(butter(1,5000,'low',fs=SR,output='sos'),irL); irR=sosfilt(butter(1,5000,'low',fs=SR,output='sos'),irR)
irL/=np.sqrt((irL**2).sum()); irR/=np.sqrt((irR**2).sum())
wL=fftconvolve(L,irL)[:N]; wR=fftconvolve(R,irR)[:N]
oL=0.55*L+0.8*wL; oR=0.55*R+0.8*wR
fade=np.ones(N); fe=int(SR*71.7); fade[fe-int(SR*2.5):fe]=np.linspace(1,0,int(SR*2.5)); fade[fe:]=0
fade[:int(SR*2)]*=np.linspace(0,1,int(SR*2))
oL*=fade; oR*=fade
pk=max(abs(oL).max(),abs(oR).max()); oL/=pk/0.89; oR/=pk/0.89
st=(np.stack([oL,oR],1)*32767).astype(np.int16)
w=wave.open("music.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print("ok")
