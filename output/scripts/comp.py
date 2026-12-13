import numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
D = "/tmp/claude-0/s/365605603516/scratchpad/"
F = D + "fonts/"
BASE = D + "v/base.mp4"
TOTAL = 71.7

def font(n, s): return ImageFont.truetype(F + n + ".ttf", s)
CAPF = font("Poppins", 62)

# ---------------- captions ----------------
LINES = [
 (0.30, 2.62, "Namaskar doston, main Sandeep Sahil."),
 (3.41, 6.90, "Aaj baitha hua tha to ek rachna mere saamne yaad aa gayi,"),
 (6.90, 9.81, "ek bahut purani rachna jo college ke zamaane ki thi."),
 (11.09, 13.03, "Woh rachna mere dil ke bahut kareeb rahi hai"),
 (13.03, 14.97, "jise main pesh karne ja raha hoon doston."),
 (15.40, 18.39, "Zyada baat na karta hua pesh-e-nazar karta hoon doston"),
 (18.94, 21.36, "ki aapko aapse main chura to loon..."),
 (22.75, 25.42, "Aapko aapse main chura to loon,"),
 (25.95, 28.56, "zindagi pehle apni bana to loon."),
 (29.28, 31.86, "Zindagi pehle apni bana to loon."),
 (32.32, 35.04, "Apne chehron pe naaz jo karte hain,"),
 (35.63, 38.46, "apne chehron pe naaz jo karte hain,"),
 (38.86, 41.45, "aaina unko pehle dikha to loon."),
 (41.98, 44.49, "Aaina unko pehle dikha to loon."),
 (44.84, 47.32, "Aur is jahan ki har shay se pehle Sahil,"),
 (48.01, 50.86, "aur is jahan ki har shay se pehle Sahil,"),
 (51.50, 54.09, "shayari ko maseeha bana to loon,"),
 (54.62, 57.11, "shayari ko maseeha bana to loon."),
 (57.56, 59.95, "Aapko aapse main chura to loon."),
 (60.38, 62.96, "Zindagi pehle apni bana to loon,"),
 (63.57, 65.52, "aapko aapse chura to loon,"),
 (65.70, 67.60, "aapko aapse chura..."),
]
def wrap(words, maxw):
    rows, cur = [], []
    for w in words:
        t = " ".join(cur + [w])
        if cur and CAPF.getlength(t) > maxw:
            rows.append(cur); cur = [w]
        else: cur.append(w)
    if cur: rows.append(cur)
    return rows
CAPS = []
for i, (s, e, txt) in enumerate(LINES):
    words = txt.split()
    wts = np.array([len(w) + 2 for w in words], float); cum = np.concatenate([[0], np.cumsum(wts)]) / wts.sum()
    wt = [(s + (e - s) * cum[k], s + (e - s) * cum[k + 1]) for k in range(len(words))]
    nxt = LINES[i + 1][0] if i + 1 < len(LINES) else 99
    CAPS.append(dict(s=s - 0.12, e=min(e + 0.6, nxt - 0.08), words=words, wt=wt, rows=wrap(words, 940)))

_capcache = {}
def caption_img(c, active):
    key = (id(c), active)
    if key in _capcache: return _capcache[key]
    lh = 84; rows = c["rows"]; h = lh * len(rows) + 40
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (W, h), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    idx = 0
    for r, row in enumerate(rows):
        tw = CAPF.getlength(" ".join(row)); x = (W - tw) / 2; y = 20 + r * lh
        for w in row:
            col = (255, 214, 110, 255) if idx == active else ((255, 255, 255, 255) if idx < active or active < 0 else (235, 235, 235, 255))
            ds.text((x + 3, y + 5), w, font=CAPF, fill=(0, 0, 0, 200))
            dr.text((x, y), w, font=CAPF, fill=col, stroke_width=4, stroke_fill=(10, 10, 10, 255))
            x += CAPF.getlength(w + " "); idx += 1
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    out = Image.alpha_composite(sh, im)
    _capcache[key] = out
    return out

# ---------------- helpers ----------------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.68)) ** 2), 0, 1)[..., None] ** 1.2
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def lum(a): return (a[..., 0:1] * 0.3 + a[..., 1:2] * 0.59 + a[..., 2:3] * 0.11)

def grade(a, mode):
    a = a / 255.0
    if mode == "warm":
        a = ss(a * 1.04 - 0.01) * 0.6 + a * 0.4
        a = a * np.array([1.05, 1.0, 0.92], np.float32)
        a = a * (0.35 + 0.65 * VIG)
    elif mode == "mood":
        l = lum(a); a = a * 0.75 + l * 0.25
        a = ss(a * 1.08 - 0.04)
        a = a * np.array([1.02, 0.98, 1.04], np.float32) * 0.95
        a = a * (0.25 + 0.75 * VIG)
    elif mode == "blue":
        l = lum(a); a = a * 0.55 + l * 0.45
        a = ss(a * 1.05 - 0.03)
        a = a * np.array([0.86, 0.96, 1.12], np.float32) * 0.9
        a = a * (0.22 + 0.78 * VIG)
    elif mode == "sepia":
        l = lum(a); l = ss(l * 1.1 - 0.05)
        a = l * np.array([1.12, 0.95, 0.72], np.float32)
        a = a * (0.3 + 0.7 * VIG)
    return np.clip(a, 0, 1)

rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grain(a, f, amt):
    g = GRAIN[f % 6].repeat(2, 0).repeat(2, 1)[..., None]
    return a + g * amt

def zoom(a, z, cx=0.5, cy=0.42):
    if z <= 1.0001: return a
    im = Image.fromarray(a); w, h = W / z, H / z
    x0 = cx * W - w / 2; y0 = cy * H - h / 2
    x0 = min(max(0, x0), W - w); y0 = min(max(0, y0), H - h)
    return np.asarray(im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)))

# ---------------- generated scenes (rendered at half res) ----------------
hw, hh = W // 2, H // 2
gy, gx = np.mgrid[0:hh, 0:hw].astype(np.float32)
STARS = np.stack([rng.random(260) * hw, rng.random(260) * hh * 0.75, rng.random(260), rng.random(260) * 6.28], 1)
PARTS = np.stack([rng.random(70) * hw, rng.random(70) * hh, rng.random(70), rng.random(70) * 6.28], 1)

def glow_dots(img, pts, rad, col):
    for x, y, r, a in pts:
        if a <= 0.01: continue
        x0, x1 = int(max(0, x - rad * 3)), int(min(hw, x + rad * 3 + 1)); y0, y1 = int(max(0, y - rad * 3)), int(min(hh, y + rad * 3 + 1))
        if x0 >= x1 or y0 >= y1: continue
        d2 = (gx[y0:y1, x0:x1] - x) ** 2 + (gy[y0:y1, x0:x1] - y) ** 2
        img[y0:y1, x0:x1] += (np.exp(-d2 / (2 * (rad * r + 0.6) ** 2)) * a)[..., None] * col

def scene_moon(t):
    top = np.array([0.02, 0.03, 0.10]); bot = np.array([0.18, 0.08, 0.22])
    k = (gy / hh)[..., None]; img = top * (1 - k) + bot * k
    mx, my = hw * 0.62, hh * 0.27 + t * 3
    d = np.sqrt((gx - mx) ** 2 + (gy - my) ** 2)[..., None]
    img += np.exp(-d / 70) * np.array([0.35, 0.33, 0.45]) + np.exp(-d / 18) * 0.25
    img = np.where(d < 52, np.array([0.95, 0.93, 0.85]) - 0.06 * np.sin(gx[..., None] / 9) * np.cos(gy[..., None] / 7), img)
    pts = [(x, y, 0.6 + r, 0.5 + 0.5 * math.sin(t * 2.5 + p)) for x, y, r, p in STARS]
    glow_dots(img, pts[:160], 0.9, np.array([0.9, 0.9, 1.0]))
    # rising embers
    ps = [((x + 15 * math.sin(t * 0.7 + p)) % hw, (y - t * 25 * (0.5 + r)) % hh, 1.5 + r * 2, 0.5 * (0.5 + 0.5 * math.sin(t * 1.3 + p))) for x, y, r, p in PARTS[:40]]
    glow_dots(img, ps, 1.6, np.array([1.0, 0.55, 0.45]))
    # hills silhouette
    ridge = hh * 0.80 + 30 * np.sin(gx / 60 + 1) + 14 * np.sin(gx / 23)
    img = np.where((gy > ridge)[..., None], img * 0.12, img)
    return img

def scene_lanterns(t):
    k = (gy / hh)[..., None]
    img = np.array([0.08, 0.05, 0.16]) * (1 - k) + np.array([0.95, 0.45, 0.18]) * k ** 1.6
    hor = hh * 0.78
    d = np.sqrt((gx - hw / 2) ** 2 + ((gy - hor) * 1.6) ** 2)[..., None]
    img += np.exp(-d / 120) * np.array([0.6, 0.35, 0.1])
    ps = []
    for i, (x, y, r, p) in enumerate(PARTS):
        yy_ = (y + hh * 0.3 - t * (18 + 30 * r)) % (hh * 1.1)
        ps.append(((x + 10 * math.sin(t * 0.6 + p)), yy_, 1.4 + 2.2 * r, 0.8))
    glow_dots(img, ps, 3.4, np.array([1.0, 0.62, 0.25]))
    ridge = hor + 18 * np.sin(gx / 45) + 8 * np.sin(gx / 17 + 2)
    img = np.where((gy > ridge)[..., None], img * 0.1, img)
    return img

def scene_galaxy(t):
    cx, cy = hw / 2, hh * 0.45
    dx, dy = gx - cx, (gy - cy) * 1.25
    r = np.sqrt(dx ** 2 + dy ** 2) + 1e-3; th = np.arctan2(dy, dx) + t * 0.08
    arm = (np.cos(2 * (th - np.log(r) * 2.2)) * 0.5 + 0.5) ** 3
    neb = arm * np.exp(-r / 170)[...]
    img = np.zeros((hh, hw, 3)) + np.array([0.01, 0.01, 0.04])
    img += neb[..., None] * np.array([0.55, 0.30, 0.75]) + (np.exp(-r / 40) * 0.9)[..., None] * np.array([1.0, 0.85, 0.6])
    img += (arm * np.exp(-r / 300) * 0.25)[..., None] * np.array([0.2, 0.45, 0.8])
    pts = [(x, y / 0.75, 0.4 + r_, 0.35 + 0.35 * math.sin(t * 3 + p)) for x, y, r_, p in STARS]
    glow_dots(img, pts, 0.8, np.array([1, 1, 1.0]))
    return img

PAPER = None
def make_paper():
    n = rng.normal(0, 1, (hh // 8, hw // 8)); n = np.asarray(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize((hw, hh), Image.BICUBIC)) / 255.0
    base = np.array([0.93, 0.84, 0.66]) * (0.9 + 0.2 * n[..., None])
    d = np.sqrt(((gx - hw / 2) / hw) ** 2 + ((gy - hh / 2) / hh) ** 2)[..., None]
    base *= (1 - 0.9 * d ** 2)
    # ruled lines
    for yl in range(130, hh - 60, 38): base[yl:yl + 1] *= 0.9
    return base
TXTF = font("DancingScript", 52); SIGF = font("DancingScript", 34)
def paper_text_layer():
    im = Image.new("L", (hw, hh), 0); dr = ImageDraw.Draw(im)
    lines = ["Aapko aapse main", "chura to loon,", "", "shayari ko maseeha", "bana to loon..."]
    y = 250
    for ln in lines:
        if ln: dr.text(((hw - TXTF.getlength(ln)) / 2, y), ln, font=TXTF, fill=255)
        y += 62
    dr.text((hw - 110 - SIGF.getlength("~ Sahil"), y + 30), "~ Sahil", font=SIGF, fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.6))) / 255.0, 250, y + 80
PTXT = None
def scene_paper(t, dur):
    global PAPER, PTXT
    if PAPER is None: PAPER = make_paper(); PTXT = paper_text_layer()
    txt, y0, y1 = PTXT
    prog = min(1, t / (dur * 0.75))
    # reveal top-to-bottom, line by line left-to-right
    rowp = y0 + (y1 - y0) * prog
    mask = np.clip((rowp - gy) / 40, 0, 1)
    rowline = ((gy > rowp - 62) & (gy <= rowp)).astype(float)
    frac = (prog * (y1 - y0) % 62) / 62
    mask = np.where(rowline > 0, (gx < frac * hw * 1.1).astype(float) * (gy < rowp), np.clip((rowp - 62 - gy) / 1e-3, 0, 1))
    ink = (txt * mask)[..., None]
    img = PAPER * (1 - ink * 0.85) + ink * np.array([0.08, 0.05, 0.12]) * 0.85
    # candle warm flicker light from bottom-left
    fl = 0.85 + 0.1 * math.sin(t * 13) + 0.05 * math.sin(t * 29 + 1)
    d = np.sqrt((gx - hw * 0.15) ** 2 + (gy - hh * 1.0) ** 2)[..., None]
    img = img * (0.45 + 0.75 * fl * np.exp(-d / 650)) + np.exp(-d / 160) * np.array([0.9, 0.45, 0.1]) * 0.5 * fl
    return img

def upscale(img):
    a = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(a).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255.0

# mirror
MIR_IN = None
def mirror_masks():
    cx, cy, rx, ry = W / 2, H * 0.43, 360, 500
    e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    inner = np.clip((1 - e) * 60, 0, 1)
    e2 = ((xx - cx) / (rx + 46)) ** 2 + ((yy - cy) / (ry + 46)) ** 2
    outer = np.clip((1 - e2) * 60, 0, 1)
    frame = np.clip(outer - inner, 0, 1)
    ang = np.arctan2(yy - cy, xx - cx)
    gold = (0.55 + 0.45 * np.cos(ang * 2 - 0.8))[..., None] * np.array([0.95, 0.72, 0.32]) + (0.15 * np.cos(ang * 18) ** 2)[..., None]
    return inner[..., None], frame[..., None], gold, (cx, cy, rx, ry)
MM = None
def scene_mirror(spk, t):
    global MM
    if MM is None: MM = mirror_masks()
    inner, frame, gold, (cx, cy, rx, ry) = MM
    # dark wall
    k = (yy / H)[..., None]
    wall = np.array([0.10, 0.07, 0.09]) * (1 - k) + np.array([0.03, 0.02, 0.03]) * k
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)[..., None]
    wall = wall + np.exp(-d / 500) * np.array([0.25, 0.16, 0.10])
    # reflection: crop speaker around face, flip
    im = Image.fromarray((spk * 255).astype(np.uint8)).crop((230, 380, 1010, 1450)).transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((int(2 * rx + 20), int(2 * ry + 20)), Image.BILINEAR)
    refl = np.zeros((H, W, 3), np.float32); x0, y0 = int(cx - rx - 10), int(cy - ry - 10)
    refl[y0:y0 + im.height, x0:x0 + im.width] = np.asarray(im) / 255.0
    refl = refl * np.array([0.92, 0.95, 1.0]) * 0.92 + 0.03
    # shine sweep
    p = ((t * 0.35) % 1.4) - 0.2
    band = np.exp(-(((xx + yy * 0.5) / (W + H * 0.5) - p) / 0.04) ** 2)[..., None] * 0.22
    img = wall * (1 - inner - frame) + (refl + band) * inner + gold * frame
    return img

# rain overlay
DROPS = np.stack([rng.random(180) * W, rng.random(180) * H, 0.5 + rng.random(180)], 1)
def rain(img, t):
    lay = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(lay)
    for x, y, s in DROPS:
        yy_ = (y + t * 1400 * s) % (H + 200) - 100; xx_ = (x + t * 120 * s) % W
        dr.line((xx_, yy_, xx_ + 6 * s, yy_ + 55 * s), fill=int(90 * s), width=2)
    a = np.asarray(lay.filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255.0
    return img * (1 - a * 0.5) + a * np.array([0.8, 0.85, 0.95]) * 0.5

LTF1 = font("DancingScript", 96); LTF2 = font("Poppins", 34)
def lower_third(alpha):
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.text((80 + 3, 30 + 4), "Sandeep Sahil", font=LTF1, fill=(0, 0, 0, 160))
    dr.text((80, 30), "Sandeep Sahil", font=LTF1, fill=(255, 220, 140, 255))
    dr.line((84, 160, 470, 160), fill=(255, 220, 140, 220), width=3)
    dr.text((86, 175), "S H A Y A R I", font=LTF2, fill=(255, 255, 255, 230))
    a = np.asarray(im, np.float32) / 255.0; a[..., 3] *= alpha
    return a
LT = None
ENDF1 = font("PlayfairDisplay", 70); ENDF2 = font("DancingScript", 84)
def endcard():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    for i, ln in enumerate(["Aapko aapse", "main chura to loon..."]):
        dr.text(((W - ENDF1.getlength(ln)) / 2, 760 + i * 100), ln, font=ENDF1, fill=(255, 255, 255, 255))
    s = "~ Sandeep Sahil"; dr.text(((W - ENDF2.getlength(s)) / 2, 1010), s, font=ENDF2, fill=(255, 214, 120, 255))
    return np.asarray(im, np.float32) / 255.0
END = None

def paste_rgba(img, rgba, y):
    h = rgba.shape[0]; a = rgba[..., 3:4]
    img[y:y + h] = img[y:y + h] * (1 - a) + rgba[..., :3] * a
    return img

# ---------------- timeline ----------------
def speaker_mode(t):
    if 5.0 <= t < 10.2: return "sepia"
    if t >= 57.0: return "blue"
    if t >= 18.6: return "mood"
    return "warm"

GEN = [  # (start, end, name)
    (18.75, 25.75, "moon"), (25.55, 29.0, "lanterns"),
    (38.65, 44.65, "mirror"), (44.55, 51.15, "galaxy"), (51.05, 57.35, "paper")]
XF = 0.45

def render(f, spk):
    t = f / FPS
    mode = speaker_mode(t)
    # zoom: slow push in specific sections
    z = 1.0
    if 28.9 <= t < 38.7: z = 1.0 + 0.12 * (t - 28.9) / 9.8
    elif 57.3 <= t < 66: z = 1.04 + 0.08 * (t - 57.3) / 8.7
    elif 10.2 <= t < 18.7: z = 1.0 + 0.05 * (t - 10.2) / 8.5
    elif t >= 66: z = 1.12 - 0.08 * min(1, (t - 66) / 3)
    s8 = zoom(spk, z)
    img = grade(s8.astype(np.float32), mode)
    # blend grade transitions
    for tb, m0 in ((5.0, "warm"), (10.2, "sepia"), (57.0, "mood")):
        if tb <= t < tb + 0.5:
            img = img * ((t - tb) / 0.5) + grade(s8.astype(np.float32), m0) * (1 - (t - tb) / 0.5)
    if mode == "sepia":
        img = grain(img, f, 0.05) * (0.92 + 0.08 * math.sin(f * 1.7))
    if t >= 57.0: img = rain(img, t)
    # generated scenes
    for s, e, name in GEN:
        if s <= t < e:
            lt = t - s
            if name == "moon": g = upscale(scene_moon(lt))
            elif name == "lanterns": g = upscale(scene_lanterns(lt))
            elif name == "galaxy": g = upscale(scene_galaxy(lt))
            elif name == "paper": g = upscale(scene_paper(lt, e - s))
            elif name == "mirror": g = scene_mirror(grade(spk.astype(np.float32), "mood"), lt)
            g = grain(g, f, 0.015)
            a = min(1, lt / XF, (e - t) / XF)
            img = img * (1 - a) + g * a
    img = np.clip(img, 0, 1)
    # lower third
    global LT, END
    if 0.4 <= t < 5.0:
        if LT is None: LT = lower_third(1.0)
        a = min(1, (t - 0.4) / 0.5, (5.0 - t) / 0.5)
        l = LT.copy(); l[..., 3] *= a
        img = paste_rgba(img, l, 150)
    # end fade + card
    if t >= 67.8:
        k = min(1, (t - 67.8) / 1.5); img = img * (1 - 0.82 * k)
        if END is None: END = endcard()
        a = min(1, (t - 68.3) / 1.0) if t >= 68.3 else 0
        if t > TOTAL - 0.8: a *= max(0, (TOTAL - t) / 0.8); img *= max(0, (TOTAL - t) / 0.8)
        if a > 0:
            e2 = END.copy(); e2[..., 3] *= a; img = paste_rgba(img, e2, 0)
    if t < 0.4: img *= t / 0.4
    out = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    # captions (hidden on paper scene, which writes the sher itself)
    if not (51.3 <= t < 57.3):
        for c in CAPS:
            if c["s"] <= t < c["e"]:
                act = -1
                for k, (a0, a1) in enumerate(c["wt"]):
                    if a0 <= t < a1: act = k
                if t >= c["wt"][-1][1]: act = -1
                ci = caption_img(c, act)
                al = min(1, (t - c["s"]) / 0.15, (c["e"] - t) / 0.15)
                pil = Image.fromarray(out)
                if al < 1:
                    ci = ci.copy(); ci.putalpha(ci.getchannel("A").point(lambda v: int(v * al)))
                y = 1480 if not (38.65 <= t < 44.65) else 1500
                pil.paste(ci, (0, y), ci); out = np.asarray(pil)
    return out

if __name__ == "__main__":
    f0, f1, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{f0 / FPS:.4f}", "-i", BASE, "-frames:v", str(f1 - f0),
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    last = None
    for f in range(f0, f1):
        buf = rd.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        wr.stdin.write(render(f, last).tobytes())
    wr.stdin.close(); wr.wait(); rd.wait()
