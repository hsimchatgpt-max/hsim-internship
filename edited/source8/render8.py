import numpy as np, subprocess, math, sys, json, re, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = glob.glob("/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/a776ce29*")[0]
W, H, FPS = 1080, 1920, 30
DUR = 43.3
A = "../assets/"
FD = "/usr/share/fonts/opentype/inter/"
def FI(w, s): return ImageFont.truetype(FD + {"black": "InterDisplay-Black.otf", "bold": "InterDisplay-Bold.otf", "semi": "InterDisplay-SemiBold.otf",
                                               "med": "InterDisplay-Medium.otf", "xb": "InterDisplay-ExtraBold.otf"}[w], s)
def FT(n, s): return ImageFont.truetype(A + n, s)
NAVY = (28, 36, 84); NAVY2 = (14, 18, 46); GOLD = (246, 186, 24); GOLD2 = (255, 214, 90); CREAM = (250, 244, 232); INK = (40, 40, 52)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def einout(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)
SS = 3
def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new("RGBA", (w * SS, h * SS)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], r * SS, fill=fill, outline=outline, width=ow * SS); return im.resize((w, h), Image.LANCZOS)
def grad(w, h, c1, c2, horiz=False):
    g = np.linspace(0, 1, w if horiz else h); arr = np.zeros((h, w, 4), np.uint8)
    for i in range(3):
        v = (c1[i] * (1 - g) + c2[i] * g).astype(np.uint8); arr[..., i] = v[None, :] if horiz else v[:, None]
    arr[..., 3] = 255; return Image.fromarray(arr, "RGBA")
def grad_rrect(w, h, r, c1, c2, horiz=False):
    im = grad(w, h, c1, c2, horiz); im.putalpha(rrect(w, h, r, (255, 255, 255, 255)).split()[3]); return im
def shadow(im, blur=22, off=(0, 14), alpha=90, pad=60):
    a = im.split()[3]; sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    m = Image.new("L", sh.size, 0); m.paste(a, (pad + off[0], pad + off[1])); m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh.putalpha(m); sh.alpha_composite(im, (pad, pad)); return sh
def text_img(txt, font, fill, stroke=0, sfill=(0, 0, 0)):
    bb = font.getbbox(txt, stroke_width=stroke); pad = 18
    im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def glow(im, col, r=14, k=2):
    g = Image.new("RGBA", im.size, col + (0,)); g.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, v * k)))
    out = Image.new("RGBA", im.size); out.alpha_composite(g); out.alpha_composite(im); return out
def set_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a))); return im
def paste_c(base, im, cx, cy, scale=1., alpha=1., rot=0., blur=0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if blur > 0.4: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = set_alpha(im, alpha); x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if x >= W or y >= H or x + im.width <= 0 or y + im.height <= 0: return
    base.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def popv(t, st, d=0.35):
    p = prog(t, st, d); return 0.6 + 0.4 * eback(p), min(1, p * 3)

# ---------------- paper background (reference-style B-roll set) ----------------
def paper_bg():
    rng = np.random.default_rng(3)
    Y, X = np.mgrid[0:H + 200, 0:W + 200].astype(np.float32)
    base = np.array([244, 230, 206], np.float32)
    n = rng.normal(0, 1, (H + 200, W + 200)).astype(np.float32)
    nimg = Image.fromarray(np.clip(n * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    n = (np.asarray(nimg).astype(np.float32) - 128) / 40
    # window light: diagonal soft bright bands with mullions
    u = (X * 0.8 + Y * 0.6) / 1.0
    band = ((u % 520) < 380).astype(np.float32)
    v = (X * -0.6 + Y * 0.8)
    band *= ((v % 640) < 560)
    bimg = Image.fromarray((band * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))
    band = np.asarray(bimg).astype(np.float32) / 255
    vign = 1 - 0.25 * (((X - (W + 200) / 2) / W) ** 2 + ((Y - (H + 200) / 2) / H) ** 2) * 2
    img = base[None, None, :] * (0.86 + 0.16 * band[..., None]) * vign[..., None] + n[..., None] * 3
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    # leaf shadows
    lf = Image.new("L", im.size, 0); d = ImageDraw.Draw(lf)
    for k in range(16):
        cx, cy = rng.uniform(780, 1300), rng.uniform(-50, 600); a = rng.uniform(0, 6.28); L = rng.uniform(90, 170)
        pts = [(cx + math.cos(a + s) * L * f, cy + math.sin(a + s) * L * f) for s, f in [(0, 1), (0.35, 0.45), (math.pi, 0.15), (-0.35, 0.45)]]
        d.polygon(pts, fill=150)
    lf = lf.filter(ImageFilter.GaussianBlur(14))
    dark = Image.new("RGBA", im.size, (120, 100, 70, 0)); dark.putalpha(lf.point(lambda v: v * 70 // 255)); im.alpha_composite(dark)
    return im
PAPER = paper_bg()
def paper_at(t):
    ox = int(100 + 40 * math.sin(t * 0.3)); oy = int(100 + 30 * math.cos(t * 0.23))
    return PAPER.crop((ox, oy, ox + W, oy + H)).copy()

# ---------------- words / captions ----------------
WORDS = json.load(open("words.json"))
KEYS = {"successful", "story", "hear.", "businessmen,", "entrepreneurs,", "founders,", "CEOs", "leaders!", "podcast", "guest.", "journey,", "struggles,",
        "achievements", "vision", "reality.", "business,", "brand", "inspire", "generation", "success", "inspiration.", "Legacy.", "Chandigarh", "Talks.", "session.", "story."}
groups = []; cur = []
for i, (s, e, wd) in enumerate(WORDS):
    cur.append(i)
    if wd[-1] in ",.!" or len(cur) >= 3 or (i + 1 < len(WORDS) and WORDS[i + 1][0] - e > 0.25):
        groups.append(cur); cur = []
if cur: groups.append(cur)
CF = FI("bold", 60); KF = FT("Anton.ttf", 112)
def word_img(wd, key):
    if key:
        t = text_img(wd.upper(), KF, GOLD2 + (255,)); return glow(t, (255, 190, 20), 16, 2)
    t = text_img(wd, CF, (255, 255, 255, 255)); return t
CAPS = []
for g in groups:
    ims = [word_img(WORDS[i][2], WORDS[i][2] in KEYS) for i in g]
    CAPS.append((WORDS[g[0]][0], WORDS[g[-1]][1], g, ims))
NOCAP = [(34.9, 37.6), (38.4, DUR)]
def draw_caps(base, t, cy=1560):
    for k, (s, e, g, ims) in enumerate(CAPS):
        nxt = CAPS[k + 1][0] if k + 1 < len(CAPS) else DUR
        if not (s - 0.05 <= t < max(e + 0.25, min(nxt, e + 0.6))) or t >= nxt: continue
        if any(a <= t < b for a, b in NOCAP): return
        gap = -18; tw = sum(im.width for im in ims) + gap * (len(ims) - 1)
        if tw > 1040:  # two lines
            pass
        x = (W - tw) / 2; hmax = max(im.height for im in ims)
        for i, im in zip(g, ims):
            ws = WORDS[i][0]
            p = prog(t, ws - 0.04, 0.2)
            if p > 0:
                sc = 0.75 + 0.25 * eback(p); al = min(1, p * 3)
                sh = shadow(im, 10, (0, 5), 150, 24)
                paste_c(base, sh, x + im.width / 2, cy + (hmax - im.height) / 2 - (14 if im.height < hmax else 0), sc, al)
            x += im.width + gap
        return

# ---------------- assets ----------------
LOGO = Image.open("logo_crop.png").convert("RGBA")
def logo_card(w=430):
    lg = LOGO.resize((w - 40, int((w - 40) * LOGO.height / LOGO.width)), Image.LANCZOS)
    b = rrect(w, lg.height + 40, 36, (250, 247, 240, 255)); m = rrect(lg.width, lg.height, 26, (255, 255, 255, 255)).split()[3]
    lg.putalpha(m); b.alpha_composite(lg, (20, 20)); return shadow(b, 22, (0, 12), 120, 50)
LOGOCARD = logo_card()
AV = Image.open("avatar.png").convert("RGBA").resize((220, 220), Image.LANCZOS)
m = Image.new("L", (660, 660), 0); ImageDraw.Draw(m).ellipse([0, 0, 659, 659], fill=255); AV.putalpha(m.resize((220, 220), Image.LANCZOS))

def hand(s=120):
    k = s * 3; im = Image.new("RGBA", (k, k)); d = ImageDraw.Draw(im); w = (255, 255, 255, 255); o = (30, 30, 40, 255)
    pts = [(.40, .05), (.52, .05), (.52, .42), (.62, .38), (.72, .42), (.80, .46), (.88, .52), (.88, .80), (.78, .98), (.42, .98), (.24, .74), (.14, .56), (.22, .50), (.40, .62)]
    P = [(x * k, y * k) for x, y in pts]; d.polygon(P, fill=w, outline=o); d.line(P + [P[0]], fill=o, width=int(k * .03))
    return shadow(im.resize((s, s), Image.LANCZOS), 8, (4, 6), 120, 20)
HAND = hand()

def icon(kind, s=70, col=(255, 255, 255)):
    k = s * 3; im = Image.new("RGBA", (k, k)); d = ImageDraw.Draw(im); c = col + (255,); lw = int(k * .08)
    if kind == "brief":
        d.rounded_rectangle([.1 * k, .32 * k, .9 * k, .86 * k], int(.08 * k), fill=c); d.rounded_rectangle([.34 * k, .14 * k, .66 * k, .36 * k], int(.06 * k), outline=c, width=lw)
    elif kind == "rocket":
        d.ellipse([.35 * k, .08 * k, .65 * k, .75 * k], fill=c); d.polygon([(.35 * k, .5 * k), (.18 * k, .78 * k), (.38 * k, .7 * k)], fill=c); d.polygon([(.65 * k, .5 * k), (.82 * k, .78 * k), (.62 * k, .7 * k)], fill=c)
        d.polygon([(.42 * k, .78 * k), (.58 * k, .78 * k), (.5 * k, .96 * k)], fill=(255, 150, 40, 255))
    elif kind == "bulb":
        d.ellipse([.22 * k, .08 * k, .78 * k, .62 * k], fill=c); d.rectangle([.36 * k, .58 * k, .64 * k, .8 * k], fill=c); d.rectangle([.4 * k, .82 * k, .6 * k, .9 * k], fill=c)
    elif kind == "crown":
        d.polygon([(.1 * k, .78 * k), (.1 * k, .3 * k), (.32 * k, .52 * k), (.5 * k, .2 * k), (.68 * k, .52 * k), (.9 * k, .3 * k), (.9 * k, .78 * k)], fill=c)
    elif kind == "chart":
        for j, hh in enumerate([.35, .55, .8]): d.rectangle([(.12 + j * .28) * k, (.9 - hh) * k, (.32 + j * .28) * k, .9 * k], fill=c)
    elif kind == "mic":
        d.rounded_rectangle([.34 * k, .06 * k, .66 * k, .6 * k], int(.16 * k), fill=c); d.arc([.2 * k, .3 * k, .8 * k, .76 * k], 0, 180, fill=c, width=lw)
        d.line([.5 * k, .76 * k, .5 * k, .92 * k], fill=c, width=lw); d.line([.32 * k, .93 * k, .68 * k, .93 * k], fill=c, width=lw)
    elif kind == "check":
        d.line([(.2 * k, .52 * k), (.42 * k, .74 * k), (.82 * k, .28 * k)], fill=c, width=int(k * .13), joint="curve")
    elif kind == "at":
        f = FI("black", int(k * .8)); bb = f.getbbox("@"); d.text(((k - bb[2] - bb[0]) / 2, (k - bb[3] - bb[1]) / 2), "@", font=f, fill=c)
    elif kind == "trophy":
        d.pieslice([.2 * k, -.1 * k, .8 * k, .62 * k], 0, 180, fill=c); d.rectangle([.2 * k, .05 * k, .8 * k, .27 * k], fill=c)
        d.arc([.04 * k, .08 * k, .34 * k, .44 * k], 90, 270, fill=c, width=lw); d.arc([.66 * k, .08 * k, .96 * k, .44 * k], 270, 90, fill=c, width=lw)
        d.rectangle([.44 * k, .6 * k, .56 * k, .78 * k], fill=c); d.rounded_rectangle([.28 * k, .78 * k, .72 * k, .92 * k], int(.03 * k), fill=c)
    return im.resize((s, s), Image.LANCZOS)

# ---- B1 storyboard paper ----
def storyboard():
    w, h = 600, 700; pp = rrect(w, h, 10, (252, 250, 245, 255)); d = ImageDraw.Draw(pp); g = (90, 90, 100, 255)
    d.rounded_rectangle([60, 110, 360, 300], 10, outline=g, width=5); d.polygon([(185, 165), (185, 245), (250, 205)], outline=g, fill=None); d.line([(185, 165), (185, 245), (250, 205), (185, 165)], fill=g, width=5)
    for j in range(4): d.line([390, 130 + j * 45, 540 - (j % 2) * 40, 130 + j * 45], fill=g, width=5)
    for j in range(3):
        x = 60 + j * 165; d.rectangle([x, 360, x + 140, 470], outline=g, width=5); d.line([x, 360, x + 140, 470], fill=g, width=4); d.line([x + 140, 360, x, 470], fill=g, width=4)
    t = text_img("Every business", FT("Caveat.ttf", 72), NAVY + (255,)); pp.alpha_composite(t, (60, 500))
    t2 = text_img("has a story...", FT("Caveat.ttf", 72), NAVY + (255,)); pp.alpha_composite(t2, (150, 575))
    return pp
SB = storyboard()
def clip_img():
    im = Image.new("RGBA", (180, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 70, 160, 140], 10, fill=(25, 25, 30, 255)); d.arc([45, 5, 85, 95], 180, 0, fill=(60, 60, 66, 255), width=8); d.arc([95, 5, 135, 95], 180, 0, fill=(60, 60, 66, 255), width=8)
    return im
CLIP = clip_img()
def B1(base, t, t0):
    a = t - t0; p = eout(prog(a, 0, 0.45))
    pp = SB.copy()
    # sketch draw-on reveal (mask from left to right & top to bottom)
    r = prog(a, 0.1, 0.7); mk = Image.new("L", pp.size, 0); ImageDraw.Draw(mk).rectangle([0, 0, pp.width, int(pp.height * (0.12 + 0.88 * r))], fill=255)
    blank = rrect(pp.width, pp.height, 10, (252, 250, 245, 255)); blank.paste(pp, (0, 0), mk); pp = blank
    pp.alpha_composite(CLIP, ((pp.width - 180) // 2, 0))
    paste_c(base, shadow(pp, 30, (10, 26), 110, 70), 540, 900 - (1 - p) * 900, 1.0, 1, -4 + 2 * (1 - p))

# ---- B2 role chips ----
ROLES = [("BUSINESSMEN", "brief", 6.3), ("ENTREPRENEURS", "rocket", 7.13), ("STARTUP FOUNDERS", "bulb", 8.19), ("CEOs", "crown", 9.15), ("INDUSTRY LEADERS", "chart", 9.44)]
def chip(txt, ic, i):
    t = text_img(txt, FT("Anton.ttf", 64), (255, 255, 255, 255)); w = t.width + 150; h = 118
    b = grad_rrect(w, h, 59, NAVY, (48, 62, 140), True); circ = Image.new("RGBA", (92, 92)); ImageDraw.Draw(circ).ellipse([0, 0, 91, 91], fill=GOLD + (255,))
    circ.alpha_composite(icon(ic, 56, NAVY), (18, 18)); b.alpha_composite(circ, (13, 13)); b.alpha_composite(t, (118, (h - t.height) // 2))
    return shadow(b, 18, (0, 12), 110, 40)
CHIPS = [chip(r, ic, i) for i, (r, ic, _) in enumerate(ROLES)]
CALL = text_img("CALLING ALL", FT("Anton.ttf", 130), NAVY + (255,))
def B2(base, t, t0):
    s, al = popv(t, t0, 0.35); paste_c(base, CALL, 540, 470, s, al)
    for i, (r, ic, ts) in enumerate(ROLES):
        p = prog(t, ts - 0.05, 0.35)
        if p <= 0: continue
        x = 540 + (-60 if i % 2 == 0 else 60); y = 690 + i * 165
        paste_c(base, CHIPS[i], x + (1 - eout(p)) * (600 if i % 2 else -600), y, 0.9 + 0.1 * eback(p), min(1, p * 3), (i % 2 * 2 - 1) * 1.5)

# ---- B3 invite card ----
def invite():
    w, h = 760, 960; c = grad_rrect(w, h, 46, (36, 46, 108), NAVY2); d = ImageDraw.Draw(c)
    c.alpha_composite(rrect(w - 36, h - 36, 34, (0, 0, 0, 0), GOLD + (255,), 4), (18, 18))
    t = text_img("Y O U ' R E   I N V I T E D", FI("bold", 40), GOLD2 + (255,)); c.alpha_composite(t, ((w - t.width) // 2, 70))
    circ = Image.new("RGBA", (250, 250)); ImageDraw.Draw(circ).ellipse([0, 0, 249, 249], fill=GOLD + (255,)); circ.alpha_composite(icon("mic", 170, NAVY), (40, 40))
    circ = glow(circ, (255, 200, 60), 24, 1); c.alpha_composite(circ, ((w - 250) // 2, 170))
    t = text_img("SPECIAL", FT("Anton.ttf", 120), (255, 255, 255, 255)); c.alpha_composite(t, ((w - t.width) // 2, 450))
    t = text_img("PODCAST GUEST", FT("Anton.ttf", 120), GOLD2 + (255,)); c.alpha_composite(t, ((w - t.width) // 2, 590))
    lg = LOGO.resize((230, int(230 * LOGO.height / LOGO.width)), Image.LANCZOS); mm = rrect(lg.width, lg.height, 20, (255, 255, 255, 255)).split()[3]; lg.putalpha(mm)
    c.alpha_composite(lg, ((w - lg.width) // 2, h - lg.height - 50))
    return shadow(c, 34, (0, 26), 130, 80)
INV = invite()
rs = np.random.default_rng(11); SPK = [(rs.uniform(80, 1000), rs.uniform(300, 1600), rs.uniform(0, 6), rs.uniform(10, 24)) for _ in range(26)]
def sparkles(base, t, a, col=GOLD2):
    d = ImageDraw.Draw(base)
    for x, y, ph, s in SPK:
        v = 0.5 + 0.5 * math.sin(t * 5 + ph)
        if v < 0.3: continue
        r = s * v * a
        d.polygon([(x, y - r), (x + r * .25, y - r * .25), (x + r, y), (x + r * .25, y + r * .25), (x, y + r), (x - r * .25, y + r * .25), (x - r, y), (x - r * .25, y - r * .25)], fill=col + (int(220 * a),))
def B3(base, t, t0):
    p = prog(t, t0, 0.5); paste_c(base, INV, 540, 960 + (1 - eout(p)) * 500, 0.85 + 0.15 * eback(p), min(1, p * 3), 8 * (1 - eout(p)))
    sparkles(base, t, clamp((t - t0 - 0.3) * 3))

# ---- B4 roadmap ----
def bez(p0, p1, p2, p3, n=120):
    return [((1 - s) ** 3 * p0[0] + 3 * (1 - s) ** 2 * s * p1[0] + 3 * (1 - s) * s * s * p2[0] + s ** 3 * p3[0],
             (1 - s) ** 3 * p0[1] + 3 * (1 - s) ** 2 * s * p1[1] + 3 * (1 - s) * s * s * p2[1] + s ** 3 * p3[1]) for s in np.linspace(0, 1, n)]
PATH = bez((300, 1650), (1150, 1350), (-100, 950), (560, 560))
NODES = [(0.14, "JOURNEY", 14.77), (0.5, "STRUGGLES", 15.41), (0.86, "ACHIEVEMENTS", 16.25)]
NL = [shadow(text_img(n, FT("Anton.ttf", 74), NAVY + (255,)), 8, (0, 4), 60, 20) for _, n, _ in NODES]
TROPHY = icon("trophy", 220, GOLD)
def B4(base, t, t0):
    p = prog(t, t0, 2.0); n = int(len(PATH) * (0.1 + 0.9 * einout(p)))
    d = ImageDraw.Draw(base)
    pts = PATH[:max(2, n)]
    d.line([(x + 6, y + 10) for x, y in pts], fill=(120, 100, 70, 70), width=30, joint="curve")
    d.line(pts, fill=NAVY + (255,), width=26, joint="curve")
    for j in range(0, len(pts) - 1, 8): d.line([pts[j], pts[min(j + 3, len(pts) - 1)]], fill=GOLD + (255,), width=6)
    for k, (fr, name, ts) in enumerate(NODES):
        q = prog(t, ts - 0.05, 0.35)
        if q <= 0: continue
        x, y = PATH[int(fr * (len(PATH) - 1))]; r = 36 * eback(q)
        d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=(255, 255, 255, 255)); d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (255,))
        lx = x + (230 if x < 540 else -230)
        paste_c(base, NL[k], lx, y, 0.7 + 0.3 * eback(q), min(1, q * 3))
    q = prog(t, 16.35, 0.45)
    if q > 0: paste_c(base, glow(TROPHY, (255, 200, 60), 30, 1), 560, 400, 0.5 + 0.5 * eback(q), min(1, q * 3)); sparkles(base, t, q * 0.7)

# ---- B5 bulb ----
def bulb(on):
    k = 3; s = 520; im = Image.new("RGBA", (s * k, int(s * 1.5) * k)); d = ImageDraw.Draw(im)
    cx = s * k / 2; R = s * k * 0.36
    gl = (255, 226, 120, 255) if on else (225, 225, 220, 235)
    d.ellipse([cx - R, 40 * k, cx + R, 40 * k + 2 * R], fill=gl)
    d.polygon([(cx - R * .55, 40 * k + 1.75 * R), (cx + R * .55, 40 * k + 1.75 * R), (cx + R * .38, 40 * k + 2.35 * R), (cx - R * .38, 40 * k + 2.35 * R)], fill=gl)
    if on: d.ellipse([cx - R * .35, 40 * k + R * .45, cx - R * .05, 40 * k + R * .9], fill=(255, 250, 230, 255))
    fil = (200, 110, 20, 255) if on else (120, 120, 120, 255)
    d.line([(cx - R * .25, 40 * k + 2.3 * R), (cx - R * .2, 40 * k + 1.1 * R), (cx, 40 * k + 1.3 * R), (cx + R * .2, 40 * k + 1.1 * R), (cx + R * .25, 40 * k + 2.3 * R)], fill=fil, width=4 * k)
    by = 40 * k + 2.35 * R
    for j in range(4):
        d.rounded_rectangle([cx - R * .4, by + j * 22 * k, cx + R * .4, by + j * 22 * k + 18 * k], 8 * k, fill=(150, 150, 160, 255) if j % 2 == 0 else (110, 110, 120, 255))
    d.ellipse([cx - R * .16, by + 84 * k, cx + R * .16, by + 108 * k], fill=(60, 60, 66, 255))
    return im.resize((s, int(s * 1.5)), Image.LANCZOS)
BOFF, BON = bulb(False), bulb(True)
BON_G = glow(BON, (255, 200, 60), 50, 2)
DR = text_img("DREAMS", FT("Anton.ttf", 120), NAVY + (255,)); RE = glow(text_img("REALITY", FT("Anton.ttf", 120), GOLD + (255,)), (255, 200, 60), 12, 1)
ARR = text_img("→", FI("black", 110), NAVY + (255,))
def B5(base, t, t0):
    p = prog(t, t0, 0.4); on = prog(t, 19.45, 0.12)
    cy = 820 + (1 - eout(p)) * -900
    if on > 0:
        rays = Image.new("RGBA", (1000, 1000)); d = ImageDraw.Draw(rays)
        for j in range(16):
            a = j * math.pi / 8 + t * 0.4; d.polygon([(500, 500), (500 + 520 * math.cos(a - 0.06), 500 + 520 * math.sin(a - 0.06)), (500 + 520 * math.cos(a + 0.06), 500 + 520 * math.sin(a + 0.06))], fill=(255, 220, 120, 90))
        rays = rays.filter(ImageFilter.GaussianBlur(14)); paste_c(base, rays, 540, cy - 120, 1, on)
    paste_c(base, shadow(BOFF, 30, (16, 30), 90, 60), 540, cy, 1, 1 - on * 0.999 if on < 1 else 0)
    if on > 0: paste_c(base, BON_G, 540, cy, 1, on)
    q = prog(t, 19.5, 0.35)
    if q > 0:
        paste_c(base, DR, 300, 1420, 0.7 + 0.3 * eback(q), min(1, q * 3)); paste_c(base, ARR, 545, 1420, 1, min(1, q * 3))
    q = prog(t, 19.95, 0.35)
    if q > 0: paste_c(base, RE, 790, 1420, 0.7 + 0.3 * eback(q), min(1, q * 3))

# ---- B6 personal brand profile card ----
def profile_base():
    w, h = 820, 760; c = rrect(w, h, 44, (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    c.alpha_composite(grad_rrect(w, 190, 44, NAVY, (60, 80, 170), True), (0, 0)); d.rectangle([0, 150, w, 190], fill=(255, 255, 255, 255))
    ring = Image.new("RGBA", (244, 244)); ImageDraw.Draw(ring).ellipse([0, 0, 243, 243], fill=GOLD + (255,)); ring.alpha_composite(AV, (12, 12)); c.alpha_composite(ring, (50, 60))
    t = text_img("Founder & CEO", FI("black", 52), INK + (255,)); c.alpha_composite(t, (310, 200))
    vb = Image.new("RGBA", (44, 44)); ImageDraw.Draw(vb).ellipse([0, 0, 43, 43], fill=(30, 136, 229, 255)); vb.alpha_composite(icon("check", 34), (5, 5)); c.alpha_composite(vb, (310 + t.width - 22, 216))
    t = text_img("Building a personal brand", FI("med", 34), (110, 110, 125, 255)); c.alpha_composite(t, (310, 268))
    return c
PROF = profile_base()
FOLF = FI("black", 66); LBF = FI("semi", 30)
def B6(base, t, t0):
    p = prog(t, t0, 0.45); c = PROF.copy(); d = ImageDraw.Draw(c)
    q = einout(prog(t, t0 + 0.3, 1.6)); n = 1200 + (98600 - 1200) * q
    txt = f"{n / 1000:.1f}K"; d.text((60, 360), txt, font=FOLF, fill=NAVY); d.text((60, 445), "Followers", font=LBF, fill=(120, 120, 135))
    d.text((330, 360), f"{int(12 + 340 * q)}", font=FOLF, fill=NAVY); d.text((330, 445), "Podcasts", font=LBF, fill=(120, 120, 135))
    d.text((570, 360), f"{int(5 + 95 * q)}%", font=FOLF, fill=(30, 160, 80)); d.text((570, 445), "Reach", font=LBF, fill=(120, 120, 135))
    pts = [(60 + i * 70, 690 - (40 + 150 * (i / 10) ** 1.6 + 18 * math.sin(i * 1.7))) for i in range(11)]
    k = min(len(pts), max(2, int(len(pts) * q) + 1)); d.line(pts[:k], fill=GOLD, width=10, joint="curve"); x, y = pts[k - 1]; d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=NAVY)
    paste_c(base, shadow(c, 34, (0, 24), 110, 70), 540, 900 + (1 - eout(p)) * 700, 0.85 + 0.15 * eback(p), min(1, p * 3))
    b = prog(t, 23.55, 0.35)
    if b > 0:
        bd = grad_rrect(520, 110, 55, (233, 160, 20), GOLD, True); tt = text_img("PERSONAL BRAND", FT("Anton.ttf", 62), NAVY + (255,)); bd.alpha_composite(tt, ((520 - tt.width) // 2, (110 - tt.height) // 2))
        paste_c(base, shadow(bd, 16, (0, 10), 110, 30), 540, 420, 0.6 + 0.4 * eback(b), min(1, b * 3), -3)

# ---- B7 kinetic legacy ----
NAVYBG = None
def navy_bg():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((X - 540) / W) ** 2 + ((Y - 900) / H) ** 2)
    k = np.clip(d / 0.7, 0, 1)[..., None]; c0 = np.array([40, 52, 120]); c1 = np.array([8, 10, 30])
    return Image.fromarray((c0 * (1 - k) + c1 * k).astype(np.uint8)).convert("RGBA")
NAVYBG = navy_bg()
KL = [(35.08, "YOUR JOURNEY.", (255, 255, 255)), (35.75, "YOUR VOICE.", (255, 255, 255)), (36.62, "YOUR LEGACY.", GOLD2)]
KLI = [text_img(s, FT("Anton.ttf", 170), c + (255,)) for _, s, c in KL]; KLI[2] = glow(KLI[2], (255, 190, 30), 22, 2)
def B7(base, t, t0):
    base.alpha_composite(NAVYBG)
    for j in range(5):
        y = (j * 430 + t * 260) % 2300 - 200; ImageDraw.Draw(base).line([(0, y), (W, y - 300)], fill=(80, 100, 190, 40), width=2)
    for i, (ts, s, c) in enumerate(KL):
        p = prog(t, ts - 0.05, 0.35)
        if p <= 0: continue
        y = 720 + i * 230; paste_c(base, KLI[i], 540 + (1 - eout(p)) * (-200 if i % 2 == 0 else 200), y, 1.25 - 0.25 * eout(p), min(1, p * 3), 0, (1 - p) * 10)
    sparkles(base, t, prog(t, 36.62, 0.4))

BROLL = [(2.63, 4.13, B1), (5.85, 10.42, B2), (12.62, 14.0, B3), (14.55, 17.3, B4), (19.3, 21.0, B5), (23.0, 25.5, B6), (34.95, 37.5, B7)]

# ---- interaction stickers ----
def poll_base():
    w, h = 700, 380; c = rrect(w, h, 40, (255, 255, 255, 250)); d = ImageDraw.Draw(c)
    t = text_img("Do you have a story to tell?", FI("black", 44), INK + (255,)); c.alpha_composite(t, ((w - t.width) // 2, 30))
    return c
POLL = poll_base()
def poll(base, t, t0, t1, tap):
    p = prog(t, t0, 0.35); out = prog(t, t1 - 0.25, 0.25)
    if p <= 0 or out >= 1: return
    c = POLL.copy(); d = ImageDraw.Draw(c); q = eout(prog(t, tap, 0.6))
    for j, (lab, pc) in enumerate([("YES", 87), ("NOT YET", 13)]):
        y = 130 + j * 115; d.rounded_rectangle([40, y, 660, y + 90], 45, fill=(240, 240, 245))
        if q > 0:
            fw = 40 + int(620 * pc / 100 * q); d.rounded_rectangle([40, y, max(130, fw), y + 90], 45, fill=GOLD if j == 0 else (200, 205, 220))
            d.text((610, y + 45), f"{int(pc * q)}%", font=FI("black", 38), fill=NAVY, anchor="rm")
        d.text((80, y + 45), lab, font=FI("black", 40), fill=NAVY, anchor="lm")
    paste_c(base, shadow(c, 26, (0, 18), 110, 60), 540, 1180, (0.7 + 0.3 * eback(p)) * (1 - 0.15 * out), min(1, p * 3) * (1 - out), -2)
    hp = prog(t, tap - 0.45, 0.45)
    if 0 < hp and t < tap + 0.5:
        hx = 900 - 515 * eout(hp); hy = 1500 - 465 * eout(hp); press = 0.85 if tap - 0.02 < t < tap + 0.12 else 1
        paste_c(base, HAND, hx + 40, hy + 50, press)
        if t > tap:
            r = 30 + 260 * (t - tap); ImageDraw.Draw(base).ellipse([hx - r, hy - r, hx + r, hy + r], outline=(255, 255, 255, int(255 * clamp(1 - (t - tap) * 2.5))), width=6)
def tag_sticker():
    w, h = 760, 170; c = rrect(w, h, 85, (255, 255, 255, 250)); circ = Image.new("RGBA", (130, 130)); ImageDraw.Draw(circ).ellipse([0, 0, 129, 129], fill=GOLD + (255,))
    circ.alpha_composite(icon("at", 100, NAVY), (15, 13)); c.alpha_composite(circ, (20, 20))
    t1 = text_img("Tag a founder", FI("black", 52), INK + (255,)); t2 = text_img("who deserves to be heard", FI("semi", 36), (90, 90, 110, 255))
    c.alpha_composite(t1, (170, 18)); c.alpha_composite(t2, (172, 88)); return shadow(c, 24, (0, 14), 110, 50)
TAG = tag_sticker()
def tag(base, t, t0, t1):
    p = prog(t, t0, 0.4); out = prog(t, t1 - 0.25, 0.25)
    if p <= 0 or out >= 1: return
    wob = math.sin((t - t0) * 9) * 2.5 * clamp(1 - (t - t0) / 1.2)
    paste_c(base, TAG, 540, 1230, (0.6 + 0.4 * eback(p)) * (1 - 0.15 * out), min(1, p * 3) * (1 - out), wob)

# ---- CTA ----
def cta_btn():
    t = text_img("BOOK YOUR PODCAST SESSION", FT("Anton.ttf", 64), NAVY + (255,)); b = grad_rrect(t.width + 110, 130, 65, (255, 205, 60), (238, 160, 10), True)
    b.alpha_composite(t, ((b.width - t.width) // 2, (130 - t.height) // 2)); return shadow(b, 20, (0, 12), 140, 40)
BTN = cta_btn()
BE1 = shadow(text_img("BE THE NEXT FACE OF", FT("Anton.ttf", 84), (255, 255, 255, 255)), 10, (0, 5), 150, 24)
BE2 = shadow(glow(text_img("CHANDIGARH TALKS", FT("Anton.ttf", 120), GOLD2 + (255,)), (255, 190, 30), 16, 1), 10, (0, 5), 150, 24)
CONN = shadow(text_img("Connect with us today", FI("semi", 44), (230, 232, 245, 255)), 8, (0, 4), 150, 20)
GR = np.zeros((H, W, 4), np.uint8); yy = np.arange(H)[:, None]
GR[..., 0] = 10; GR[..., 1] = 14; GR[..., 2] = 40; GR[..., 3] = (np.clip((yy - 820) / 500, 0, 1) * 235).astype(np.uint8)
GRAD = Image.fromarray(GR, "RGBA")
def cta(base, t):
    t0 = 37.55
    if t < t0: return
    p = prog(t, t0, 0.6); base.alpha_composite(set_alpha(GRAD, p))
    q = prog(t, t0 + 0.1, 0.45); paste_c(base, LOGOCARD, 540, 1090, 0.6 + 0.4 * eback(q), min(1, q * 3))
    q = prog(t, 37.7, 0.4); paste_c(base, BE1, 540, 1340, 0.7 + 0.3 * eback(q), min(1, q * 3))
    q = prog(t, 38.7, 0.4); paste_c(base, BE2, 540, 1460, 0.7 + 0.3 * eback(q), min(1, q * 3))
    q = prog(t, 39.6, 0.4); tap = 41.45; pul = 1 + 0.03 * math.sin(t * 7) if t < tap else (0.92 if t < tap + 0.12 else 1.0)
    paste_c(base, BTN, 540, 1640, (0.7 + 0.3 * eback(q)) * pul, min(1, q * 3))
    q = prog(t, 40.0, 0.4); paste_c(base, CONN, 540, 1780, 1, min(1, q * 3))
    hp = prog(t, tap - 0.5, 0.5)
    if hp > 0:
        hx = 960 - 300 * eout(hp); hy = 1900 - 230 * eout(hp); paste_c(base, HAND, hx + 40, hy + 50, 0.88 if tap - 0.02 < t < tap + 0.14 else 1)
        if t > tap:
            r = 30 + 300 * (t - tap); ImageDraw.Draw(base).ellipse([hx - r, hy - r, hx + r, hy + r], outline=(255, 255, 255, int(255 * clamp(1 - (t - tap) * 2))), width=6)

# ---------------- video treatment ----------------
SHOTS = [(0, 3.0, "w"), (3.0, 5.767, "c"), (5.767, 17.167, "w"), (17.167, 21.233, "c"), (21.233, 30.367, "w"), (30.367, 31.833, "c"), (31.833, 34.267, "w"),
         (34.267, 35.267, "c"), (35.267, 37.233, "c"), (37.233, 39.733, "c"), (39.733, 43.4, "w")]
PUNCH = [(10.44, 1.08), (28.8, 1.07), (32.13, 1.06)]
def zoom_for(t):
    for s, e, k in SHOTS:
        if s <= t < e:
            z = 1.0 + 0.05 * (t - s) / max(1, e - s)
            for pt, pz in PUNCH:
                if s <= pt <= t < e: z += (pz - 1) * eout(prog(t, pt, 0.18))
            c = (560, 760) if k == "c" else (330, 1020)
            if t - s < 0.2 and s > 0: z += 0.06 * (1 - eout((t - s) / 0.2))   # cut punch
            return z, c
    return 1.0, (540, 960)
from wm import unwm
def treat(fr, t):
    fr = unwm(fr)
    z, (cx, cy) = 1.0, (540, 960)
    im = Image.fromarray(fr)
    if z > 1.001:
        w, h = W / z, H / z; x0 = min(max(0, cx - w / 2), W - w); y0 = min(max(0, cy - h / 2), H - h)
        im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    a = np.asarray(im).astype(np.float32)
    a = (a - 128) * 1.03 + 128; a[..., 0] *= 1.01; a[..., 2] *= 0.985
    l = a.mean(-1, keepdims=True); a = l + (a - l) * 1.04
    return np.clip(a, 0, 255).astype(np.uint8)

def render(fr, t, fi):
    base = Image.fromarray(treat(fr, t)).convert("RGBA")
    for s, e, fn in BROLL:
        if s - 0.01 <= t < e + 0.22:
            if fn is B7: bg = Image.new("RGBA", (W, H))
            else: bg = paper_at(t)
            fn(bg, t, s)
            pi = prog(t, s, 0.22); po = prog(t, e, 0.22)
            al = eout(pi) * (1 - po)
            sc = (1.08 - 0.08 * eout(pi)) * (1 + 0.05 * po)
            if sc != 1: bg = bg.resize((int(W * sc), int(H * sc)), Image.BILINEAR).crop(((int(W * sc) - W) // 2, (int(H * sc) - H) // 2, (int(W * sc) - W) // 2 + W, (int(H * sc) - H) // 2 + H))
            if al < 1:
                bg = bg.filter(ImageFilter.GaussianBlur((1 - al) * 12)); base = Image.blend(base, bg, al)
            else: base = bg
    poll(base, t, 4.15, 5.85, 5.05)
    tag(base, t, 28.75, 31.5)
    cta(base, t)
    draw_caps(base, t, 1580 if not any(s <= t < e for s, e, _ in BROLL) else 1720)
    arr = np.asarray(base.convert("RGB"))
    if t > DUR - 0.4: arr = (arr * clamp((DUR - t) / 0.4)).astype(np.uint8)
    return np.ascontiguousarray(arr)

def frames(a, b):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a / FPS:.4f}", "-i", SRC, "-frames:v", str(b - a), "-vf", "hqdn3d=1:1:3:3", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for i in range(b - a):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        yield a + i, np.frombuffer(buf, np.uint8).reshape(H, W, 3)
def main():
    out = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "9", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    last = None
    for fi, fr in frames(a, b):
        last = fr; p.stdin.write(render(fr, fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()
if __name__ == "__main__":
    if sys.argv[1] == "still":
        for ts in sys.argv[2].split(","):
            t = float(ts); fi = int(t * FPS)
            for _, fr in frames(fi, fi + 1): Image.fromarray(render(fr, t, fi)).save(f"s_{t:05.2f}.jpg", quality=88)
    else: main()
