import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, ".")
from wm import unwm

W, H, FPS = 1080, 1920, 30
BASE_DUR = 86.64; DUR = 88.9
A = "../assets/"; FD = "/usr/share/fonts/opentype/inter/"
def FI(w, s): return ImageFont.truetype(FD + {"black": "InterDisplay-Black.otf", "bold": "InterDisplay-Bold.otf", "semi": "InterDisplay-SemiBold.otf", "xb": "InterDisplay-ExtraBold.otf", "med": "InterDisplay-Medium.otf"}[w], s)
def FT(n, s): return ImageFont.truetype(A + n, s)
BLUE1, BLUE2 = (10, 60, 160), (30, 136, 229); MAG1, MAG2 = (136, 14, 79), (233, 30, 99); INK = (22, 26, 40); WHITE = (255, 255, 255)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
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
def grad_rrect(w, h, r, c1, c2, horiz=True):
    im = grad(w, h, c1, c2, horiz); im.putalpha(rrect(w, h, r, (255, 255, 255, 255)).split()[3]); return im
def shadow(im, blur=20, off=(0, 12), alpha=110, pad=50):
    a = im.split()[3]; sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    m = Image.new("L", sh.size, 0); m.paste(a, (pad + off[0], pad + off[1])); m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh.putalpha(m); sh.alpha_composite(im, (pad, pad)); return sh
def text_img(txt, font, fill, stroke=0, sfill=(0, 0, 0)):
    bb = font.getbbox(txt, stroke_width=stroke); pad = 16
    im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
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
def show(base, im, cx, cy, t0, t1, rot=0, d=0.32, wob=0):
    """pop in at t0, shrink-fade out at t1"""
    p = prog(T, t0, d); q = prog(T, t1 - 0.22, 0.22)
    if p <= 0 or q >= 1: return
    w = math.sin((T - t0) * 8) * wob * clamp(1 - (T - t0) / 1.2)
    paste_c(base, im, cx, cy, (0.55 + 0.45 * eback(p)) * (1 - 0.2 * q), min(1, p * 3) * (1 - q), rot + w, (1 - eout(p)) * 6)
T = 0.

# ---------------- elements ----------------
def card(txt, size=62, fg=INK, bg=(255, 255, 255, 248), accent=BLUE2, maxw=940, icon="?"):
    f = FT("Anton.ttf", size)
    while f.getbbox(txt)[2] > maxw - 170 and size > 30: size -= 3; f = FT("Anton.ttf", size)
    t = text_img(txt, f, fg + (255,)); h = max(130, t.height + 40); w = t.width + 150
    c = rrect(w, h, h // 2, bg)
    ci = Image.new("RGBA", (h - 34, h - 34)); ImageDraw.Draw(ci).ellipse([0, 0, h - 35, h - 35], fill=accent + (255,))
    q = text_img(icon, FI("black", int((h - 34) * 0.62)), (255, 255, 255, 255)); ci.alpha_composite(q, ((ci.width - q.width) // 2, (ci.height - q.height) // 2 - 2))
    c.alpha_composite(ci, (17, 17)); c.alpha_composite(t, (h - 6, (h - t.height) // 2)); return shadow(c)
def bubble(txt, w=600):
    f = FI("black", 46); words = txt.split(); lines = []; cur = ""
    for wd in words:
        tt = (cur + " " + wd).strip()
        if f.getbbox(tt)[2] > w - 90 and cur: lines.append(cur); cur = wd
        else: cur = tt
    lines.append(cur); lh = 58; h = 70 + lh * len(lines)
    im = Image.new("RGBA", (w, h + 70)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h], 60, fill=(255, 255, 255, 245))
    for k, (x, y, r) in enumerate([(w * 0.62, h + 18, 16), (w * 0.68, h + 50, 10)]): d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 245))
    for i, l in enumerate(lines):
        bb = f.getbbox(l); d.text(((w - bb[2]) / 2, 35 + i * lh), l, font=f, fill=INK)
    q = text_img("?", FI("black", 54), MAG2 + (255,)); im.alpha_composite(q, (w - 64, -6))
    return shadow(im, 18, (0, 10), 100, 40)
def chip(txt, c1, c2, size=54, check=False):
    t = text_img(txt, FT("Anton.ttf", size), (255, 255, 255, 255)); h = int(size * 1.9); w = t.width + (h + 30 if check else 60)
    b = grad_rrect(w, h, h // 2, c1, c2)
    x0 = 30
    if check:
        ci = Image.new("RGBA", (h - 24, h - 24)); d = ImageDraw.Draw(ci); d.ellipse([0, 0, h - 25, h - 25], fill=(255, 255, 255, 255)); k = h - 24
        d.line([(k * .24, k * .52), (k * .43, k * .7), (k * .78, k * .3)], fill=(30, 170, 90, 255), width=int(k * .13), joint="curve"); b.alpha_composite(ci, (12, 12)); x0 = h
    b.alpha_composite(t, (x0, (h - t.height) // 2)); return shadow(b, 16, (0, 10), 110, 40)
def title(l1, l2):
    a = shadow(text_img(l1, FT("Anton.ttf", 104), (255, 255, 255, 255), 4, INK), 12, (0, 8), 200, 30)
    b = text_img(l2, FT("Anton.ttf", 120), (255, 255, 255, 255)); g = grad(b.width, b.height, (255, 90, 150), MAG2); g.putalpha(b.split()[3])
    b = shadow(text_img(l2, FT("Anton.ttf", 120), INK + (255,), 6, INK), 12, (0, 8), 200, 30); bb = Image.new("RGBA", b.size); bb.alpha_composite(b)
    gg = Image.new("RGBA", b.size); gg.alpha_composite(g, (30 + 0, 30)); bb.alpha_composite(gg)
    return a, bb
TA, TB = title("BUSINESS CHALA RAHE HO...", "YA SAMAJH RAHE HO?")
Q1 = card("KPI? MATLAB?", 70, icon="?", accent=MAG2)
Q2 = card("GO-TO-MARKET STRATEGY KYA HAI?", 64)
Q3 = card("KITNE RECURRING CUSTOMERS HAIN?", 64)
NODATA = chip("EXACT DATA? NAHI PATA", MAG1, MAG2, 46)
QM = shadow(text_img("?", FT("Anton.ttf", 210), (255, 255, 255, 255), 6, MAG2), 14, (0, 10), 160, 40)
TH = [bubble("KPIs kya hote hain?"), bubble("Customer retention kaise track hota hai?"), bubble("Go-to-Market Strategy kaise banti hai?")]
def dots(t):
    im = rrect(220, 110, 55, (255, 255, 255, 245)); d = ImageDraw.Draw(im)
    for k in range(3):
        y = 55 - 10 * max(0, math.sin(t * 9 - k * 0.9)); d.ellipse([45 + k * 50 - 14, y - 14, 45 + k * 50 + 14, y + 14], fill=(120, 125, 140, 255))
    return shadow(im, 14, (0, 8), 100, 30)
LATER = card("KUCH DIN BAAD...", 66, icon="⏱", accent=BLUE1) if False else card("KUCH DIN BAAD...", 66, icon="»", accent=BLUE1)
MONT = [("BUSINESS KPIs", 0), ("GO-TO-MARKET STRATEGY", 1), ("CUSTOMER ACQUISITION & RETENTION", 2), ("AI TOOLS: CAMPAIGNS & CREATIVES", 3)]
MCH = [(chip(s, BLUE1, BLUE2, 44, False), chip(s, BLUE1, BLUE2, 44, True)) for s, _ in MONT]
IMPL = chip("ANSWERS + IMPLEMENTATION", MAG1, MAG2, 56, True)
PAY = [chip("CUSTOMER ACQUISITION COST", BLUE1, BLUE2, 52, True), chip("CONVERSION RATE", BLUE1, BLUE2, 52, True), chip("RETENTION RATE", BLUE1, BLUE2, 52, True)]
SAB = chip("SAB TRACK HOTA HAI!", MAG1, MAG2, 58, True)
GTM = chip("GO-TO-MARKET STRATEGY: KHUD PLAN", MAG1, MAG2, 50, True)
NAZ1 = shadow(text_img("SIRF KNOWLEDGE NAHI,", FT("Anton.ttf", 84), (255, 255, 255, 255), 4, INK), 12, (0, 8), 200, 30)
NAZ2 = chip("NAZARIYA BADAL SAKTA HAI", BLUE1, BLUE2, 60)
LBI = [shadow(text_img(s, FT("Anton.ttf", 120), c + (255,), 5, INK), 12, (0, 8), 200, 30) for s, c in [("LEARN.", WHITE), ("BUILD.", WHITE), ("IMPLEMENT.", (255, 120, 170))]]
CRASH = chip("15-DAY CRASH COURSE", MAG1, MAG2, 64)
def date_card():
    w, h = 820, 250; c = rrect(w, h, 40, (255, 255, 255, 250)); d = ImageDraw.Draw(c)
    cal = rrect(170, 190, 26, (255, 255, 255, 255), BLUE2 + (255,), 5); dd = ImageDraw.Draw(cal); dd.rounded_rectangle([0, 0, 169, 56], 26, fill=BLUE2); dd.rectangle([0, 30, 169, 56], fill=BLUE2)
    m = text_img("DEC", FT("Anton.ttf", 40), (255, 255, 255, 255)); cal.alpha_composite(m, ((170 - m.width) // 2, 0))
    n = text_img("19", FT("Anton.ttf", 110), INK + (255,)); cal.alpha_composite(n, ((170 - n.width) // 2, 52)); c.alpha_composite(cal, (30, 30))
    c.alpha_composite(text_img("NEW BATCH STARTS", FI("black", 50), INK + (255,)), (225, 50)); c.alpha_composite(text_img("19th December", FT("Anton.ttf", 78), MAG2 + (255,)), (222, 108))
    return shadow(c, 22, (0, 14), 120, 50)
DATE = date_card()
def join_btn():
    t = text_img("JOIN NOW", FT("Anton.ttf", 84), (255, 255, 255, 255)); b = grad_rrect(t.width + 160, 150, 75, MAG1, MAG2); b.alpha_composite(t, ((b.width - t.width) // 2, (150 - t.height) // 2)); return shadow(b, 20, (0, 12), 140, 40)
JOIN = join_btn()
def hand(s=130):
    k = s * 3; im = Image.new("RGBA", (k, k)); d = ImageDraw.Draw(im); w = (255, 255, 255, 255); o = (30, 30, 40, 255)
    pts = [(.40, .05), (.52, .05), (.52, .42), (.62, .38), (.72, .42), (.80, .46), (.88, .52), (.88, .80), (.78, .98), (.42, .98), (.24, .74), (.14, .56), (.22, .50), (.40, .62)]
    P = [(x * k, y * k) for x, y in pts]; d.polygon(P, fill=w); d.line(P + [P[0]], fill=o, width=int(k * .03)); return shadow(im.resize((s, s), Image.LANCZOS), 8, (4, 6), 120, 20)
HAND = hand()
LOGO = Image.open("../v5/logo_t.png").convert("RGBA")
def endcard():
    bg = Image.new("RGBA", (W, H), (255, 255, 255, 255)); Y, X = np.mgrid[0:H, 0:W]
    glowa = np.exp(-(((X - 540) / 700) ** 2 + ((Y - 1900) / 500) ** 2)) * 0.25 + np.exp(-(((X - 540) / 700) ** 2 + ((Y - 0) / 500) ** 2)) * 0.18
    arr = np.asarray(bg).astype(np.float32); arr[..., 0] -= glowa * (255 - 233) * 0 + glowa * 40; arr[..., 1] -= glowa * 160; arr[..., 2] -= glowa * 60
    bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return bg
ENDBG = endcard()
LOGO_E = LOGO.resize((760, int(760 * LOGO.height / LOGO.width)), Image.LANCZOS)
TAG = text_img("Learn. Build. Implement.", FT("Anton.ttf", 92), BLUE1 + (255,))
SUB = text_img("15-Day Crash Course  |  New batch: 19th December", FI("semi", 40), (80, 86, 110, 255))

rs = np.random.default_rng(3); SPK = [(rs.uniform(0, W), rs.uniform(100, 1800), rs.uniform(0, 6), rs.uniform(10, 26)) for _ in range(30)]
def sparkles(base, t, a, col=(255, 230, 160), region=None):
    d = ImageDraw.Draw(base)
    for x, y, ph, s in SPK:
        if region and not (region[0] < x < region[2] and region[1] < y < region[3]): continue
        v = 0.5 + 0.5 * math.sin(t * 5 + ph)
        if v < 0.3: continue
        r = s * v * a
        d.polygon([(x, y - r), (x + r * .25, y - r * .25), (x + r, y), (x + r * .25, y + r * .25), (x, y + r), (x - r * .25, y + r * .25), (x - r, y), (x - r * .25, y - r * .25)], fill=col + (int(230 * a),))

def door_light(base, t):
    a = prog(t, 30.1, 1.6) * (1 - prog(t, 34.6, 1.2))
    if a <= 0: return
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    cx, cy = 1010, 720
    for j in range(14):
        ang = math.pi + (j - 6.5) * 0.12 + 0.03 * math.sin(t * 2 + j)
        L = 900; d.polygon([(cx, cy), (cx + L * math.cos(ang - .03), cy + L * math.sin(ang - .03) * 0.9), (cx + L * math.cos(ang + .03), cy + L * math.sin(ang + .03) * 0.9)], fill=(255, 196, 110, 150))
    d.ellipse([cx - 260, cy - 520, cx + 260, cy + 520], fill=(255, 205, 130, 120))
    im = im.filter(ImageFilter.GaussianBlur(28)); base.alpha_composite(set_alpha(im, a))
    sparkles(base, t, a * 0.8, region=(500, 150, 1080, 1400))

def progress(base, t):
    t0, t1 = 35.95, 57.84
    if not (t0 <= t < t1 + 0.3): return
    p = prog(t, t0, t1 - t0); al = min(prog(t, t0, 0.3), 1 - prog(t, t1, 0.3))
    w, h = 900, 120; im = rrect(w, h, 60, (255, 255, 255, 240)); d = ImageDraw.Draw(im)
    day = 1 + int(14 * p); d.text((36, 60), f"DAY {day:02d}", font=FT("Anton.ttf", 58), fill=BLUE1, anchor="lm")
    d.text((w - 36, 60), "15", font=FT("Anton.ttf", 58), fill=MAG2, anchor="rm")
    bx0, bx1 = 230, w - 110; d.rounded_rectangle([bx0, 48, bx1, 72], 12, fill=(225, 230, 240))
    d.rounded_rectangle([bx0, 48, bx0 + max(24, (bx1 - bx0) * p), 72], 12, fill=BLUE2)
    paste_c(base, shadow(im, 16, (0, 10), 110, 40), 540, 1790, 1, al)

def glitch_np(a, amt, seed):
    rng = np.random.default_rng(seed); out = a.copy(); dx = int(30 * amt)
    out[..., 0] = np.roll(a[..., 0], dx, 1); out[..., 2] = np.roll(a[..., 2], -dx, 1)
    for _ in range(int(10 * amt) + 2):
        y = rng.integers(0, H - 80); h = rng.integers(8, 90); s = int(rng.integers(-100, 100) * amt); out[y:y + h] = np.roll(out[y:y + h], s, 1)
    return out
CUTS = [7.55, 15.72, 29.78, 35.95, 57.84, 71.69, BASE_DUR]

def render(fr, t, fi):
    global T; T = t
    if t < BASE_DUR:
        base = Image.fromarray(unwm(fr)).convert("RGBA")
    else:
        base = Image.new("RGBA", (W, H))
    # ---- hook title ----
    if t < 2.9:
        p = prog(t, 0.08, 0.25); q = prog(t, 2.55, 0.3)
        paste_c(base, TA, 540 + (1 - eout(p)) * -300, 230, 1, min(1, p * 3) * (1 - q))
        p2 = prog(t, 0.5, 0.28); paste_c(base, TB, 540 + (1 - eout(p2)) * 300, 370, (0.8 + 0.2 * eback(p2)), min(1, p2 * 3) * (1 - q))
    # ---- scene 1 reaction ----
    show(base, Q1, 790, 330, 2.85, 5.75, -2, wob=3)
    if 6.0 <= t < 7.6:
        for k, (x, y, r, dl) in enumerate([(230, 380, -14, 0.0), (420, 230, 8, 0.15), (130, 620, -6, 0.3)]):
            p = prog(t, 6.1 + dl, 0.3)
            if p > 0: paste_c(base, QM, x, y + 12 * math.sin(t * 6 + k), 0.4 + 0.6 * eback(p) * (0.85 if k else 1), min(1, p * 3) * (1 - prog(t, 7.35, 0.2)), r + 6 * math.sin(t * 5 + k))
    # ---- scene 2 ----
    show(base, Q2, 540, 330, 7.68, 10.5, wob=2)
    if 10.45 <= t < 14.4:
        paste_c(base, dots(t), 600, 470, 0.6 + 0.4 * eback(prog(t, 10.45, 0.3)), min(1, prog(t, 10.45, 0.15) * 3) * (1 - prog(t, 14.2, 0.2)))
    # ---- scene 3 ----
    show(base, Q3, 540, 300, 15.82, 18.7, wob=2)
    show(base, NODATA, 760, 460, 18.95, 21.4, 3)
    for k, (st, x, y) in enumerate([(21.65, 340, 150), (25.57, 770, 355), (27.65, 320, 560)]):
        en = 29.75
        p = prog(t, st, 0.35)
        if p <= 0 or t >= en: continue
        dz = prog(t, 28.9, 0.8)   # dizzy swirl at end
        ox = 18 * math.sin(t * (2 + 6 * dz) + k * 2); oy = 10 * math.cos(t * (2 + 6 * dz) + k)
        paste_c(base, TH[k], x + ox, y + oy, 0.5 + 0.5 * eback(p), min(1, p * 3) * (1 - prog(t, en - 0.2, 0.2)), 3 * math.sin(t * 3 + k))
    # ---- door ----
    door_light(base, t)
    # ---- montage ----
    progress(base, t)
    VO0 = 34.15; VOD = [5.53, 2.51, 2.76, 3.66, 3.83, 4.88]; vs = [VO0 + sum(VOD[:i]) + 0.1 * i for i in range(6)]
    if 36.2 <= t < 57.9:
        for i in range(4):
            st = vs[i + 1] if i < 3 else vs[4]
            if i == 0: st = vs[1]
            p = prog(t, st, 0.35)
            if p <= 0: continue
            off, on = MCH[i]; ck = prog(t, st + 1.0, 0.2)
            im = on if ck > 0 else off
            out = prog(t, vs[5] - 0.1, 0.3)
            paste_c(base, im, 540 + (1 - eout(p)) * (-500 if i % 2 == 0 else 500), 1230 + i * 120, 1 + 0.08 * math.sin(ck * math.pi), min(1, p * 3) * (1 - out))
        show(base, IMPL, 540, 1400, vs[5] + 0.2, 57.75)
    # ---- payoff ----
    show(base, LATER, 540, 300, 57.95, 59.9)
    for k, st in enumerate([61.69, 63.15, 64.05]):
        p = prog(t, st, 0.35)
        if p > 0 and t < 67.3: paste_c(base, PAY[k], 540, 170 + k * 125, 0.6 + 0.4 * eback(p), min(1, p * 3) * (1 - prog(t, 67.1, 0.2)))
    show(base, SAB, 540, 545, 65.1, 67.3, -2)
    show(base, GTM, 540, 330, 67.45, 71.5, wob=2)
    # ---- CTA (girl) ----
    show(base, NAZ1, 540, 1330, 72.1, 76.5)
    show(base, NAZ2, 540, 1470, 73.9, 76.5)
    if 79.45 <= t < 83.2:
        for k in range(3):
            p = prog(t, 79.5 + k * 0.28, 0.22)
            if p > 0: paste_c(base, LBI[k], 540, 1250 + k * 150, 1.4 - 0.4 * eout(p), min(1, p * 3) * (1 - prog(t, 83.0, 0.2)), 0, (1 - p) * 8)
    show(base, CRASH, 540, 1720, 80.4, 83.25)
    show(base, DATE, 540, 1380, 83.3, BASE_DUR + 0.25)
    if 84.0 <= t < BASE_DUR + 0.25:
        tap = 85.9; p = prog(t, 84.0, 0.35); pul = 1 + 0.04 * math.sin(t * 7) if t < tap else (0.9 if t < tap + 0.12 else 1)
        paste_c(base, JOIN, 540, 1640, (0.6 + 0.4 * eback(p)) * pul, min(1, p * 3) * (1 - prog(t, BASE_DUR, 0.25)))
        hp = prog(t, tap - 0.5, 0.5)
        if hp > 0:
            hx = 900 - 280 * eout(hp); hy = 1900 - 230 * eout(hp); paste_c(base, HAND, hx + 40, hy + 50)
            if t > tap:
                rr = 30 + 300 * (t - tap); ImageDraw.Draw(base).ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=(255, 255, 255, int(255 * clamp(1 - (t - tap) * 2))), width=6)
    # ---- end card ----
    if t >= BASE_DUR - 0.05:
        e = ENDBG.copy(); te = t - BASE_DUR
        p = prog(te, 0.05, 0.4); paste_c(e, LOGO_E, 540, 760, 0.6 + 0.4 * eback(p), min(1, p * 3))
        p = prog(te, 0.35, 0.35); paste_c(e, TAG, 540, 1060, 0.7 + 0.3 * eback(p), min(1, p * 3))
        p = prog(te, 0.55, 0.35); paste_c(e, SUB, 540, 1170, 1, min(1, p * 3))
        p = prog(te, 0.75, 0.35); paste_c(e, JOIN, 540, 1360, (0.6 + 0.4 * eback(p)) * (1 + 0.03 * math.sin(te * 7)), min(1, p * 3))
        k = clamp(prog(te, -0.05, 0.25)); base = Image.blend(base, e, k) if k < 1 else e
    arr = np.asarray(base.convert("RGB"))
    # hook flash + glitch
    if t < 0.5:
        arr = glitch_np(arr, clamp(1 - t / 0.4), fi + 1)
        fl = math.exp(-t * 9) * 0.95; arr = (arr * (1 - fl) + 255 * fl).astype(np.uint8)
    for k, c in enumerate(CUTS):
        if c in (57.84, 71.69):  # talking face comes in: glitch only on the outgoing side, face stays clean
            cc = 57.767 if c == 57.84 else c  # real cut frame in base
            if cc - 0.1 <= t < cc - 0.025: arr = glitch_np(arr, 0.45, fi * 7 + k)
        elif abs(t - c) < 0.1: arr = glitch_np(arr, 0.6 * (1 - abs(t - c) / 0.1), fi * 7 + k)
    if t > DUR - 0.3: arr = (arr * clamp((DUR - t) / 0.3)).astype(np.uint8)
    return np.ascontiguousarray(arr)

def frames(a, b):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a / FPS:.4f}", "-i", "base.mp4", "-frames:v", str(b - a), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = np.zeros((H, W, 3), np.uint8); n = a
    for i in range(b - a):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        last = np.frombuffer(buf, np.uint8).reshape(H, W, 3); n = a + i + 1; yield a + i, last
    for fi in range(n, b): yield fi, last
def main():
    out = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "9", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi, fr in frames(a, b): p.stdin.write(render(fr, fi / FPS, fi).tobytes())
    p.stdin.close(); p.wait()
if __name__ == "__main__":
    if sys.argv[1] == "still":
        for ts in sys.argv[2].split(","):
            t = float(ts); fi = int(round(t * FPS))
            for _, fr in frames(fi, fi + 1): Image.fromarray(render(fr, t, fi)).save(f"s_{t:05.2f}.jpg", quality=88)
    else: main()
