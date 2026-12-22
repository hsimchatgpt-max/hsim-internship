import sys,os,subprocess,numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
i=sys.argv[1]; W,H=1080,1920; od=f"v17/m{i}"; os.makedirs(od,exist_ok=True)
so=ort.SessionOptions(); so.intra_op_num_threads=1
s=ort.InferenceSession("assets/u2net_human_seg.onnx",so,providers=["CPUExecutionProvider"]); n=s.get_inputs()[0].name
p=subprocess.Popen(["ffmpeg","-v","error","-i",f"v17/raw/{i}.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W]; wm=np.clip((np.hypot(xx-899,yy-1740)-40)/15,0,1).astype(np.float32)
k=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3); im=Image.fromarray(a)
    x=np.asarray(im.resize((320,320),Image.BILINEAR),np.float32)/255; x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    m=s.run(None,{n:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; m=(m-m.min())/(m.max()-m.min()+1e-6)
    mu=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)/255
    af=a.astype(np.float32); L=af.mean(2); g=af.max(2)-af.min(2)
    sm=Image.fromarray(L.astype(np.uint8)).resize((270,480),Image.BOX)
    bgl=np.asarray(sm.filter(ImageFilter.MaxFilter(5)).resize((27,48),Image.BOX).filter(ImageFilter.GaussianBlur(2)).resize((W,H),Image.BILINEAR)).astype(np.float32)
    mc=np.clip((np.maximum(bgl-L,g*1.5)-14)/22,0,1)
    ms=Image.fromarray((m>0.3).astype(np.uint8)*255).resize((270,480))
    near=np.asarray(ms.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BILINEAR)).astype(np.float32)/255
    ys,xs=np.where(mu>0.5); box=np.zeros((H,W),np.float32)
    if len(ys): box[ys.min():,max(xs.min()-120,0):min(xs.max()+120,W)]=1
    al=np.maximum(mu,mc*np.maximum(near,box))*wm
    al=np.clip((al-0.08)/0.84,0,1)
    Image.fromarray((al*255).astype(np.uint8)).save(f"{od}/{k:04d}.png"); k+=1
print(i,k)
