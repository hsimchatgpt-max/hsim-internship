import numpy as np, cv2, subprocess
W,H=1080,1920
p=subprocess.Popen(["ffmpeg","-v","error","-i","clean.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
acc=np.zeros((H//4,W//4,3)); cnt=np.zeros((H//4,W//4)); k=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    if k%10==0:
        a=cv2.resize(np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32),(W//4,H//4),interpolation=cv2.INTER_AREA)
        m=cv2.resize(cv2.imread(f"m2/{k:04d}.png",0),(W//4,H//4)).astype(np.float32)/255
        bgm=(cv2.dilate(m,np.ones((9,9)))<0.05).astype(np.float32)
        acc+=a*bgm[...,None]; cnt+=bgm
    k+=1
pl=acc/np.maximum(cnt,1)[...,None]; ok=cnt>0
# fill holes with normalized blur
for s in (8,24,80):
    num=cv2.GaussianBlur(pl*ok[...,None],(0,0),s); den=cv2.GaussianBlur(ok.astype(np.float32),(0,0),s)[...,None]
    fill=num/np.maximum(den,1e-6); pl=np.where(ok[...,None],pl,fill); ok=ok|(den[...,0]>1e-3)
pl=cv2.GaussianBlur(pl,(0,0),6)
cv2.imwrite("plate.png",cv2.cvtColor(cv2.resize(pl,(W,H)).clip(0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)); print("ok")
