import numpy as np, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30
BLUE=(8,101,171); BLUE2=(3,136,205); MAG=(253,79,130); PURP=(150,42,100); NAVY=(14,28,56)
FI="/usr/share/fonts/opentype/inter/"
BLK=lambda s: ImageFont.truetype(FI+"InterDisplay-Black.otf",s)
XB=lambda s: ImageFont.truetype(FI+"Inter-ExtraBold.otf",s)
BOLD=lambda s: ImageFont.truetype(FI+"Inter-Bold.otf",s)
MED=lambda s: ImageFont.truetype(FI+"Inter-Medium.otf",s)
SER=lambda s: ImageFont.truetype("../assets/InstrSerifI.ttf",s)
LOGO=Image.open("../v17/logo_rgba.png")
SPEND=46.6; VEND=53.73; ENDL=2.6; DUR=VEND+ENDL

# ---- chat (students' wishes), word timings from whisper ----
CHAT=[("Student 1",(37,160,90),[(0.0,"Jesus,"),(1.08,"mujhe"),(1.4,"future"),(1.82,"mein"),(2.48,"ek"),(2.6,"successful"),(3.2,"insaan"),(3.56,"banna"),(3.9,"hai."),(4.5,"Koi"),(4.84,"achhi"),(5.12,"skill"),(5.4,"seekhni"),(5.84,"hai.")]),
      ("Student 2",(230,120,20),[(5.98,"Jesus,"),(7.12,"mujhe"),(7.66,"financially"),(8.04,"independent"),(8.2,"banna"),(8.86,"hai."),(9.0,"Main"),(9.9,"apna"),(10.04,"khud"),(10.25,"ka"),(10.42,"kaam"),(10.66,"karna"),(10.96,"chahta"),(11.3,"hoon.")]),
      ("Student 3",(150,60,200),[(11.42,"Jesus,"),(12.5,"mujhe"),(12.88,"bhi"),(13.0,"aisi"),(13.26,"skill"),(13.54,"chahiye"),(14.12,"jiski"),(14.46,"future"),(14.84,"mein"),(15.02,"bahut"),(15.3,"demand"),(15.74,"ho.")])]
CHAT_IN=[0.0,5.98,11.42]; CHAT_OUT=15.93
# ---- kinetic captions: chunks of (word start, word, hilite) ----
CAP=[[(18.78,"Mere",0),(19.6,"bachchon...",0)],
     [(20.48,"tumhari",0),(20.98,"wishes",1),(21.28,"poori",0),(21.7,"hongi!",0)],
     [(29.66,"Lekin",0),(30.12,"Jesus...",0)],
     [(30.66,"ye",0),(31.82,"sab",0),(32.04,"seekhenge",0),(32.52,"kahan",0),(32.76,"se?",0)],
     [(32.98,"Itni",0),(33.4,"si",0),(33.58,"baat?",0)],
     [(34.9,"jaao",0),(35.34,"bachchon!",0)],
     [(35.86,"Wahan",0),(36.16,"seekho",0),(36.58,"ye",0),(36.78,"saari",0)],
     [(37.24,"practical",1),(37.82,"skills",1)],
     [(38.38,"aur",0),(39.2,"banao",0),(39.68,"apna",0),(40.42,"FUTURE!",1)],
     [(40.96,"Is",0),(41.22,"baar",0),(41.48,"sirf",0),(41.76,"wish",1),(42.0,"mat",0),(42.22,"maango,",0)],
     [(42.64,"apne",0),(43.44,"future",0),(43.86,"ke",0),(44.04,"liye",0)]]
CAP_END=[20.48,22.06,30.66,32.98,33.98,35.86,37.24,38.38,40.96,42.64,44.24]
HL={"successful","skill","financially","independent","demand","future","khud"}
SC=[];SC_END=[]
for nm,col,ws in CHAT:
    ch=[]
    for st,w_ in ws:
        ch.append((st,w_,1 if w_.strip(",.").lower() in HL else 0))
        if len(ch)>=4 or w_.endswith((",",".")):
            SC.append(ch); ch=[]
    if ch: SC.append(ch)
for i,ch in enumerate(SC): SC_END.append(SC[i+1][0][0] if i+1<len(SC) else 15.93)
CAP=SC+CAP; CAP_END=SC_END+CAP_END
ROLES=[(22.06,24.66,"Tu banega","PERFORMANCE","MARKETER",(BLUE,BLUE2),23.3),
       (24.66,27.44,"Tu banega","SEO","EXPERT",(MAG,PURP),25.46),
       (27.44,29.73,"Aur tum banogi","INFLUENCER",None,(PURP,MAG),28.52)]
HSIM_FLASH=(33.98,34.9)
ACTION=(44.24,44.86); JOIN=(44.86,SPEND)
HOOK=(0.0,3.2)

def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def eback(x): x=min(max(x,0),1); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def grad(w,h,c1,c2):
    t=np.linspace(0,1,w); g=(np.array(c1)[None]*(1-t[:,None])+np.array(c2)[None]*t[:,None]).astype(np.uint8)
    return Image.fromarray(np.ascontiguousarray(np.broadcast_to(g[None],(h,w,3))))
def rmask(w,h,r): m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m
TB=ImageDraw.Draw(Image.new("L",(1,1)))
def tw(s,f): b=TB.textbbox((0,0),s,font=f); return b[2]-b[0]
def chip(s,f,fg,cols,pad=(30,16)):
    b=TB.textbbox((0,0),s,font=f); w=b[2]-b[0]+2*pad[0]; h=b[3]-b[1]+2*pad[1]
    im=Image.new("RGBA",(w,h),(0,0,0,0)); im.paste(grad(w,h,*cols),(0,0),rmask(w,h,min(h//2,40)))
    ImageDraw.Draw(im).text((pad[0]-b[0],pad[1]-b[1]),s,font=f,fill=fg); return im
def text_img(s,f,fill=(255,255,255),shadow=True,stroke=0):
    b=TB.textbbox((0,0),s,font=f,stroke_width=stroke); w=b[2]-b[0]+60; h=b[3]-b[1]+60
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    if shadow:
        sh=Image.new("L",(w,h),0); ImageDraw.Draw(sh).text((30-b[0],36-b[1]),s,font=f,fill=200,stroke_width=stroke); sh=sh.filter(ImageFilter.GaussianBlur(10))
        im=Image.merge("RGBA",[Image.new("L",(w,h),0)]*3+[sh])
    ImageDraw.Draw(im).text((30-b[0],30-b[1]),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0)); return im
def paste(fr,im,cx,cy,p,dy=40,s0=0.85,a=None):
    if p<=0: return
    al=eo(p) if a is None else a; s=s0+(1-s0)*eback(p); w,h=max(1,int(im.width*s)),max(1,int(im.height*s))
    x=im.resize((w,h),Image.BILINEAR)
    if al<1: x.putalpha(x.getchannel("A").point(lambda v:int(v*al)))
    fr.alpha_composite(x,(int(cx-w/2),int(cy-h/2+dy*(1-eo(p)))))
def scrim_bottom(fr,y0,alpha=150):
    h=H-y0; g=(np.linspace(0,1,h)**1.2*alpha)[:,None].repeat(W,1).astype(np.uint8)
    fr.alpha_composite(Image.merge("RGBA",[Image.new("L",(W,h),0)]*3+[Image.fromarray(g)]),(0,y0))

# ---------- WhatsApp-style group chat panel ----------
PX0,PW=60,960
def wrap(words,f,maxw):
    lines=[[]]
    for w_ in words:
        if lines[-1] and tw(" ".join(lines[-1]+[w_]),f)>maxw: lines.append([])
        lines[-1].append(w_)
    return lines
FB=MED(38); FN=BOLD(28); FT=MED(22)
def bubble(name,col,words,full_words,t):
    lines=wrap(full_words,FB,PW-200)        # layout from full text so bubble doesn't reflow
    nshow=len(words); lh=50
    bw=min(PW-120,max(tw(" ".join(l),FB) for l in lines)+60); bw=max(bw,tw(name,FN)+60, 300)
    bh=40+38+lh*len(lines)+30
    im=Image.new("RGBA",(bw+16,bh),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.polygon([(0,0),(30,0),(30,30)],fill=(255,255,255,255))
    d.rounded_rectangle((14,0,bw+14,bh-1),22,fill=(255,255,255,255))
    d.text((40,18),name,font=FN,fill=col)
    k=0
    for i,l in enumerate(lines):
        s=[]
        for w_ in l:
            if k<nshow: s.append(w_)
            k+=1
        if s: d.text((40,64+i*lh),"",font=FB); d.text((40,62+i*lh)," ".join(s),font=FB,fill=(17,27,33))
    d.text((bw-56,bh-36),"now",font=FT,fill=(140,150,155))
    return im
def chat_panel(t):
    a=eo(t/0.35) * (1-eo((t-CHAT_OUT+0.3)/0.3))
    if a<=0: return None
    bs=[]
    for i,(nm,col,ws) in enumerate(CHAT):
        if t<CHAT_IN[i]: continue
        shown=[w_ for (st,w_) in ws if st<=t+0.05]
        bs.append((bubble(nm,col,shown,[w_ for _,w_ in ws],t),t-CHAT_IN[i]))
    while len(bs)>1 and 108+24+sum(b.height+18 for b,_ in bs)+10>640: bs=bs[1:]
    ph=108+24+sum(b.height+18 for b,_ in bs)+10; panel=Image.new("RGBA",(PW,ph),(0,0,0,0))
    body=Image.new("RGBA",(PW,ph),(236,229,221,238)); panel.paste(body,(0,0),rmask(PW,ph,36))
    d=ImageDraw.Draw(panel)
    hd=Image.new("RGBA",(PW,108),(7,94,84,255)); m=rmask(PW,140,36).crop((0,0,PW,108)); panel.paste(hd,(0,0),m)
    d.ellipse((28,22,92,86),fill=(255,255,255)); d.text((60,54),"J",font=BLK(40),fill=(7,94,84),anchor="mm")
    d.text((112,22),"Dear Jesus",font=BOLD(36),fill=(255,255,255)); d.text((112,66),"Student 1, Student 2, Student 3",font=MED(24),fill=(200,230,225))
    y=ph-24
    for im,lt in reversed(bs):
        p=eo(lt/0.25); y-=im.height
        if y<118: break
        x=im.copy()
        if p<1: x.putalpha(x.getchannel("A").point(lambda v:int(v*p)))
        panel.alpha_composite(x,(14,int(y+30*(1-p)))); y-=18
    if a<1: panel.putalpha(panel.getchannel("A").point(lambda v:int(v*a)))
    return panel

# ---------- frame compose ----------
def compose(base,t):
    if t>=SPEND: return base
    fr=base.convert("RGBA")
    # hook
    if HOOK[0]<=t<HOOK[1]:
        lt=t-HOOK[0]; out=1-eo((t-HOOK[1]+0.3)/0.3)
        paste(fr,text_img("3 students.",XB(84)),W//2,250,lt/0.3,a=eo(lt/0.3)*out)
        paste(fr,chip("3 WISHES",BLK(96),(255,255,255),(MAG,PURP),(40,16)),W//2,385,(lt-0.25)/0.3,a=eo((lt-0.25)/0.3)*out)
    # chat
    # captions
    for ci,ch in enumerate(CAP):
        if ch[0][0]-0.05<=t<CAP_END[ci]:
            scrim_bottom(fr,1250,140)
            words=[(st,w_,hl) for st,w_,hl in ch if st<=t+0.03]
            f=BLK(92); gap=26
            ims=[]
            for st,w_,hl in words:
                if hl: ims.append((chip(w_,BLK(84),(255,255,255),(MAG,PURP),(22,10)),st,0))
                else: ims.append((text_img(w_,f),st,60))
            # layout lines (max width 960)
            lines=[[]]; lw=0
            for im,st,pd in ims:
                ww=im.width-pd
                if lines[-1] and lw+ww+gap>960: lines.append([]); lw=0
                lines[-1].append((im,st,ww)); lw+=ww+gap
            y=1520-(len(lines)-1)*60
            for ln in lines:
                tot=sum(x[2] for x in ln)+gap*(len(ln)-1); x=W/2-tot/2
                for im,st,ww in ln:
                    paste(fr,im,x+ww/2,y,(t-st)/0.14,dy=18,s0=0.7); x+=ww+gap
                y+=120
    # role reveals
    for (a,b,pre,l1,l2,cols,kt) in ROLES:
        if a<=t<b:
            scrim_bottom(fr,1150,170)
            lt=t-a
            paste(fr,text_img(pre,SER(84)),W//2,1330,lt/0.25,dy=20,s0=1)
            if t>=kt-0.05:
                k=t-kt+0.05
                paste(fr,chip(l1,BLK(118 if len(l1)<9 else 104),(255,255,255),cols,(40,18)),W//2,1480,k/0.2,dy=0,s0=0.5)
                if l2: paste(fr,text_img(l2,BLK(120)),W//2,1630,(k-0.25)/0.2,dy=0,s0=0.5)
    # HSIM flash (full screen)
    if HSIM_FLASH[0]<=t<HSIM_FLASH[1]:
        lt=t-HSIM_FLASH[0]; a=min(1,lt/0.08)*(1-eo((t-HSIM_FLASH[1]+0.15)/0.15))
        card=Image.new("RGBA",(W,H),(255,255,255,255))
        lg=LOGO.resize((820,int(820*LOGO.height/LOGO.width)),Image.LANCZOS); paste(card,lg,W//2,900,lt/0.25,dy=0,s0=0.6)
        paste(card,text_img("Hindustan School of Internet Marketing",BOLD(38),NAVY,shadow=False),W//2,1130,(lt-0.2)/0.2,dy=15,s0=1)
        card.putalpha(card.getchannel("A").point(lambda v:int(v*a))); fr.alpha_composite(card)
    # ACTION + JOIN HSIM
    if ACTION[0]<=t<JOIN[1]:
        scrim_bottom(fr,1150,170); lt=t-ACTION[0]
        paste(fr,text_img("ACTION lo!",BLK(150)),W//2,1420,lt/0.15,dy=0,s0=0.5)
        if t>=JOIN[0]:
            k=t-JOIN[0]; pulse=1+0.04*np.sin(k*10)
            c=chip("JOIN HSIM  →",BLK(96),(255,255,255),(MAG,PURP),(50,24)); c=c.resize((int(c.width*pulse),int(c.height*pulse)))
            paste(fr,c,W//2,1620,k/0.2,dy=0,s0=0.5)
    return fr.convert("RGB")

def end_frame(k):
    fr=Image.new("RGBA",(W,H),(255,255,255,255)); p=k/(0.45*FPS)
    lg=LOGO.resize((800,int(800*LOGO.height/LOGO.width)),Image.LANCZOS); paste(fr,lg,W//2,860,p,dy=0,s0=0.7)
    paste(fr,text_img("Practical skills. Real future.",BOLD(48),NAVY,shadow=False),W//2,1100,(k-8)/(0.35*FPS),dy=20,s0=1)
    paste(fr,chip("Join HSIM today",BLK(64),(255,255,255),(MAG,PURP),(40,18)),W//2,1240,(k-14)/(0.35*FPS),dy=20,s0=0.7)
    return fr.convert("RGB")

ONLY=[float(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 else None
if ONLY:
    for t in ONLY:
        if t<VEND:
            p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i","clean2.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
            im=compose(Image.frombytes("RGB",(W,H),p),t)
        else: im=end_frame(int((t-VEND)*FPS))
        im.save(f"prev_{t:05.2f}.png")
    sys.exit()
dec=subprocess.Popen(["ffmpeg","-v","error","-i","clean2.mp4","-t",str(VEND),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv420p","r20.mp4"],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    enc.stdin.write(compose(Image.frombytes("RGB",(W,H),b),i/FPS).tobytes()); i+=1
for k in range(int(ENDL*FPS)): enc.stdin.write(end_frame(k).tobytes())
enc.stdin.close(); enc.wait(); print("done",i)
