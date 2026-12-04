import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SRC = "/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/9ed22f29-offer_ad_01.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else "video5.mp4"
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
W, H, FPS = 1080, 1920, 30
SRC_DUR = 33.90; HOLD = 1.8; OUT_DUR = SRC_DUR + HOLD
FD = "/usr/share/fonts/opentype/inter/"
def F(w, s):
    return ImageFont.truetype(FD + {"black": "InterDisplay-Black.otf", "blacki": "InterDisplay-BlackItalic.otf", "bold": "InterDisplay-Bold.otf",
        "semi": "InterDisplay-SemiBold.otf", "med": "InterDisplay-Medium.otf", "medi": "InterDisplay-MediumItalic.otf",
        "xbi": "InterDisplay-ExtraBoldItalic.otf", "semii": "InterDisplay-SemiBoldItalic.otf"}[w], s)
BLUE1, BLUE2 = (10, 60, 160), (30, 136, 229); MAG1, MAG2 = (136, 14, 79), (233, 30, 99); INK = (20, 22, 30); GREY = (110, 112, 125)
CUTS_RAW = [8.267, 13.367, 18.367, 23.5, 28.333, 29.6, 31.567]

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
def shadow(im, blur=24, off=(0, 14), alpha=90, pad=60):
    a = im.split()[3]; sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    m = Image.new("L", sh.size, 0); m.paste(a, (pad + off[0], pad + off[1])); m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh.putalpha(m); sh.alpha_composite(im, (pad, pad)); return sh
def text_img(txt, font, fill, stroke=0, sfill=(0, 0, 0), glow=0):
    bb = font.getbbox(txt, stroke_width=stroke); pad = 20 + glow * 2
    im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad)); d = ImageDraw.Draw(im)
    if glow:
        d.text((pad - bb[0], pad - bb[1] + 4), txt, font=font, fill=(0, 0, 0, 170), stroke_width=stroke + 3, stroke_fill=(0, 0, 0, 170))
        im = im.filter(ImageFilter.GaussianBlur(glow)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def grad_text(txt, size, c1, c2, maxw=1000, font="blacki"):
    while size > 50:
        f = F(font, size); bb = f.getbbox(txt)
        if bb[2] - bb[0] <= maxw: break
        size -= 6
    m = text_img(txt, f, (255, 255, 255)); g = grad(m.width, m.height, c1, c2); g.putalpha(m.split()[3]); return g
def set_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a))); return im
def paste_c(base, im, cx, cy, scale=1., alpha=1., rot=0., blur=0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if blur > 0.4: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = set_alpha(im, alpha); x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    base.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def pop(t, st, d=0.35, s=1.7):
    p = prog(t, st, d); return 0.8 + 0.2 * eback(p, s), min(1, p * 2.2), (1 - eout(p)) * 10

# ---------- masks ----------
M = np.load("masks320.npy"); NF = len(M)
tops = []
for m in M:
    rows = np.where((m > 128).any(1))[0]; tops.append(rows[0] / 320 * 1920 if len(rows) else 600)
TOPS = np.array(tops)
def mask_img(i):
    i = min(i, NF - 1)
    m = (M[max(0, i - 1)].astype(np.float32) + 2 * M[i] + M[min(NF - 1, i + 1)]) / 4
    return Image.fromarray(np.clip((m - 70) * 2.2, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
def head_top(i):
    i = min(i, NF - 1); seg = TOPS[max(0, i - 4): i + 5]; return float(np.median(seg))

# ---------- assets ----------
LOGO = Image.open("logo_t.png").convert("RGBA")
def logo_chip():
    lg = LOGO.resize((200, int(200 * LOGO.height / LOGO.width)), Image.LANCZOS)
    b = rrect(lg.width + 36, lg.height + 26, 20, (255, 255, 255, 240)); b.alpha_composite(lg, (18, 13)); return shadow(b, 14, (0, 8), 70, 30)
LOGOCHIP = logo_chip()
def logo_card(w=620):
    lg = LOGO.resize((w - 80, int((w - 80) * LOGO.height / LOGO.width)), Image.LANCZOS)
    b = rrect(w, lg.height + 80, 40, (255, 255, 255, 255)); b.alpha_composite(lg, (40, 40))
    b.alpha_composite(rrect(w, lg.height + 80, 40, (0, 0, 0, 0), MAG2 + (255,), 5)); return shadow(b, 30, (0, 18), 110, 60)
LOGOCARD = logo_card()
def badge(txt, c1, c2, size=46, fg=(255, 255, 255)):
    t = text_img(txt, F("blacki", size), fg); b = grad_rrect(t.width + 30, int(size * 1.9), int(size * 0.95), c1, c2, True); b.alpha_composite(t, (15, (b.height - t.height) // 2))
    return shadow(b, 16, (0, 10), 100, 40)
def lead(txt, size=56, col=(40, 44, 60)): return text_img(txt, F("semii", size), col)
# Headlines: (start, end, lead, big, palette)
HEADS = [
    (0.13, 2.39, "naye saal ki", "SHURUAAT", 0), (1.55, 2.39, None, None, 0),
    (2.68, 4.23, "career ke liye ek", "STRONG STEP", 1),
    (6.74, 8.27, "HSIM laaya hai", "NEW YEAR", 0),
    (8.40, 11.20, "HSIM ka", "DIGITAL MARKETING", 1),
    (23.57, 25.30, "naya saal,", "NAYI SKILLS", 0),
    (25.42, 27.49, "career ko aage badhane ka", "NAYA MAUKA", 1),
    (28.35, 29.55, "toh der", "KIS BAAT KI?", 0),
]
PAL = [(BLUE1, BLUE2), (MAG1, MAG2)]
HIMG = []
for a, b, ld, bg, p in HEADS:
    HIMG.append((lead(ld) if ld else None, grad_text(bg, 190, PAL[p][0], PAL[p][1], 1000) if bg else None))
OFFER = badge("SPECIAL OFFER", MAG1, MAG2, 50)
BIG20 = grad_text("20%", 640, BLUE1, BLUE2, 1060)
FEE = badge("NEW YEAR FEE BENEFIT", MAG1, MAG2, 44)
Y2027 = grad_text("2027", 520, MAG1, MAG2, 1040)
def sticker20():
    s = 250; im = Image.new("RGBA", (s * 3, s * 3)); d = ImageDraw.Draw(im); c = s * 1.5
    pts = [(c + (s * 1.45 if k % 2 == 0 else s * 1.25) * math.cos(math.pi * k / 12), c + (s * 1.45 if k % 2 == 0 else s * 1.25) * math.sin(math.pi * k / 12)) for k in range(24)]
    d.polygon(pts, fill=MAG2); im = im.resize((s, s), Image.LANCZOS)
    t1 = text_img("20%", F("black", 76), (255, 255, 255)); t2 = text_img("OFF*", F("blacki", 34), (255, 255, 255))
    im.alpha_composite(t1, ((s - t1.width) // 2, 52)); im.alpha_composite(t2, ((s - t2.width) // 2, 132)); return shadow(im, 14, (0, 8), 100, 30)
STICK = sticker20()

# benefits scene
BEN = [(13.52, "3 Days FREE Demo Classes", "cal"), (16.14, "Live Workshops by Industry Experts", "mic"), (18.51, "FREE AI Masterclasses", "ai"),
       (20.10, "Professional Communication Training", "chat"), (22.06, "Interview Preparation", "bag")]
def icon(kind, s=64):
    im = Image.new("RGBA", (s * 3, s * 3)); d = ImageDraw.Draw(im); k = s * 3; w = (255, 255, 255)
    if kind == "cal":
        d.rounded_rectangle([.15 * k, .22 * k, .85 * k, .85 * k], int(.1 * k), outline=w, width=int(.08 * k)); d.line([.15 * k, .42 * k, .85 * k, .42 * k], fill=w, width=int(.07 * k))
        d.line([.33 * k, .12 * k, .33 * k, .3 * k], fill=w, width=int(.08 * k)); d.line([.67 * k, .12 * k, .67 * k, .3 * k], fill=w, width=int(.08 * k))
    elif kind == "mic":
        d.rounded_rectangle([.36 * k, .1 * k, .64 * k, .58 * k], int(.14 * k), fill=w); d.arc([.22 * k, .3 * k, .78 * k, .72 * k], 0, 180, fill=w, width=int(.07 * k)); d.line([.5 * k, .72 * k, .5 * k, .88 * k], fill=w, width=int(.07 * k))
    elif kind == "ai":
        d.rounded_rectangle([.22 * k, .22 * k, .78 * k, .78 * k], int(.1 * k), outline=w, width=int(.07 * k))
        for j in range(3):
            x = (.35 + .15 * j) * k; d.line([x, .08 * k, x, .22 * k], fill=w, width=int(.05 * k)); d.line([x, .78 * k, x, .92 * k], fill=w, width=int(.05 * k))
        t = text_img("AI", F("black", int(s * 0.95)), w); im.alpha_composite(t, ((k - t.width) // 2, (k - t.height) // 2))
    elif kind == "chat":
        d.rounded_rectangle([.12 * k, .18 * k, .88 * k, .7 * k], int(.14 * k), fill=w); d.polygon([(.3 * k, .66 * k), (.3 * k, .88 * k), (.5 * k, .68 * k)], fill=w)
    elif kind == "bag":
        d.rounded_rectangle([.12 * k, .32 * k, .88 * k, .85 * k], int(.08 * k), fill=w); d.rounded_rectangle([.35 * k, .15 * k, .65 * k, .36 * k], int(.06 * k), outline=w, width=int(.07 * k))
    return im.resize((s, s), Image.LANCZOS)
def ben_row(i, checked):
    st, txt, kind = BEN[i]; c = [(BLUE1, BLUE2), (MAG1, MAG2)][i % 2]
    t = text_img(txt, F("bold", 34), INK); w = 760; b = rrect(w, 108, 30, (255, 255, 255, 255))
    ib = grad_rrect(80, 80, 22, c[0], c[1]); ib.alpha_composite(icon(kind, 56), (12, 12)); b.alpha_composite(ib, (14, 14))
    b.alpha_composite(t, (108, (108 - t.height) // 2))
    if checked:
        ck = rrect(46, 46, 23, (34, 197, 94, 255)); ct = text_img("✓", F("black", 30), (255, 255, 255)); ck.alpha_composite(ct, ((46 - ct.width) // 2, (46 - ct.height) // 2 + 1)); b.alpha_composite(ck, (w - 62, 31))
    return shadow(b, 16, (0, 10), 70, 40)
BROWS = [(ben_row(i, False), ben_row(i, True)) for i in range(5)]
def sky_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = (yy / H)[..., None]
    arr = np.array([120, 185, 240]) * (1 - g) + np.array([225, 240, 252]) * g
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA"); cl = Image.new("L", (W, H), 0); d = ImageDraw.Draw(cl); rng = np.random.default_rng(4)
    for _ in range(26):
        cx, cy, r = rng.uniform(-100, W + 100), rng.uniform(H * 0.45, H * 1.05), rng.uniform(120, 300); d.ellipse([cx - r, cy - r * .65, cx + r, cy + r * .65], fill=255)
    for _ in range(8):
        cx, cy, r = rng.uniform(-100, W + 100), rng.uniform(0, H * 0.3), rng.uniform(80, 180); d.ellipse([cx - r, cy - r * .5, cx + r, cy + r * .5], fill=200)
    cl = cl.filter(ImageFilter.GaussianBlur(45)); wl = Image.new("RGBA", (W, H), (255, 255, 255, 0)); wl.putalpha(cl); im.alpha_composite(wl); return im
SKY = sky_bg()
def phone_frame():
    w, h = 860, 1250; b = rrect(w, h, 80, (255, 255, 255, 70), (255, 255, 255, 230), 8)
    d = ImageDraw.Draw(b); d.rounded_rectangle([w // 2 - 90, 26, w // 2 + 90, 62], 18, fill=(20, 20, 26, 230)); return b
PHONE = phone_frame()
BEN_HEAD = text_img("Course ke saath milega", F("medi", 44), (30, 40, 70))
BEN_HEAD2 = grad_text("BONUS BENEFITS", 96, BLUE1, MAG2, 760)

# CTA assets
def cta_button(txt="BOOK 3 DAYS FREE DEMO"):
    t = text_img(txt, F("black", 46), (255, 255, 255)); b = grad_rrect(t.width + 90, 118, 59, MAG1, MAG2, True); b.alpha_composite(t, (45, (118 - t.height) // 2))
    b.alpha_composite(rrect(b.width, 118, 59, (0, 0, 0, 0), (255, 255, 255, 160), 3)); return shadow(b, 22, (0, 14), 120, 50)
CTA = cta_button()
def hand_cursor():
    s = 3; im = Image.new("RGBA", (70 * s, 90 * s)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([22 * s, 4 * s, 36 * s, 50 * s], 7 * s, fill=(255, 255, 255), outline=INK, width=3 * s)
    d.rounded_rectangle([12 * s, 38 * s, 62 * s, 86 * s], 14 * s, fill=(255, 255, 255), outline=INK, width=3 * s)
    d.rectangle([25 * s, 36 * s, 33 * s, 44 * s], fill=(255, 255, 255)); return shadow(im.resize((70, 90), Image.LANCZOS), 6, (2, 4), 90, 16)
HAND = hand_cursor()
ARROWS = text_img("↓", F("black", 110), MAG2, 6, (255, 255, 255))
CLOCK = text_img("⏰", F("black", 90), INK) if False else None

# captions (bottom, never on face)
GROUPS = [
    (0.13, 1.30, "Naye saal ki shuruaat"), (1.30, 2.39, "apne career* ke liye"), (2.68, 4.23, "ek strong step* lekar karo"),
    (4.35, 6.41, "kyunki HSIM* lekar aaya hai"), (6.74, 8.30, "New Year Special Offer!*"),
    (8.40, 10.10, "Ab HSIM ke Digital Marketing* Course"), (10.24, 11.10, "par paaiye"), (11.23, 13.32, "20%* New Year Fee Benefit!"),
    (13.52, 15.75, "Saath hi milengi 3 Days Free Demo* Classes"), (16.14, 18.26, "Industry Experts ke Live Workshops*"),
    (18.51, 19.96, "Free AI Masterclasses*"), (20.10, 21.73, "Professional Communication* Training"), (22.06, 23.36, "aur Interview Preparation*"),
    (23.57, 25.30, "Naya saal, nayi skills*"), (25.42, 27.49, "aur career ko aage badhane ka naya mauka!*"),
    (28.35, 29.55, "Toh der kis baat ki?*"), (29.60, 31.10, "Neeche diye button* par click karo"), (31.25, 33.70, "aur apna 3 Days Free Demo* book karo!"),
]
CF = F("black", 54); CK = F("blacki", 56)
CAPS = []
for a, b, txt in GROUPS:
    words = txt.split(); ims = []
    for wd in words:
        k = wd.endswith("*"); wd = wd.rstrip("*")
        ims.append((text_img(wd, CK if k else CF, (255, 214, 64) if k else (255, 255, 255), 6, (10, 12, 30), 6), k))
    L = [len(w.rstrip("*")) + 2 for w in words]; tot = sum(L); acc = 0; times = []; span = min(b - a, 1.8)
    for l in L: times.append(a + span * 0.85 * acc / tot); acc += l
    lines = [[]]; lw = 0
    for i, (im, kk) in enumerate(ims):
        w = im.width - 64
        if lines[-1] and lw + w > 900: lines.append([]); lw = 0
        lines[-1].append(i); lw += w + 4
    CAPS.append((a, b, ims, times, lines))
def draw_caps(base, ts, cy):
    for a, b, ims, times, lines in CAPS:
        if not (a - 0.05 <= ts < b + 0.15): continue
        out = prog(ts, b + 0.02, 0.13) if ts > b else 0
        y = cy - (len(lines) - 1) * 36
        for ln in lines:
            ws = [ims[i][0].width - 64 for i in ln]; tw = sum(ws) + 16 * (len(ln) - 1); x = W / 2 - tw / 2
            for i, w in zip(ln, ws):
                p = prog(ts, times[i], 0.18)
                if p > 0:
                    im, kk = ims[i]; sc = (0.6 + 0.4 * eback(p, 2.2)) * (1 - 0.12 * out)
                    paste_c(base, im, x + w / 2, y + (1 - eout(p)) * 20, sc, min(1, p * 2) * (1 - out))
                x += w + 16
            y += 72

# pixel squares near headlines
rngp = np.random.default_rng(9)
PIX = [(rngp.uniform(-1, 1), rngp.uniform(-1, 1), rngp.uniform(14, 34), rngp.integers(0, 2), rngp.uniform(0, 0.4)) for _ in range(14)]
def pixels(base, ts, st, cx, cy, spread=(480, 160)):
    p = ts - st
    if p < 0 or p > 1.0: return
    for (dx, dy, s, c, dl) in PIX:
        q = prog(p, dl, 0.35)
        if 0 < q < 1:
            a = math.sin(math.pi * q); col = (BLUE2 if c == 0 else MAG2) + (int(220 * a),)
            sq = Image.new("RGBA", (int(s), int(s)), col); base.alpha_composite(sq, (int(cx + dx * spread[0]), int(cy + dy * spread[1])))

def streak(base, ts, st):
    p = prog(ts, st, 0.45)
    if not 0 < p < 1: return
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    x = -300 + (W + 600) * eout(p); d.line([(x - 500, H * 0.85), (x, H * 0.55)], fill=MAG2 + (255,), width=34)
    L = L.filter(ImageFilter.GaussianBlur(16)); d = ImageDraw.Draw(L); d.line([(x - 500, H * 0.85), (x, H * 0.55)], fill=(255, 220, 235, 255), width=8)
    base.alpha_composite(set_alpha(L, math.sin(math.pi * p)))

def confetti(base, ts, st, n=70):
    p = ts - st
    if p < 0 or p > 2.2: return
    r = np.random.default_rng(int(st * 100))
    for k in range(n):
        ang = r.uniform(-math.pi * 0.9, -math.pi * 0.1); sp = r.uniform(700, 1500); x0 = W / 2 + r.uniform(-60, 60); y0 = 700
        x = x0 + math.cos(ang) * sp * p; y = y0 + math.sin(ang) * sp * p + 900 * p * p
        col = [BLUE2, MAG2, (255, 214, 64), (255, 255, 255)][k % 4]
        sz = r.uniform(10, 22); a = clamp(1 - p / 2.2)
        sq = Image.new("RGBA", (int(sz), int(sz * 0.55)), col + (int(255 * a),)).rotate(r.uniform(0, 360) + p * 400, expand=True)
        if 0 <= x < W and 0 <= y < H: base.alpha_composite(sq, (int(x), int(y)))

# ---------- zoom (punch-ins) ----------
def zoom_at(ts):
    keys = [(0, 1.0), (2.68, 1.0), (2.78, 1.10), (4.3, 1.10), (4.4, 1.0), (6.74, 1.0), (6.84, 1.12), (8.25, 1.12), (8.27, 1.0),
            (11.2, 1.0), (11.3, 1.10), (13.35, 1.10), (13.37, 1.0), (23.5, 1.0), (24.45, 1.0), (24.55, 1.08), (28.3, 1.08), (28.33, 1.0),
            (29.6, 1.0), (31.25, 1.0), (31.35, 1.10), (40, 1.13)]
    for (t0, z0), (t1, z1) in zip(keys, keys[1:]):
        if t0 <= ts <= t1:
            d = t1 - t0; return z0 + (z1 - z0) * (einout((ts - t0) / d) if d > 0.3 else eout((ts - t0) / d))
    return keys[-1][1]

BENS = (13.37, 23.50)
def render(t, fr, idx):
    ts = min(t, SRC_DUR)
    hold = t > SRC_DUR
    # --- intro shock zoom ---
    z = zoom_at(ts)
    zi = 1 + 0.55 * (1 - eback(prog(t, 0.0, 0.55), 1.2)); z *= zi
    since_cut = min([ts - c for c in CUTS_RAW if ts >= c] + [9])
    if since_cut < 0.22: z *= 1 + 0.07 * (1 - eout(since_cut / 0.22))
    z = max(1.0, z); cw, ch = W / z, H / z; ht = head_top(idx)
    cx0 = W / 2; cy0 = clamp(ht + 250, ch / 2, H - ch / 2)
    box = (cx0 - cw / 2, cy0 - ch / 2, cx0 + cw / 2, cy0 + ch / 2)
    frame = fr.resize((W, H), Image.LANCZOS, box=box) if z != 1 else fr
    m = mask_img(idx); m = m.resize((W, H), Image.BILINEAR, box=box) if z != 1 else m
    htz = (ht - box[1]) * z  # head top in output coords
    # bg clean-up: desaturate/brighten background, keep subject
    bgc = Image.blend(frame, frame.convert("L").convert("RGB"), 0.45).point(lambda v: min(255, int(v * 1.06 + 10)))
    base = Image.composite(frame, bgc, m).convert("RGBA")
    subj = frame.convert("RGBA"); subj.putalpha(m)
    in_ben = BENS[0] + 0.15 <= ts < BENS[1] - 0.15
    top_y = max(250, htz - 170)  # headline center: above head
    # ---------------- behind-subject layer ----------------
    behind = []
    if 6.74 <= ts < 8.27: behind.append((Y2027, 6.85, 8.27, 1080))
    if 11.23 <= ts < 13.37: behind.append((BIG20, 11.25, 13.37, 1050))
    if behind:
        for im, s0, e0, cy in behind:
            pi = prog(ts, s0, 0.4); po = prog(ts, e0 - 0.15, 0.15)
            paste_c(base, im, W / 2, cy, 1.25 - 0.25 * eback(pi, 1.4), min(1, pi * 2) * (1 - po), 0, (1 - eout(pi)) * 16)
        base.alpha_composite(subj)
    # ---------------- headlines (above head) ----------------
    if not in_ben:
        for k, (a, b, ld, bg, p) in enumerate(HEADS):
            if not (a <= ts < b + 0.2) or HIMG[k][1] is None: continue
            o = 1 - prog(ts, b, 0.2)
            li, bi = HIMG[k]
            pl = prog(ts, a, 0.3); pb = prog(ts, a + 0.25, 0.35)
            if li is not None: paste_c(base, li, W / 2, top_y - bi.height * 0.42, 0.9 + 0.1 * eout(pl), min(1, pl * 2) * o, 0, (1 - eout(pl)) * 6)
            sc = 1.35 - 0.35 * eback(pb, 1.5) if k == 0 else 0.85 + 0.15 * eback(pb, 1.6)
            paste_c(base, bi, W / 2, top_y + 10, sc, min(1, pb * 2) * o, 0, (1 - eout(pb)) * 12)
            pixels(base, ts, a, W / 2, top_y)
    # ---------------- specific overlays ----------------
    if 4.35 <= ts < 6.74:
        s_, a_, bl = pop(ts, 4.55, 0.45, 2.0); o = 1 - prog(ts, 6.55, 0.2)
        paste_c(base, LOGOCARD, W / 2, top_y, s_, a_ * o, -2 + 2 * math.sin(ts * 3), bl)
        pixels(base, ts, 4.55, W / 2, top_y, (420, 140))
    if 6.74 <= ts < 8.27:
        s_, a_, bl = pop(ts, 7.3, 0.4, 2.2); paste_c(base, OFFER, W / 2 + 160, top_y + 125, s_, a_ * (1 - prog(ts, 8.1, 0.15)), -5, bl)
        confetti(base, ts, 6.9)
    if 11.23 <= ts < 13.37:
        s_, a_, bl = pop(ts, 11.6, 0.4); paste_c(base, FEE, W / 2, top_y, s_, a_ * (1 - prog(ts, 13.2, 0.15)), 0, bl)
        s_, a_, bl = pop(ts, 12.0, 0.45, 2.4); paste_c(base, STICK, W - 170, 1150, s_, a_ * (1 - prog(ts, 13.2, 0.15)), -12 + ts * 20 % 360 * 0, bl)
    if 29.6 <= ts and not hold:
        o = 1 if hold else 1
        s_, a_, bl = pop(ts, 29.7, 0.4, 2.0); by = 1490
        paste_c(base, CTA, W / 2, by, s_ * (1 + 0.035 * math.sin(ts * 7)), a_, 0, bl)
        tap = (ts - 30.3) % 1.2
        if ts > 30.3: paste_c(base, HAND, W / 2 + 230, by + 60 - 18 * math.sin(math.pi * clamp(tap / 0.3)), 1 - 0.12 * math.sin(math.pi * clamp(tap / 0.3)), 1)
        if ts < 31.25: paste_c(base, ARROWS, W / 2, by - 140 + 16 * math.sin(ts * 8), eback(prog(ts, 29.65, 0.3)), 1 - prog(ts, 31.1, 0.2))
    if 31.25 <= ts and not hold:
        s_, a_, bl = pop(ts, 31.4, 0.4); paste_c(base, LOGOCHIP, W / 2, top_y - 20, s_ * 1.4, a_, 0, bl)
    streak(base, ts, 0.25); streak(base, ts, 23.55)
    # ---------------- benefits scene ----------------
    if BENS[0] <= ts < BENS[1]:
        tr_in = prog(ts, BENS[0], 0.35); tr_out = prog(ts, BENS[1] - 0.35, 0.35)
        sc = SKY.copy()
        pa = eback(prog(ts, BENS[0] + 0.1, 0.5), 1.2)
        paste_c(sc, PHONE, W / 2, 820 + (1 - pa) * 200, 0.9 + 0.1 * pa, min(1, pa * 1.5))
        ha = eout(prog(ts, BENS[0] + 0.25, 0.4)); paste_c(sc, BEN_HEAD, W / 2, 330, 1, ha); paste_c(sc, BEN_HEAD2, W / 2, 420, 0.9 + 0.1 * ha, ha)
        for i, (st, txt, kind) in enumerate(BEN):
            s_, a_, bl = pop(ts, st, 0.4); ck = ts >= st + 0.5
            paste_c(sc, BROWS[i][1 if ck else 0], W / 2 + (1 - eout(prog(ts, st, 0.4))) * 200, 560 + i * 128, s_, a_, 0, bl)
        # presenter cutout bottom
        pz = 0.74; sw, sh = int(W * pz), int(H * pz)
        sub = frame.resize((sw, sh), Image.LANCZOS).convert("RGBA"); sub.putalpha(m.resize((sw, sh), Image.BILINEAR))
        shm = m.resize((sw // 4, sh // 4)).filter(ImageFilter.GaussianBlur(5)).resize((sw, sh)).point(lambda v: v * 0.35)
        sl = Image.new("RGBA", (sw, sh), (10, 30, 80, 0)); sl.putalpha(shm)
        yb = H - sh + 120 - htz * pz * 0 + 0
        # align so her head sits near y=1220
        yb = int(1160 - htz * pz)
        sc.alpha_composite(sl, ((W - sw) // 2 + 14, yb + 16)); sc.alpha_composite(sub, ((W - sw) // 2, yb))
        pixels(sc, ts, BENS[0] + 0.2, W / 2, 420, (420, 120))
        # pixel-wipe transition
        k = min(tr_in, 1 - tr_out)
        if k < 1:
            cell = 60; gm = np.zeros((H // cell + 1, W // cell + 1), np.uint8)
            rr = np.random.default_rng(1).random(gm.shape)
            gm = ((rr < k) * 255).astype(np.uint8)
            mk = Image.fromarray(gm).resize((W // cell * cell + cell, H // cell * cell + cell), Image.NEAREST).crop((0, 0, W, H))
            base = Image.composite(sc, base, mk)
        else: base = sc
    # captions bottom
    cap_y = 1760 if not (29.6 <= ts) else 1700
    if not hold: draw_caps(base, ts, cap_y)
    # end hold card
    if hold:
        hp = eout(prog(t, SRC_DUR, 0.5))
        ov = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * hp))); base.alpha_composite(ov)
        s_, a_, bl = pop(t, SRC_DUR + 0.1, 0.45, 1.8); paste_c(base, LOGOCARD, W / 2, 640, s_, a_, 0, bl)
        s_, a_, bl = pop(t, SRC_DUR + 0.35, 0.4); paste_c(base, badge("NEW YEAR OFFER: 20% FEE BENEFIT", BLUE1, BLUE2, 40), W / 2, 960, s_, a_, 0, bl)
        s_, a_, bl = pop(t, SRC_DUR + 0.55, 0.4); paste_c(base, CTA, W / 2, 1140, s_ * (1 + 0.035 * math.sin(t * 7)), a_, 0, bl)
        confetti(base, t, SRC_DUR + 0.1, 50)
    rgb = base.convert("RGB")
    # --- shock FX at start: flash + RGB split + shake ---
    if t < 0.6:
        k = 1 - eout(t / 0.6); off = int(28 * k)
        r, g, b = rgb.split(); r = ImageChops.offset(r, off, 0); b = ImageChops.offset(b, -off, int(off * 0.4)); rgb = Image.merge("RGB", (r, g, b))
        sx, sy = int(math.sin(t * 95) * 26 * k), int(math.cos(t * 77) * 18 * k); rgb = ImageChops.offset(rgb, sx, sy)
        if t < 0.12: rgb = Image.blend(rgb, Image.new("RGB", (W, H), (255, 255, 255)), 1 - t / 0.12)
    # glitch on raw cuts
    for c in CUTS_RAW + [BENS[0], BENS[1]]:
        p = ts - c
        if 0 <= p < 0.12:
            k = 1 - p / 0.12; off = int(16 * k); r, g, b = rgb.split()
            rgb = Image.merge("RGB", (ImageChops.offset(r, off, 0), g, ImageChops.offset(b, -off, 0)))
    return rgb

def main():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", "eq=contrast=1.06:saturation=1.08:brightness=0.01,hqdn3d=1:1:2:2",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    nout = int(OUT_DUR * FPS); want = None if ONLY is None else sorted(int(round(x * FPS)) for x in ONLY)
    enc = None
    if ONLY is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    cur = -1; frame = None
    for o in range(nout):
        t = o / FPS; si = min(int(round(min(t, SRC_DUR) * FPS)), NF - 1)
        while cur < si:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: si = cur; break
            cur += 1; frame = buf
        if want is not None and o not in want:
            if o > want[-1]: break
            continue
        im = render(t, Image.frombytes("RGB", (W, H), frame), cur)
        if enc: enc.stdin.write(im.tobytes())
        else: im.resize((540, 960)).save(f"p_{t:05.2f}.jpg", quality=85)
        if o % 90 == 0: print(o, nout, flush=True)
    if enc: enc.stdin.close(); enc.wait()
    dec.kill()
main()
