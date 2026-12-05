import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HW, HH = 540, 960
DUR = 46.5
A = "../assets/"
def FT(name, s): return ImageFont.truetype(A + name, s)
FD = "/usr/share/fonts/opentype/inter/"
def FI(w, s): return ImageFont.truetype(FD + {"black": "InterDisplay-Black.otf", "bold": "InterDisplay-Bold.otf", "semi": "InterDisplay-SemiBold.otf", "med": "InterDisplay-Medium.otf"}[w], s)

BLUE1, BLUE2 = (10, 60, 160), (30, 136, 229); MAG1, MAG2 = (136, 14, 79), (233, 30, 99)
CREAM = (250, 246, 240)
PINK = ((255, 120, 170), (233, 30, 99)); SKY = ((150, 210, 255), (30, 136, 229))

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
def shadow(im, blur=18, off=(0, 10), alpha=150, pad=50):
    a = im.split()[3]; sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    m = Image.new("L", sh.size, 0); m.paste(a, (pad + off[0], pad + off[1])); m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh.putalpha(m); sh.alpha_composite(im, (pad, pad)); return sh
def text_raw(txt, font, fill=(255, 255, 255)):
    bb = font.getbbox(txt); pad = 16
    im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad)); ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill); return im
def fit_font(txt, fname, size, maxw):
    while size > 30:
        f = FT(fname, size); bb = f.getbbox(txt)
        if bb[2] - bb[0] <= maxw: return f
        size -= 4
    return FT(fname, size)
def line(txt, size, maxw=920, col=CREAM, fname="Anton.ttf", sh=True):
    f = fit_font(txt, fname, size, maxw); m = text_raw(txt, f)
    if isinstance(col[0], tuple):
        g = grad(m.width, m.height, col[0], col[1]); g.putalpha(m.split()[3]); m = g
    else:
        c = Image.new("RGBA", m.size, col + (255,)); c.putalpha(m.split()[3]); m = c
    return shadow(m, 16, (0, 8), 170, 40) if sh else m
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

# ---------------- noise textures (tileable, FFT) ----------------
def tile(n, beta, seed):
    rng = np.random.default_rng(seed); w = rng.standard_normal((n, n)); F = np.fft.fft2(w)
    f = np.fft.fftfreq(n); k = np.sqrt(f[:, None] ** 2 + f[None, :] ** 2); k[0, 0] = 1; F /= k ** beta; F *= np.exp(-(k / 0.08) ** 2); F[0, 0] = 0
    r = np.real(np.fft.ifft2(F)); r = (r - r.mean()) / r.std(); return (r * 0.22 + 0.5).astype(np.float32)
T1 = tile(1024, 1.75, 1); T2 = tile(1024, 1.55, 2); T3 = tile(1024, 1.6, 3)
def samp(T, ox, oy, z=0.5, h=HH, w=HW):
    ry = np.arange(h) * z + oy; rx = np.arange(w) * z + ox
    iy = np.floor(ry).astype(int); ix = np.floor(rx).astype(int); fy = (ry - iy)[:, None]; fx = (rx - ix)[None, :]
    r = iy % 1024; c = ix % 1024; r2 = (r + 1) % 1024; c2 = (c + 1) % 1024
    Tr = T[r]; Tr2 = T[r2]
    return (Tr[:, c] * (1 - fx) + Tr[:, c2] * fx) * (1 - fy) + (Tr2[:, c] * (1 - fx) + Tr2[:, c2] * fx) * fy
YY, XX = np.mgrid[0:HH, 0:HW].astype(np.float32)

# background: deep navy radial + magenta floor glow
def make_bg():
    cx, cy = HW / 2, HH * 0.45
    d = np.sqrt(((XX - cx) / HW) ** 2 + ((YY - cy) / HH * 0.9) ** 2)
    c0 = np.array([16, 48, 140], np.float32); c1 = np.array([3, 8, 30], np.float32)
    k = np.clip(d / 0.75, 0, 1)[..., None] ** 1.1
    bg = c0 * (1 - k) + c1 * k
    fl = np.exp(-(((YY - HH * 1.02) / (HH * 0.22)) ** 2))[..., None] * np.exp(-((XX - HW / 2) / (HW * 0.7)) ** 2)[..., None]
    bg += fl * np.array([120, 10, 70], np.float32) * 0.8
    return bg
BG = make_bg()
SMK_D = np.array([18, 24, 48], np.float32); SMK_L = np.array([120, 132, 165], np.float32)

# explosions: (t0, cx, cy, scale)  [full-res coords]
EXP = [(7.15, 540, 1020, 1.35), (9.8, 540, 1080, 1.0), (13.85, 540, 1000, 1.1), (18.45, 540, 1000, 0.95),
       (24.2, 540, 1080, 1.0), (29.4, 540, 1080, 1.0), (34.6, 540, 1080, 1.0), (41.2, 540, 1100, 1.25)]
GLITCH = [13.3, 22.05, 26.8, 32.0, 37.3, 46.2]
STOPS = np.array([0, .2, .42, .62, .8, 1.0], np.float32)
SCOL = np.array([[0, 0, 0], [120, 10, 55], [233, 45, 100], [255, 120, 70], [255, 205, 120], [255, 250, 235]], np.float32)
def ramp(v):
    v = np.clip(v, 0, 1); out = np.zeros(v.shape + (3,), np.float32)
    for i in range(3): out[..., i] = np.interp(v, STOPS, SCOL[:, i])
    return out

rng0 = np.random.default_rng(7)
DEB = [[(rng0.uniform(0, 2 * math.pi), rng0.uniform(500, 1700), rng0.uniform(6, 22), rng0.uniform(0, 6.28), rng0.uniform(-8, 8), rng0.integers(3, 6)) for _ in range(46)] for _ in EXP]

def field(t):
    """returns half-res float rgb image (bg+smoke+fire), flash amount"""
    # base mix: black during hook, navy after first explosion
    bgk = clamp((t - 7.18) / 0.25)
    fadeblack = 1 - 0.85 * (prog(t, 13.25, 0.35) * (1 - prog(t, 13.8, 0.12)))
    img = BG * bgk
    # smoke
    sa = clamp((t - 6.35) / 0.4) * (1 if t < 46 else 1 - prog(t, 46, 0.5))
    n1 = samp(T1, t * 5, t * 14, 0.42); n2 = samp(T2, -t * 8 + 300, t * 9 + 200, 0.6)
    n = 0.62 * n1 + 0.38 * n2
    yy = YY / HH
    dens = np.clip((yy - 0.42) / 0.5, 0, 1) ** 1.2 * 0.75 + np.clip(np.abs(XX / HW - 0.5) * 2 - 0.55, 0, 1) * 0.5
    if t < 7.3:  # pre-explosion: smoke fills screen
        dens = dens * bgk + (1 - bgk) * 0.65
    puff = np.zeros_like(n)
    fire = np.zeros((HH, HW, 3), np.float32); flash = 0.
    for k, (t0, cx, cy, sc) in enumerate(EXP):
        a = t - t0
        if a < -0.05 or a > 2.6: continue
        cxh, cyh = cx / 2, cy / 2
        d = np.sqrt((XX - cxh) ** 2 + (YY - cyh) ** 2) / (200 * sc)
        nn = samp(T3, cxh + k * 97 + t * 20, cyh + k * 51 - t * 40)
        if a >= 0:
            # smoke puff (expanding, then fading)
            pr = 0.35 + 1.25 * (1 - math.exp(-a * 2.2))
            pa = clamp(a * 2.5) * clamp((2.6 - a) / 1.3)
            puff = np.maximum(puff, np.clip((1 - d / pr) * 1.6 + (nn - 0.5) * 1.6, 0, 1) * pa)
            # fireball
            rf = 1.15 * (1 - math.exp(-a * 9)); heat = math.exp(-a * 4.2)
            if heat > 0.02:
                fb = np.clip(1 - d / (rf * (0.55 + 0.9 * nn) + 1e-3), 0, 1) ** 0.55 * heat * 1.3 * (0.75 + 0.5 * nn)
                col = ramp(fb) * np.clip(fb * 3, 0, 1)[..., None]
                fire += col
            # rays
            if a < 0.5:
                th = np.arctan2(YY - cyh, XX - cxh)
                sp = (0.5 + 0.5 * np.cos(13 * th + k)) ** 28 + (0.5 + 0.5 * np.cos(7 * th + 2 * k + 1)) ** 40
                ray = sp * np.exp(-d / (0.35 + a * 4)) * (1 - a / 0.5) * 1.6
                fire += ray[..., None] * np.array([255, 220, 235], np.float32)
            # shock ring (brand blue)
            if a < 0.7:
                ring = np.exp(-((d - a * 3.2) / 0.07) ** 2) * math.exp(-a * 4) * 0.9
                fire += ring[..., None] * np.array([120, 190, 255], np.float32)
            flash = max(flash, math.exp(-a * 11) * 0.85)
        else:
            flash = max(flash, 0)
    sal = np.clip((n + np.maximum(dens, 0) - 1.0) * 4.0, 0, 1) ** 1.2 * 0.9 * sa
    sal = np.maximum(sal, puff * 0.95 * (1 if t > 6.9 else 0))
    shade = np.clip((n1 - samp(T1, t * 5 + 6, t * 14 - 8, 0.42)) * 6 + 0.4 + (n2 - 0.5) * 0.9, 0, 1)[..., None]
    scol = SMK_D + (SMK_L - SMK_D) * shade
    # warm underlight on smoke near fire
    img = img * (1 - sal[..., None]) + scol * sal[..., None]
    img = img + fire * (1 - 0.35 * sal[..., None])
    img = img * fadeblack
    return img, flash

# ---------------- assets ----------------
LOGO = Image.open("logo_w.png").convert("RGBA")
def logo(w):
    lg = LOGO.resize((w, int(w * LOGO.height / LOGO.width)), Image.LANCZOS); return shadow(lg, 14, (0, 6), 140, 30)
LOGO_BIG = logo(640); LOGO_TOP = logo(330); LOGO_CTA = logo(560)

# hook words: (start, end, text, style)  style: 'big' (magenta brand), 'scr' (script overlay)
HOOKF = "Anton.ttf"
def hook_word(txt, maxw=800, size=300):
    return line(txt, size, maxw, ((255, 70, 140), (200, 16, 90)), HOOKF, sh=False)
def script_word(txt, size=150, col=(160, 215, 255)):
    f = FT("Caveat.ttf", size); m = text_raw(txt, f); c = Image.new("RGBA", m.size, col + (255,)); c.putalpha(m.split()[3]); return shadow(c, 8, (0, 4), 200, 30)
HOOK = [
    (0.00, 0.48, hook_word("AGAR"), None),
    (0.50, 0.97, hook_word("TUM LOGO"), None),
    (1.00, 1.22, hook_word("KE", 400), None),
    (1.25, 1.72, hook_word("PATAKE"), (1.42, script_word("khatam", 150, (255, 255, 255)))),
    (1.75, 2.45, hook_word("KHATAM HO"), None),
    (2.50, 3.62, hook_word("GAYE TOH"), None),
    (4.22, 4.98, hook_word("MEIN", 560), (4.45, script_word("dhamaka", 170, (255, 255, 255)))),
    (5.00, 5.24, hook_word("SHURU"), None),
    (5.25, 5.95, script_word("karu?", 230), None),
]
GHOST = line("SHURU", 900, 2400, (120, 10, 55), HOOKF, sh=False)

def wipe(im, p, block_col=(120, 8, 50)):
    """letter wipe reveal with leading color block"""
    if p >= 1: return im
    w = int(im.width * eout(p)); out = Image.new("RGBA", im.size)
    if w > 0: out.alpha_composite(im.crop((0, 0, w, im.height)), (0, 0))
    bw = int(im.width * 0.16 * (1 - p))
    if bw > 2:
        blk = Image.new("RGBA", (bw, int(im.height * 0.78)), block_col + (235,)); out.alpha_composite(blk, (min(w, im.width - bw), int(im.height * 0.11)))
    return out

# slides: list of (t_in, t_out, exit, items) items: (img, cy, delay)
def rule(w=760, col=(250, 246, 240)):
    im = Image.new("RGBA", (w, 6)); ImageDraw.Draw(im).rectangle([0, 0, w, 5], fill=col + (230,)); return im
def sub(txt, size=46, col=(205, 215, 240), maxw=900):
    words = txt.split(); lines = []; cur = ""
    f = FI("semi", size)
    for wd in words:
        tt = (cur + " " + wd).strip()
        if f.getbbox(tt)[2] > maxw and cur: lines.append(cur); cur = wd
        else: cur = tt
    lines.append(cur)
    ims = [text_raw(l, f, col + (255,)) for l in lines]
    h = sum(i.height - 18 for i in ims) + 18; w = max(i.width for i in ims); out = Image.new("RGBA", (w, h)); y = 0
    for i in ims: out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height - 18
    return shadow(out, 10, (0, 4), 170, 30)
def pill(txt, c1, c2, size=44):
    t = text_raw(txt, FT("Bebas.ttf", size), (255, 255, 255, 255)); b = grad(t.width + 50, int(size * 1.45), c1, c2, True)
    b.putalpha(rrect(b.width, b.height, b.height // 2, (255, 255, 255, 255)).split()[3]); b.alpha_composite(t, (25, (b.height - t.height) // 2 + 2)); return shadow(b, 12, (0, 6), 150, 30)

SLIDES = []
SLIDES.append((9.95, 13.3, "fade", [(line("NEW YEAR", 200), 760, 0), (line("SPECIAL OFFER", 200), 930, 0.08), (line("2027", 330, 920, PINK), 1170, 0.16)]))
SLIDES.append((14.0, 18.3, "glitch", [(line("20%", 560, 920, PINK), 820, 0), (line("NEW YEAR FEE OFFER", 150, 900), 1110, 0.1), (rule(820), 1200, 0.16), (line("DIGITAL MARKETING COURSE", 92, 860, SKY), 1275, 0.22)]))
SLIDES.append((18.6, 21.95, "blur", [(line("DIGITAL", 260), 760, 0), (line("MARKETING", 260, 940, PINK), 1000, 0.08), (line("COURSE", 260), 1240, 0.16)]))
SLIDES.append((22.15, 24.15, "blur", [(line("YOUR EXCLUSIVE", 170), 840, 0), (line("LEARNING BENEFITS", 190, 940, SKY), 1020, 0.1)]))
BEN = [
    (["3 DAYS", "FREE DEMO", "CLASSES"], 1, "HSIM ki practical learning approach experience karein."),
    (["LIVE WORKSHOPS", "WITH INDUSTRY", "EXPERTS"], 0, "Real-world strategies aur industry insights seekhein."),
    (["FREE AI &", "ADVANCED MARKETING", "MASTERCLASSES"], 0, "AI tools aur modern marketing techniques explore karein."),
    (["PROFESSIONAL", "COMMUNICATION &", "PUBLIC SPEAKING"], 2, "Communication, confidence aur presentation skills improve karein."),
    (["INTERVIEW &", "CAREER READINESS", "TRAINING"], 1, "Mock interviews, resume building aur interview preparation."),
]
for i, (ls, acc, sb) in enumerate(BEN):
    t0 = 24.35 + i * 2.6; t1 = t0 + 2.3
    items = [(pill(f"BENEFIT 0{i + 1}", MAG1, MAG2, 50) if i % 2 == 0 else pill(f"BENEFIT 0{i + 1}", BLUE1, BLUE2, 50), 610, 0)]
    for j, l in enumerate(ls):
        items.append((line(l, 175, 940, (PINK if i % 2 == 0 else SKY) if j == acc else CREAM), 790 + j * 175, 0.06 + j * 0.06))
    items.append((rule(700), 1250, 0.22)); items.append((sub(sb), 1350, 0.28))
    SLIDES.append((t0, t1 if i < 4 else 37.2, "glitch" if i % 2 == 0 else "blur", items))
SLIDES.append((37.45, 41.05, "blur", [(line("ONE COURSE.", 190), 760, 0), (line("MULTIPLE SKILLS.", 190, 940, SKY), 960, 0.35),
                                      (line("A STRONGER CAREER", 140, 900), 1170, 0.75), (line("FOUNDATION.", 170, 900, PINK), 1320, 0.85)]))
def cta_button():
    t = text_raw("BOOK FREE DEMO", FT("Anton.ttf", 78), (10, 30, 90, 255)); b = rrect(t.width + 110, 140, 70, (250, 246, 240, 255))
    b.alpha_composite(t, ((b.width - t.width) // 2, (b.height - t.height) // 2)); return shadow(b, 20, (0, 10), 170, 40)
CTA_ITEMS = [(cta_button(), 1130, 0.25), (line("Book Your 3 Days Free Demo", 84, 940, CREAM, "Oswald.ttf"), 1300, 0.4),
             (line("at HSIM!", 120, 900, PINK, "Anton.ttf"), 1420, 0.5), (line("HSIM – NEW YEAR SPECIAL OFFER 2027", 40, 900, (190, 200, 230), "Oswald.ttf"), 1780, 0.7)]

def glitch_np(a, amt, seed):
    rng = np.random.default_rng(seed); out = a.copy(); dx = int(26 * amt)
    out[..., 0] = np.roll(a[..., 0], dx, 1); out[..., 2] = np.roll(a[..., 2], -dx, 1)
    for _ in range(int(9 * amt) + 2):
        y = rng.integers(0, H - 80); h = rng.integers(8, 90); s = int(rng.integers(-90, 90) * amt); out[y:y + h] = np.roll(out[y:y + h], s, 1)
    for _ in range(2):
        y = rng.integers(200, H - 200); c = [(233, 30, 99), (60, 170, 255)][rng.integers(0, 2)]
        out[y:y + int(rng.integers(3, 9))] = c
    return out

def flare(base, t, t0):
    a = t - t0
    if a < 0 or a > 0.9: return
    p = a / 0.9; x = -300 + p * 1700; y = 980
    im = Image.new("RGBA", (W, 60)); d = ImageDraw.Draw(im)
    for k, (w, al) in enumerate([(1100, 60), (700, 120), (300, 230)]):
        d.ellipse([x - w / 2, 30 - (6 - 2 * k), x + w / 2, 30 + (6 - 2 * k)], fill=(200, 225, 255, al))
    im = im.filter(ImageFilter.GaussianBlur(4)); base.alpha_composite(im, (0, y - 30))
    g = Image.new("RGBA", (500, 500)); ImageDraw.Draw(g).ellipse([0, 0, 499, 499], fill=(255, 120, 190, 150)); g = g.filter(ImageFilter.GaussianBlur(80))
    paste_c(base, g, x, y, 1, math.sin(p * math.pi))

def render(t, fi):
    f, flash = field(t)
    if flash > 0: f = f + flash * 255 * 0.9
    base = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).convert("RGBA")
    # ---- hook ----
    if t < 6.2:
        for st, en, im, scr in HOOK:
            if st <= t < en:
                p = prog(t, st, 0.16); sc = 1.06 - 0.06 * eout(prog(t, st, 0.4))
                if im.width > 900 and "SHURU" == "": pass
                if st == 5.00:
                    paste_c(base, GHOST, 540, 960, 1.0 + 0.15 * prog(t, st, 0.3), 0.55)
                if st == 5.25:  # script: handwriting wipe
                    paste_c(base, wipe(im, prog(t, st, 0.35), (0, 0, 0)), 540, 960, 1.0)
                else:
                    paste_c(base, wipe(im, p), 540, 960, sc)
                if scr:
                    ps = prog(t, scr[0], 0.3)
                    if ps > 0: paste_c(base, wipe(scr[1], ps, (0, 0, 0)), 540, 975, 1.0, 1.0, 6)
    # ---- logo ----
    if 7.38 <= t < 9.95:
        p = prog(t, 7.38, 0.45); mv = einout(prog(t, 9.4, 0.5))
        cy = 960 + (225 - 960) * mv; w = 1.0 + (330 / 640 - 1.0) * mv
        paste_c(base, LOGO_BIG, 540, cy, (0.75 + 0.25 * eback(p)) * w, min(1, p * 2.5), 0, (1 - p) * 8)
    if 9.95 <= t < 41.1:
        a = 1 - 0.75 * prog(t, 13.25, 0.3) * (1 - prog(t, 13.8, 0.2))
        paste_c(base, LOGO_TOP, 540, 225, 1, a)
    # ---- slides ----
    for (t0, t1, ex, items) in SLIDES:
        if t < t0 - 0.05 or t > t1 + 0.4: continue
        for im, cy, dl in items:
            p = prog(t, t0 + dl, 0.42)
            if p <= 0: continue
            sc = 1.35 - 0.35 * eout(p); al = min(1, p * 2.5); bl = (1 - eout(p)) * 10
            q = prog(t, t1, 0.35)
            if ex == "blur": bl += q * 22; al *= 1 - q; sc *= 1 + 0.08 * q
            elif ex == "fade": al *= 1 - q
            elif ex == "glitch": al *= 1 - prog(t, t1 + 0.12, 0.08)
            paste_c(base, im, 540, cy, sc, al, 0, bl)
    # ---- flare intros ----
    flare(base, t, 37.3); flare(base, t, 9.2)
    # ---- CTA ----
    if t >= 41.25:
        p = prog(t, 41.3, 0.5); pul = 1 + 0.035 * math.sin((t - 41.3) * 6) * prog(t, 42.2, 0.3)
        paste_c(base, LOGO_CTA, 540, 690, 0.7 + 0.3 * eback(p), min(1, p * 2.5), 0, (1 - p) * 8)
        for im, cy, dl in CTA_ITEMS:
            q = prog(t, 41.3 + dl, 0.4)
            if q > 0: paste_c(base, im, 540, cy, (0.8 + 0.2 * eback(q)) * (pul if cy == 1130 else 1), min(1, q * 2.5), 0, (1 - q) * 8)
    # ---- debris (full res) ----
    d = ImageDraw.Draw(base)
    for k, (t0, cx, cy, sc) in enumerate(EXP):
        a = t - t0
        if a < 0 or a > 1.6: continue
        for ang, sp, sz, r0, rs, nv in DEB[k]:
            x = cx + math.cos(ang) * sp * sc * a; y = cy + math.sin(ang) * sp * sc * a + 1400 * a * a
            if not (-50 < x < W + 50 and -50 < y < H + 50): continue
            rr = r0 + rs * a; s = sz * sc
            pts = [(x + s * math.cos(rr + j * 6.28 / nv) * (0.6 + 0.4 * ((j * 7 + k) % 3) / 2), y + s * math.sin(rr + j * 6.28 / nv)) for j in range(nv)]
            al = int(255 * clamp((1.6 - a) / 0.5)); hot = clamp(1 - a * 2.5)
            col = (int(20 + 200 * hot), int(14 + 90 * hot), int(22 + 60 * hot), al)
            d.polygon(pts, fill=col)
    arr = np.asarray(base.convert("RGB"))
    # camera shake
    sh = 0
    for (t0, *_r) in EXP:
        a = t - t0
        if 0 <= a < 0.5: sh = max(sh, 22 * math.exp(-a * 7))
    if sh > 0.5:
        dx = int(sh * math.sin(fi * 2.1)); dy = int(sh * math.cos(fi * 1.7))
        arr = np.roll(np.roll(arr, dx, 1), dy, 0)
    # glitch
    for k, tg in enumerate(GLITCH):
        if abs(t - tg) < 0.13: arr = glitch_np(arr, 1 - abs(t - tg) / 0.13, fi * 31 + k)
    # hook micro-glitch on word changes
    if t < 6.0:
        for st, *_r in HOOK:
            if 0 <= t - st < 0.05 and st > 0: arr = glitch_np(arr, 0.4, fi)
    # final fade
    if t > DUR - 0.5: arr = (arr * clamp((DUR - t) / 0.5)).astype(np.uint8)
    return np.ascontiguousarray(arr)

def main():
    out = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(render(fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for ts in sys.argv[2].split(","):
            t = float(ts); Image.fromarray(render(t, int(t * FPS))).save(f"s_{t:05.2f}.jpg", quality=88)
    else: main()
