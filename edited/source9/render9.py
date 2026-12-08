import sys, glob, math
sys.path.insert(1, "../v8")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render8 as r
from render8 import (W, H, FPS, FI, FT, NAVY, NAVY2, GOLD, GOLD2, INK, clamp, eout, einout, eback, prog, rrect, grad_rrect, shadow, text_img, glow,
                     set_alpha, paste_c, popv, paper_at, sparkles, icon, HAND, LOGOCARD, NAVYBG, GRAD)

SRC_DUR = 21.15
r.SRC = glob.glob("/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/edf37fb8*")[0]
r.DUR = DUR = 22.95
ROSE = (236, 112, 150)

# ---- captions ----
r.KEYS = {"dreamed.", "believed.", "empire.", "inspiring", "women", "entrepreneurs,", "founders", "leaders!", "Chandigarh", "Talks", "achievements,", "challenges",
          "journey.", "story", "empower", "thousands", "women.", "shine.", "podcast", "guest."}
groups = []; cur = []
for i, (s, e, wd) in enumerate(r.WORDS):
    cur.append(i)
    if wd[-1] in ",.!" or len(cur) >= 3 or (i + 1 < len(r.WORDS) and r.WORDS[i + 1][0] - e > 0.25):
        groups.append(cur); cur = []
if cur: groups.append(cur)
r.CAPS = [(r.WORDS[g[0]][0], r.WORDS[g[-1]][1], g, [r.word_img(r.WORDS[i][2], r.WORDS[i][2] in r.KEYS) for i in g]) for g in groups]
r.NOCAP = [(0, 3.3), (14.9, 16.12), (17.4, DUR)]

# ---- extra icons ----
def icon2(kind, s=70, col=(255, 255, 255)):
    k = s * 3; im = Image.new("RGBA", (k, k)); d = ImageDraw.Draw(im); c = col + (255,)
    if kind == "heart":
        d.ellipse([.1 * k, .18 * k, .52 * k, .58 * k], fill=c); d.ellipse([.48 * k, .18 * k, .9 * k, .58 * k], fill=c)
        d.polygon([(.13 * k, .48 * k), (.87 * k, .48 * k), (.5 * k, .9 * k)], fill=c)
    elif kind == "cloud":
        for x0, y0, x1, y1 in [(.08, .42, .44, .78), (.28, .2, .7, .62), (.55, .36, .92, .78)]: d.ellipse([x0 * k, y0 * k, x1 * k, y1 * k], fill=c)
        d.rectangle([.26 * k, .6 * k, .74 * k, .78 * k], fill=c)
    elif kind == "woman":
        d.ellipse([.33 * k, .06 * k, .67 * k, .4 * k], fill=c); d.pieslice([.26 * k, .02 * k, .74 * k, .5 * k], 180, 360, fill=c)
        d.polygon([(.5 * k, .4 * k), (.16 * k, .96 * k), (.84 * k, .96 * k)], fill=c); d.rectangle([.28 * k, .3 * k, .38 * k, .62 * k], fill=c); d.rectangle([.62 * k, .3 * k, .72 * k, .62 * k], fill=c)
    else:
        return icon(kind, s, col)
    return im.resize((s, s), Image.LANCZOS)
def circ_icon(kind, s=120, bg=GOLD, fg=NAVY):
    c = Image.new("RGBA", (s, s)); ImageDraw.Draw(c).ellipse([0, 0, s - 1, s - 1], fill=bg + (255,)); ic = icon2(kind, int(s * 0.6), fg)
    c.alpha_composite(ic, ((s - ic.width) // 2, (s - ic.height) // 2)); return shadow(c, 12, (0, 8), 100, 30)

# ---- H1 hook: She dreamed / believed / built an empire ----
SHE = text_img("SHE...", FT("Anton.ttf", 96), (120, 110, 100, 255))
HL = [(0.28, "DREAMED.", "cloud", NAVY), (1.08, "BELIEVED.", "heart", NAVY), (1.92, "BUILT AN EMPIRE.", "crown", GOLD)]
HLI = []
for _, txt, ic, col in HL:
    t = text_img(txt, FT("Anton.ttf", 150 if col == NAVY else 116), col + (255,), 5 if col == GOLD else 0, NAVY)
    HLI.append((circ_icon(ic, 130, GOLD if col == NAVY else NAVY, NAVY if col == NAVY else GOLD), shadow(t, 10, (0, 6), 70, 24)))
rb = np.random.default_rng(4); BLD = [(x, rb.uniform(120, 330), rb.uniform(90, 150)) for x in range(-20, 1100, 120)]
def H1(base, t, t0):
    q = prog(t, 1.95, 1.0)
    if q > 0:
        d = ImageDraw.Draw(base)
        for j, (x, hh, ww) in enumerate(BLD):
            h = hh * eout(clamp(q * 1.6 - j * 0.05)); top = H - 200 - h
            if h < 2: continue
            d.rectangle([x, top, x + ww, H], fill=NAVY + (255,))
            for yy in range(int(top) + 20, H - 220, 46):
                for xx in range(int(x) + 16, int(x + ww) - 20, 34): d.rectangle([xx, yy, xx + 14, yy + 20], fill=GOLD2 + (int(255 * q),))
        sparkles(base, t, q * 0.8)

    s, al = popv(t, 0.0, 0.3); paste_c(base, SHE, 540, 520, s, al)
    for i, (ts, *_r) in enumerate(HL):
        p = prog(t, ts - 0.05, 0.35)
        if p <= 0: continue
        ic, tx = HLI[i]; y = 720 + i * 210
        paste_c(base, ic, 150, y, 0.5 + 0.5 * eback(p), min(1, p * 3))
        x = 240 + tx.width / 2 + (1 - eout(p)) * 120
        paste_c(base, tx, x, y, 1, min(1, p * 3))
# ---- H2 chips ----
ROLES = [("INSPIRING WOMEN", "woman", 3.81), ("ENTREPRENEURS", "rocket", 4.74), ("FOUNDERS", "bulb", 5.99), ("BUSINESS LEADERS", "chart", 6.51)]
def chip(txt, ic):
    t = text_img(txt, FT("Anton.ttf", 70), (255, 255, 255, 255)); w = t.width + 160; h = 128
    b = grad_rrect(w, h, 64, NAVY, (48, 62, 140), True); c = Image.new("RGBA", (100, 100)); ImageDraw.Draw(c).ellipse([0, 0, 99, 99], fill=GOLD + (255,))
    c.alpha_composite(icon2(ic, 60, NAVY), (20, 20)); b.alpha_composite(c, (14, 14)); b.alpha_composite(t, (128, (h - t.height) // 2))
    return shadow(b, 18, (0, 12), 110, 40)
CHIPS = [chip(a, b) for a, b, _ in ROLES]
CALL = text_img("CALLING ALL", FT("Anton.ttf", 140), NAVY + (255,))
def H2(base, t, t0):
    s, al = popv(t, t0, 0.35); paste_c(base, CALL, 540, 560, s, al)
    for i, (_, _, ts) in enumerate(ROLES):
        p = prog(t, ts - 0.05, 0.35)
        if p <= 0: continue
        x = 540 + (-50 if i % 2 == 0 else 50); y = 800 + i * 180
        paste_c(base, CHIPS[i], x + (1 - eout(p)) * (600 if i % 2 else -600), y, 0.9 + 0.1 * eback(p), min(1, p * 3), (i % 2 * 2 - 1) * 1.5)
    q = prog(t, 4.41, 0.3)
    if q > 0: sparkles(base, t, q * 0.6, ROSE)

# ---- H3 journey roadmap ----
PATH = r.bez((300, 1620), (1150, 1350), (-100, 1000), (560, 640))
NODES = [(0.14, "ACHIEVEMENTS", 10.51), (0.5, "CHALLENGES", 11.64), (0.86, "JOURNEY", 12.87)]
NL = [shadow(text_img(n, FT("Anton.ttf", 78), NAVY + (255,)), 8, (0, 4), 60, 20) for _, n, _ in NODES]
TROPHY = glow(icon("trophy", 220, GOLD), (255, 200, 60), 30, 1)
SHARE = text_img("SHARE YOUR", FT("Anton.ttf", 92), (120, 110, 100, 255))
def H3(base, t, t0):
    s, al = popv(t, t0, 0.3); paste_c(base, SHARE, 540, 330, s, al)
    p = prog(t, t0, 3.0); n = int(len(PATH) * (0.08 + 0.92 * einout(p))); pts = PATH[:max(2, n)]
    d = ImageDraw.Draw(base)
    d.line([(x + 6, y + 10) for x, y in pts], fill=(120, 100, 70, 70), width=30, joint="curve"); d.line(pts, fill=NAVY + (255,), width=26, joint="curve")
    for j in range(0, len(pts) - 1, 8): d.line([pts[j], pts[min(j + 3, len(pts) - 1)]], fill=GOLD + (255,), width=6)
    for k, (fr, name, ts) in enumerate(NODES):
        q = prog(t, ts - 0.05, 0.35)
        if q <= 0: continue
        x, y = PATH[int(fr * (len(PATH) - 1))]; rr = 36 * eback(q)
        d.ellipse([x - rr - 8, y - rr - 8, x + rr + 8, y + rr + 8], fill=(255, 255, 255, 255)); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=GOLD + (255,))
        paste_c(base, NL[k], x + (250 if x < 540 else -250), y, 0.7 + 0.3 * eback(q), min(1, q * 3))
    q = prog(t, 13.3, 0.45)
    if q > 0: paste_c(base, TROPHY, 560, 500, 0.5 + 0.5 * eback(q), min(1, q * 3)); sparkles(base, t, q * 0.7)

# ---- H4 empower thousands ----
T1 = text_img("YOUR STORY COULD", FT("Anton.ttf", 96), NAVY + (255,))
T2 = glow(text_img("EMPOWER", FT("Anton.ttf", 170), GOLD + (255,)), (255, 190, 30), 14, 1)
T3 = shadow(text_img("THOUSANDS", FT("Anton.ttf", 150), (255, 255, 255, 255)), 10, (0, 6), 130, 24)
WOFF = icon2("woman", 92, (175, 165, 150)); WON = icon2("woman", 92, NAVY); WROSE = icon2("woman", 92, ROSE)
def H4(base, t, t0):
    s, al = popv(t, t0, 0.3); paste_c(base, T1, 540, 470, s, al)
    s, al = popv(t, 14.95, 0.35); paste_c(base, T2, 540, 630, s, al)
    q = prog(t, 14.9, 1.1)
    for j in range(24):
        cx = 540 + (j % 6 - 2.5) * 140; cy = 860 + (j // 6) * 150
        on = q * 24 > (j * 7) % 24 + 0.0
        ic = (WROSE if j % 3 == 0 else WON) if on else WOFF
        sc = 1.0 + (0.12 if on and q * 24 - (j * 7) % 24 < 2 else 0)
        paste_c(base, ic, cx, cy, sc)
    p = prog(t, 15.61, 0.35)
    if p > 0:
        bd = grad_rrect(T3.width + 60, T3.height - 40, 40, NAVY, (60, 80, 170), True); bd = shadow(bd, 16, (0, 10), 110, 30)
        paste_c(base, bd, 540, 1520, 0.6 + 0.4 * eback(p), min(1, p * 3), -2); paste_c(base, T3, 540, 1510, 0.6 + 0.4 * eback(p), min(1, p * 3), -2)

# ---- H5 time to shine (navy kinetic) ----
KL = [(17.42, "IT'S YOUR", (255, 255, 255), 150), (17.8, "TIME", (255, 255, 255), 300), (18.45, "TO SHINE.", GOLD2, 210)]
KLI = [text_img(s, FT("Anton.ttf", sz), c + (255,)) for _, s, c, sz in KL]; KLI[2] = glow(KLI[2], (255, 190, 30), 26, 2)
def H5(base, t, t0):
    base.alpha_composite(NAVYBG)
    q = prog(t, 18.45, 0.5)
    if q > 0:
        rays = Image.new("RGBA", (1400, 1400)); d = ImageDraw.Draw(rays)
        for j in range(20):
            a = j * math.pi / 10 + t * 0.5; d.polygon([(700, 700), (700 + 760 * math.cos(a - .05), 700 + 760 * math.sin(a - .05)), (700 + 760 * math.cos(a + .05), 700 + 760 * math.sin(a + .05))], fill=(255, 210, 90, 70))
        rays = rays.filter(ImageFilter.GaussianBlur(10)); paste_c(base, rays, 540, 1150, 0.6 + 0.4 * eout(q), q)
    for i, (ts, *_r) in enumerate(KL):
        p = prog(t, ts - 0.05, 0.3)
        if p <= 0: continue
        y = [700, 900, 1150][i]; paste_c(base, KLI[i], 540, y, 1.3 - 0.3 * eout(p), min(1, p * 3), 0, (1 - p) * 10)
    sparkles(base, t, max(0.25, q))

BROLL = [(3.28, 7.8, H2), (9.98, 14.15, H3), (14.19, 16.12, H4), (17.42, 19.1, H5)]


# ---- talking-head hook (speaker stays on screen) ----
def _spot():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((X - 250) / 430) ** 2 + ((Y - 930) / 560) ** 2)
    a = np.clip((d - 0.55) / 0.9, 0, 1) ** 1.3 * 175
    g = np.clip((Y - 1180) / 420, 0, 1) * 215
    a = np.maximum(a, g)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 0] = 6; arr[..., 1] = 8; arr[..., 2] = 22; arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")
SPOT = _spot()
def big(txt, size, col, gl=False):
    t = text_img(txt, FT("Anton.ttf", size), col + (255,))
    if gl: t = glow(t, (255, 180, 20), 22, 2)
    return shadow(t, 14, (0, 8), 190, 30)
SHE2 = big("SHE", 120, (255, 255, 255))
HK = [(0.28, 1.06, [(big("DREAMED.", 250, (255, 255, 255)), 1560)]),
      (1.08, 1.90, [(big("BELIEVED.", 250, (255, 255, 255)), 1560)]),
      (1.92, 3.40, [(big("BUILT AN", 170, (255, 255, 255)), 1440), (big("EMPIRE.", 270, GOLD2, True), 1640)])]
def hook(base, t):
    if t >= 3.45: return
    fade = 1 - prog(t, 3.15, 0.3)
    base.alpha_composite(set_alpha(SPOT, fade))
    s, al = popv(t, 0.0, 0.25); paste_c(base, SHE2, 540, 1290 if t < 1.92 else 1270, s, al * fade)
    for ts, te, items in HK:
        if not (ts - 0.02 <= t < te): continue
        for k, (im, cy) in enumerate(items):
            st = ts + (0.48 if k == 1 else 0)
            p = prog(t, st, 0.16)
            if p <= 0: continue
            sc = 1.9 - 0.9 * eout(p); sh = 10 * math.exp(-(t - st) * 14) * math.sin(t * 90)
            paste_c(base, im, 540 + sh, cy, sc, min(1, p * 2.5) * fade, 0, (1 - p) * 6)
    # impact flashes
    fl = 0
    for ts, a0 in [(0.0, 0.9), (0.28, 0.35), (1.08, 0.35), (1.92, 0.45), (2.40, 0.6)]:
        if t >= ts: fl = max(fl, a0 * math.exp(-(t - ts) * 12))
    if fl > 0.01:
        col = (255, 215, 120) if t >= 1.92 else (255, 255, 255)
        base.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * fl),)))
    if t >= 2.4: sparkles(base, t, clamp((t - 2.4) * 3) * fade)

# ---- interactions ----
def poll_card():
    w, h = 640, 370; c = rrect(w, h, 40, (255, 255, 255, 250)); t = text_img("Ready to share your story?", FI("black", 40), INK + (255,)); c.alpha_composite(t, ((w - t.width) // 2, 30)); return c
POLLC = poll_card()
def poll(base, t, t0, t1, tap, cx=720, cy=1160):
    p = prog(t, t0, 0.35); out = prog(t, t1 - 0.25, 0.25)
    if p <= 0 or out >= 1: return
    c = POLLC.copy(); d = ImageDraw.Draw(c); q = eout(prog(t, tap, 0.6)); top = 125
    for j, (lab, pc) in enumerate([("YES, I'M IN!", 92), ("MAYBE LATER", 8)]):
        y = top + j * 112; d.rounded_rectangle([36, y, 604, y + 88], 44, fill=(240, 240, 245))
        if q > 0:
            fw = 36 + int(568 * pc / 100 * q); d.rounded_rectangle([36, y, max(124, fw), y + 88], 44, fill=GOLD if j == 0 else (200, 205, 220))
            d.text((570, y + 44), f"{int(pc * q)}%", font=FI("black", 36), fill=NAVY, anchor="rm")
        d.text((72, y + 44), lab, font=FI("black", 36), fill=NAVY, anchor="lm")
    paste_c(base, shadow(c, 26, (0, 18), 110, 60), cx, cy, (0.7 + 0.3 * eback(p)) * (1 - 0.15 * out), min(1, p * 3) * (1 - out), -2)
    tx, ty = cx - 140, cy - 185 + top + 44   # YES bar target
    hp = prog(t, tap - 0.45, 0.45)
    if 0 < hp and t < tap + 0.5:
        hx = tx + 360 * (1 - eout(hp)); hy = ty + 360 * (1 - eout(hp)); paste_c(base, HAND, hx + 25, hy + 56, 0.85 if tap - 0.02 < t < tap + 0.12 else 1)
        if t > tap:
            rr = 30 + 260 * (t - tap); ImageDraw.Draw(base).ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=(255, 255, 255, int(255 * clamp(1 - (t - tap) * 2.5))), width=6)
def tag_card():
    w, h = 720, 170; c = rrect(w, h, 85, (255, 255, 255, 250)); ci = Image.new("RGBA", (130, 130)); ImageDraw.Draw(ci).ellipse([0, 0, 129, 129], fill=GOLD + (255,))
    ci.alpha_composite(icon("at", 100, NAVY), (15, 13)); c.alpha_composite(ci, (20, 20))
    c.alpha_composite(text_img("Tag a woman founder", FI("black", 48), INK + (255,)), (168, 20)); c.alpha_composite(text_img("who inspires you", FI("semi", 36), (90, 90, 110, 255)), (170, 88))
    return shadow(c, 24, (0, 14), 110, 50)
TAGC = tag_card()
def tag(base, t, t0, t1, cx=680, cy=1180):
    p = prog(t, t0, 0.4); out = prog(t, t1 - 0.25, 0.25)
    if p <= 0 or out >= 1: return
    wob = math.sin((t - t0) * 9) * 2.5 * clamp(1 - (t - t0) / 1.2)
    paste_c(base, TAGC, cx, cy, (0.6 + 0.4 * eback(p)) * (1 - 0.15 * out), min(1, p * 3) * (1 - out), wob)

# ---- CTA ----
def btn():
    t = text_img("BOOK YOUR PODCAST SESSION", FT("Anton.ttf", 64), NAVY + (255,)); b = grad_rrect(t.width + 110, 130, 65, (255, 205, 60), (238, 160, 10), True)
    b.alpha_composite(t, ((b.width - t.width) // 2, (130 - t.height) // 2)); return shadow(b, 20, (0, 12), 140, 40)
BTN = btn()
BE1 = shadow(text_img("BE OUR NEXT", FT("Anton.ttf", 96), (255, 255, 255, 255)), 10, (0, 5), 150, 24)
BE2 = shadow(glow(text_img("PODCAST GUEST", FT("Anton.ttf", 140), GOLD2 + (255,)), (255, 190, 30), 16, 1), 10, (0, 5), 150, 24)
SUBC = shadow(text_img("Chandigarh Talks invites you", FI("semi", 44), (230, 232, 245, 255)), 8, (0, 4), 150, 20)
def cta(base, t):
    t0 = 19.12
    if t < t0: return
    p = prog(t, t0, 0.5); base.alpha_composite(set_alpha(GRAD, p))
    q = prog(t, 19.25, 0.4); paste_c(base, BE1, 540, 1250, 0.7 + 0.3 * eback(q), min(1, q * 3))
    q = prog(t, 19.6, 0.4); paste_c(base, BE2, 540, 1385, 0.7 + 0.3 * eback(q), min(1, q * 3))
    tap = 21.6; q = prog(t, 20.3, 0.4); pul = 1 + 0.03 * math.sin(t * 7) if t < tap else (0.92 if t < tap + 0.12 else 1.0)
    paste_c(base, BTN, 540, 1590, (0.7 + 0.3 * eback(q)) * pul, min(1, q * 3))
    q = prog(t, 20.6, 0.4); paste_c(base, SUBC, 540, 1730, 1, min(1, q * 3))
    hp = prog(t, tap - 0.5, 0.5)
    if hp > 0:
        hx = 960 - 300 * eout(hp); hy = 1850 - 230 * eout(hp); paste_c(base, HAND, hx + 40, hy + 50, 0.88 if tap - 0.02 < t < tap + 0.14 else 1)
        if t > tap:
            rr = 30 + 300 * (t - tap); ImageDraw.Draw(base).ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=(255, 255, 255, int(255 * clamp(1 - (t - tap) * 2))), width=6)
    sparkles(base, t, 0.35 * prog(t, 19.6, 0.5))

def render(fr, t, fi):
    base = Image.fromarray(r.treat(fr, t)).convert("RGBA")
    for s, e, fn in BROLL:
        if s - 0.01 <= t < e + 0.22:
            bg = Image.new("RGBA", (W, H)) if fn is H5 else paper_at(t)
            fn(bg, t, s)
            pi = 1.0 if s == 0 else prog(t, s, 0.22); po = prog(t, e, 0.22); al = eout(pi) * (1 - po)
            sc = (1.08 - 0.08 * eout(pi)) * (1 + 0.05 * po)
            if abs(sc - 1) > 1e-3:
                bg = bg.resize((int(W * sc), int(H * sc)), Image.BILINEAR); ox, oy = (bg.width - W) // 2, (bg.height - H) // 2; bg = bg.crop((ox, oy, ox + W, oy + H))
            if al < 1: bg = bg.filter(ImageFilter.GaussianBlur((1 - al) * 12)); base = Image.blend(base, bg, al)
            else: base = bg
    hook(base, t)
    poll(base, t, 7.85, 9.95, 8.95)
    tag(base, t, 16.15, 17.45)
    cta(base, t)
    r.draw_caps(base, t, 1600 if not any(s <= t < e for s, e, _ in BROLL) else 1730)
    arr = np.asarray(base.convert("RGB"))
    if t > DUR - 0.35: arr = (arr * clamp((DUR - t) / 0.35)).astype(np.uint8)
    return np.ascontiguousarray(arr)
r.render = render

_frames = r.frames
def frames(a, b):
    last = None; n = a
    for fi, fr in _frames(a, b):
        last = fr; n = fi + 1; yield fi, fr
    if last is None:  # chunk begins after source end
        for fi, fr in _frames(int(SRC_DUR * FPS) - 2, int(SRC_DUR * FPS) - 1): last = fr
    for fi in range(n, b): yield fi, last
r.frames = frames

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for ts in sys.argv[2].split(","):
            t = float(ts); fi = int(t * FPS)
            for _, fr in frames(fi, fi + 1): Image.fromarray(render(fr, t, fi)).save(f"s_{t:05.2f}.jpg", quality=88)
    else: r.main()
