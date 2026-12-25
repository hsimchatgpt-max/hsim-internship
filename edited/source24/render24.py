import numpy as np, subprocess, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS=1080,1920,24
BG=(250,250,252); NAVY=(14,28,56); GREY=(110,116,130)
BLUE=(8,101,171); BLUE2=(3,136,205); MAG=(253,79,130); PURP=(150,42,100); GREEN=(34,170,90); RED=(230,57,70)
FI="/usr/share/fonts/opentype/inter/"
def F(name,s): return ImageFont.truetype(FI+name,s)
SER=lambda s: ImageFont.truetype("../assets/InstrSerifI.ttf",s)
MONO=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",s)
BLK=lambda s: F("InterDisplay-Black.otf",s)
BOLD=lambda s: F("Inter-Bold.otf",s)
SEMI=lambda s: F("Inter-SemiBold.otf",s) if os.path.exists(FI+"Inter-SemiBold.otf") else F("Inter-Bold.otf",s)
LOGO=Image.open("logo_rgba.png")
PH1=Image.open("../../images/20.png").convert("RGB"); PH1=PH1.crop((60,70,PH1.width,PH1.height)); PH2=Image.open("../../images/21.png").convert("RGB"); PH2=PH2.crop((0,45,PH2.width,PH2.height))

# ---------------- timeline ----------------
# (raw clip, in, out)
SEG=[(4,0.07,6.45),(3,0.35,7.55),(2,0.14,7.20),(5,0.20,7.60)]
T0=[];t=0
for c,a,b in SEG: T0.append(t); t+=b-a
DUR=t; NF=int(round(DUR*FPS))
def G(si,ts): return T0[si]+ts-SEG[si][1]   # source time -> global
# text events: (global t, italic, big, sub, highlight)
TX=[]
def tx(si,ts,it,big=None,sub=None,hl=False,logo=False): TX.append((G(si,ts),it,big,sub,hl,logo))
tx(0,0.07,"Ye video maine","Shoot nahi ki")
tx(0,2.12,"ek","Second")
tx(0,2.76,"ek second bhi","Nahi")
tx(0,3.70,"ye mera",None)
tx(0,4.04,"ye mera","AI Clone",hl=True)
tx(0,5.16,"sirf kuch",None)
tx(0,5.50,"sirf kuch","Photos")
tx(0,5.78,"sirf kuch","Photos","se bana")
tx(1,0.43,"aur aisi",None)
tx(1,0.90,"aur aisi","AI Skills")
tx(1,1.44,"aur aisi","AI Skills","ke saath")
tx(1,1.90,"seekho","Meta Ads")
tx(1,2.88,"seekho","Google Ads")
tx(1,3.76,"seekho","SEO")
tx(1,4.72,"seekho","Social Media")
tx(1,5.78,"sab hum",None)
tx(1,6.24,"sab hum",None,logo=True)
tx(1,6.82,"sab hum",None,"mein sikhate hain",logo=True)
tx(2,0.22,"bilkul",None)
tx(2,0.74,"bilkul","Practical",hl=True)
tx(2,1.40,"live","Projects")
tx(2,2.62,"live","Projects","ke saath")
tx(2,3.16,"taaki aap",None)
tx(2,3.82,"taaki aap","Job")
tx(2,4.58,"taaki aap","Freelancing")
tx(2,5.74,"ya apna","Business")
tx(2,6.38,"ya apna","Business","shuru kar sako")
tx(3,0.28,"aur",None)
tx(3,0.40,"aur","Shuruaat")
tx(3,0.80,"shuruaat bilkul",None)
tx(3,1.14,"shuruaat bilkul","FREE",hl=True)
tx(3,1.94,"teen din ki","3 Din")
tx(3,2.58,"teen din ki","Free Demo")
tx(3,3.14,"teen din ki","Free Demo","class")
tx(3,3.98,"comment karo",None)
tx(3,4.50,"comment karo","DEMO",hl=True)
tx(3,5.14,"comment karo","DEMO","details DM mein bhej dunga",hl=True)
# card events: (global start, name, person position)
CD=[]
def cd(si,ts,name,pos): CD.append((G(si,ts),name,pos))
cd(0,0.0,"rec","c"); cd(0,2.12,"raw","r"); cd(0,3.70,"toggle","r"); cd(0,5.16,"photos","r")
cd(1,0.43,"term","r"); cd(1,1.90,"skills","c"); cd(1,5.78,"none","c")
cd(2,0.22,"pract","r"); cd(2,1.40,"proj","r"); cd(2,3.16,"path","r")
cd(3,0.20,"free","r"); cd(3,1.94,"days","r"); cd(3,3.98,"cta","c")
CD.append((DUR+1,"end","c"))

# ---------------- helpers ----------------
def eo(x): x=min(max(x,0),1); return 1-(1-x)**3
def spring(x):
    x=max(x,0)
    return 1.0 if x>=1.6 else 1-math.exp(-6.5*x)*math.cos(9.5*x)
ICON={k:Image.open(f"../v24/icons/{v}.png").convert("RGBA") for k,v in [("meta","meta-icon"),("gads","google-ads"),("google","google-icon"),("insta","instagram")]}
def icon_img(k,s):
    key=("ic",k,s)
    if key not in _tc: _tc[key]=ICON[k].resize((s,s),Image.LANCZOS)
    return _tc[key]
_tc={}
def eback(x):
    x=min(max(x,0),1); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def grad(w,h,c1,c2,horiz=True):
    t=np.linspace(0,1,w if horiz else h)
    g=(np.array(c1)[None]*(1-t[:,None])+np.array(c2)[None]*t[:,None]).astype(np.uint8)
    a=np.broadcast_to(g[None],(h,w,3)) if horiz else np.broadcast_to(g[:,None],(h,w,3))
    return Image.fromarray(np.ascontiguousarray(a))
def rmask(w,h,r):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m
def card(w,h,r=28,fill=(255,255,255),gradc=None,border=None):
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    if gradc: body=grad(w,h,*gradc).convert("RGBA")
    else: body=Image.new("RGBA",(w,h),fill+(255,))
    im.paste(body,(0,0),rmask(w,h,r))
    if border: ImageDraw.Draw(im).rounded_rectangle((1,1,w-2,h-2),r,outline=border,width=3)
    return im
_sh={}
def shadow(w,h,r=28):
    k=(w,h,r)
    if k not in _sh:
        p=40; m=Image.new("L",(w+2*p,h+2*p),0); ImageDraw.Draw(m).rounded_rectangle((p,p+10,p+w,p+h+10),r,fill=60)
        _sh[k]=m.filter(ImageFilter.GaussianBlur(18))
    return _sh[k]
def tw(d,s,f): b=d.textbbox((0,0),s,font=f); return b[2]-b[0]
def ctext(d,xy,s,f,fill,anchor="mm"): d.text(xy,s,font=f,fill=fill,anchor=anchor)
def check(d,cx,cy,r,col=GREEN,on=1.0):
    if on<=0: return
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col)
    p=[(cx-r*0.45,cy),(cx-r*0.1,cy+r*0.38),(cx+r*0.5,cy-r*0.35)]
    d.line(p,fill=(255,255,255),width=max(3,int(r*0.28)),joint="curve")
def chip(s,f,fg,bg,pad=(22,12)):
    d0=ImageDraw.Draw(Image.new("L",(1,1))); b=d0.textbbox((0,0),s,font=f)
    w=b[2]-b[0]+2*pad[0]; h=b[3]-b[1]+2*pad[1]
    im=card(w,h,h//2,fill=bg) if not isinstance(bg[0],tuple) else card(w,h,h//2,gradc=bg)
    ImageDraw.Draw(im).text((pad[0]-b[0],pad[1]-b[1]),s,font=f,fill=fg); return im
def photo_card(src,w,h,label,rot=0):
    im=card(w+16,h+60,22)
    ph=src.copy(); r=max(w/ph.width,h/ph.height); ph=ph.resize((int(ph.width*r)+1,int(ph.height*r)+1),Image.LANCZOS)
    ph=ph.crop(((ph.width-w)//2,0,(ph.width-w)//2+w,h))
    im.paste(ph,(8,8),rmask(w,h,16))
    c=chip(label,BOLD(24),(255,255,255),(MAG,PURP)); im.alpha_composite(c,((w+16-c.width)//2,h+16))
    return im.rotate(rot,resample=Image.BICUBIC,expand=True) if rot else im

# icons
def icon(d,kind,cx,cy,s,col=(255,255,255)):
    if kind=="mega":
        d.polygon([(cx-s*.45,cy-s*.15),(cx+s*.35,cy-s*.5),(cx+s*.35,cy+s*.5),(cx-s*.45,cy+s*.15)],fill=col); d.rectangle((cx-s*.55,cy-s*.18,cx-s*.38,cy+s*.18),fill=col)
    elif kind=="bars":
        for k,hh in enumerate([.35,.6,.9]): d.rounded_rectangle((cx-s*.5+k*s*.36,cy+s*.45-s*hh,cx-s*.5+k*s*.36+s*.26,cy+s*.45),4,fill=col)
    elif kind=="search":
        d.ellipse((cx-s*.45,cy-s*.45,cx+s*.15,cy+s*.15),outline=col,width=max(4,int(s*.13))); d.line((cx+s*.08,cy+s*.08,cx+s*.45,cy+s*.45),fill=col,width=max(5,int(s*.16)))
    elif kind=="heart":
        r=s*.26; d.ellipse((cx-2*r,cy-r*1.3,cx,cy+r*.7),fill=col); d.ellipse((cx,cy-r*1.3,cx+2*r,cy+r*.7),fill=col); d.polygon([(cx-2*r+2,cy),(cx+2*r-2,cy),(cx,cy+s*.48)],fill=col)
    elif kind=="bag":
        d.rounded_rectangle((cx-s*.5,cy-s*.25,cx+s*.5,cy+s*.45),8,fill=col); d.rounded_rectangle((cx-s*.2,cy-s*.48,cx+s*.2,cy-s*.18),6,outline=col,width=max(4,int(s*.1)))
    elif kind=="laptop":
        d.rounded_rectangle((cx-s*.38,cy-s*.4,cx+s*.38,cy+s*.18),6,outline=col,width=max(4,int(s*.1))); d.rounded_rectangle((cx-s*.55,cy+s*.22,cx+s*.55,cy+s*.36),5,fill=col)
    elif kind=="rocket":
        d.line([(cx-s*.5,cy+s*.4),(cx-s*.1,cy),(cx+s*.1,cy+s*.15),(cx+s*.5,cy-s*.35)],fill=col,width=max(5,int(s*.14)),joint="curve")
        d.polygon([(cx+s*.55,cy-s*.45),(cx+s*.2,cy-s*.4),(cx+s*.5,cy-s*.1)],fill=col)

# ---------------- cards (return list of (RGBA,x,y,local_start_offset)) ----------------
def C_rec(t,tg):
    L=[]; im=Image.new("RGBA",(860,1300),(0,0,0,0)); d=ImageDraw.Draw(im)
    w,h=im.size; c=NAVY; a=70; th=7
    for (x,y,sx,sy) in [(0,0,1,1),(w,0,-1,1),(0,h,1,-1),(w,h,-1,-1)]:
        x0=x if sx>0 else x-a; y0=y if sy>0 else y-th
        d.rectangle((min(x,x+sx*a),min(y,y+sy*th),max(x,x+sx*a),max(y,y+sy*th)),fill=c)
        d.rectangle((min(x,x+sx*th),min(y,y+sy*a),max(x,x+sx*th),max(y,y+sy*a)),fill=c)
    off=tg>=G(0,1.06)
    blink=(int(t*2.5)%2==0) or off
    if blink: d.ellipse((40,44,66,70),fill=RED)
    d.text((80,38),"REC",font=BOLD(34),fill=NAVY)
    if off: d.line((76,57,152,57),fill=RED,width=5)
    d.text((w-40,40),"4K · 24p",font=BOLD(30),fill=NAVY,anchor="ra"); d.text((w-40,80),"00:00:00:00",font=SEMI(28),fill=NAVY,anchor="ra")
    L.append((im,110,560,0))
    if off:
        c2=chip("✕  Camera off",BOLD(30),(255,255,255),RED); L.append((c2,150,1700,G(0,1.06)-tg+t))
    return L
def C_raw(t,tg):
    w,h=560,250; im=card(w,h,26,fill=NAVY); d=ImageDraw.Draw(im)
    d.text((26,22),"Raw footage",font=BOLD(30),fill=(255,255,255))
    c=chip("0 clips",BOLD(24),(255,255,255),RED,(16,8)); im.alpha_composite(c,(w-c.width-22,20))
    for k,lab in enumerate(["V1","V2","A1"]):
        y=86+k*50; d.text((26,y+4),lab,font=SEMI(22),fill=(150,160,185)); d.rounded_rectangle((80,y,w-26,y+34),8,fill=(30,46,82))
    px=80+(w-106)*min(t/1.4,1); d.line((px,80,px,h-14),fill=MAG,width=4)
    c2=card(300,170,26,gradc=(MAG,PURP)); d2=ImageDraw.Draw(c2); d2.text((24,20),"Camera time",font=BOLD(28),fill=(255,255,255)); d2.text((24,62),"0 sec",font=BLK(80),fill=(255,255,255))
    return [(im,50,560,0),(c2,50,840,0.18)]
def C_toggle(t,tg):
    w,h=430,180; im=card(w,h,26); d=ImageDraw.Draw(im)
    d.text((28,22),"Kaun bol raha hai?",font=SEMI(28),fill=GREY)
    ai=eo((tg-G(0,4.36))/0.25)
    d.text((28,98),"Real",font=BOLD(40),fill=NAVY); d.text((w-28,98),"AI",font=BOLD(40),fill=NAVY,anchor="ra")
    x0,x1=150,290; col=tuple(int(GREY[i]*(1-ai)+MAG[i]*ai) for i in range(3))
    d.rounded_rectangle((x0,96,x1,150),27,fill=col); kx=x0+27+(x1-x0-54)*ai; d.ellipse((kx-22,101,kx+22,145),fill=(255,255,255))
    pc=photo_card(PH2,190,330,"AI · me",rot=-6)
    return [(im,50,580,0),(pc,90,800,0.25)]
def C_photos(t,tg):
    L=[]; x=40
    for k,(lab,kind) in enumerate([("Photos","img"),("Prompt","spark"),("AI me","ai")]):
        bw,bh=150,150
        c=card(bw,bh,26,gradc=(BLUE,BLUE2)) if kind=="ai" else card(bw,bh,26); d=ImageDraw.Draw(c)
        fg=(255,255,255) if kind=="ai" else NAVY
        if kind=="img": d.rounded_rectangle((45,30,105,80),8,outline=NAVY,width=5); d.polygon([(52,76),(70,56),(84,70),(92,62),(100,76)],fill=NAVY)
        elif kind=="spark":
            for a in range(0,360,30): r=28; d.line((75,56,75+r*math.cos(math.radians(a)),56+r*math.sin(math.radians(a))),fill=MAG,width=5)
        else: d.polygon([(75,22),(85,48),(112,56),(85,64),(75,90),(65,64),(38,56),(65,48)],fill=(255,255,255))
        d.text((bw//2,120),lab,font=BOLD(24),fill=fg,anchor="mm")
        L.append((c,x,580,k*0.15)); x+=bw
        if k<2:
            s=Image.new("RGBA",(56,150),(0,0,0,0)); ImageDraw.Draw(s).text((28,75),"+" if k==0 else "=",font=BLK(54),fill=NAVY,anchor="mm"); L.append((s,x,580,k*0.15+0.08)); x+=56
    L.append((photo_card(PH1,190,240,"Photo 1",rot=7),60,800,0.35)); L.append((photo_card(PH2,170,300,"Photo 2",rot=-5),265,780,0.5))
    return L
def C_term(t,tg):
    w,h=600,300; im=card(w,h,24,fill=NAVY); d=ImageDraw.Draw(im)
    for k,c in enumerate([(255,95,87),(255,189,46),(39,201,63)]): d.ellipse((24+k*34,22,46+k*34,44),fill=c)
    lines=["$ hsim learn --ai-skills","> prompts ........ ✓","> automation ..... ✓","> ai ads ......... ✓"]
    tt=tg-G(1,0.43)
    for k,s in enumerate(lines):
        n=int(len(s)*min(max((tt-0.1-k*0.28)/0.25,0),1))
        if n: d.text((28,70+k*52),s[:n],font=MONO(30),fill=(255,255,255) if k==0 else (120,220,255))
    return [(im,40,580,0)]
SK=[("Meta Ads","meta",1.90),("Google Ads","gads",2.88),("SEO","google",3.76),("Social Media","insta",4.72)]
def C_skills(t,tg):
    L=[]; bw,bh,gap=240,200,12; x0=(W-4*bw-3*gap)//2
    for k,(lab,ic,ts) in enumerate(SK):
        st=G(1,ts)
        if tg<st: continue
        on=tg<(G(1,SK[k+1][2]) if k<3 else G(1,5.78))
        c=card(bw,bh,26,border=MAG if on else (225,228,236)); d=ImageDraw.Draw(c)
        if on: d.rounded_rectangle((2,2,bw-3,bh-3),25,outline=MAG,width=6)
        c.alpha_composite(icon_img(ic,92),(bw//2-46,24))
        d.text((bw//2,160),lab,font=BOLD(30),fill=NAVY,anchor="mm")
        if not on: check(d,bw-30,30,16)
        L.append((c,x0+k*(bw+gap),560,st-tg+t))
    return L
def C_pract(t,tg):
    w,h=470,250; im=card(w,h,26); d=ImageDraw.Draw(im)
    d.text((28,24),"HSIM training",font=BOLD(30),fill=NAVY)
    p=eo((t-0.2)/0.8)
    for k,(lab,v,cols) in enumerate([("Theory",0.2,((200,205,215),(200,205,215))),("Practical",0.8,(BLUE,BLUE2))]):
        y=90+k*76; d.text((28,y),lab,font=SEMI(26),fill=GREY); d.rounded_rectangle((28,y+36,w-28,y+60),12,fill=(236,238,243))
        bw=int((w-56)*v*p)
        if bw>24: im.paste(grad(bw,24,*cols),(28,y+36),rmask(bw,24,12))
        d.text((w-28,y),f"{int(v*100*p)}%",font=BOLD(26),fill=NAVY,anchor="ra")
    return [(im,40,580,0)]
def C_proj(t,tg):
    w,h=500,330; im=card(w,h,26); d=ImageDraw.Draw(im)
    d.text((28,24),"Live Projects",font=BOLD(32),fill=NAVY); c=chip("LIVE",BOLD(20),(255,255,255),RED,(12,6)); im.alpha_composite(c,(w-c.width-24,26))
    for k,s in enumerate(["Client ka Meta Ads campaign","Website SEO audit","Instagram growth plan"]):
        y=96+k*76; on=t>0.35+k*0.35
        d.rounded_rectangle((20,y,w-20,y+62),16,fill=(243,246,251))
        check(d,56,y+31,18,GREEN if on else (205,210,220)); d.text((88,y+31),s,font=SEMI(26),fill=NAVY,anchor="lm")
    return [(im,40,580,0)]
PT=[("Job","bag",3.82),("Freelancing","laptop",4.58),("Apna Business","rocket",5.74)]
def C_path(t,tg):
    L=[]
    for k,(lab,ic,ts) in enumerate(PT):
        on=tg>=G(2,ts); w,h=440,110
        c=card(w,h,26,gradc=(MAG,PURP)) if on else card(w,h,26,border=(225,228,236)); d=ImageDraw.Draw(c)
        d.ellipse((22,17,98,93),fill=(255,255,255) if on else BLUE); icon(d,ic,60,55,44,PURP if on else (255,255,255))
        d.text((120,55),lab,font=BOLD(34),fill=(255,255,255) if on else NAVY,anchor="lm")
        if on: check(d,w-46,55,20,(255,255,255)); ImageDraw.Draw(c).line([(w-55,55),(w-48,62),(w-36,48)],fill=PURP,width=5)
        L.append((c,40,580+k*126,k*0.12))
    n=sum(tg>=G(2,ts) for _,_,ts in PT); last=max([G(2,ts) for _,_,ts in PT if tg>=G(2,ts)] or [tg])
    prog=((n-1)+spring((tg-last)/0.45))/3 if n else 0
    b=Image.new("RGBA",(440,70),(0,0,0,0)); d=ImageDraw.Draw(b); d.text((0,0),"Career path",font=BOLD(24),fill=GREY)
    d.rounded_rectangle((0,38,439,58),10,fill=(236,238,243)); bw=int(439*min(max(prog,0),1))
    if bw>20: b.paste(grad(bw,20,BLUE,MAG),(0,38),rmask(bw,20,10))
    L.append((b,40,580+3*126+4,0.3))
    return L
def C_free(t,tg):
    w,h=420,260; im=card(w,h,26); d=ImageDraw.Draw(im)
    d.text((28,24),"Demo class fee",font=SEMI(28),fill=GREY)
    d.text((28,64),"₹0",font=BLK(130),fill=NAVY)
    if tg>=G(3,1.14):
        c=chip("FREE",BOLD(30),(255,255,255),(MAG,PURP)); im.alpha_composite(c,(w-c.width-28,110))
    return [(im,40,580,0)]
def C_days(t,tg):
    L=[]; hd=chip("Free Demo Class",BOLD(28),(255,255,255),(BLUE,BLUE2)); L.append((hd,40,575,0))
    for k in range(3):
        w,h=140,170; c=card(w,h,24); d=ImageDraw.Draw(c)
        d.rounded_rectangle((0,0,w-1,46),24,fill=MAG); d.rectangle((0,24,w-1,46),fill=MAG)
        d.text((w//2,24),"DAY",font=BOLD(24),fill=(255,255,255),anchor="mm"); d.text((w//2,108),str(k+1),font=BLK(80),fill=NAVY,anchor="mm")
        L.append((c,40+k*154,660,0.15+k*0.18))
    return L
def C_cta(t,tg):
    L=[]; t0=G(3,4.50); tsend=t0+0.48; tdm=G(3,5.14)
    if tsend<=tg<tdm:
        w,h=560,120; c=card(w,h,26); d=ImageDraw.Draw(c)
        d.ellipse((22,24,94,96),fill=BLUE2); d.text((58,60),"you",font=BOLD(22),fill=(255,255,255),anchor="mm")
        d.text((112,26),"you · now",font=SEMI(24),fill=GREY); d.text((112,54),"DEMO",font=BLK(46),fill=NAVY)
        icon(d,"heart",w-48,58,40,RED)
        L.append((c,(W-w)//2,585,tsend-tg+t))
    if tg<tdm:
        w,h=600,104; b=card(w,h,52,border=(215,219,230)); d=ImageDraw.Draw(b)
        n=max(0,min(4,int((tg-t0)/0.09)+1)) if tg>=t0 else 0
        if tg>=tsend: n=0
        txt="DEMO"[:n]
        if n: d.text((40,52),txt,font=BOLD(42),fill=NAVY,anchor="lm")
        else: d.text((40,52),"Add a comment...",font=SEMI(32),fill=(160,165,178),anchor="lm")
        if int(tg*3)%2==0 and tg<tsend: x=40+(tw(d,txt,BOLD(42)) if n else 0)+4; d.line((x,30,x,74),fill=MAG,width=4)
        pr=1-0.15*max(0,1-abs(tg-tsend)/0.12)
        sb=Image.new("RGBA",(80,80),(0,0,0,0)); sd=ImageDraw.Draw(sb); sd.ellipse((0,0,79,79),fill=MAG if n==4 or tg>=tsend else (200,204,214))
        sd.line((22,40,56,40),fill=(255,255,255),width=7); sd.polygon([(46,24),(62,40),(46,56)],fill=(255,255,255))
        sb=sb.resize((int(80*pr),int(80*pr))); b.alpha_composite(sb,(w-92+int(40*(1-pr)),12+int(40*(1-pr))))
        L.append((b,(W-w)//2,590,0.0))
    else:
        w,h=640,130; c=card(w,h,30,fill=NAVY); d=ImageDraw.Draw(c)
        lg=logo_img(46); bg=card(100,100,22); bg.alpha_composite(lg.resize((90,int(90*lg.height/lg.width))),(5,50-int(45*lg.height/lg.width))); c.alpha_composite(bg,(16,15))
        d.text((134,30),"HSIM · Direct message",font=SEMI(24),fill=(160,175,205))
        d.text((134,66),"Demo details bhej di",font=BOLD(36),fill=(255,255,255)); check(d,w-50,65,22,GREEN)
        L.append((c,(W-w)//2,585,tdm-tg+t))
    return L
CARDS=dict(rec=C_rec,raw=C_raw,toggle=C_toggle,photos=C_photos,term=C_term,skills=C_skills,pract=C_pract,proj=C_proj,path=C_path,free=C_free,days=C_days,cta=C_cta,none=lambda t,tg:[])

# ---------------- text ----------------
def big_img(s,hl):
    k=(s,hl)
    if k in _tc: return _tc[k]
    sz=170; f=BLK(sz); d0=ImageDraw.Draw(Image.new("L",(1,1)))
    while tw(d0,s,f)>(900 if hl else 1000): sz-=6; f=BLK(sz)
    b=d0.textbbox((0,0),s,font=f); w=b[2]-b[0]; h=b[3]-b[1]
    if hl:
        px,py=34,22; im=card(w+2*px,h+2*py,22,gradc=(MAG,PURP)); ImageDraw.Draw(im).text((px-b[0],py-b[1]),s,font=f,fill=(255,255,255))
    else:
        im=Image.new("RGBA",(w+20,h+20),(0,0,0,0)); ImageDraw.Draw(im).text((10-b[0],10-b[1]),s,font=f,fill=NAVY)
    _tc[k]=im; return im
def small_img(s,sz=62,col=(40,44,60)):
    k=("s",s,sz)
    if k in _tc: return _tc[k]
    f=SER(sz); d0=ImageDraw.Draw(Image.new("L",(1,1))); b=d0.textbbox((0,0),s,font=f)
    im=Image.new("RGBA",(b[2]-b[0]+20,b[3]-b[1]+24),(0,0,0,0)); ImageDraw.Draw(im).text((10-b[0],12-b[1]),s,font=f,fill=col)
    _tc[k]=im; return im
def logo_img(h):
    k=("logo",h)
    if k not in _tc: r=h/LOGO.height; _tc[k]=LOGO.resize((int(LOGO.width*r),h),Image.LANCZOS)
    return _tc[k]

def paste_anim(fr,im,cx,cy,p,blur=False,dy=30,s0=0.94,anchor="c"):
    if p<=0: return
    a=eo(p); s=s0+(1-s0)*spring(p*1.4) if not blur else 1.08-0.08*eo(p)
    w,h=max(1,int(im.width*s)),max(1,int(im.height*s)); x=im.resize((w,h),Image.BILINEAR) if s!=1 else im
    if blur and p<1: x=x.filter(ImageFilter.GaussianBlur(10*(1-eo(p))))
    if a<1:
        al=x.getchannel("A").point(lambda v:int(v*a)); x=x.copy(); x.putalpha(al)
    if anchor=="c": X,Y=int(cx-w/2),int(cy-h/2+dy*(1-a))
    else: X,Y=int(cx+(im.width-w)/2),int(cy+(im.height-h)/2+dy*(1-a))
    fr.alpha_composite(x,(X,Y))

def text_state(tg):
    cur=None; idx=-1
    for i,e in enumerate(TX):
        if e[0]<=tg+1e-6: cur=e; idx=i
    return cur,idx
def since(field,idx,tg):
    # time since the field value last changed
    v=TX[idx][field]; j=idx
    while j>0 and TX[j-1][field]==v and TX[j-1][0]>=T0[seg_of(TX[idx][0])]-0.01: j-=1
    return tg-TX[j][0]
def seg_of(tg):
    for i in range(len(SEG)-1,-1,-1):
        if tg>=T0[i]-1e-6: return i
    return 0

# ---------------- person ----------------
SC=0.74; POSX={"c":118,"r":350}; PY=1912-int(1862*SC)
def pos_at(tg):
    prev="c"; x=POSX["c"]
    for i,(st,name,pos) in enumerate(CD[:-1]):
        if tg>=st:
            p=eo((tg-st)/0.4); x=POSX[prev]*(1-p)+POSX[pos]*p if not any(abs(st-T0[k])<0.02 for k in range(len(T0))) or st<0.01 else POSX[pos]
            prev=pos
    return x

HITS=[0.0,G(0,1.06),G(0,4.04),G(1,0.90),G(1,6.24),G(2,0.74),G(3,1.14),G(3,4.50)]
def zoom_at(tg):
    z=1+0.010*math.sin(tg*1.3)
    for h in HITS:
        d=tg-h
        if 0<=d<1.2: z+=0.045*math.exp(-3.2*d)*(1-math.exp(-40*d))
    return z
# background: soft brand mesh + dot grid + grain
_dots=Image.new("RGBA",(W,H),(0,0,0,0)); _dd=ImageDraw.Draw(_dots)
for yy in range(30,H,54):
    for xx in range(27,W,54): _dd.ellipse((xx-2,yy-2,xx+2,yy+2),fill=(14,28,56,22))
_rng=np.random.default_rng(3); GRAIN=[(_rng.standard_normal((H//2,W//2))*3.2).astype(np.float32) for _ in range(4)]
def bg_at(tg):
    w,h=135,240; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    img=np.ones((h,w,3),np.float32)*np.array(BG,np.float32)
    for (cx,cy,r,col,ph) in [(0.15,0.25,0.55,BLUE2,0.0),(0.9,0.55,0.6,MAG,2.0),(0.3,0.9,0.5,BLUE,4.0)]:
        x0=(cx+0.06*math.sin(tg*0.5+ph))*w; y0=(cy+0.05*math.cos(tg*0.4+ph))*h
        g=np.exp(-((xx-x0)**2+(yy-y0)**2)/(2*(r*w)**2))[...,None]*0.085
        img=img*(1-g)+np.array(col,np.float32)*g
    im=Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
    a=np.asarray(im).astype(np.float32); gr=GRAIN[int(tg*12)%4]
    a+=np.repeat(np.repeat(gr,2,0),2,1)[...,None]
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert("RGBA"); im.alpha_composite(_dots); return im
CSCALE=dict(raw=1.07,toggle=1.3,photos=1.06,term=1.0,pract=1.27,proj=1.2,path=1.36,free=1.4,days=1.3)
def frames(si):
    c,a,b=SEG[si]; n=int(round((b-a)*FPS)); k0=int(round(a*FPS))
    p=subprocess.Popen(["ffmpeg","-v","error","-i",f"raw/{c}.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    k=0
    while True:
        bb=p.stdout.read(W*H*3)
        if len(bb)<W*H*3: break
        if k>=k0 and k<k0+n:
            m=Image.open(f"m{c}/{k:04d}.png")
            yield Image.frombytes("RGB",(W,H),bb),m
        k+=1
    p.wait()

ONLY=[float(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 and sys.argv[1]!="all" else None
OUT="r24.mp4"; ENDL=1.75
enc=None
if ONLY is None:
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","10","-preset","medium","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
fi=0
for si in range(len(SEG)):
    n=int(round((SEG[si][2]-SEG[si][1])*FPS))
    for j,(src,m) in enumerate(frames(si)):
        tg=T0[si]+j/FPS
        if ONLY is not None and not any(abs(tg-o)<0.5/FPS for o in ONLY): fi+=1; continue
        fr=bg_at(tg)
        # cards
        ci=max(i for i,c in enumerate(CD) if c[0]<=tg+1e-6) if tg>=CD[0][0] else 0
        st,name,pos=CD[ci]; tl=tg-st
        nxt=CD[ci+1][0] if ci+1<len(CD) else 1e9; ex=min(1,(nxt-tg)/0.16)
        ks=CSCALE.get(name,1.0)
        for (im,x,y,d0) in CARDS[name](tl,tg):
            p=(tl-d0)/0.32
            if p<=0: continue
            if ks!=1.0:
                im=im.resize((int(im.width*ks),int(im.height*ks)),Image.LANCZOS); y=580+int((y-580)*ks) if y>=560 else y; x=40+int((x-40)*ks)
            if ex<1:
                a_=im.getchannel("A").point(lambda v,e=ex:int(v*e)); im=im.copy(); im.putalpha(a_); y=y-int(24*(1-ex))
            if name!="rec" and p>=0.5:
                a=im.getchannel("A"); sm=a.resize((max(1,a.width//4)+20,max(1,a.height//4)+20)) if False else None
                q=Image.new("L",(a.width//4+20,a.height//4+20),0); q.paste(a.resize((max(1,a.width//4),max(1,a.height//4))).point(lambda v:v*55//255),(10,12))
                q=q.filter(ImageFilter.GaussianBlur(5)).resize((q.width*4,q.height*4),Image.BILINEAR)
                fr.alpha_composite(Image.merge("RGBA",[Image.new("L",q.size,0)]*3+[q]),(x-40,y-40))
            paste_anim(fr,im,x,y,p,anchor="tl")
        # person
        px=pos_at(tg); z=zoom_at(tg); sw,shh=int(W*SC*z),int(H*SC*z)
        pi=src.resize((sw,shh),Image.LANCZOS).convert("RGBA"); pi.putalpha(m.resize((sw,shh),Image.BILINEAR))
        cx=px+W*SC/2; fr.alpha_composite(pi,(int(cx-sw/2),int(1912-(1912-PY)*z)))
        # top logo
        lg=logo_img(64); fr.alpha_composite(lg,((W-lg.width)//2,196))
        # text
        e,idx=text_state(tg)
        if e:
            _,it,big,sub,hl,logo=e
            ts=since(1,idx,tg); paste_anim(fr,small_img(it),W//2,300,ts/0.22,dy=18,s0=1)
            if big=="Shoot nahi ki" and tg<0.6:
                p=spring(tg/0.32); bi=big_img(big,hl); half=bi.width//2
                L_=bi.crop((0,0,half,bi.height)); R_=bi.crop((half,0,bi.width,bi.height))
                fr.alpha_composite(L_,(int(W/2-half-(1-p)*700),420-bi.height//2)); fr.alpha_composite(R_,(int(W/2+(1-p)*700),420-bi.height//2))
                if 0.2<tg<0.6:
                    k=(tg-0.2)/0.4; r=int(80+520*eo(k)); ring=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ring).ellipse((W/2-r,420-r,W/2+r,420+r),outline=MAG+(int(200*(1-k)),),width=int(14*(1-k))+2); fr.alpha_composite(ring)
            elif big: paste_anim(fr,big_img(big,hl),W//2,420,since(2,idx,tg)/0.2,blur=True,dy=0)
            if logo: paste_anim(fr,logo_img(150),W//2,430,since(5,idx,tg)/0.3,dy=0,s0=0.8)
            if sub: paste_anim(fr,small_img(sub,50,GREY),W//2,524 if (big or logo) else 380,since(3,idx,tg)/0.22,dy=14,s0=1)
        out=fr.convert("RGB")
        if ONLY is not None: out.save(f"prev_{tg:05.2f}.png")
        else: enc.stdin.write(out.tobytes())
        fi+=1
def end_frame(k):
    t=k/FPS; fr=bg_at(DUR+min(t,0.9))
    tt=min(t,0.9)
    lg=logo_img(200); p=spring(tt/0.5); w=max(1,int(lg.width*(0.8+0.2*p))); h=max(1,int(lg.height*(0.8+0.2*p)))
    l2=lg.resize((w,h),Image.LANCZOS); wipe=int(w*min(1,tt/0.45)); mk=Image.new("L",(w,h),0); mk.paste(255,(0,0,wipe,h))
    l2.putalpha(Image.fromarray(np.minimum(np.asarray(l2.getchannel("A")),np.asarray(mk)))); fr.alpha_composite(l2,((W-w)//2,820-h//2))
    paste_anim(fr,small_img("AI Skills · Practical · Free Demo",54,GREY),W//2,1010,(tt-0.3)/0.3,dy=14,s0=1)
    paste_anim(fr,chip("Comment DEMO",BLK(64),(255,255,255),(MAG,PURP),(40,18)),W//2,1140,(tt-0.45)/0.3,dy=0,s0=0.7)
    return fr.convert("RGB")
if ONLY is None:
    for k in range(int(ENDL*FPS)): enc.stdin.write(end_frame(k).tobytes())
else:
    for o in ONLY:
        if o>=DUR: end_frame(int((o-DUR)*FPS)).save(f"prev_{o:05.2f}.png")
if enc: enc.stdin.close(); enc.wait()
print("done",DUR,NF,fi,[round(x,2) for x in T0])
