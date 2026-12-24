import cv2, numpy as np, subprocess
W,H,FPS=1080,1920,30; END=48.5; N=int(END*FPS)
RX,RY=700,1450
p=subprocess.run(["ffmpeg","-v","error","-i","raw/raw.mp4","-t",str(END),"-vf",f"crop={W-RX}:{H-RY}:{RX}:{RY}","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
C=np.frombuffer(p,np.uint8).reshape(-1,H-RY,W-RX,3); N=len(C); print("frames",N)
def star(r):
    S=int(r*2+9); y,x=np.mgrid[:S,:S]-S//2
    return ((np.abs(x)**(2/3)+np.abs(y)**(2/3))<=r**(2/3)).astype(np.float32)
def hp(g): return g-cv2.GaussianBlur(g,(0,0),12)
def gray(i):
    g=np.zeros((H,W),np.float32); g[RY:,RX:]=hp(cv2.cvtColor(C[i],cv2.COLOR_BGR2GRAY).astype(np.float32)); return g
# locate second star at 47.5 to the right of fixed one
i0=int(47.5*FPS); g=gray(i0); T=hp(star(36)*100)
x0,y0=935,1600; sub=g[y0:1900,x0:1080]; res=cv2.matchTemplate(sub,T,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(res)
c=(ml[0]+x0+T.shape[1]//2, ml[1]+y0+T.shape[0]//2); print("second@47.5",c,mv)
P=46
def patch(i,c): return gray(i)[c[1]-P:c[1]+P,c[0]-P:c[0]+P].copy()
track={i0:c}
for direction in (-1,1):
    cc=c; tp=patch(i0,c); i=i0
    while True:
        i+=direction
        if i<0 or i>=N: break
        g=gray(i); S=26
        xa,ya=max(cc[0]-P-S,0),max(cc[1]-P-S,0); sub=g[ya:min(cc[1]+P+S,H),xa:min(cc[0]+P+S,W)]
        if sub.shape[0]<tp.shape[0] or sub.shape[1]<tp.shape[1]: break
        res=cv2.matchTemplate(sub,tp,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(res)
        nc=(ml[0]+xa+P,ml[1]+ya+P)
        if mv<0.45: break
        if direction<0 and abs(nc[0]-900)<6 and abs(nc[1]-1740)<6: break   # merged into fixed star
        cc=nc; track[i]=cc
        if i%3==0: tp=patch(i,cc)
print("tracked",min(track)/FPS,max(track)/FPS)
base=np.zeros((H,W),np.uint8)
s=(star(46)*255).astype(np.uint8); hS=s.shape[0]//2
base[1740-hS:1740+hS+1,900-hS:900+hS+1]=s
s2=(star(42)*255).astype(np.uint8); h2=s2.shape[0]//2
dec=subprocess.Popen(["ffmpeg","-v","error","-i","raw/raw.mp4","-t",str(END),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","clean.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    m=base.copy()
    if i in track:
        x,y=track[i]; ya,xa=y-h2,x-h2
        ys,xs=slice(max(ya,0),min(ya+2*h2+1,H)),slice(max(xa,0),min(xa+2*h2+1,W))
        m[ys,xs]=np.maximum(m[ys,xs],s2[ys.start-ya:ys.stop-ya,xs.start-xa:xs.stop-xa])
    m=cv2.dilate(m,np.ones((7,7),np.uint8))
    x0,y0,x1,y1=760,1500,1080,1920
    out=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy(); roi=out[y0:y1,x0:x1].copy()
    out[y0:y1,x0:x1]=cv2.inpaint(roi,m[y0:y1,x0:x1],7,cv2.INPAINT_TELEA)
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); print("ok")
