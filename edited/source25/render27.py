import numpy as np, subprocess, os, sys, math, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,30
NAVY=(14,28,56); GREY=(110,116,130); WHITE=(255,255,255)
BLUE=(8,101,171); BLUE2=(3,136,205); MAG=(253,79,130); PURP=(150,42,100); GREEN=(34,170,90)
FI="/usr/share/fonts/opentype/inter/"
def F(n,s): return ImageFont.truetype(FI+n,s)
BLK=lambda s: F("InterDisplay-Black.otf",s); BOLD=lambda s: F("Inter-Bold.otf",s); XB=lambda s: F("Inter-ExtraBold.otf",s)
MED=lambda s: F("Inter-Medium.otf",s)
SER=lambda s: ImageFont.truetype("../assets/InstrSerifI.ttf",s)
LOGO=Image.open("../v17/logo_rgba.png").convert("RGBA"); MASC=Image.open("mascot.png").convert("RGBA")
IC={k:Image.open(f"icons/{v}.png").convert("RGBA") for k,v in dict(dm="mdi_bullhorn-variant",ve="material-symbols_movie-edit-rounded",pr="logos_adobe-premiere",
   g="logos_google-icon",aiv="mdi_robot-happy-outline",ugc="mdi_account-voice",ava="mdi_face-man-shimmer",shoot="mdi_video-vintage",
   edit="mdi_auto-fix",ok="mdi_check-decagram",cur="mdi_cursor-default-click").items()}
DUR_RAW=1196/FPS; ENDL=1.6; NF=1196+int(ENDL*FPS)

# ---------- easing / drawing helpers ----------
def cl(x): return min(max(x,0.0),1.0)
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return x*x*(3-2*x)
def spring(x):
    x=max(x,0); return 1.0 if x>=1.6 else 1-math.exp(-6.5*x)*math.cos(9.5*x)
_c={}
def memo(k,f):
    if k not in _c: _c[k]=f()
    return _c[k]
def grad(w,h,c1,c2,horiz=True):
    t=np.linspace(0,1,w if horiz else h)
    g=(np.array(c1)[None]*(1-t[:,None])+np.array(c2)[None]*t[:,None]).astype(np.uint8)
    a=np.broadcast_to(g[None],(h,w,3)) if horiz else np.broadcast_to(g[:,None],(h,w,3))
    return Image.fromarray(np.ascontiguousarray(a))
def rmask(w,h,r):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m
def card(w,h,r=30,fill=WHITE,gradc=None,border=None,bw=3):
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    body=grad(w,h,*gradc).convert("RGBA") if gradc else Image.new("RGBA",(w,h),fill+(255,))
    im.paste(body,(0,0),rmask(w,h,r))
    if border: ImageDraw.Draw(im).rounded_rectangle((1,1,w-2,h-2),r,outline=border,width=bw)
    return im
def shadowed(im,blur=22,op=70,dy=14):
    p=50; a=im.getchannel("A").point(lambda v:v*op//255)
    m=Image.new("L",(im.width+2*p,im.height+2*p),0); m.paste(a,(p,p+dy)); m=m.filter(ImageFilter.GaussianBlur(blur))
    out=Image.merge("RGBA",[Image.new("L",m.size,c) for c in (20,30,70)]+[m]); out.alpha_composite(im,(p,p)); return out,p
def tsize(s,f):
    b=ImageDraw.Draw(Image.new("L",(1,1))).textbbox((0,0),s,font=f); return b
def text_im(s,f,fill):
    b=tsize(s,f); im=Image.new("RGBA",(b[2]-b[0]+16,b[3]-b[1]+16),(0,0,0,0)); ImageDraw.Draw(im).text((8-b[0],8-b[1]),s,font=f,fill=fill); return im
def chip(s,f,fg,bg,pad=(26,14),r=None):
    b=tsize(s,f); w=b[2]-b[0]+2*pad[0]; h=b[3]-b[1]+2*pad[1]
    im=card(w,h,r if r is not None else h//2,gradc=bg) if isinstance(bg[0],tuple) else card(w,h,r if r is not None else h//2,fill=bg)
    ImageDraw.Draw(im).text((pad[0]-b[0],pad[1]-b[1]),s,font=f,fill=fg); return im
def icon(k,s): return memo(("ic",k,s),lambda: IC[k].resize((s,int(s*IC[k].height/IC[k].width)),Image.LANCZOS))
def logo(h): return memo(("lg",h),lambda: LOGO.resize((int(LOGO.width*h/LOGO.height),h),Image.LANCZOS))
def mascot(w): return memo(("m",w),lambda: MASC.resize((w,int(w*MASC.height/MASC.width)),Image.LANCZOS))
def fade(im,a):
    if a>=1: return im
    x=im.copy(); x.putalpha(im.getchannel("A").point(lambda v:int(v*a))); return x
def shine_im(im,q):
    w,h=im.size; band=Image.new("L",(w,h),0); d=ImageDraw.Draw(band)
    x=int(-0.4*w+q*1.8*w); d.polygon([(x,0),(x+w*0.16,0),(x+w*0.16-h*0.5,h),(x-h*0.5,h)],fill=120)
    band=band.filter(ImageFilter.GaussianBlur(10)); a=im.getchannel("A")
    band=Image.fromarray(np.minimum(np.asarray(band),np.asarray(a)))
    out=im.copy(); out.alpha_composite(Image.merge("RGBA",[Image.new("L",(w,h),255)]*3+[band])); return out
def put(fr,im,cx,cy,p,mode="pop",dy=40,exitp=1.0,shine=False):
    """paste centred with entrance progress p (seconds-normalised) and exit alpha"""
    if p<=0 or exitp<=0: return
    a=eo(p*1.6)*exitp
    if mode=="pop": s=0.6+0.4*spring(p)
    elif mode=="rise": s=1.0
    elif mode=="blur": s=1.06-0.06*eo(p)
    else: s=1.0
    s*=0.96+0.04*exitp
    if shine and 0.35<p<1.35: im=shine_im(im,(p-0.35))
    w,h=max(1,int(im.width*s)),max(1,int(im.height*s)); x=im.resize((w,h),Image.BILINEAR) if s!=1 else im
    if mode=="blur" and p<0.8: x=x.filter(ImageFilter.GaussianBlur(12*(1-eo(p/0.8))))
    x=fade(x,a); off=dy*(1-eo(p*1.4)) if mode in("rise","blur") else 0
    fr.alpha_composite(x,(int(cx-w/2),int(cy-h/2+off-(1-exitp)*30)))

# ---------- words / captions ----------
FIX={"aagaya":"aa gaya","peheli":"pehli","jaara":"ja raha","diskas":"discuss","Yaha":"Yahan","yaa":"ya","hi.":"hi","Toh":"toh"}
WD=[]
for w,a,b in json.load(open("words.json")):
    w=w.strip(); w=FIX.get(w,w); w=w.strip(",.!?")
    WD.append((w,a,b))
def chunks():
    out=[];cur=[]
    for i,(w,a,b) in enumerate(WD):
        cur.append((w,a,b))
        gap=(WD[i+1][1]-b) if i+1<len(WD) else 9
        if len(cur)>=3 or gap>0.12 or len(" ".join(x[0] for x in cur))>16: out.append(cur);cur=[]
    if cur: out.append(cur)
    res=[]
    for k,c in enumerate(out):
        st=c[0][1]; en=out[k+1][0][1] if k+1<len(out) else c[-1][2]+0.4
        en=min(en,c[-1][2]+0.5); res.append((st,en," ".join(x[0] for x in c),c))
    return res
CAPS=chunks()
def T(word,n=1):
    k=0
    for w,a,b in WD:
        if w.lower().startswith(word.lower()):
            k+=1
            if k==n: return a
    raise SystemExit("no word "+word)

# ---------- timeline: modes ----------
# FULL = raw frame, SPLIT = Deep small at bottom + UI on top, BIG = Deep on HSIM-blue with big type
MODES=[(0.0,"FULL"),(1.25,"SPLIT"),(5.30,"BIG"),(6.40,"SPLIT"),(9.17,"FULL"),(10.40,"SPLIT"),(12.80,"BIG"),(15.90,"SPLIT"),
       (30.80,"BIG"),(33.37,"FULL"),(36.50,"SPLIT")]
SC_SPLIT=0.56
def mode_at(t):
    m=MODES[0][1]; st=0
    for a,n in MODES:
        if t>=a: m=n; st=a
    prev=None
    for i,(a,n) in enumerate(MODES):
        if a==st and i>0: prev=MODES[i-1][1]
    return m,st,prev
def scale_of(m): return SC_SPLIT if m=="SPLIT" else 1.0
def person_scale(t):
    m,st,prev=mode_at(t); s1=scale_of(m)
    if prev is None: return s1
    s0=scale_of(prev); p=(t-st)/0.42
    return s1 if p>=1 else s0+(s1-s0)*spring(p*1.6) if p>0 else s0
LABELS=[(0.6,5.3,"01 / Search"),(6.5,9.17,"02 / HSIM"),(9.2,12.8,"03 / Journey"),(15.95,24.5,"04 / What you'll learn"),
        (24.6,30.8,"05 / Tools"),(33.37,36.5,"06 / Your career"),(36.5,39.9,"07 / Free consultation")]

# ---------- backgrounds ----------
_dots=Image.new("RGBA",(W,H),(0,0,0,0)); _dd=ImageDraw.Draw(_dots)
for yy in range(30,H,54):
    for xx in range(27,W,54): _dd.ellipse((xx-2,yy-2,xx+2,yy+2),fill=(14,28,56,20))
def light_bg(t):
    w,h=135,240; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    img=np.ones((h,w,3),np.float32)*np.array((246,248,252),np.float32)
    for (cx,cy,r,col,ph) in [(0.12,0.18,0.5,BLUE2,0.0),(0.92,0.42,0.55,MAG,2.0),(0.4,0.95,0.5,BLUE,4.0)]:
        x0=(cx+0.06*math.sin(t*0.5+ph))*w; y0=(cy+0.05*math.cos(t*0.4+ph))*h
        g=np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*(r*w)**2))[...,None]*0.11
        img=img*(1-g)+np.array(col,np.float32)*g
    im=Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC).convert("RGBA"); im.alpha_composite(_dots); return im
def blue_bg(t):
    def mk():
        yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); y=yy/(H/4); x=xx/(W/4)
        top=np.array((10,22,60),np.float32); mid=np.array(BLUE,np.float32); bot=np.array(BLUE2,np.float32)
        img=top*(1-y[...,None])+mid*y[...,None]
        glow=np.exp(-(((x-0.5)/0.45)**2+((y-1.0)/0.28)**2))[...,None]
        img=img*(1-glow*0.8)+np.array((120,200,255),np.float32)*glow*0.8
        return Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC).convert("RGBA")
    return memo("bluebg",mk).copy()

# ---------- section graphics (drawn on top half, y 220-860 when SPLIT) ----------
def ex(t,end,d=0.18): return cl((end-t)/d)
def G_search(fr,t):
    # two course tiles + plus, then search bar typing
    for k,(lab,ik,tt,col,x) in enumerate([("Digital\nMarketing","dm",1.3,(BLUE,BLUE2),300),("Video\nEditing","ve",max(T("Video"),1.45),(MAG,PURP),780)]):
        p=(t-tt+0.08)/0.35
        if p<=0: continue
        c=card(400,330,36); d=ImageDraw.Draw(c)
        tile=card(130,130,30,gradc=col); tile.alpha_composite(icon(ik,86),(22,22)); c.alpha_composite(tile,(135,34))
        d.multiline_text((200,250),lab,font=XB(46),fill=NAVY,anchor="mm",align="center",spacing=4)
        s,pd=shadowed(c); put(fr,s,x,470,p,"pop",exitp=ex(t,5.3),shine=True)
    pp=(t-max(T("Video"),1.3)-0.2)/0.3
    if pp>0: put(fr,text_im("+",BLK(110),MAG),540,470,pp,"pop",exitp=ex(t,5.3))
    # search bar
    t0=T("seekhne"); p=(t-t0)/0.3
    if p>0:
        q="Digital Marketing + Video Editing institute"; n=int(len(q)*cl((t-t0-0.15)/1.3))
        b=card(960,110,55,border=(220,224,235)); d=ImageDraw.Draw(b)
        d.ellipse((30,30,80,80),outline=BLUE,width=7); d.line((72,72,92,92),fill=BLUE,width=9)
        f=MED(34); d.text((120,55),q[:n] or "Search...",font=f,fill=NAVY if n else (160,165,178),anchor="lm")
        if n<len(q) and int(t*4)%2==0: x=120+(tsize(q[:n],f)[2] if n else 0)+4; d.line((x,30,x,80),fill=MAG,width=4)
        s,_=shadowed(b,op=50); put(fr,s,540,760,p,"rise",exitp=ex(t,5.3))
def G_hsim(fr,t):
    t0=T("HSIM"); p=(t-t0)/0.4
    c=card(860,300,40); c.alpha_composite(logo(200),((860-logo(200).width)//2,50)); s,_=shadowed(c)
    if p>0: put(fr,s,540,420 if t<T("dono") else 390,p,"pop",exitp=ex(t,9.17),shine=True)
    p2=(t-T("dono"))/0.35
    if p2>0:
        for k,(lab,col,x) in enumerate([("Digital Marketing",(BLUE,BLUE2),300),("Video Editing",(MAG,PURP),780)]):
            put(fr,chip(lab,XB(36),WHITE,col,(30,20)),x,680,p2-k*0.15,"pop",exitp=ex(t,9.17))
        p3=(t-T("ek",1))/0.35
        if p3>0: put(fr,chip("2 Courses · 1 Roof",BLK(44),NAVY,WHITE,(34,18)),540,790,p3,"rise",exitp=ex(t,9.17))
def G_years(fr,t):
    t0=T("HSIM",2); p=(t-t0)/0.35
    if p<=0: return
    e=ex(t,12.8)
    c=card(760,420,44); d=ImageDraw.Draw(c)
    v=int(round(8*eo((t-T("8"))/0.6))) if t>=T("8")-0.6 else 0
    v=max(0,min(8,v))
    d.text((380,40),"HSIM ki journey",font=BOLD(40),fill=GREY,anchor="mt")
    num=str(v); d.text((300,250),num,font=BLK(230),fill=BLUE,anchor="mm"); d.text((430,250),"YEARS",font=BLK(76),fill=NAVY,anchor="lm")
    for k in range(8):
        on=k<v; x=110+k*77
        d.rounded_rectangle((x,360,x+60,378),9,fill=MAG if on else (230,233,240))
    s,_=shadowed(c); put(fr,s,540,520,p,"pop",exitp=e,shine=True)
def G_learn(fr,t):
    items=[("AI Videos","aiv",T("AI",1),(BLUE,BLUE2)),("UGC Videos","ugc",T("UGC"),(MAG,PURP)),("AI Avatar","ava",T("AI",2),(BLUE,BLUE2)),
           ("Video Shoots","shoot",T("Professional",2),(MAG,PURP)),("Advanced Editing","edit",T("Advanced"),(BLUE,BLUE2))]
    e=ex(t,24.55)
    p=(t-15.98)/0.3
    if p>0: put(fr,text_im("Yahan aap seekhenge",SER(64),NAVY),540,262,p,"blur",exitp=e)
    pos=[(292,420),(788,420),(292,600),(788,600),(540,780)]
    last=max([k for k,it in enumerate(items) if t>=it[2]] or [-1])
    for k,(lab,ik,tt,col) in enumerate(items):
        pk=(t-tt+0.06)/0.35
        if pk<=0: continue
        w=480 if k<4 else 580
        on=k==last
        c=card(w,150,34,border=MAG if on else (226,229,238),bw=5 if on else 2); d=ImageDraw.Draw(c)
        tile=card(100,100,24,gradc=col); tile.alpha_composite(icon(ik,66),(17,17)); c.alpha_composite(tile,(25,25))
        d.text((148,75),lab,font=XB(42),fill=NAVY,anchor="lm")
        if not on:
            d.ellipse((w-58,55,w-18,95),fill=GREEN); d.line([(w-48,75),(w-41,83),(w-28,67)],fill=WHITE,width=6)
        s,_=shadowed(c,op=55); put(fr,s,*pos[k],pk,"pop",exitp=e,shine=True)
def tool_tile(k):
    def mk():
        c=card(300,330,40); d=ImageDraw.Draw(c)
        if k=="heygen":
            t=card(170,170,40,fill=(20,20,28)); dt=ImageDraw.Draw(t); dt.text((85,85),"HG",font=BLK(80),fill=WHITE,anchor="mm"); c.alpha_composite(t,(65,40)); nm="HeyGen"
        elif k=="flow":
            t=card(170,170,40,fill=(244,246,250)); t.alpha_composite(icon("g",120),(25,25)); c.alpha_composite(t,(65,40)); nm="Google Flow"
        else:
            c.alpha_composite(icon("pr",170),(65,40)); nm="Premiere Pro"
        d.text((150,265),nm,font=XB(38),fill=NAVY,anchor="mm"); return c
    return memo(("tool",k),mk)
def G_tools(fr,t):
    e=ex(t,30.8)
    p=(t-24.72)/0.3
    if p>0: put(fr,text_im("Chahe ho...",SER(64),NAVY),540,262,p,"blur",exitp=e)
    for k,(nm,tt,x) in enumerate([("heygen",T("HeyGen"),200),("flow",T("Google"),540),("prem",T("Adobe"),880)]):
        pk=(t-tt+0.06)/0.35
        if pk<=0: continue
        s,_=shadowed(tool_tile(nm)); bob=6*math.sin((t-tt)*3+k)
        put(fr,s,x,520+bob,pk,"pop",exitp=e,shine=True)
    p3=(t-T("practical"))/0.35
    if p3>0:
        c=chip("Practical Training",BLK(50),WHITE,(MAG,PURP),(40,22)); cc=Image.new("RGBA",(c.width+80,c.height),(0,0,0,0)); cc.alpha_composite(c,(80,0))
        cc.alpha_composite(icon("ok",64).copy(),(0,(c.height-64)//2));
        put(fr,c,540,790,p3,"pop",exitp=e)
def G_cta(fr,t):
    t0=T("HSIM",3); p=(t-t0)/0.35
    if p>0: put(fr,logo(150),540,300,p,"pop")
    p2=(t-T("free"))/0.35
    if p2>0:
        put(fr,text_im("Free Career",SER(128),NAVY),540,470,p2,"blur")
        put(fr,text_im("CONSULTATION",BLK(112),MAG),540,600,p2-0.12,"blur")
    p3=(t-T("book"))/0.3
    if p3>0:
        pulse=1+0.04*math.sin(max(0,t-T("book")-0.4)*2*math.pi/1.3) if t<DUR_RAW else 1
        b=chip("Book Now  →",BLK(56),WHITE,(BLUE,BLUE2),(56,26)); b=b.resize((int(b.width*pulse),int(b.height*pulse)),Image.BILINEAR)
        s,_=shadowed(b); put(fr,s,540,770,p3,"pop",shine=True)
        tc=t-T("book")-0.25
        if 0<tc<1.2:
            cx=540+120+int(120*(1-eo(tc/0.4))); cy=800+int(80*(1-eo(tc/0.4)))
            press=0.85 if 0.4<tc<0.55 else 1.0; cu=icon("cur",int(90*press)); fr.alpha_composite(cu,(cx,cy))
GR=[(0.45,5.30,G_search),(6.40,9.17,G_hsim),(10.40,12.80,G_years),(15.90,24.6,G_learn),(24.6,30.8,G_tools),(36.5,99,G_cta)]

# ---------- BIG type moments ----------
def big_text(fr,t):
    m,st,_=mode_at(t)
    if m!="BIG": return
    if st==5.30: L=[("Toh intezaar",SER(120),WHITE,T("Toh")),("KHATAM!",BLK(170),MAG,T("khatam"))]
    elif st==12.80: L=[("pehli baar",SER(110),WHITE,T("pehli")),("VIDEO EDITING",BLK(120),WHITE,T("Video",2)),("COURSE",BLK(150),MAG,T("course"))]
    else: L=[("complete learning journey",SER(84),WHITE,T("complete")),("6 MONTHS",BLK(190),MAG,T("6"))]
    y=1180 if len(L)==2 else 1120
    C0,C1=31.95,33.25
    if st==30.80 and C0<=t<C1+0.2:
        six_card(fr,t,C0,C1)
        if C0+0.12<=t<C1: return
    for k,(s,f,col,tt) in enumerate(L):
        im=memo(("bt",s),lambda: text_im(s,f,col))
        if im.width>1000: im=im.resize((1000,int(im.height*1000/im.width)),Image.LANCZOS)
        put(fr,im,540,y,(t-tt+0.05)/0.3,"blur",dy=30)
        y+=im.height-10
    if st==12.80 and t>T("introduce"):
        put(fr,chip("NEW",BLK(46),WHITE,(MAG,PURP),(28,12)),860,1020,(t-T("introduce"))/0.3,"pop")

def six_card(fr,t,C0,C1):
    def mk():
        w,h=960,720; c=card(w,h,56); d=ImageDraw.Draw(c)
        d.text((w//2,110),"complete learning journey",font=SER(64),fill=GREY,anchor="mt")
        six=text_im("6",BLK(420),WHITE); g=grad(six.width,six.height,MAG,PURP,horiz=False).convert("RGBA"); g.putalpha(six.getchannel("A"))
        c.alpha_composite(g,(70,200))
        d.text((70+six.width+30,380),"MONTHS",font=BLK(124),fill=NAVY,anchor="lm")
        d.rounded_rectangle((70+six.width+34,480,70+six.width+380,496),8,fill=BLUE2)
        d.text((70+six.width+34,530),"sirf 6 mahine",font=BOLD(46),fill=GREY,anchor="lt")
        s,_=shadowed(c,blur=30,op=110,dy=18); return s
    im=memo("sixcard",mk)
    p=(t-C0)/0.15; e=cl((C1+0.2-t)/0.2)
    s_=0.85+0.15*spring(p*1.3) if p<1.6 else 1.0
    s_*=0.9+0.1*e
    w,h=int(im.width*s_),int(im.height*s_); x=im.resize((w,h),Image.BILINEAR)
    x=fade(x,eo(p*2.5)*e); fr.alpha_composite(x,(540-w//2,985-h//2))
# ---------- captions + label ----------
def caption(fr,t,S):
    m,_,_=mode_at(t)
    if m=="BIG" or t>=T("free") or t<1.25: return
    cur=[c for c in CAPS if c[0]<=t<c[1]]
    yc=int(1920-(1920-1230)*S) if S<0.99 else 1230
    yc=min(yc,1700)
    if cur:
        st,en,s,ws=cur[0]
        wi=max([i for i,x in enumerate(ws) if x[1]<=t+0.02] or [0])
        im=memo(("cap",s,wi),lambda: cap_im(ws,wi))
        put(fr,im,540,yc,(t-st)/0.18,"rise",dy=14)
    for a,b,lab in LABELS:
        if a<=t<b:
            im=memo(("lab",lab),lambda: chip("▣ "+lab if False else lab,BOLD(28),WHITE,(BLUE,BLUE2),(20,9),r=12))
            put(fr,im,540,yc-72,(t-a)/0.25,"rise",dy=10,exitp=cl((b-t)/0.15))

def cap_im(ws,wi):
    f=XB(46); parts=[x[0] for x in ws]; sp=14
    wd=[tsize(p,f)[2]-tsize(p,f)[0] for p in parts]; b=tsize("Hg",f); hh=b[3]-b[1]
    w=sum(wd)+sp*(len(parts)-1)+52; h=hh+28; im=card(w,h,16); d=ImageDraw.Draw(im); x=26
    for i,p in enumerate(parts):
        d.text((x-tsize(p,f)[0],14-b[1]),p,font=f,fill=MAG if i==wi else NAVY); x+=wd[i]+sp
    return im
# ---------- mascot (HSIM arrow) ----------
MAS=[(0.9,5.2,880,262),(6.9,9.1,850,250),(10.8,12.7,860,300),(16.2,24.4,940,330),(25.1,30.7,960,330)]
def mascot_draw(fr,t):
    for a,b,x,y in MAS:
        if a<=t<b:
            tl=t-a; hop=abs(math.sin(tl*3.2))*26
            sq=1+0.08*math.sin(tl*6.4)
            m=mascot(150); w=int(m.width*(2-sq)); h=int(m.height*sq); mm=m.resize((w,h),Image.BILINEAR)
            put(fr,mm,x,y-hop,tl/0.3,"pop",exitp=cl((b-t)/0.15))

def glow_im(t,m):
    key=("glow",m,int(t*6)%36)
    def mk():
        g=Image.new("RGBA",(W,H),(0,0,0,0)); yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32)
        cy=(H-H*SC_SPLIT*0.62)/4 if m=="SPLIT" else H*0.42/4; ph=(int(t*6)%36)/36*2*math.pi
        r=(105 if m=="SPLIT" else 170)*(1+0.06*math.sin(ph))
        d=np.exp(-((xx-W/8)**2+(yy-cy)**2)/(2*r*r))
        col=np.array(BLUE2 if m=="SPLIT" else (120,200,255),np.float32)*(0.5+0.5*math.cos(ph))+np.array(MAG,np.float32)*(0.5-0.5*math.cos(ph))
        a=np.dstack([np.broadcast_to(col,(H//4,W//4,3)),d*(110 if m=="SPLIT" else 90)]).clip(0,255).astype(np.uint8)
        return Image.fromarray(a,"RGBA").resize((W,H),Image.BICUBIC)
    return memo(key,mk)
_rp=np.random.default_rng(5).random((70,4))
def particles(fr,t,st):
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for x0,y0,sp,sz in _rp:
        y=(y0*H-(t-st)*(60+140*sp))%H; x=x0*W+18*math.sin(t*1.5+sp*9); r=2+sz*5
        al=int(170*(0.4+0.6*abs(math.sin(t*2+sz*7))))
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,230,250,al) if sz>0.6 else (180,225,255,al))
    fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
def hook(fr,t):
    if t<0.14:
        a=int(255*(1-t/0.14)); fr.alpha_composite(Image.new("RGBA",(W,H),(255,255,255,a)))
    l1=memo("h1",lambda: text_im("DIGITAL MARKETING",BLK(104),WHITE)); l2=memo("h2",lambda: chip("+ VIDEO EDITING",BLK(92),WHITE,(MAG,PURP),(36,14),r=24))
    sh=memo("h1s",lambda: Image.merge("RGBA",[Image.new("L",l1.size,0)]*3+[l1.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v:v*150//255)]))
    e=cl((1.25-t)/0.15)
    p=spring((t-0.05)/0.35); x=int(540-(1-p)*900)
    if t>0.05:
        fr.alpha_composite(fade(sh,e),(x-sh.width//2,1235-sh.height//2+6)); fr.alpha_composite(fade(l1,e),(x-l1.width//2,1235-l1.height//2))
    p2=spring((t-0.3)/0.35); x2=int(540+(1-p2)*900)
    if t>0.3: fr.alpha_composite(fade(l2,e),(x2-l2.width//2,1370-l2.height//2))
def load_leak(st,hue):
    cmd=["ffmpeg","-v","error","-ss",str(st),"-t","0.8","-i","../v18/src/lightleaks.mp4","-vf",f"fps=30,scale=-2:1920,crop=1080:1920,hue=h={hue}:s=1.2","-f","rawvideo","-pix_fmt","rgb24","-"]
    b=subprocess.run(cmd,capture_output=True).stdout; n=len(b)//(W*H*3)
    return np.frombuffer(b[:n*W*H*3],np.uint8).reshape(n,H,W,3)
LEAKS=[(1.25,6.8,-35),(5.30,0.0,-35),(12.80,6.8,-35),(30.80,0.0,-35),(36.50,6.8,-35)]
def leak(fr,t):
    for a,st,hue in LEAKS:
        if a-0.25<=t<a+0.55:
            arr=memo(("leak",st,hue),lambda: load_leak(st,hue)); i=min(len(arr)-1,int((t-a+0.25)*30))
            env=math.sin(math.pi*cl((t-a+0.25)/0.8))*0.35
            base=np.asarray(fr.convert("RGB")).astype(np.float32); L=arr[i].astype(np.float32)*env
            out=255-(255-base)*(255-L)/255
            fr.paste(Image.fromarray(out.clip(0,255).astype(np.uint8)).convert("RGBA"))
# ---------- frame source ----------
def frames():
    p=subprocess.Popen(["ffmpeg","-v","error","-i","clean.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    k=0
    while True:
        bb=p.stdout.read(W*H*3)
        if len(bb)<W*H*3: break
        yield k,bb
        k+=1
    p.wait()

def compose(k,bb):
    t=k/FPS; m,st,prev=mode_at(t)
    src=Image.frombytes("RGB",(W,H),bb).convert("RGBA")
    mt=Image.open(f"m2/{k:04d}.png").convert("L")
    S=person_scale(t)
    # background mix: raw (FULL) / light (SPLIT) / blue (BIG)
    def bgw(md): return {"FULL":0,"SPLIT":1,"BIG":2}[md]
    trans=cl((t-st)/0.3) if prev else 1.0
    def bgimg(md):
        if md=="FULL": return src if (prev is None or trans>=1) else memo("plate",lambda: Image.open("plate.png").convert("RGBA")).copy()
        if md=="SPLIT": return light_bg(t)
        return blue_bg(t)
    fr=bgimg(m)
    if trans<1 and prev:
        fr=Image.blend(bgimg(prev),bgimg(m) if m!="FULL" else memo("plate",lambda: Image.open("plate.png").convert("RGBA")).copy(),eio(trans))
    if m=="FULL" and trans>=1 and t<1.25:            # hook punch-in on the raw frame
        z=1+0.05*math.exp(-2.2*t)*(1-math.exp(-30*t)); zw,zh=int(W*z),int(H*z)
        fr=src.resize((zw,zh),Image.LANCZOS).crop(((zw-W)//2,int((zh-H)*0.3),(zw-W)//2+W,int((zh-H)*0.3)+H))
    if m=="SPLIT" or (m=="BIG"):
        fr.alpha_composite(glow_im(t,m))
    if m=="BIG": particles(fr,t,st)
    if m=="BIG" and st!=30.80: S=S*(1+0.04*eio((t-st)/2.5))
    # person cutout (always cutout over the bg; in FULL the bg is the raw frame itself)
    if m!="FULL" or (prev and trans<1):
        sw,sh=int(W*S),int(H*S)
        pi=src.resize((sw,sh),Image.LANCZOS) if S!=1 else src.copy()
        pi.putalpha(mt.resize((sw,sh),Image.BILINEAR) if S!=1 else mt)
        fr.alpha_composite(pi,((W-sw)//2,H-sh))
    # graphics
    for a,b,g in GR:
        if a<=t<b+0.2 and m=="SPLIT": g(fr,t)
    big_text(fr,t)
    mascot_draw(fr,t) if m=="SPLIT" else None
    caption(fr,t,S)
    if t<1.25: hook(fr,t)
    leak(fr,t)
    # whip blur on hard mode changes (3 frames)
    if prev and 0<=t-st<0.1 and {m,prev}&{"BIG"}:
        fr=fr.filter(ImageFilter.GaussianBlur(10*(1-(t-st)/0.1)))
    return fr.convert("RGB")

def end_frame(j):
    t=DUR_RAW+j/FPS; tt=j/FPS; fr=light_bg(DUR_RAW+min(tt,1.25))
    q=min(tt,1.25)
    put(fr,logo(190),540,640,q/0.45,"pop")
    put(fr,text_im("Free Career Consultation",SER(92),NAVY),540,860,(q-0.2)/0.35,"blur")
    put(fr,chip("Book Now  →",BLK(64),WHITE,(BLUE,BLUE2),(60,28)),540,1030,(q-0.35)/0.35,"pop")
    put(fr,text_im("Digital Marketing  +  Video Editing",BOLD(40),GREY),540,1170,(q-0.5)/0.35,"rise")
    return fr.convert("RGB")

if __name__=="__main__":
    ONLY=[float(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 and sys.argv[1]!="all" else None
    if ONLY is not None:
        want={int(round(o*FPS)):o for o in ONLY}
        for k,bb in frames():
            if k in want: compose(k,bb).save(f"prev_{want[k]:05.2f}.png")
        for o in ONLY:
            if o>=DUR_RAW: end_frame(int((o-DUR_RAW)*FPS)).save(f"prev_{o:05.2f}.png")
        sys.exit()
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","11","-preset","medium","-pix_fmt","yuv420p","r27.mp4"],stdin=subprocess.PIPE)
    n=0
    for k,bb in frames(): enc.stdin.write(compose(k,bb).tobytes()); n+=1
    for j in range(int(ENDL*FPS)): enc.stdin.write(end_frame(j).tobytes()); n+=1
    enc.stdin.close(); enc.wait(); print("done",n)
