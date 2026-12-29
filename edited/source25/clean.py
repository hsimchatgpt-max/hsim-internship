import numpy as np, cv2, subprocess
W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W]; cx,cy,r=900,1740,46
d=(np.abs(xx-cx)/r)**(2/3)+(np.abs(yy-cy)/r)**(2/3)
m=(d<=1).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((15,15),np.uint8))
x0,y0,x1,y1=cx-120,cy-120,cx+120,cy+120; mc=m[y0:y1,x0:x1]
p=subprocess.Popen(["ffmpeg","-v","error","-i","raw/raw.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","10","-preset","fast","-pix_fmt","yuv420p","clean.mp4"],stdin=subprocess.PIPE)
k=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    a[y0:y1,x0:x1]=cv2.inpaint(np.ascontiguousarray(a[y0:y1,x0:x1]),mc,9,cv2.INPAINT_TELEA)
    e.stdin.write(a.tobytes()); k+=1
e.stdin.close(); e.wait(); print("frames",k)
