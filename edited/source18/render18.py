import numpy as np, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30
BLUE=(8,101,171); BLUE2=(3,136,205); MAG=(253,79,130); PURP=(150,42,100); NAVY=(14,28,56)
FI="/usr/share/fonts/opentype/inter/"
BLK=lambda s: ImageFont.truetype(FI+"InterDisplay-Black.otf",s)
BOLD=lambda s: ImageFont.truetype(FI+"Inter-Bold.otf",s)
SER=lambda s: ImageFont.truetype("../assets/InstrSerifI.ttf",s)
LOGO=Image.open("../v17/logo_rgba.png")
PHOTO=Image.open("raw/IMG_4345.jpeg").convert("RGB")   # 3024x4032

# (source, start, dur)  source = clip number or PHOTO_* / END
SEG=[(4336,3.0,0.5),(4347,15.0,0.5),(4338,6.0,0.5),("PFULL",0,3.0),
     (4346,0.8,2.0),(4343,0.5,2.0),(4337,0.5,1.5),
     ("PBMC",0,2.5),(4350,0.0,1.5),(4354,1.5,1.5),(4339,1.0,1.5),
     ("PEMC",0,2.5),(4346,4.0,1.5),(4338,0.5,1.5),(4342,0.0,1.0),
     (4335,6.5,1.5),(4336,0.2,1.5),(4335,10.0,1.0),(4337,6.0,1.0),(4350,4.5,1.0),(4343,13.0,1.0),(4354,8.0,1.0),(4360,11.0,1.0),(4347,16.0,1.5),
     (4361,6.0,1.5),(4360,1.0,1.5),(4338,7.0,1.5),("END",0,2.5)]
T0=[];t=0
for s in SEG: T0.append(round(t,3)); t+=s[2]
DUR=t
SECTION=[3,7,11,15,24,27]          # light leak + whoosh at these segment starts
LEAK=[0.0,1.0,4.75,7.25,8.75,12.75]
# labels: (seg from, seg to incl, kind, texts)
LAB=[(3,3,"title",None),(4,6,"name",("with","Vivek Attri")),(7,7,"canvas",("Business Model Canvas","9 BMC decisions")),
     (11,11,"canvas",("Empathy Map Canvas","6 EMC perspectives")),(15,17,"chip",("Students in action",)),
     (19,22,"chip",("Learning by doing",)),(24,26,"chip",("Learn · Apply · Validate",))]

def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def eback(x): x=min(max(x,0),1); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def grad(w,h,c1,c2):
    t=np.linspace(0,1,w); g=(np.array(c1)[None]*(1-t[:,None])+np.array(c2)[None]*t[:,None]).astype(np.uint8)
    return Image.fromarray(np.ascontiguousarray(np.broadcast_to(g[None],(h,w,3))))
def rmask(w,h,r): m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m
def chip(s,f,fg,cols,pad=(30,16)):
    d0=ImageDraw.Draw(Image.new("L",(1,1))); b=d0.textbbox((0,0),s,font=f); w=b[2]-b[0]+2*pad[0]; h=b[3]-b[1]+2*pad[1]
    im=Image.new("RGBA",(w,h),(0,0,0,0)); im.paste(grad(w,h,*cols),(0,0),rmask(w,h,h//2))
    ImageDraw.Draw(im).text((pad[0]-b[0],pad[1]-b[1]),s,font=f,fill=fg); return im
def text_img(s,f,fill=(255,255,255),shadow=True):
    d0=ImageDraw.Draw(Image.new("L",(1,1))); b=d0.textbbox((0,0),s,font=f); w=b[2]-b[0]+40; h=b[3]-b[1]+40
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    if shadow:
        sh=Image.new("L",(w,h),0); ImageDraw.Draw(sh).text((20-b[0],24-b[1]),s,font=f,fill=170); sh=sh.filter(ImageFilter.GaussianBlur(8))
        im.putalpha(sh); im=Image.merge("RGBA",[Image.new("L",(w,h),0)]*3+[sh])
    ImageDraw.Draw(im).text((20-b[0],20-b[1]),s,font=f,fill=fill); return im
def paste(fr,im,cx,cy,p,dy=40,s0=0.9):
    if p<=0: return
    a=eo(p); s=s0+(1-s0)*eback(p); w,h=max(1,int(im.width*s)),max(1,int(im.height*s))
    x=im.resize((w,h),Image.BILINEAR)
    if a<1: x.putalpha(x.getchannel("A").point(lambda v:int(v*a)))
    fr.alpha_composite(x,(int(cx-w/2),int(cy-h/2+dy*(1-a))))

def scrim(fr,y0,y1,alpha=110):
    # soft dark gradient behind top labels (ceiling area), keeps text readable
    h=y1-y0; g=np.linspace(alpha,0,h)[:,None].repeat(W,1).astype(np.uint8)
    top=Image.merge("RGBA",[Image.new("L",(W,h),0)]*3+[Image.fromarray(g)]); fr.alpha_composite(top,(0,y0))

# ---------- sources ----------
def clip_frames(c,st,du):
    n=int(round(du*FPS))
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(st),"-i",f"raw/IMG_{c}.mov","-t",str(du+0.2),"-vf",f"fps={FPS},scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    fs=[Image.frombytes("RGB",(W,H),p[i*W*H*3:(i+1)*W*H*3]) for i in range(len(p)//(W*H*3))]
    while len(fs)<n: fs.append(fs[-1])
    return fs[:n]
PH_BG=None
def photo_full(k,n):
    # 9:16 crop of photo, gentle push-in 1.0 -> 1.06
    cw=2268; ch=4032; x0=620
    s=1+0.06*k/n; w=cw/s; h=ch/s; cx=x0+cw/2; cy=ch/2-150*(k/n)
    return PHOTO.crop((int(cx-w/2),int(cy-h/2),int(cx+w/2),int(cy+h/2))).resize((W,H),Image.LANCZOS)
def photo_card(k,n,box):
    global PH_BG
    if PH_BG is None:
        PH_BG=photo_full(0,1).filter(ImageFilter.GaussianBlur(28)); PH_BG=Image.blend(PH_BG,Image.new("RGB",(W,H),NAVY),0.45)
    fr=PH_BG.copy()
    x0,y0,x1,y1=box; s=1+0.05*k/n; cx,cy=(x0+x1)/2,(y0+y1)/2; w=(x1-x0)/s; h=(y1-y0)/s
    cr=PHOTO.crop((int(cx-w/2),int(cy-h/2),int(cx+w/2),int(cy+h/2)))
    cwid=980; chh=int(cwid*(y1-y0)/(x1-x0)); cr=cr.resize((cwid,chh),Image.LANCZOS)
    p=eo(k/(0.35*FPS)); yy=int(1010-chh/2+80*(1-p))
    sh=Image.new("L",(cwid+80,chh+80),0); ImageDraw.Draw(sh).rounded_rectangle((40,52,cwid+40,chh+52),30,fill=150); sh=sh.filter(ImageFilter.GaussianBlur(20))
    fr.paste(Image.new("RGB",sh.size,(0,0,0)),((W-cwid)//2-40,yy-40),sh.point(lambda v:int(v*p)))
    m=rmask(cwid,chh,30).point(lambda v:int(v*p)); fr.paste(cr,((W-cwid)//2,yy),m)
    return fr
BMC_BOX=(880,925,1765,1770); EMC_BOX=(1730,850,2690,1730)
def end_frame(k,n):
    fr=Image.new("RGBA",(W,H),(255,255,255,255)); p=k/(0.5*FPS)
    lg=LOGO.resize((760,int(760*LOGO.height/LOGO.width)),Image.LANCZOS); paste(fr,lg,W//2,880,p,dy=0,s0=0.8)
    paste(fr,text_img("Business Model Workshop",BOLD(46),NAVY,shadow=False),W//2,1100,(k-8)/(0.4*FPS),dy=20,s0=1)
    paste(fr,text_img("BMC · EMC",SER(58),(90,96,110),shadow=False),W//2,1180,(k-12)/(0.4*FPS),dy=20,s0=1)
    return fr.convert("RGB")

leak=None
def leak_frame(i,t):
    global leak
    if leak is None:
        leak={}
    key=(i,round(t*25))
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(LEAK[i%len(LEAK)]+t),"-i","src/lightleaks.mp4","-frames:v","1","-vf","scale=-2:1920,crop=1080:1920","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(H,W,3).astype(np.float32)/255

enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv420p","r18.mp4"],stdin=subprocess.PIPE)
ONLY=[float(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 else None
for si,(src,st,du) in enumerate(SEG):
    n=int(round(du*FPS))
    if ONLY and not any(T0[si]<=o<T0[si]+du for o in ONLY): continue
    if isinstance(src,int): frames=clip_frames(src,st,du)
    else: frames=None
    for k in range(n):
        tg=T0[si]+k/FPS
        if ONLY and not any(abs(tg-o)<0.5/FPS for o in ONLY): continue
        if src=="PFULL": base=photo_full(k,n)
        elif src=="PBMC": base=photo_card(k,n,BMC_BOX)
        elif src=="PEMC": base=photo_card(k,n,EMC_BOX)
        elif src=="END": base=end_frame(k,n)
        else:
            base=frames[k]
            s=1+0.025*k/n   # very gentle push
            if s>1: w,h=W/s,H/s; base=base.crop((int((W-w)/2),int((H-h)/2),int((W+w)/2),int((H+h)/2))).resize((W,H),Image.BILINEAR)
        fr=base.convert("RGBA")
        # labels
        for (a,b,kind,tx) in LAB:
            if a<=si<=b:
                lt=tg-T0[a]
                if kind=="title":
                    g=np.linspace(0,190,700)[:,None].repeat(W,1).astype(np.uint8)
                    fr.alpha_composite(Image.merge("RGBA",[Image.new("L",(W,700),0)]*3+[Image.fromarray(g)]),(0,H-700))
                    paste(fr,chip("HSIM WORKSHOP",BOLD(36),(255,255,255),(BLUE,BLUE2)),W//2,1390,lt/0.3)
                    paste(fr,text_img("Business Model",BLK(118)),W//2,1530,(lt-0.15)/0.3)
                    c=chip("BMC & EMC",BLK(120),(255,255,255),(MAG,PURP),(40,18)); paste(fr,c,W//2,1690,(lt-0.35)/0.3)
                elif kind=="name":
                    cw,chh=640,190; card=Image.new("RGBA",(cw,chh),(0,0,0,0)); card.paste(Image.new("RGBA",(cw,chh),(255,255,255,240)),(0,0),rmask(cw,chh,30))
                    cd=ImageDraw.Draw(card); card.paste(grad(14,chh-60,MAG,PURP),(30,30))
                    cd.text((70,26),tx[0],font=SER(52),fill=(90,96,110)); cd.text((70,82),tx[1],font=BLK(78),fill=NAVY)
                    paste(fr,card,W//2,1520,lt/0.35)
                elif kind=="canvas":
                    paste(fr,text_img(tx[0],BLK(78)),W//2,330,lt/0.3)
                    paste(fr,chip(tx[1],BOLD(40),(255,255,255),(MAG,PURP)),W//2,445,(lt-0.15)/0.3)
                elif kind=="chip":
                    scrim(fr,0,520,100)
                    paste(fr,chip(tx[0],BLK(62),(255,255,255),(MAG,PURP) if "Students" in tx[0] or "Validate" in tx[0] else (BLUE,BLUE2),(36,18)),W//2,330,lt/0.3)
        # small logo watermark (not on hook flashes / end)
        if 3<=si<len(SEG)-1:
            lg=LOGO.resize((150,int(150*LOGO.height/LOGO.width)),Image.LANCZOS)
            bg=Image.new("RGBA",(lg.width+28,lg.height+20),(0,0,0,0)); bg.paste(Image.new("RGBA",bg.size,(255,255,255,225)),(0,0),rmask(*bg.size,14)); bg.alpha_composite(lg,(14,10))
            fr.alpha_composite(bg,(W-bg.width-36,H-bg.height-60))
        out=np.asarray(fr.convert("RGB")).astype(np.float32)/255
        # hook flash
        if si<3 and k<4: out=out+(1-out)*(1-k/4)*0.85
        # light leak at section starts
        for j,ss in enumerate(SECTION):
            lt=tg-T0[ss]+0.25
            if 0<=lt<0.6:
                L=leak_frame(j,lt)*0.85; out=1-(1-out)*(1-L)
        img=(np.clip(out,0,1)*255).astype(np.uint8)
        if ONLY: Image.fromarray(img).save(f"prev_{tg:05.2f}.png")
        else: enc.stdin.write(img.tobytes())
enc.stdin.close(); enc.wait()
print("done",DUR,[round(x,2) for x in T0])
