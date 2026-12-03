import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from common3 import *

SRC = "/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/141a7343-04.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else "video3.mp4"
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
SRC_DUR = 30.55; HOLD = 1.2
CUTS = [(5.05, 5.52), (24.70, 25.06)]
SEGS = []; _s = 0.0
for a, b in CUTS: SEGS.append((_s, a)); _s = b
SEGS.append((_s, SRC_DUR))
OUT_DUR = sum(b - a for a, b in SEGS) + HOLD
def src_time(t):
    acc = 0
    for a, b in SEGS:
        if t < acc + (b - a): return a + (t - acc)
        acc += b - a
    return SRC_DUR + (t - acc)  # hold region: ts continues (frame frozen)
BLUE = (66, 133, 244); PURPLE = (94, 53, 177); TEAL = (0, 137, 123); ORG = (232, 113, 10)

# ---------- tracking ----------
M = np.load("masks320.npy"); NF = len(M)
xs = []
for m in M:
    b = m > 128; rows = np.where(b.any(1))[0]
    if len(rows) == 0: xs.append(xs[-1] if xs else .5); continue
    top = rows[0]; cols = np.where(b[top:top + 40].any(0))[0]
    xs.append(cols.mean() / 320 if len(cols) else .5)
k = 31; FXS = np.convolve(np.pad(xs, k // 2, mode="edge"), np.ones(k) / k, "valid")

# ---------- card ----------
CW0, CH0 = 780, 1386
MASK = rrect(CW0, CH0, 54, (255, 255, 255, 255)).split()[3]
def card_state(ts):
    # (scale, cy)
    keys = [(0, 1.0, 1010), (6.95, 1.0, 1010), (7.45, 0.74, 1190), (18.45, 0.74, 1190), (18.95, 0.86, 1060), (27.35, 0.86, 1060), (27.8, 1.0, 1010)]
    for (t0, s0, y0), (t1, s1, y1) in zip(keys, keys[1:]):
        if t0 <= ts <= t1:
            p = einout((ts - t0) / (t1 - t0)); return s0 + (s1 - s0) * p, y0 + (y1 - y0) * p
    return keys[-1][1], keys[-1][2]
def zoom_at(ts):
    keys = [(0, 1.30), (2.6, 1.32), (2.75, 1.38), (5.55, 1.38), (5.62, 1.22), (6.9, 1.28), (18.5, 1.30), (18.6, 1.24), (24.6, 1.28), (25.1, 1.36),
            (27.4, 1.36), (27.5, 1.24), (31.8, 1.30)]
    for (t0, z0), (t1, z1) in zip(keys, keys[1:]):
        if t0 <= ts <= t1:
            d = t1 - t0; return z0 + (z1 - z0) * (einout((ts - t0) / d) if d > 0.3 else eout((ts - t0) / d))
    return keys[-1][1]

def make_cta(l1, l2a, l2b, l2c):
    im = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
    a = text_img(l1, F("bold", 44), INK)
    b1 = text_img(l2a, F("med", 36), (90, 92, 104)); b2 = text_img(l2b, F("xbi", 36), ORANGE); b3 = text_img(l2c, F("med", 36), (90, 92, 104))
    im.alpha_composite(a, ((W - a.width) // 2, 10))
    tw = b1.width + b2.width + b3.width - 40; x = (W - tw) // 2
    im.alpha_composite(b1, (x, 72)); im.alpha_composite(b2, (x + b1.width - 20, 72)); im.alpha_composite(b3, (x + b1.width + b2.width - 40, 72))
    return im
CTA1 = make_cta("Follow & Save karo", "aise aur ", "SEO tips", " ke liye")
CTA2 = make_cta("Comment mein batao", "", "Haan ya Nahi?", "")

def make_panel(tag, title, sub):
    w, h = CW0 - 120, 540
    p = grad_rrect(w, h, 46, (30, 46, 140), (8, 12, 40))
    arr = np.array(p).astype(np.float32); xx = np.arange(w); stripe = (np.sin(xx / w * np.pi * 14) * 0.5 + 0.5) ** 6 * 26
    arr[..., :3] = np.clip(arr[..., :3] + stripe[None, :, None], 0, 255); p = Image.fromarray(arr.astype(np.uint8), "RGBA")
    p.alpha_composite(rrect(w, h, 46, (0, 0, 0, 0), (120, 150, 255, 140), 3))
    p.alpha_composite(text_img(tag, F("semi", 30), (170, 185, 255)), (50, 56))
    y = 130
    for ln, fnt, col in title:
        tt = text_img(ln, fnt, col); p.alpha_composite(tt, ((w - tt.width) // 2, y)); y += tt.height - 22
    s = text_img(sub, F("semi", 38), (255, 255, 255)); p.alpha_composite(s, ((w - s.width) // 2, h - 112))
    return shadow(p, 30, (0, 24), 120, 80)[0]
PANEL = make_panel("FREE TOOL  •  BY GOOGLE", [("Google", F("semi", 64), (255, 255, 255)), ("Search", F("xbi", 108), LIME), ("Console", F("xbi", 108), LIME)], "website ka report card")

# ---------- hook assets ----------
def snippet():
    b = rrect(660, 190, 26, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    d.ellipse([22, 22, 62, 62], fill=(230, 236, 250)); d.text((34, 26), "A", font=F("bold", 28), fill=BLUE)
    b.alpha_composite(text_img("Aapki Website", F("semi", 26), INK), (66, 6)); b.alpha_composite(text_img("aapkiwebsite.com", F("med", 22), (100, 100, 110)), (66, 36))
    b.alpha_composite(text_img("Best SEO Course in Hindi – Aapki Website", F("bold", 32), (26, 13, 171)), (12, 72))
    d.rounded_rectangle([24, 140, 560, 152], 6, fill=(225, 226, 232)); d.rounded_rectangle([24, 162, 420, 174], 6, fill=(225, 226, 232))
    return shadow(b, 22, (0, 14), 90, 50)[0]
SNIP = snippet()
def live_pill():
    t = text_img("Google pe show ho rahi hai ✓", F("bold", 28), (255, 255, 255)); b = rrect(t.width + 30, 58, 29, (34, 160, 90, 255)); b.alpha_composite(t, (15, (58 - t.height) // 2))
    return shadow(b, 12, (0, 8), 80, 30)[0]
LIVE = live_pill()
def q_pill(txt, col=(20, 20, 26)):
    t = text_img(txt, F("black", 36), (255, 255, 255)); b = rrect(t.width + 40, 72, 36, col + (255,)); b.alpha_composite(t, (20, (72 - t.height) // 2))
    return shadow(b, 14, (0, 10), 90, 30)[0]
def cursor_img():
    s = 3; im = Image.new("RGBA", (60 * s, 80 * s)); d = ImageDraw.Draw(im)
    pts = [(4, 4), (4, 62), (18, 49), (28, 72), (38, 67), (28, 45), (46, 45)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=(20, 20, 26), outline=(255, 255, 255), width=4 * s)
    return shadow(im.resize((60, 80), Image.LANCZOS), 6, (2, 4), 90, 16)[0]
CURSOR = cursor_img()
QMARK = text_img("?", F("blacki", 300), ORANGE, 10, (255, 255, 255), 10)

# ---------- dashboard ----------
DW, DH = 920, 720
TILES = [("Total clicks", BLUE), ("Total impressions", PURPLE), ("Average CTR", TEAL), ("Average position", ORG)]
QUERIES = [("seo course in hindi", "412", "9.8K"), ("seo kya hai", "305", "14.2K"), ("google search console", "268", "11.5K"), ("free seo tools", "163", "13.1K")]
def dash_base():
    b = rrect(DW, DH, 30, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    ic = grad_rrect(54, 54, 14, BLUE, PURPLE); di = ImageDraw.Draw(ic)
    for i, hgt in enumerate([14, 26, 36]): di.rounded_rectangle([12 + i * 11, 42 - hgt, 19 + i * 11, 42], 2, fill=(255, 255, 255))
    b.alpha_composite(ic, (26, 22))
    b.alpha_composite(text_img("Search Console", F("bold", 32), INK), (82, 12)); b.alpha_composite(text_img("Performance  •  Last 3 months", F("med", 22), (110, 110, 120)), (82, 50))
    d.line([20, 96, DW - 20, 96], fill=(232, 232, 238), width=2)
    # chart frame
    for i in range(4): d.line([30, 300 + i * 40, DW - 30, 300 + i * 40], fill=(240, 240, 245), width=2)
    # table header
    b.alpha_composite(text_img("Top queries", F("bold", 24), (90, 90, 100)), (28, 430))
    b.alpha_composite(text_img("Clicks", F("bold", 24), (90, 90, 100)), (DW - 290, 430)); b.alpha_composite(text_img("Impr.", F("bold", 24), (90, 90, 100)), (DW - 150, 430))
    d.line([20, 478, DW - 20, 478], fill=(232, 232, 238), width=2)
    for i, (q, c, im) in enumerate(QUERIES):
        y = 486 + i * 56
        b.alpha_composite(text_img(q, F("med", 28), INK), (28, y - 6)); b.alpha_composite(text_img(c, F("semi", 28), INK), (DW - 290, y - 6)); b.alpha_composite(text_img(im, F("semi", 28), INK), (DW - 150, y - 6))
        if i < 3: d.line([20, y + 52, DW - 20, y + 52], fill=(244, 244, 248), width=1)
    return b
DBASE = dash_base()
_tile_cache = {}
def tile(i, val, active):
    key = (i, val, active)
    if key in _tile_cache: return _tile_cache[key]
    name, col = TILES[i]; w, h = 206, 150
    b = rrect(w, h, 18, col + (255,) if active else (248, 248, 251, 255), None if active else (226, 226, 234, 255), 0 if active else 2)
    fc = (255, 255, 255) if active else (90, 90, 100)
    b.alpha_composite(text_img(name, F("semi", 21), fc), (6, 6)); b.alpha_composite(text_img(val, F("black", 50), (255, 255, 255) if active else INK), (6, 52))
    _tile_cache[key] = b; return b
# chart series (normalized 0..1)
rng = np.random.default_rng(5); n = 60
CL = np.clip(0.25 + np.cumsum(rng.normal(0.008, 0.03, n)), 0.05, 0.95); IM = np.clip(0.35 + np.cumsum(rng.normal(0.009, 0.025, n)), 0.05, 0.95)
def draw_chart(d, p_blue, p_purp, s=2):
    x0, x1, y0, y1 = 30, DW - 30, 290, 410
    for ser, p, col in [(IM, p_purp, PURPLE), (CL, p_blue, BLUE)]:
        m = int(n * p)
        if m < 2: continue
        pts = [((x0 + (x1 - x0) * j / (n - 1)) * s, (y1 - (y1 - y0) * ser[j]) * s) for j in range(m)]
        d.line(pts, fill=col, width=5 * s, joint="curve")
def num_fmt(v, kind):
    if kind == 0: return f"{int(v):,}"
    if kind == 1: return f"{v / 1000:.1f}K"
    if kind == 2: return f"{v:.1f}%"
    return f"{v:.1f}"
def dashboard(ts):
    b = DBASE.copy()
    # chart via supersampled layer
    pb = eout(prog(ts, 12.9, 1.4)); pp = eout(prog(ts, 14.8, 1.2))
    if pb > 0 or pp > 0:
        L = Image.new("RGBA", (DW * 2, DH * 2)); draw_chart(ImageDraw.Draw(L), pb, pp); b.alpha_composite(L.resize((DW, DH), Image.LANCZOS))
    # query highlights
    for i in range(4):
        st = 9.85 + i * 0.6
        a = prog(ts, st, 0.2) * (1 - prog(ts, 12.85, 0.3))
        if a > 0:
            y = 486 + i * 56 - 4
            hl = Image.new("RGBA", (DW - 40, 54), (255, 138, 61, int(40 * a))); dd = ImageDraw.Draw(hl); dd.rectangle([0, 0, 6, 54], fill=(255, 138, 61, int(255 * a)))
            b.alpha_composite(hl, (20, y))
    vals = [(12.9, 0.9, 0, 1248, 0), (14.82, 0.7, 0, 48600, 1), (15.9, 0.8, 0, 2.6, 2), (16.3, 1.2, 24, 8.4, 3)]
    for i, (st, du, v0, v1, kd) in enumerate(vals):
        p = eout(prog(ts, st, du)); v = v0 + (v1 - v0) * p
        active = ts >= st and not (i == 2)
        im = tile(i, num_fmt(v, kd) if ts >= st else "—", active)
        hl_on = {0: (12.9, 14.8), 1: (14.82, 15.9), 3: (16.3, 18.5)}.get(i)
        sc = 1.0
        if hl_on and hl_on[0] <= ts < hl_on[1] + 0.2: sc = 1 + 0.07 * eback(prog(ts, hl_on[0], 0.3)) * (1 - prog(ts, hl_on[1], 0.2))
        x = 22 + i * 222 + 103; y = 112 + 75
        if sc > 1.001:
            ring = rrect(222, 166, 24, (0, 0, 0, 0), TILES[i][1] + (255,), 5); paste_c(b, ring, x, y, sc)
        paste_c(b, im, x, y, sc)
    return shadow(b, 30, (0, 18), 100, 60)[0]
def cursor_pos(ts):
    # (time, x, y) in dashboard coords; returns pos and click flag
    keys = [(9.6, DW + 60, 720), (9.85, 300, 500), (10.45, 320, 556), (11.05, 340, 612), (11.65, 330, 668), (12.6, 330, 668),
            (12.9, 120, 200), (14.6, 120, 200), (14.82, 340, 200), (16.0, 340, 200), (16.3, 790, 200), (18.3, 790, 200)]
    if ts < keys[0][0] or ts > 18.4: return None
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
        if t0 <= ts <= t1:
            p = einout((ts - t0) / (t1 - t0))
            return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    return keys[-1][1], keys[-1][2]
CLICKS = [9.85, 10.45, 11.05, 11.65, 12.9, 14.82, 16.3]

# ---------- takeaway assets ----------
def app_tile():
    s = 170; b = grad_rrect(s, s, 40, BLUE, PURPLE); d = ImageDraw.Draw(b)
    for i, hgt in enumerate([40, 70, 100]): d.rounded_rectangle([40 + i * 34, 130 - hgt, 64 + i * 34, 130], 6, fill=(255, 255, 255))
    b.alpha_composite(rrect(s, s, 40, (0, 0, 0, 0), (255, 255, 255, 90), 3))
    out = Image.new("RGBA", (360, 250)); out.alpha_composite(b, ((360 - s) // 2, 0))
    t = text_img("Search Console", F("bold", 34), INK); out.alpha_composite(t, ((360 - t.width) // 2, s + 8))
    return shadow(out, 18, (0, 12), 70, 40)[0]
APPT = app_tile()
def check_badge(s=64):
    b = rrect(s, s, s // 2, (34, 197, 94, 255)); t = text_img("✓", F("black", int(s * 0.7)), (255, 255, 255)); b.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 + 2))
    return shadow(b, 8, (0, 5), 90, 20)[0]
CHECK = check_badge(); CHECKS = check_badge(48)
def seo_chip():
    t = text_img("Learning SEO", F("bold", 36), INK); b = rrect(t.width + 100, 80, 40, (255, 255, 255, 255))
    ic = grad_rrect(60, 60, 30, (52, 168, 83), (16, 120, 60)); di = ImageDraw.Draw(ic); di.ellipse([14, 12, 38, 36], outline=(255, 255, 255), width=5); di.line([34, 33, 46, 46], fill=(255, 255, 255), width=6)
    b.alpha_composite(ic, (10, 10)); b.alpha_composite(t, (78, (80 - t.height) // 2)); return shadow(b, 16, (0, 10), 80, 40)[0]
SEOCHIP = seo_chip()
def website_card():
    b = rrect(300, 250, 24, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, 299, 44], 24, fill=(238, 239, 244)); d.rectangle([0, 24, 299, 44], fill=(238, 239, 244))
    for i, c in enumerate([(255, 95, 87), (255, 189, 46), (40, 200, 64)]): d.ellipse([16 + i * 24, 15, 30 + i * 24, 29], fill=c)
    d.rounded_rectangle([20, 62, 280, 120], 10, fill=(200, 215, 245)); d.rounded_rectangle([20, 134, 200, 148], 6, fill=(225, 226, 232)); d.rounded_rectangle([20, 158, 250, 172], 6, fill=(225, 226, 232))
    b.alpha_composite(text_img("Website banana", F("bold", 30), INK), (10, 186))
    return shadow(b, 18, (0, 12), 90, 40)[0]
WEBC = website_card()
def perf_card(p):
    b = rrect(300, 250, 24, (255, 255, 255, 255)); L = Image.new("RGBA", (600, 500)); d = ImageDraw.Draw(L)
    pts = [(40, 330), (110, 290), (170, 305), (240, 230), (310, 245), (380, 170), (450, 150), (540, 80)]
    m = max(2, int(len(pts) * p + 0.999)); seg = pts[:m]
    if p > 0: d.line(seg, fill=(34, 160, 90), width=14, joint="curve")
    b.alpha_composite(L.resize((300, 250), Image.LANCZOS))
    b.alpha_composite(text_img("Performance track", F("bold", 28), INK), (10, 186))
    return shadow(b, 18, (0, 12), 90, 40)[0]
PERF = [perf_card(i / 20) for i in range(21)]

# ---------- poll ----------
def poll_head():
    t = text_img("Kya aapne Search Console use kiya hai?", F("bold", 34), INK); b = rrect(t.width + 60, 96, 28, (255, 255, 255, 255)); b.alpha_composite(t, (30, (96 - t.height) // 2))
    return shadow(b, 18, (0, 10), 80, 40)[0]
def poll_btn(txt, col):
    t = text_img(txt, F("black", 40), (255, 255, 255)); b = rrect(300, 92, 46, col + (255,)); b.alpha_composite(t, ((300 - t.width) // 2, (92 - t.height) // 2))
    return shadow(b, 16, (0, 10), 90, 40)[0]
POLLH = poll_head(); YES = poll_btn("Haan ✓", (34, 160, 90)); NO = poll_btn("Abhi nahi", (20, 20, 26))

# ---------- captions ----------
GROUPS = [
    (0.27, 1.30, "Aapki website*"), (1.30, 2.48, "Google* pe show ho rahi hai"),
    (2.65, 3.76, "lekin kitne log"), (3.91, 4.97, "uspe click* kar rahe hain"),
    (5.62, 6.75, "ye kaise pata chalega?*"),
    (8.62, 9.45, "ki help se aap dekh sakte hain"),
    (9.60, 11.28, "ki log kin keywords*"), (11.35, 12.75, "se website par aa rahe hain"),
    (12.90, 14.75, "kitne clicks* mile hain"), (14.81, 15.60, "kitni baar show* hui"),
    (15.90, 17.05, "aur Google pe uski"), (17.05, 18.38, "average position* kya hai"),
    (18.61, 20.00, "agar aap SEO* seekh rahe hain"), (20.15, 21.40, "toh Google Search Console*"), (21.48, 22.52, "use karna zaroor* seekhiye"),
    (22.87, 24.62, "kyunki website banana hi nahi"), (25.14, 26.30, "uski performance*"), (26.33, 27.32, "track* karna bhi zaroori hai"),
    (27.48, 28.45, "kya aapne kabhi"), (28.45, 29.30, "Google Search Console*"), (29.30, 31.75, "use kiya hai?*"),
]
FW = F("black", 70); FK = F("blacki", 76)
CAPS = []
for a, b, txt in GROUPS:
    words = txt.split(); ims = []
    for wd in words:
        k = wd.endswith("*"); wd = wd.rstrip("*")
        ims.append((text_img(wd, FK if k else FW, LIME if k else (255, 255, 255), 7, (10, 10, 16), 6), k))
    L = [len(w.rstrip("*")) + 2 for w in words]; tot = sum(L); acc = 0; times = []
    span = min(b - a, 2.0)
    for l in L: times.append(a + span * 0.85 * acc / tot); acc += l
    lines = [[]]; lw = 0
    for i, (im, kk) in enumerate(ims):
        w = im.width - 22
        if lines[-1] and lw + w > 660: lines.append([]); lw = 0
        lines[-1].append(i); lw += w + 6
    CAPS.append((a, b, ims, times, lines))
def draw_caps(base, ts, cx, cy, s):
    for a, b, ims, times, lines in CAPS:
        if not (a - 0.05 <= ts < b + 0.18): continue
        out = prog(ts, b + 0.02, 0.16) if ts > b else 0
        y = cy - (len(lines) - 1) * 44 * s
        for ln in lines:
            ws = [(ims[i][0].width - 22) * s for i in ln]; tw = sum(ws) + 6 * (len(ln) - 1); x = cx - tw / 2
            for i, w in zip(ln, ws):
                p = prog(ts, times[i], 0.2)
                if p > 0:
                    im, kk = ims[i]; sc = s * (0.55 + 0.45 * eback(p, 2.4)) * (1 - 0.15 * out)
                    paste_c(base, im, x + w / 2, y + (1 - eout(p)) * 26, sc, min(1, p * 2) * (1 - out), -4 * (1 - eout(p)) if kk else 0)
                x += w + 6
            y += 88 * s

# ---------- frame ----------
def shake(ts):
    o = 0
    for tt in (5.62, 20.15):
        p = ts - tt
        if 0 <= p < 0.25: o += math.sin(p * 90) * 12 * (1 - p / 0.25)
    return o
def render(t, fr, idx):
    ts = src_time(t)
    out = BG.copy()
    # pill
    pa = eback(prog(ts, 0.1, 0.5)) * (1 - einout(prog(ts, 7.0, 0.4)) + einout(prog(ts, 27.4, 0.4)))
    paste_c(out, PILL, W / 2, 150 - (1 - min(1, pa)) * 40, 0.7 + 0.3 * min(1, pa), min(1, pa))
    s, cy = card_state(ts); intro = eback(prog(t, 0, 0.55), 1.4); s *= 0.82 + 0.18 * intro
    cx = W / 2 + shake(ts); cw, ch = int(CW0 * s), int(CH0 * s)
    z = zoom_at(ts); i = min(idx, NF - 1); fx = FXS[i]
    ww, wh = 1080 / z, 1920 / z
    x0 = clamp(fx * 1080 - ww / 2, 0, 1080 - ww); y0 = clamp(0.29 * 1920 - wh * 0.30, 0, 1920 - wh)
    vid = fr.resize((cw, ch), Image.LANCZOS, box=(x0, y0, x0 + ww, y0 + wh)).convert("RGBA")
    m = MASK if (cw, ch) == (CW0, CH0) else MASK.resize((cw, ch), Image.BILINEAR); vid.putalpha(m)
    sh = Image.new("L", ((cw + 160) // 4, (ch + 160) // 4), 0); sh.paste(m.resize((cw // 4, ch // 4)), (20, 28))
    sh = sh.filter(ImageFilter.GaussianBlur(9)).resize((cw + 160, ch + 160)).point(lambda v: v * 110 // 255)
    shl = Image.new("RGBA", sh.size, (0, 0, 20, 0)); shl.putalpha(sh)
    out.alpha_composite(shl, (int(cx - cw / 2 - 80), int(cy - ch / 2 - 80))); out.alpha_composite(vid, (int(cx - cw / 2), int(cy - ch / 2)))
    top, bot, left, right = cy - ch / 2, cy + ch / 2, cx - cw / 2, cx + cw / 2

    # ----- hook -----
    if ts < 6.95:
        o = 1 - prog(ts, 6.75, 0.2)
        a = eback(prog(ts, 0.4, 0.45)); paste_c(out, SNIP, cx, top + 190 + (1 - a) * 40, 0.8 + 0.2 * a, min(1, a * 1.5) * o)
        a2 = eback(prog(ts, 1.4, 0.35)); paste_c(out, LIVE, cx - 110, top + 330, a2, o)
        # cursor click on title
        cp = prog(ts, 2.9, 0.9)
        if 2.9 <= ts < 6.95:
            e = einout(cp); px = right + 40 + (cx - 60 - right - 40) * e; py = bot - 300 + (top + 190 - bot + 300) * e
            press = 1 - 0.18 * math.sin(math.pi * prog(ts, 3.95, 0.18))
            rp = prog(ts, 3.95, 0.45)
            if 0 < rp < 1:
                rg = Image.new("RGBA", (200, 200)); dr = ImageDraw.Draw(rg); r = 20 + 80 * eout(rp); dr.ellipse([100 - r, 100 - r, 100 + r, 100 + r], outline=(66, 133, 244, int(220 * (1 - rp))), width=6)
                paste_c(out, rg, px - 22, py - 30)
            paste_c(out, CURSOR, px + 8, py + 18, press, o)
        if 4.1 <= ts:
            digits = "".join(str((int(ts * 23) + j * 7) % 10) for j in range(3)) if ts < 5.62 else "???"
            paste_c(out, q_pill(f"Clicks: {digits}"), cx + 170, top + 420, eback(prog(ts, 4.1, 0.35)), o)
        if 5.62 <= ts:
            q = eback(prog(ts, 5.62, 0.4), 2.4); paste_c(out, QMARK, right - 70, top + 520, q, o, -8 + 6 * math.sin(ts * 6))
    # ----- explain -----
    if 6.85 <= ts < 18.6:
        da = eback(prog(ts, 8.25, 0.5), 1.3); do = einout(prog(ts, 18.3, 0.3))
        if da > 0:
            paste_c(out, dashboard(ts), W / 2, 470 - (1 - da) * 80 - do * 60, (0.85 + 0.15 * da) * 0.98, min(1, da * 1.5) * (1 - do))
            cp = cursor_pos(ts)
            if cp:
                dx = W / 2 - DW / 2 * 0.98 + cp[0] * 0.98; dy = 470 - DH / 2 * 0.98 + cp[1] * 0.98
                press = 1
                for ck in CLICKS:
                    if 0 <= ts - ck < 0.18: press = 1 - 0.18 * math.sin(math.pi * (ts - ck) / 0.18)
                paste_c(out, CURSOR, dx + 8, dy + 18, press, 1 - do)
        # title panel
        if 6.9 <= ts < 8.55:
            pi = eback(prog(ts, 6.9, 0.35), 1.6); po = einout(prog(ts, 8.3, 0.25))
            paste_c(out, PANEL, W / 2, 1000 - (1 - pi) * -120 - po * 520, (0.5 + 0.5 * pi) * (1 - 0.5 * po), min(1, pi * 2) * (1 - po), (1 - pi) * -6)
    # ----- takeaway -----
    if 18.5 <= ts < 27.6:
        o = 1 - prog(ts, 27.35, 0.25)
        a = eback(prog(ts, 18.65, 0.4)); paste_c(out, SEOCHIP, left + 170, top + 70, a, o, -4)
        a = eback(prog(ts, 20.15, 0.5), 2.0); paste_c(out, APPT, cx, 200 + math.sin(ts * 2.2) * 6, a, o)
        c = eback(prog(ts, 21.6, 0.35), 2.4)
        if c > 0: paste_c(out, CHECK, cx + 80, 110 + math.sin(ts * 2.2) * 6, c, o)
        a = eback(prog(ts, 22.9, 0.45)); paste_c(out, WEBC, left + 40, cy - 40 + math.sin(ts * 2.5) * 8, a * 0.95, o, 5)
        a = eback(prog(ts, 25.14, 0.45)); pp = prog(ts, 25.3, 1.0)
        paste_c(out, PERF[int(pp * 20)], right - 40, cy + 120 - math.sin(ts * 2.5) * 8, a * 0.95, o, -5)
        for j, (bx, by, st) in enumerate([(left + 160, cy - 160, 26.6), (right + 80, cy + 2, 26.85)]):
            c = eback(prog(ts, st, 0.3), 2.4)
            if c > 0: paste_c(out, CHECKS, bx, by, c, o)
    # ----- question -----
    if ts >= 27.45:
        a = eback(prog(ts, 27.55, 0.45)); paste_c(out, POLLH, W / 2, 240, a, min(1, a * 1.5))
        a = eback(prog(ts, 28.2, 0.4), 2.2); paste_c(out, YES, W / 2 - 170, 370, a * (1 + 0.04 * math.sin(ts * 5)), min(1, a * 1.5))
        a = eback(prog(ts, 28.45, 0.4), 2.2); paste_c(out, NO, W / 2 + 170, 370, a, min(1, a * 1.5))
    # captions
    cap_y = bot - 270 * s if not (6.85 <= ts < 18.6) else bot - 230 * s
    if not (6.9 <= ts < 8.5): draw_caps(out, ts, cx, cap_y, max(s, 0.86))
    # CTA
    ca = eout(prog(t, 0.6, 0.6)); sw = einout(prog(ts, 29.3, 0.35))
    cta_hide = einout(prog(ts, 7.0, 0.4)) * (1 - einout(prog(ts, 18.5, 0.4)))
    paste_c(out, CTA1, W / 2, 1820 + (1 - ca) * 30 + 40 * cta_hide, 1, ca * (1 - sw) * (1 - cta_hide))
    if sw > 0: paste_c(out, CTA2, W / 2, 1820, 0.9 + 0.1 * eback(sw), sw)
    for ft in (0.0, 18.5):
        fp = ts - ft
        if 0 <= fp < 0.2 and not (ft == 0 and t > 0.2):
            out.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - fp / 0.2)))))
    return out.convert("RGB")

def main():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf",
        "eq=contrast=1.06:saturation=1.12:brightness=0.005,colorbalance=rs=0.02:bs=-0.02,hqdn3d=1:1:2:2",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    nout = int(OUT_DUR * FPS); want = None if ONLY is None else sorted(int(round(x * FPS)) for x in ONLY)
    enc = None
    if ONLY is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    cur = -1; frame = None
    for o in range(nout):
        t = o / FPS; si = min(int(round(min(src_time(t), SRC_DUR) * FPS)), NF - 1)
        while cur < si:
            buf = dec.stdout.read(1080 * 1920 * 3)
            if len(buf) < 1080 * 1920 * 3: si = cur; break
            cur += 1; frame = buf
        if want is not None and o not in want:
            if o > want[-1]: break
            continue
        im = render(t, Image.frombytes("RGB", (1080, 1920), frame), cur)
        if enc: enc.stdin.write(im.tobytes())
        else: im.resize((540, 960)).save(f"p_{t:05.2f}.jpg", quality=85)
        if o % 90 == 0: print(o, nout, flush=True)
    if enc: enc.stdin.close(); enc.wait()
    dec.kill()
main()
