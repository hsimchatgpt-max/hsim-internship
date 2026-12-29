import numpy as np, cv2, subprocess, sys, os
W,H=1080,1920; i=int(sys.argv[1]); NW=int(sys.argv[2]); ONLY=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 else None
os.makedirs("m2",exist_ok=True)
p=subprocess.Popen(["ffmpeg","-v","error","-i","clean.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
k=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    if (ONLY is None and k%NW!=i) or (ONLY is not None and k not in ONLY): k+=1; continue
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
    sm=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA)
    r,g,bl=sm[...,0],sm[...,1],sm[...,2]
    bgm=((bl>r+8)&(bl>g+8)&(bl>170)&(sm.mean(2)>150)).astype(np.float32)
    bgm=cv2.erode(bgm,np.ones((5,5),np.uint8))
    num=cv2.GaussianBlur(sm*bgm[...,None],(0,0),12); den=cv2.GaussianBlur(bgm,(0,0),12)[...,None]
    num2=cv2.GaussianBlur(sm*bgm[...,None],(0,0),60); den2=cv2.GaussianBlur(bgm,(0,0),60)[...,None]
    gm=(sm*bgm[...,None]).sum((0,1))/max(bgm.sum(),1)
    b2=np.where(den2>1e-3,num2/np.maximum(den2,1e-6),gm)
    w=np.clip(den/0.08,0,1); bgest=np.where(den>1e-4,num/np.maximum(den,1e-6),b2)*w+b2*(1-w)
    bgest=cv2.resize(bgest,(W,H),interpolation=cv2.INTER_LINEAR)
    d=np.sqrt(((a-bgest)**2).sum(2))
    al=np.clip((d-16)/22,0,1)
    al=cv2.morphologyEx(al,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    # keep only big connected regions
    mk=(al>0.5).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(cv2.resize(mk,(270,480),interpolation=cv2.INTER_NEAREST))
    keep=np.zeros(n,bool); keep[1:]=st[1:,4]>400
    km=cv2.resize(keep[lab].astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)
    km=cv2.dilate(km,np.ones((25,25),np.uint8))
    al=al*km
    # fill holes: background = low-alpha region connected to top/left/right borders
    lo=(cv2.resize(al,(540,960),interpolation=cv2.INTER_AREA)<0.5).astype(np.uint8)
    n,lab=cv2.connectedComponents(lo,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[:,0],lab[:,-1],lab[-1]])))
    border.discard(0) if False else None
    bgc=np.isin(lab,[l for l in border if lo[lab==l].any()]) if n<400 else lo.astype(bool)
    fg=(~bgc).astype(np.float32); fg=cv2.erode(fg,np.ones((5,5),np.uint8))
    fg=cv2.resize(fg,(W,H),interpolation=cv2.INTER_LINEAR)
    al=np.maximum(al,fg); al=cv2.GaussianBlur(al,(0,0),0.8)
    cv2.imwrite(f"m2/{k:04d}.png",(al*255).astype(np.uint8)); k+=1
print("ok")
