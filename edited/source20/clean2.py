import cv2, numpy as np, subprocess
W,H,FPS=1080,1920,30; END=53.8
def star(r):
    S=int(r*2+9); y,x=np.mgrid[:S,:S]-S//2
    return ((np.abs(x)**(2/3)+np.abs(y)**(2/3))<=r**(2/3)).astype(np.float32)
def hp(g): return g-cv2.GaussianBlur(g,(0,0),12)
KF=[(46.8,905,1742),(46.9,925,1740),(47.0,930,1735),(47.1,935,1685),(47.2,950,1670),(47.3,965,1680),(47.4,970,1715),(47.5,970,1730),(47.6,965,1685),(47.8,955,1705),(48,930,1700),(48.5,954,1620),(49,1010,1600),(49.5,980,1600),(50,1020,1596),(50.45,1050,1640),(50.6,1058,1690),(50.7,1058,1695),(50.8,1058,1665),(50.9,1060,1640),
    (51,1070,1610),(51.5,1082,1620),(52,1050,1700),(52.5,1010,1720),(53,1010,1720),(53.7,1020,1710),(53.8,1020,1710)]
kt=np.array([k[0] for k in KF]); kx=np.array([k[1] for k in KF]); ky=np.array([k[2] for k in KF])
X0,Y0=640,1400
s=(star(46)*255).astype(np.uint8); h=s.shape[0]//2
fixed=np.zeros((H,W),np.uint8); fixed[1740-h:1740+h+1,900-h:900+h+1]=s
fixed=cv2.dilate(fixed,np.ones((7,7),np.uint8))[Y0:,X0:]
TS=[hp(star(r)*100) for r in (32,36,40)]; T=TS[1]; th=T.shape[0]//2
s2=(star(42)*255).astype(np.uint8); h2=s2.shape[0]//2
dec=subprocess.Popen(["ffmpeg","-v","error","-i","raw/raw.mp4","-t",str(END),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","clean2.mp4"],stdin=subprocess.PIPE)
i=0; log=[]
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    fr=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); t=i/FPS
    roi=cv2.inpaint(fr[Y0:,X0:].copy(),fixed,7,cv2.INPAINT_TELEA)
    if t>=46.8:
        px,py=np.interp(t,kt,kx),np.interp(t,kt,ky)
        g=hp(cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY).astype(np.float32))
        R=150; xa=int(max(px-X0-R-th,0)); ya=int(max(py-Y0-R-th,0))
        sub=g[ya:int(py-Y0+R+th),xa:int(min(px-X0+R+th,W-X0))]
        cx,cy=px,py
        if sub.shape[0]>T.shape[0] and sub.shape[1]>T.shape[1]:
            best=(0,None)
            for Tk in TS:
                tk=Tk.shape[0]//2; res=cv2.matchTemplate(sub,Tk,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(res)
                if mv>best[0]: best=(mv,(ml[0]+xa+tk+X0,ml[1]+ya+tk+Y0))
            ok=best[0]>0.5
            if ok: cx,cy=best[1]
        log.append((round(t,2),int(cx),int(cy)))
        if not ok: log.append((round(t,2),'miss',round(best[0],2)))
        m=np.zeros(roi.shape[:2],np.uint8); xa,ya=int(cx-X0-h2),int(cy-Y0-h2)
        ys=slice(max(ya,0),min(ya+2*h2+1,m.shape[0])); xs=slice(max(xa,0),min(xa+2*h2+1,m.shape[1]))
        m[ys,xs]=s2[ys.start-ya:ys.stop-ya,xs.start-xa:xs.stop-xa]
        m=cv2.dilate(m,np.ones((9,9),np.uint8))
        if not ok and 46.9<=t<=53.72:
            m=cv2.dilate(m,np.ones((35,35),np.uint8)); ok=True
        if ok: roi=cv2.inpaint(roi,m,7,cv2.INPAINT_TELEA)
    fr[Y0:,X0:]=roi; enc.stdin.write(fr.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print("frames",i); print([x for x in log if x[1]=="miss"])
