import numpy as np, math, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
BPM = 132; BAR = 4 * 60 / BPM; DUR = 16 * BAR + 0.25
NF = int(DUR * FPS)
FD = "/usr/share/fonts/opentype/inter/"
def F(n, s): return ImageFont.truetype(FD + n, s)
SCRIPT = ImageFont.truetype("../assets/Caveat.ttf", 120) if os.path.exists("../assets/Caveat.ttf") else F("InterDisplay-Bold.otf", 90)
BLUE1, BLUE2, MAG = (12, 74, 160), (33, 140, 230), (214, 40, 120)
rng = np.random.default_rng(7)

# scene times (bar aligned)
B = lambda k: k * BAR
S2, S3, S4, S5, S6, S7 = B(2), B(4), B(6), B(8), B(10), B(12)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def eback(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ---------------- assets ----------------
PROF = Image.open("hsim_profile_clean.png").convert("RGBA")
DPX, DPY, DPR = 161, 372, 117
FULL = Image.open("cut_full.png").convert("RGBA")
CLOSE = Image.open("cut_close.png").convert("RGBA")
CHEV = Image.open("chevron.png").convert("RGBA")
CH_H = 1150; FULL_S = FULL.resize((int(FULL.width * CH_H / FULL.height), CH_H), Image.LANCZOS)
CHX, CHFEET = 770, 1885          # character centre x and feet y

def glow_sprite(r, col, a=1.0):
    n = r * 6; y, x = np.mgrid[0:n, 0:n] - n / 2
    d = np.sqrt(x * x + y * y)
    core = np.clip(1 - d / r, 0, 1) ** 0.8; halo = np.exp(-(d / (r * 1.6)) ** 2) * 0.55
    al = np.clip(core + halo, 0, 1) * a
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = col; im[..., 3] = (al * 255).astype(np.uint8)
    wh = np.clip(1 - d / (r * 0.45), 0, 1)
    im[..., :3] = (np.array(col)[None, None] * (1 - wh[..., None]) + 255 * wh[..., None]).astype(np.uint8)
    return Image.fromarray(im, "RGBA")
BULB_COLS = [(255, 196, 80), (60, 150, 255), (240, 60, 150), (255, 220, 120)]
BULBS = {c: glow_sprite(9, c) for c in BULB_COLS}
FLAKES = [glow_sprite(r, (255, 255, 255), 0.9) for r in (2, 3, 4, 5)]
SPARK = glow_sprite(5, (255, 235, 170))

def santa_hat(w):
    S = 4; Wd, Hd = w * S, int(w * 1.05) * S
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    base_y = Hd * 0.80
    pts = []
    for i in range(41):
        t = i / 40
        x = Wd * (0.08 + 0.84 * t); y = base_y
        pts.append((x, y))
    tip = (Wd * 0.88, Hd * 0.30)
    # cone: left edge curve to tip, right edge back down
    left = [(Wd * 0.10 + (Wd * 0.45 - Wd * 0.10) * u ** 0.8, base_y - (base_y - Hd * 0.06) * math.sin(u * math.pi / 2)) for u in np.linspace(0, 1, 30)]
    top = [(Wd * 0.45 + (tip[0] - Wd * 0.45) * u, Hd * 0.06 + (tip[1] - Hd * 0.06) * u ** 1.5) for u in np.linspace(0, 1, 20)]
    right = [(tip[0] - (tip[0] - Wd * 0.90) * u, tip[1] + (base_y - tip[1]) * u) for u in np.linspace(0, 1, 20)]
    poly = left + top + right
    red = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); ImageDraw.Draw(red).polygon(poly, fill=(200, 20, 30, 255))
    g = np.linspace(0, 1, Wd)[None, :, None]
    shade = (np.array([235, 40, 45]) * (1 - g) + np.array([140, 8, 18]) * g)
    arr = np.asarray(red).astype(np.float32); m = arr[..., 3:] / 255
    arr[..., :3] = shade * m + arr[..., :3] * (1 - m)
    im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    # fur brim
    d.rounded_rectangle((Wd * 0.02, base_y - Hd * 0.07, Wd * 0.98, base_y + Hd * 0.12), radius=int(Hd * 0.09), fill=(248, 248, 250, 255))
    for _ in range(260):
        x = rng.uniform(Wd * 0.04, Wd * 0.96); y = rng.uniform(base_y - Hd * 0.05, base_y + Hd * 0.10); r = rng.uniform(6, 16)
        c = int(rng.uniform(215, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, c + 2 if c < 253 else 255, 255))
    # pompom
    px, py, pr = tip[0], tip[1], Wd * 0.11
    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(250, 250, 252, 255))
    for _ in range(90):
        a_ = rng.uniform(0, 6.28); rr = rng.uniform(0, pr * 0.9); r = rng.uniform(5, 12); c = int(rng.uniform(210, 255))
        d.ellipse((px + rr * math.cos(a_) - r, py + rr * math.sin(a_) - r, px + rr * math.cos(a_) + r, py + rr * math.sin(a_) + r), fill=(c, c, c, 255))
    return im.resize((w, int(w * 1.05)), Image.LANCZOS)
HAT_DP = santa_hat(190)
HAT_HEAD = santa_hat(400)

def make_tree(h):
    S = 2; w = int(h * 0.62); Wd, Hd = w * S, h * S
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((Wd * 0.44, Hd * 0.86, Wd * 0.56, Hd * 0.99), fill=(92, 58, 34, 255))
    tiers = [(0.10, 0.36, 0.30), (0.25, 0.55, 0.40), (0.42, 0.73, 0.47), (0.58, 0.90, 0.50)]
    for k, (yt, yb, hw) in enumerate(tiers):
        lay = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        pts = [(Wd / 2, Hd * yt)]
        n = 7
        for i in range(n + 1):
            x = Wd / 2 - Wd * hw + 2 * Wd * hw * i / n; y = Hd * yb + (Hd * 0.025 if i % 2 else 0)
            pts.append((x, y))
        dl.polygon([pts[0]] + pts[1:], fill=(255, 255, 255, 255))
        m = np.asarray(lay)[..., 3].astype(np.float32) / 255
        gx = np.linspace(0, 1, Wd)[None, :]; gy = np.linspace(0, 1, Hd)[:, None]
        base = np.array([22, 110, 60]) * (1 - gx[..., None] * 0.6) + np.array([8, 50, 30]) * (gx[..., None] * 0.6)
        base = base * (0.85 + 0.25 * (1 - ((gy - yt) / (yb - yt)).clip(0, 1)))[..., None] if False else base
        arr = np.zeros((Hd, Wd, 4), np.float32); arr[..., :3] = base; arr[..., 3] = m * 255
        # needle texture
        noise = rng.normal(0, 14, (Hd, Wd, 1)); arr[..., :3] = np.clip(arr[..., :3] + noise, 0, 255)
        im.alpha_composite(Image.fromarray(arr.astype(np.uint8), "RGBA"))
    d = ImageDraw.Draw(im)
    orn = []
    for k, (yt, yb, hw) in enumerate(tiers):
        for i in range(3 + k):
            y = Hd * (yt + (yb - yt) * rng.uniform(0.45, 0.92)); frac = (y / Hd - yt) / (yb - yt)
            x = Wd / 2 + rng.uniform(-1, 1) * Wd * hw * frac * 0.82
            r = Wd * 0.03; c = [BLUE2, MAG, (230, 190, 70)][(i + k) % 3]
            d.ellipse((x - r, y - r, x + r, y + r), fill=c + (255,)); d.ellipse((x - r * 0.45, y - r * 0.6, x - r * 0.05, y - r * 0.2), fill=(255, 255, 255, 170))
    lights = []
    for k, (yt, yb, hw) in enumerate(tiers):
        for i in range(9 + 3 * k):
            u = i / (8 + 3 * k); y = Hd * (yt + (yb - yt) * (0.35 + 0.55 * u)); frac = (y / Hd - yt) / (yb - yt)
            x = Wd / 2 + (-1 + 2 * ((u * 1.7 + k * 0.3) % 1)) * Wd * hw * frac * 0.9
            lights.append((x / S, y / S, (i + k) % 4))
    im = im.resize((w, h), Image.LANCZOS)
    return im, lights
TREE, TREE_LIGHTS = make_tree(820)
TREEX, TREEBOT = 250, 1890

def gift_box(w, text="FREE DEMO"):
    S = 2; Wd = w * S; Hd = int(w * 1.0) * S
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = Hd * 0.30; lid = Hd * 0.12
    g = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rectangle((Wd * 0.06, top + lid, Wd * 0.94, Hd * 0.98), fill=(255, 255, 255, 255))
    m = np.asarray(g)[..., 3:] / 255.
    gx = np.linspace(0, 1, Wd)[None, :, None]
    col = np.array(BLUE2) * (1 - gx) + np.array(BLUE1) * gx
    arr = np.zeros((Hd, Wd, 4)); arr[..., :3] = col; arr[..., 3:] = m * 255
    im.alpha_composite(Image.fromarray(arr.astype(np.uint8), "RGBA")); d = ImageDraw.Draw(im)
    d.rectangle((Wd * 0.02, top, Wd * 0.98, top + lid), fill=(45, 120, 220, 255))
    d.rectangle((Wd * 0.02, top + lid - 6, Wd * 0.98, top + lid + 4), fill=(8, 50, 120, 255))
    d.rectangle((Wd * 0.45, top, Wd * 0.55, Hd * 0.98), fill=MAG + (255,))
    d.rectangle((Wd * 0.02, top + lid * 0.25, Wd * 0.98, top + lid * 0.75), fill=MAG + (255,))
    for sx in (-1, 1):
        cx = Wd * 0.5 + sx * Wd * 0.17; d.ellipse((cx - Wd * 0.17, top - Hd * 0.22, cx + Wd * 0.17, top + Hd * 0.02), outline=MAG + (255,), width=int(Wd * 0.06))
    d.ellipse((Wd * 0.43, top - Hd * 0.06, Wd * 0.57, top + Hd * 0.04), fill=(170, 20, 90, 255))
    f = F("InterDisplay-Black.otf", int(Wd * 0.13))
    words = text.split()
    yy = top + lid + Hd * 0.08
    for wd in words:
        bb = f.getbbox(wd); tw = bb[2] - bb[0]
        bgw = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); ImageDraw.Draw(bgw).text((Wd / 2 - tw / 2 - bb[0], yy - bb[1]), wd, font=f, fill=(255, 255, 255, 255))
        sh = bgw.filter(ImageFilter.GaussianBlur(6)); sh = Image.fromarray(np.concatenate([np.zeros((Hd, Wd, 3), np.uint8), (np.asarray(sh)[..., 3:] * 0.6).astype(np.uint8)], 2), "RGBA")
        im.alpha_composite(sh); im.alpha_composite(bgw); yy += (bb[3] - bb[1]) * 1.25
    return im.resize((w, int(w * 1.0)), Image.LANCZOS)
GIFT = gift_box(330); GIFT_CTA = gift_box(420)

# ---------------- helpers ----------------
def paste(cv, im, cx, cy, alpha=1., scale=1., rot=0.):
    if alpha <= 0.003: return
    if scale != 1: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def add_light(cv, im, cx, cy, a=1., scale=1.):
    """additive-ish glow paste"""
    paste(cv, im, cx, cy, a, scale)

GARLAND = []  # (x, y) bulb positions along a sagging curve
for i in range(26):
    u = i / 25; x = -20 + 1120 * u; y = 150 + 42 * math.sin(math.pi * ((u * 3) % 1)) ** 1.0
    GARLAND.append((x, y, i % 4))
def garland_y(x):
    u = (x + 20) / 1120; return 150 + 42 * math.sin(math.pi * ((u * 3) % 1))

# snow flakes
NFL = 220
FL = [dict(x=rng.uniform(0, W), y0=rng.uniform(-H, 0), v=rng.uniform(70, 170), s=int(rng.integers(0, 4)), ph=rng.uniform(0, 6.28), a=rng.uniform(4, 22)) for _ in range(NFL)]
def draw_snow(cv, T, start, amt=1.0):
    t = T - start
    if t <= 0: return
    n = int(NFL * clamp(t / 1.2) * amt)
    for f in FL[:n]:
        y = (f["y0"] + f["v"] * t) % (H + 40) - 20; x = f["x"] + f["a"] * math.sin(t * 1.3 + f["ph"])
        paste(cv, FLAKES[f["s"]], x, y, 0.9)
def snow_floor(cv, T, start):
    t = T - start
    if t <= 0: return
    hgt = 70 * eo(t / 3.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(0, H)] + [(x, H - hgt * (0.75 + 0.25 * math.sin(x / 70) + 0.1 * math.sin(x / 23))) for x in range(0, W + 20, 20)] + [(W, H)]
    d.polygon(pts, fill=(240, 246, 255, 255))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))

def sparkle_trail(cv, T, t0, t1, p0, p1, n=14, arc=-200):
    if not (t0 <= T <= t1 + 0.4): return
    for k in range(n):
        u = clamp((T - t0) / (t1 - t0)) - k * 0.035
        if u < 0 or u > 1: continue
        x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u + arc * math.sin(math.pi * u)
        a = (1 - k / n) * clamp((t1 + 0.4 - T) / 0.4)
        paste(cv, SPARK, x + rng.normal(0, 6), y + rng.normal(0, 6), a, 0.6 + 0.8 * (1 - k / n))

def ring(cv, cx, cy, r, a, col=(60, 160, 255), w=6):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (int(255 * a),), width=w)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))

BURST = [(rng.uniform(0, 6.283), rng.uniform(250, 700), [BLUE2, MAG, (120, 200, 255)][i % 3], rng.uniform(4, 9)) for i in range(60)]
def burst(cv, T, t0, cx, cy, life=0.9):
    t = T - t0
    if t < 0 or t > life: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for ang, sp, col, r in BURST:
        dist = sp * (1 - math.exp(-t * 4)) * 0.7; a = 1 - t / life
        x = cx + math.cos(ang) * dist; y = cy + math.sin(ang) * dist + 120 * t * t
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))
    cv.alpha_composite(lay); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))

def character(cv, T, scale=1., cx=None, feet=None, rot=0., alpha=1., squash=1.):
    cx = CHX if cx is None else cx; feet = CHFEET if feet is None else feet
    br = 1 + 0.006 * math.sin(T * 2 * math.pi / 2.6)
    im = FULL_S
    sx = scale * (1 / math.sqrt(squash)); sy = scale * squash * br
    im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    # contact shadow
    if scale > 0.6:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - 190 * scale, feet - 22, cx + 190 * scale, feet + 22), fill=(0, 0, 0, int(120 * alpha)))
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    cv.alpha_composite(im, (int(cx - im.width / 2), int(feet - im.height)))

def spotlight(cv, a, cx):
    if a <= 0: return
    y, x = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    half = 90 + (y / H) * 330
    inside = np.clip(1 - (np.abs(x - cx) - half) / 60, 0, 1)
    dark = Image.fromarray(((1 - inside) * 150 * a).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.putalpha(dark); cv.alpha_composite(lay)
    beam = Image.fromarray((inside * (1 - y / H * 0.5) * 70 * a).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    lay = Image.new("RGBA", (W, H), (255, 250, 230, 0)); lay.putalpha(beam); cv.alpha_composite(lay)

def text_img(txt, font, fill, stroke=0, sf=(0, 0, 0)):
    bb = font.getbbox(txt, stroke_width=stroke); w, h = bb[2] - bb[0] + 10, bb[3] - bb[1] + 10
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((5 - bb[0], 5 - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sf)
    return im
def shadowed(im, r=10, a=0.6):
    pad = r * 3; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.alpha_composite(im, (pad, pad + r // 2))
    al = sh.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 255)); sh.putalpha(al); out.alpha_composite(sh); out.alpha_composite(im, (pad, pad)); return out

# CTA text pieces
T_COMMENT = shadowed(text_img("Comment", F("InterDisplay-Black.otf", 96), (255, 255, 255)))
def demo_badge():
    t = text_img("DEMO", F("InterDisplay-Black.otf", 150), (255, 255, 255))
    w, h = t.width + 110, t.height + 60
    g = np.linspace(0, 1, w)[None, :, None]; col = np.array(MAG) * (1 - g) + np.array((240, 90, 160)) * g
    arr = np.zeros((h, w, 4), np.uint8); arr[..., :3] = np.repeat(col, h, 0).astype(np.uint8)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=255); arr[..., 3] = np.asarray(m)
    b = Image.fromarray(arr, "RGBA"); b.alpha_composite(t, (55, 30)); return shadowed(b, 14, 0.5)
T_DEMO = demo_badge()
T_SUB = shadowed(text_img("& get FREE DEMO class details", F("InterDisplay-Bold.otf", 50), (255, 255, 255)), 8, 0.7)
T_XMAS = shadowed(text_img("Merry Christmas!", SCRIPT, (255, 214, 110)), 10, 0.6)

def scene_base(T, tree_on=True):
    """profile + decorations state at time T (without character)"""
    cv = PROF.copy()
    # garland
    if T >= S2 + 0.3:
        prog = clamp((T - S2 - 0.3) / 2.2)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        xe = -20 + 1120 * prog
        pts = [(x, garland_y(x)) for x in np.arange(-20, xe, 8)]
        if len(pts) > 1: d.line(pts, fill=(40, 70, 40, 255), width=4)
        cv.alpha_composite(lay)
        for i, (x, y, c) in enumerate(GARLAND):
            if x > xe: break
            tw = 0.75 + 0.25 * math.sin(T * 5 + i * 1.7)
            pop = eback(clamp((T - (S2 + 0.3 + 2.2 * (x + 20) / 1120)) / 0.25))
            paste(cv, BULBS[BULB_COLS[c]], x, y + 14, tw, 0.6 + 0.6 * pop)
    # santa hat on DP
    if T >= S3 + 0.9:
        t = T - (S3 + 0.9)
        p = clamp(t / 0.7)
        x = CHX - 60 + (DPX - 12 - (CHX - 60)) * eio(p); y = 1250 + (268 - 1250) * eio(p) - 380 * math.sin(math.pi * p)
        rot = 22 + (-360 * (1 - eo(p)))
        sq = 1.0
        if p >= 1: sq = 1 + 0.12 * math.exp(-(t - 0.7) * 9) * math.cos((t - 0.7) * 30)
        paste(cv, HAT_DP, x, y, 1, sq * (0.6 + 0.4 * eo(p)), rot if p < 1 else 22)
    # tree
    if tree_on and T >= S5 + 0.25:
        p = eo((T - S5 - 0.25) / 0.6)
        tx = -400 + (TREEX + 400) * p
        cv.alpha_composite(TREE, (int(tx - TREE.width / 2), int(TREEBOT - TREE.height)))
        on = T >= S5 + 1.6
        if on:
            for i, (lx, ly, c) in enumerate(TREE_LIGHTS):
                tw = 0.6 + 0.4 * math.sin(T * 6 + i * 2.1)
                paste(cv, BULBS[BULB_COLS[c]], tx - TREE.width / 2 + lx, TREEBOT - TREE.height + ly, tw, 0.55)
        sp = 0.55 + (0.12 * math.sin(T * 4) if on else 0)
        paste(cv, CHEV, tx, TREEBOT - TREE.height + 40, 1, sp + (0.2 * math.exp(-(T - S5 - 1.6) * 5) if on else 0))
        if on and T < S5 + 2.4:
            g = glow_sprite(60, (255, 230, 160), 1)
            paste(cv, g, tx, TREEBOT - TREE.height * 0.5, math.exp(-(T - S5 - 1.6) * 3) * 0.8, 3.5)
    return cv

VOICE_T = S7 + 0.45
def frame(n):
    T = n / FPS
    if T < S7 - 0.35:
        cv = scene_base(T)
        # ---- character ----
        if T < 0.45:
            ring(cv, DPX, DPY, DPR + 40 * (T / 0.45) * 3, 1 - T / 0.45)
        J0, J1 = 0.45, 1.35
        if T < J0:
            pass
        elif T < J1:
            p = (T - J0) / (J1 - J0); e = eio(p)
            sc = 0.2 + 0.8 * p ** 1.6
            cx = DPX + (CHX - DPX) * e
            feet = (DPY + 0.2 * CH_H * 0.5) + (CHFEET - (DPY + 0.2 * CH_H * 0.5)) * e - 230 * math.sin(math.pi * p)
            character(cv, T, sc, cx, feet, rot=(-25 * (1 - p)))
            burst(cv, T, J0, DPX, DPY)
        else:
            t = T - J1
            sq = 1 - 0.10 * math.exp(-t * 7) * math.cos(t * 18)
            character(cv, T, 1, squash=sq)
            if t < 0.5:
                puff = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(puff)
                for k in range(14):
                    ang = math.pi * (k / 13); r = 60 + 300 * eo(t / 0.5)
                    x = CHX + math.cos(ang) * r * (1 if k % 2 else -1); y = CHFEET - 30 - math.sin(ang) * 60 * eo(t / 0.5)
                    dd.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 255, 255, int(150 * (1 - t / 0.5))))
                cv.alpha_composite(puff.filter(ImageFilter.GaussianBlur(5)))
        HAND = (CHX - 120, CHFEET - CH_H * 0.47)
        # lights trail
        sparkle_trail(cv, T, S2 + 0.1, S2 + 2.5, HAND, (900, 170), arc=-150)
        # hat throw trail
        sparkle_trail(cv, T, S3 + 0.4, S3 + 1.6, HAND, (DPX - 12, 268), arc=-380)
        # snow magic
        sparkle_trail(cv, T, S4 + 0.1, S4 + 1.0, HAND, (540, 40), arc=-60)
        draw_snow(cv, T, S4 + 0.6)
        snow_floor(cv, T, S4 + 0.8)
        sparkle_trail(cv, T, S5 + 0.1, S5 + 0.9, HAND, (TREEX, 1300), arc=-200)
        # spotlight + gift
        if T >= S6:
            sa = eo((T - S6) / 0.25); spotlight(cv, sa, CHX)
            gp = (T - S6 - 0.9) / 0.45
            if gp > 0:
                gx, gy = CHX, CHFEET - CH_H * 0.40
                g = glow_sprite(70, (255, 220, 120), 1); paste(cv, g, gx, gy, 0.5 * eo(gp), 3.0)
                paste(cv, GIFT, gx, gy + (1 - eo(gp)) * 60, eo(gp), (0.4 + 0.6 * eback(gp)) * (1 + 0.02 * math.sin(T * 4)))
        # push-in towards character before CTA
        z0 = S7 - 1.1
        if T > z0:
            p = eio((T - z0) / 0.75); z = 1 + 0.8 * p
            fx, fy = CHX, CHFEET - CH_H * 0.82
            w2, h2 = W / z, H / z; x0 = clamp(fx - w2 / 2, 0, W - w2); y0 = clamp(fy - h2 * 0.35, 0, H - h2)
            cv = cv.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.LANCZOS)
        # hook top shake on landing
        if 1.35 <= T < 1.6:
            k = math.exp(-(T - 1.35) * 14) * 14
            cv = ImageChops.offset(cv, int(k * math.sin(T * 90)), int(k * math.cos(T * 70)))
    else:
        cv = cta(T)
    # flash transition into CTA
    if abs(T - (S7 - 0.35)) < 0.18:
        a = 1 - abs(T - (S7 - 0.35)) / 0.18
        cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * a))))
    if T < 0.12:
        cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - T / 0.12)))))
    return np.asarray(cv.convert("RGB"))

_BG7 = {}
VENV = None
def cta(T):
    global VENV
    if "bg" not in _BG7:
        b = scene_base(S7 + 2)
        b = b.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
        b.alpha_composite(Image.new("RGBA", (W, H), (5, 10, 30, 90)))
        _BG7["bg"] = b
        cw = 700; _BG7["close"] = CLOSE.resize((cw, int(CLOSE.height * cw / CLOSE.width)), Image.LANCZOS)
        import wave
        w = wave.open("tts/cta_rohan.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; sr = w.getframerate()
        hop = sr // FPS; e = np.array([np.sqrt((a[i:i + hop] ** 2).mean()) for i in range(0, len(a) - hop, hop)])
        VENV = np.convolve(e / (e.max() + 1e-9), np.ones(3) / 3, "same")
    cv = _BG7["bg"].copy()
    t = T - (S7 - 0.35)
    draw_snow(cv, T, S4 + 0.6, 0.7)
    # character close-up with hat, slight "talking" motion from voice envelope
    vi = int((T - VOICE_T) * FPS); env = VENV[vi] if 0 <= vi < len(VENV) else 0
    cl = _BG7["close"]; sc = 1 + 0.03 * eo(t / 6) + 0.012 * env
    rot = 1.2 * math.sin(T * 2.1) * (0.4 + env)
    im = cl.resize((int(cl.width * sc), int(cl.height * sc)), Image.LANCZOS)
    head = Image.new("RGBA", (im.width + 200, im.height + 260), (0, 0, 0, 0))
    head.alpha_composite(im, (100, 260))
    hs = HAT_HEAD.rotate(-8, Image.BICUBIC, expand=True); head.alpha_composite(hs, (int(100 + im.width * 0.50 - hs.width / 2 + 30), int(260 + im.height * 0.20 - hs.height * 0.80)))
    head = head.rotate(rot, Image.BICUBIC, expand=False, center=(head.width / 2, head.height))
    cy_ = H - head.height + 40 + (1 - eo(t / 0.5)) * 200
    cv.alpha_composite(head, (int(W / 2 - head.width / 2 + 40), int(cy_)))
    # gift
    gp = (T - VOICE_T - 0.2) / 0.4
    paste(cv, GIFT_CTA, 230, 1560 + 10 * math.sin(T * 3), eo(gp), (0.5 + 0.5 * eback(gp)))
    # text synced to voice: "Comment DEMO" ~1.0s, sub ~2.6s, xmas ~5.4s
    v = T - VOICE_T
    p1 = (v - 0.95) / 0.3; paste(cv, T_COMMENT, W / 2, 330 - (1 - eo(p1)) * 40, eo(p1))
    p2 = (v - 1.35) / 0.35; paste(cv, T_DEMO, W / 2, 490, eo(p2), (0.5 + 0.5 * eback(p2)) * (1 + 0.03 * math.sin(T * 6) * (v > 1.8)))
    p3 = (v - 2.4) / 0.35; paste(cv, T_SUB, W / 2, 640, eo(p3))
    p4 = (v - 5.2) / 0.4; paste(cv, T_XMAS, W / 2, 750, eo(p4), 0.7 + 0.3 * eback(p4))
    return cv

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "chk":
        for t in map(float, sys.argv[2:]): Image.fromarray(frame(int(t * FPS))).save(f"c16_{t:05.2f}.png")
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else "video16.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(NF):
        p.stdin.write(frame(n).tobytes())
        if n % 60 == 0: print(n, NF, flush=True)
    p.stdin.close(); p.wait(); print("done", DUR)
