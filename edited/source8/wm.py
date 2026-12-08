import numpy as np
from PIL import Image, ImageFilter
R,CX,CY,AL=np.load("wm.npy"); CX,CY=int(CX),int(CY)
def _mask(R,ss=4,n=100):
    g=(np.arange(n*ss)+0.5)/ss-n/2; X,Y=np.meshgrid(g,g)
    return ((np.abs(X)/R)**(2/3)+(np.abs(Y)/R)**(2/3)<=1).astype(np.float32).reshape(n,ss,n,ss).mean((1,3))
M0=_mask(R); M=(M0*AL*0.93)[...,None]
inner=_mask(R-2.5); outer=_mask(R+2.5)
RIM=np.asarray(Image.fromarray(((outer-inner)>0.02).astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[...,None]/255
RIM=np.clip(RIM*1.6,0,1)
def unwm(fr):
    fr=fr.copy(); a=fr[CY-50:CY+50,CX-50:CX+50].astype(np.float32)
    c=np.clip((a-M*255)/(1-M),0,255)
    # rim: replace with blur that ignores the rim itself
    w=1-RIM; cw=Image.fromarray(np.clip(c*w,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)); ww=Image.fromarray((w[...,0]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    fill=np.asarray(cw).astype(np.float32)/np.maximum(np.asarray(ww).astype(np.float32)[...,None]/255,0.05)
    c=c*(1-RIM)+fill*RIM
    fr[CY-50:CY+50,CX-50:CX+50]=np.clip(c,0,255).astype(np.uint8); return fr
