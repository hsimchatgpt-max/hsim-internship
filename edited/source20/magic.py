import numpy as np, subprocess, cv2, sys
W,H,FPS=1080,1920,30
T0,TC,T1=14.6,15.93,18.6          # start, cut, end
rng=np.random.default_rng(7); NP=320
px=rng.uniform(0,W,NP); py0=rng.uniform(H*0.55,H*1.25,NP); sp=rng.uniform(250,650,NP)
sz=rng.uniform(2,7,NP); ph=rng.uniform(0,6.28,NP); st=rng.uniform(T0,TC-0.3,NP); wob=rng.uniform(10,40,NP)
GOLD=np.array([1.0,0.82,0.45],np.float32)
yy=np.linspace(0,1,H)[:,None]
def env(t):
    a=np.clip((t-T0)/(TC-T0),0,1)**1.5           # build up
    b=1-np.clip((t-TC)/(T1-TC),0,1)               # fade after cut
    return a if t<TC else b
def layer(t):
    L=np.zeros((H//2,W//2),np.float32)
    al=(t>=st)&(t<st+3.5)
    dt=t-st[al]; x=(px[al]+wob[al]*np.sin(ph[al]+dt*3))/2; y=(py0[al]-sp[al]*dt)/2
    tw=0.6+0.4*np.sin(ph[al]+t*14)
    fade=np.clip(dt/0.3,0,1)*np.clip((y)/(H*0.25),0,1)
    for xi,yi,si,ai in zip(x,y,sz[al],tw*fade):
        if 0<=xi<W//2 and 0<=yi<H//2: cv2.circle(L,(int(xi),int(yi)),max(1,int(si/2)),float(ai),-1,cv2.LINE_AA)
    g=cv2.GaussianBlur(L,(0,0),3)*2.2+cv2.GaussianBlur(L,(0,0),9)*3.0+L
    return cv2.resize(g,(W,H))
YG,XG=np.mgrid[0:H//2,0:W//2].astype(np.float32)*2
RA=rng.uniform(0,6.28,6); RF=[7,11,17,23,31,5]
def rays(t,cx,cy,spread):
    ang=np.arctan2(YG-cy,XG-cx); r=np.hypot(XG-cx,YG-cy)
    v=np.zeros_like(ang)
    for a0,f in zip(RA,RF): v+=np.sin(ang*f+a0+t*0.35*(1 if f%2 else -1))
    v=np.clip(v/2.6,0,1)**3.0
    fall=np.exp(-r/spread)*np.clip(r/120,0,1)
    out=cv2.GaussianBlur(v*fall,(0,0),3)
    return cv2.resize(out,(W,H))
def apply(fr,t):
    e=env(t)
    if e<=0: return fr
    f=fr.astype(np.float32)/255
    # rising glow from bottom: front moves upward as t goes to TC
    front=1.05-0.75*np.clip((t-T0)/(TC-T0),0,1)
    glow=np.clip((yy-front)/0.35+1,0,1)**2*0.28*e
    if t<TC: R=rays(t,W*0.62,-150,2200)*1.35*e
    else: R=rays(t,540,560,1500)*1.2*e
    add=glow[...,None]*GOLD+R[...,None]*np.array([1.0,0.9,0.65],np.float32)+layer(t)[...,None]*GOLD*(1.3 if t<TC else 1.3*e)
    if abs(t-TC)<0.25: add=add+(1-abs(t-TC)/0.25)*0.32*GOLD     # golden flash at cut
    f=1-(1-f)*(1-np.clip(add,0,1))
    return (np.clip(f,0,1)*255).astype(np.uint8)
dec=subprocess.Popen(["ffmpeg","-v","error","-i","r20.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv420p","r21.mp4"],stdin=subprocess.PIPE)
ONLY=[float(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 else None
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    t=i/FPS; fr=np.frombuffer(b,np.uint8).reshape(H,W,3)
    if T0<=t<=T1: fr=apply(fr,t)
    if ONLY:
        if any(abs(t-o)<0.017 for o in ONLY): cv2.imwrite(f"mg_{t:05.2f}.png",cv2.cvtColor(fr,cv2.COLOR_RGB2BGR))
        if t>max(ONLY)+0.1: break
    else: enc.stdin.write(fr.tobytes())
    i+=1
if not ONLY: enc.stdin.close(); enc.wait()
print("ok",i)
