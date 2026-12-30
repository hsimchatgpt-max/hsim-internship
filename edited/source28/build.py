import numpy as np, subprocess, math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30
ANTON=lambda s: ImageFont.truetype("../assets/Anton.ttf",s)
FI="/usr/share/fonts/opentype/inter/"
MED=lambda s: ImageFont.truetype(FI+"Inter-Medium.otf",s); SEMI=lambda s: ImageFont.truetype(FI+"Inter-Bold.otf",s)
MAG=(240,52,98); PURP=(150,30,80); NAVY=(14,28,56)
CUT=1798               # last kept original frame index (59.93 s)
FREEZE=1828            # 60.95 s, closed-ish mouth, no overlays
NB=0                  # new "SO, JOIN NOW" segment, 2.8 s
END0,END1=2086,2138    # original end card frames (69.33-71.59)
HOLD=54
def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def spring(x):
    x=max(x,0); return 1.0 if x>=1.6 else 1-math.exp(-6.5*x)*math.cos(9.5*x)
def grad(w,h,c1,c2):
    t=np.linspace(0,1,w); g=(np.array(c1)[None]*(1-t[:,None])+np.array(c2)[None]*t[:,None]).astype(np.uint8)
    return Image.fromarray(np.ascontiguousarray(np.broadcast_to(g[None],(h,w,3))))
def pill(text,f,pad=(70,22)):
    d0=ImageDraw.Draw(Image.new("L",(1,1))); b=d0.textbbox((0,0),text,font=f)
    w=b[2]-b[0]+2*pad[0]; h=b[3]-b[1]+2*pad[1]
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),h//2,fill=255)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); im.paste(grad(w,h,PURP,MAG).convert("RGBA"),(0,0),m)
    ImageDraw.Draw(im).text((pad[0]-b[0],pad[1]-b[1]),text,font=f,fill=(255,255,255)); return im
def text_im(s,f,fill,stroke=0,sc=(0,0,0)):
    d0=ImageDraw.Draw(Image.new("L",(1,1))); b=d0.textbbox((0,0),s,font=f,stroke_width=stroke)
    im=Image.new("RGBA",(b[2]-b[0]+20,b[3]-b[1]+20),(0,0,0,0)); ImageDraw.Draw(im).text((10-b[0],10-b[1]),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc); return im
def shadow(im,blur=14,op=120,dy=10):
    p=40; a=im.getchannel("A").point(lambda v:v*op//255); m=Image.new("L",(im.width+2*p,im.height+2*p),0); m.paste(a,(p,p+dy))
    m=m.filter(ImageFilter.GaussianBlur(blur)); out=Image.merge("RGBA",[Image.new("L",m.size,0)]*3+[m]); out.alpha_composite(im,(p,p)); return out
def put(fr,im,cx,cy,p,scale_from=0.6,alpha=1.0):
    if p<=0: return
    s=scale_from+(1-scale_from)*spring(p); a=eo(p*1.8)*alpha
    w,h=max(1,int(im.width*s)),max(1,int(im.height*s)); x=im.resize((w,h),Image.BILINEAR)
    if a<1: x.putalpha(x.getchannel("A").point(lambda v:int(v*a)))
    fr.alpha_composite(x,(int(cx-w/2),int(cy-h/2)))

def read_frames(start,n):
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{start/FPS:.4f}","-i","in.mp4","-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    for _ in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield Image.frombytes("RGB",(W,H),b)
    p.wait()

# ---- B: SO, JOIN NOW segment ----
L1=shadow(text_im("SO,",ANTON(120),(255,255,255),6,NAVY))
L2=shadow(text_im("JOIN NOW!",ANTON(210),(255,255,255),8,NAVY))
BTN=shadow(pill("JOIN NOW",ANTON(84)),blur=18,op=110)
CHIP=shadow(pill("FREE CAREER COUNSELLING",ANTON(76),(54,18)))
CUR=None
def cursor(sz):
    im=Image.new("RGBA",(sz,sz),(0,0,0,0)); d=ImageDraw.Draw(im); s=sz/100
    pts=[(30,10),(30,78),(46,64),(58,92),(70,86),(58,60),(80,58)]
    d.polygon([(x*s,y*s) for x,y in pts],fill=(255,255,255),outline=(20,20,20)); d.line([(x*s,y*s) for x,y in pts+[pts[0]]],fill=(20,20,20),width=max(2,int(4*s)))
    return im
CUR=cursor(120)
def seg_b(base,j):
    t=j/FPS; z=1+0.03*eo(t/2.8)
    zw,zh=int(W*z),int(H*z); fr=base.resize((zw,zh),Image.LANCZOS).crop(((zw-W)//2,(zh-H)//2,(zw-W)//2+W,(zh-H)//2+H)).convert("RGBA")
    if t<0.12: fr.alpha_composite(Image.new("RGBA",(W,H),(255,255,255,int(200*(1-t/0.12)))))
    put(fr,L1,540,1290,(t-0.05)/0.3)
    put(fr,L2,540,1440,(t-0.18)/0.3,0.5)
    tb=0.75; pulse=1+0.05*math.sin(max(0,t-tb-0.5)*2*math.pi/0.9)
    if t>tb:
        b=BTN.resize((int(BTN.width*pulse),int(BTN.height*pulse)),Image.BILINEAR); put(fr,b,540,1640,(t-tb)/0.3)
    tc=t-1.35
    if tc>0:
        cx=650+int(160*(1-eo(tc/0.45))); cy=1650+int(140*(1-eo(tc/0.45)))
        if 0.45<tc<0.6:
            ring=Image.new("RGBA",(W,H),(0,0,0,0)); r=int(30+90*(tc-0.45)/0.15)
            ImageDraw.Draw(ring).ellipse((cx+36-r,cy+12-r,cx+36+r,cy+12+r),outline=(255,255,255,200),width=6); fr.alpha_composite(ring)
        c=CUR if not 0.45<tc<0.6 else CUR.resize((104,104)); fr.alpha_composite(c,(cx,cy))
    return fr.convert("RGB")

# ---- C: end card patch (replace "New batch: 19th December") ----
NEWL=None
def patch_end(fr,k):
    a=np.asarray(fr).astype(np.float32)
    band=a[1135:1210,60:1020]; ink=(band.mean(2)<170).mean()
    vis=min(1,ink/0.06)  # how visible the original subtitle is right now
    top=a[1128:1133,60:1020].mean(0); bot=a[1212:1217,60:1020].mean(0)
    tt=np.linspace(0,1,1210-1135)[:,None,None]; fill=top[None]*(1-tt)+bot[None]*tt
    a[1135:1210,60:1020]=fill
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert("RGBA")
    if vis>0.02:
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        f1=MED(42); f2=ANTON(56); s1="15-Day Crash Course"; s2="SO, JOIN NOW!"
        w1=d.textlength(s1,font=f1); w2=d.textlength(s2,font=f2); gap=56; x0=540-(w1+gap+w2)/2
        d.text((x0,1172),s1,font=f1,fill=(70,76,96,int(255*vis)),anchor="lm")
        d.line((x0+w1+gap/2,1148,x0+w1+gap/2,1196),fill=(70,76,96,int(255*vis)),width=3)
        d.text((x0+w1+gap,1170),s2,font=f2,fill=MAG+(int(255*vis),),anchor="lm")
        im.alpha_composite(lay)
    # extra chip below JOIN NOW once the card has settled
    q=(k-(END0+30))/FPS
    if q>0: put(im,CHIP,540,1560,q/0.35)
    return im.convert("RGB")

ONLY=sys.argv[1] if len(sys.argv)>1 else None
enc=None if ONLY else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv420p","newtail.mp4"],stdin=subprocess.PIPE)
base=next(read_frames(FREEZE,1)); PREV=next(read_frames(1797,1))
outs=[]
for j in range(NB):
    f=seg_b(base,j)
    if ONLY and j in (3,12,30,50,70): f.save(f"pb_{j}.png")
    if enc: enc.stdin.write(f.tobytes())
last=None
for i,f in enumerate(read_frames(END0,END1-END0)):
    g=patch_end(f,END0+i); last=g
    if i<8:
        x=eo((i+1)/8); g=Image.blend(PREV,g,x)
    if ONLY and i in (10,30,50,66): g.save(f"pc_{i}.png")
    if enc: enc.stdin.write(g.tobytes())
for _ in range(HOLD):
    if enc: enc.stdin.write(last.tobytes())
if enc: enc.stdin.close(); enc.wait()
print("ok")
