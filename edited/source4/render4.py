import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from common4 import *

SRC = "/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/58ad4edb-1203_1.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else "video4.mp4"
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
SRC_DUR = 31.45; HOLD = 1.3
OUT_DUR = SRC_DUR + HOLD
GK = (46, 204, 113); GK2 = (34, 197, 94); MINT = (214, 246, 226); DKG = (8, 36, 18)
RED = (235, 70, 60)

# ---------- tracking + masks ----------
M = np.load("masks320.npy"); NF = len(M)
xs = []
for m in M:
    b = m > 128; rows = np.where(b.any(1))[0]
    if len(rows) == 0: xs.append(xs[-1] if xs else .5); continue
    top = rows[0]; cols = np.where(b[top:top + 40].any(0))[0]
    xs.append(cols.mean() / 320 if len(cols) else .5)
FXS = np.convolve(np.pad(xs, 15, mode="edge"), np.ones(31) / 31, "valid")
def mask_img(i):
    i = min(i, NF - 1)
    m = (M[max(0, i - 1)].astype(np.float32) + 2 * M[i] + M[min(NF - 1, i + 1)]) / 4
    return Image.fromarray(np.clip((m - 70) * 2.2, 0, 255).astype(np.uint8)).resize((1080, 1920), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))

CW0, CH0 = 760, 1350
CMASK = rrect(CW0, CH0, 30, (255, 255, 255, 255)).split()[3]
CCX, CCY = W / 2, 1010

# ---------- fonts / text helpers ----------
def fit_text(txt, col, maxw=740, size=300, font="blacki"):
    while size > 40:
        f = F(font, size); bb = f.getbbox(txt)
        if bb[2] - bb[0] <= maxw: break
        size -= 8
    return text_img(txt, f, col)

# ---------- static assets ----------
def banner():
    im = Image.new("RGBA", (W, 200)); y = 0
    for parts, size in [([("Save karo ye ", INK), ("PROMPT", RED), (" formula", INK)], 40), ([("aur follow karo", INK)], 40)]:
        ims = [text_img(t, F("bold", size), c) for t, c in parts]; tw = sum(i.width - 20 for i in ims) + 20
        box = Image.new("RGBA", (tw + 16, 60), (255, 255, 255, 255)); x = 8
        for i in ims: box.alpha_composite(i, (x - 10, (60 - i.height) // 2)); x += i.width - 20
        bx = (W - box.width) // 2 + (22 if y == 0 else 0)
        im.alpha_composite(box, (bx, y))
        if y == 0:
            ic = rrect(48, 48, 8, (235, 90, 60, 255)); d = ImageDraw.Draw(ic)
            for a in range(0, 180, 45):
                r = math.radians(a); d.line([24 - 15 * math.cos(r), 24 - 15 * math.sin(r), 24 + 15 * math.cos(r), 24 + 15 * math.sin(r)], fill=(255, 255, 255), width=5)
            im.alpha_composite(ic, (bx - 58, 6))
        y += 68
    return im
BANNER = banner()

def chip(txt, fg=INK, bg=(255, 255, 255), size=34, icon=None):
    t = text_img(txt, F("bold", size), fg); w = t.width + (70 if icon else 24); h = int(size * 2.0)
    b = rrect(w, h, h // 2, bg + (255,))
    if icon: b.alpha_composite(icon, (14, (h - icon.height) // 2))
    b.alpha_composite(t, ((58 if icon else 2), (h - t.height) // 2)); return shadow(b, 14, (0, 8), 90, 30)[0]
def dot_icon(col, s=36):
    i = Image.new("RGBA", (s * 3, s * 3)); ImageDraw.Draw(i).ellipse([0, 0, s * 3 - 1, s * 3 - 1], fill=col); return i.resize((s, s), Image.LANCZOS)
CH_CAP = chip("Caption?", icon=dot_icon((236, 72, 153))); CH_ASG = chip("Assignment?", icon=dot_icon((59, 130, 246)))

def generic_bubble():
    b = rrect(560, 250, 26, (255, 255, 255, 255))
    b.alpha_composite(text_img("AI", F("black", 26), GK2), (14, 4))
    for i, ln in enumerate(["1. Enjoy the fest!", "2. Have fun with friends!", "3. Best day ever!"]):
        b.alpha_composite(text_img(ln, F("med", 32), (120, 120, 128)), (14, 50 + i * 56))
    return shadow(b, 20, (0, 12), 110, 40)[0]
GENERIC = generic_bubble()
def stamp(txt, col):
    t = text_img(txt, F("black", 54), col); b = rrect(t.width + 20, 92, 14, (0, 0, 0, 0), col + (255,), 6); b.alpha_composite(t, (10, (92 - t.height) // 2)); return b
ST_GEN = stamp("GENERIC", RED)

TILE_NAMES = [("01", "ROLE", "kaun ho"), ("02", "TASK", "kya karna"), ("03", "CONTEXT", "kiske liye"), ("04", "FORMAT", "kaise chahiye")]
TCOL = [(34, 197, 94), (59, 130, 246), (249, 115, 22), (168, 85, 247)]
def ptile(i):
    n, nm, sub = TILE_NAMES[i]; col = TCOL[i]
    t = text_img(nm, F("blacki", 58), INK); w = max(300, t.width + 40); b = rrect(w, 170, 24, (255, 255, 255, 255))
    nb = rrect(60, 40, 12, col + (255,)); nt = text_img(n, F("black", 26), (255, 255, 255)); nb.alpha_composite(nt, ((60 - nt.width) // 2, (40 - nt.height) // 2)); b.alpha_composite(nb, (18, 16))
    b.alpha_composite(text_img(sub, F("semi", 26), (110, 110, 120)), (84, 10)); b.alpha_composite(t, (8, 62))
    b.alpha_composite(rrect(w, 8, 4, col + (255,)), (0, 0))
    return shadow(b, 18, (0, 12), 110, 40)[0]
PTILES = [ptile(i) for i in range(4)]

# mint scene assets
def mint_bg(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = (yy / h)[..., None]; arr = np.array([232, 250, 238]) * (1 - g) + np.array([178, 232, 200]) * g
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    cl = Image.new("L", (w, h), 0); d = ImageDraw.Draw(cl)
    rng = np.random.default_rng(2)
    for _ in range(14):
        cx, cy, r = rng.uniform(0, w), rng.uniform(h * 0.55, h), rng.uniform(80, 200); d.ellipse([cx - r, cy - r * .7, cx + r, cy + r * .7], fill=255)
    cl = cl.filter(ImageFilter.GaussianBlur(40)).point(lambda v: v * 0.75)
    wl = Image.new("RGBA", (w, h), (255, 255, 255, 0)); wl.putalpha(cl); im.alpha_composite(wl)
    d = ImageDraw.Draw(im)
    for x in range(0, w, 60): d.line([x, 0, x, h], fill=(255, 255, 255, 50))
    for y in range(0, h, 60): d.line([0, y, w, y], fill=(255, 255, 255, 50))
    return im
MINTBG = mint_bg(CW0, CH0)
PROMPT = [  # (start, end, text, color idx)
    (11.00, 12.30, "Tum ek Digital Marketer ho. ", 0),
    (12.36, 15.40, "College fest ke liye teen Instagram captions likho. ", 1),
    (15.50, 16.70, "Audience college students hain ", 2),
    (16.75, 19.40, "aur language simple Hindi honi chahiye.", 3),
]
PF = F("semi", 34); PFW = 560
def layout_prompt():
    # character-level layout: list of (char, seg, x, y)
    chars = []
    for si, (_, _, txt, ci) in enumerate(PROMPT):
        for ch in txt: chars.append((ch, si))
    words = []; cur = []
    for ch, si in chars:
        cur.append((ch, si))
        if ch == " ": words.append(cur); cur = []
    if cur: words.append(cur)
    out = []; x = 0; y = 0; lh = 48
    for wd in words:
        ww = PF.getlength("".join(c for c, _ in wd).rstrip())
        if x > 0 and x + ww > PFW: x = 0; y += lh
        for c, si in wd:
            out.append((c, si, x, y)); x += PF.getlength(c)
    return out, y + lh
PLAYOUT, PH = layout_prompt()
SEGLEN = [len(p[2]) for p in PROMPT]
def typed_count(ts):
    n = 0
    for (a, b, txt, ci) in PROMPT:
        n += int(len(txt) * clamp((ts - a) / max(0.3, (b - a) * 0.9)))
    return n
def chat_window(ts):
    w, h = 680, 220 + PH + (330 if ts >= 19.45 else 0)
    b = rrect(w, h, 30, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    d.ellipse([24, 26, 42, 44], fill=GK2); b.alpha_composite(text_img("AI Chat", F("bold", 30), INK), (44, 8))
    b.alpha_composite(text_img("prompt formula", F("med", 22), (130, 130, 140)), (w - 200, 16))
    d.line([20, 70, w - 20, 70], fill=(236, 236, 240), width=2)
    # user bubble
    n = typed_count(ts); bub = Image.new("RGBA", (PFW + 50, PH + 40), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle([0, 0, PFW + 49, PH + 39], 24, fill=(240, 252, 244))
    active = -1
    for k, (c, si, x, y) in enumerate(PLAYOUT[:n]):
        col = TCOL[PROMPT[si][3]]; active = si
        bd.text((25 + x, 16 + y), c, font=PF, fill=col)
    if n < len(PLAYOUT) and n > 0 and int(ts * 3) % 2 == 0:
        c, si, x, y = PLAYOUT[n]; bd.rectangle([25 + x, 22 + y, 28 + x, 58 + y], fill=INK)
    b.alpha_composite(bub, (w - bub.width - 20, 92))
    # legend tags
    lx = 22; ly = 110 + PH + 30
    for i, (nn, nm, sub) in enumerate(TILE_NAMES):
        on = active >= i or ts >= 19.4
        t = text_img(nm, F("black", 24), (255, 255, 255) if on else (150, 150, 160))
        tb = rrect(t.width + 6, 44, 22, TCOL[i] + (255,) if on else (240, 240, 244, 255)); tb.alpha_composite(t, (3, (44 - t.height) // 2))
        b.alpha_composite(tb, (lx, ly)); lx += tb.width + 10
    if ts >= 19.45:
        ay = ly + 70; p = eout(prog(ts, 19.45, 0.3))
        ab = rrect(PFW + 50, 250, 24, (246, 246, 248, 255)); ab.alpha_composite(text_img("AI", F("black", 24), GK2), (18, 4))
        for i, ln in enumerate(["1. Fest wali vibes, squad full on!", "2. Classes kal, aaj sirf fest!", "3. Yaadein banao, stories baad mein!"]):
            if ts >= 19.55 + i * 0.12: ab.alpha_composite(text_img(ln, F("semi", 30), INK), (18, 44 + i * 64))
        ab = ab if p >= 1 else ab.resize((max(1, int(ab.width * (0.9 + 0.1 * p))), max(1, int(ab.height * (0.9 + 0.1 * p)))))
        b.alpha_composite(ab, (20, ay))
    return shadow(b, 24, (0, 14), 90, 50)[0]
SEND = None

def skill_card():
    b = rrect(420, 230, 26, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    av = grad_rrect(84, 84, 42, GK, (16, 120, 60)); av.alpha_composite(text_img("DM", F("black", 30), (255, 255, 255)), (14, 14)); b.alpha_composite(av, (18, 18))
    b.alpha_composite(text_img("Digital Marketer", F("bold", 34), INK), (112, 18)); b.alpha_composite(text_img("Must-have skill", F("med", 24), (120, 120, 130)), (112, 62))
    pill = rrect(384, 70, 35, MINT + (255,)); pill.alpha_composite(text_img("✓  Prompt Writing", F("black", 32), (16, 120, 60)), (18, 4)); b.alpha_composite(pill, (18, 136))
    return shadow(b, 20, (0, 12), 110, 40)[0]
SKILL = skill_card()
ARROW = text_img("→", F("black", 80), (255, 255, 255), 6, (0, 0, 0), 6)
CH_CLEAR = chip("Clear instruction", (255, 255, 255), (20, 24, 22), 36)
CH_REL = chip("Relevant jawab ✓", (255, 255, 255), GK2, 36)
OPTS = [chip(t, INK, (255, 255, 255), 34, dot_icon(c)) for t, c in [("Captions", (236, 72, 153)), ("Assignments", (59, 130, 246)), ("Ideas", (249, 115, 22)), ("Emails", (168, 85, 247))]]

BEHIND = [(0.25, 2.85, "ChatGPT", GK, 0.20), (5.2, 7.15, "PROMPT", GK, 0.20),
          (7.25, 8.80, "4 CHEEZEIN", GK, 0.20), 
          (24.45, 26.9, "SKILL", GK, 0.20), (30.35, 99, "COMMENT", GK, 0.20)]
BIMG = [fit_text(b[2], b[3], 730, 300) for b in BEHIND]

# ---------- captions ----------
GROUPS = [
    (0.09, 1.60, "ChatGPT* se caption ya"), (1.66, 2.79, "assignment ka idea maangte ho"), (2.88, 3.90, "lekin jawab boring*"), (3.90, 5.00, "aur generic* aata hai?"),
    (5.10, 6.19, "iska solution* hai"), (6.30, 7.10, "sahi prompt* likhna"), (7.21, 8.71, "prompt mein chaar* cheezein add karo"),
    (8.86, 9.38, "Role*"), (9.40, 9.85, "Task*"), (9.89, 10.51, "Context*"), (10.51, 10.98, "aur Format*"),
    (20.43, 21.52, "ChatGPT ko jitna"), (21.60, 22.66, "clear* instruction doge"), (23.03, 24.38, "utna relevant* jawab milega"),
    (24.40, 25.30, "aur ye skill*"), (25.39, 26.85, "har Digital Marketer* ko aani chahiye"),
    (27.14, 28.04, "aap ChatGPT ka"), (28.19, 29.16, "sabse zyada use"), (29.25, 30.26, "kis kaam* ke liye karte ho?"), (30.40, 40, "Comment* karo!"),
]
FW_ = F("black", 66); FK_ = F("blacki", 72)
CAPS = []
for a, b, txt in GROUPS:
    words = txt.split(); ims = []
    for wd in words:
        k = wd.endswith("*"); wd = wd.rstrip("*")
        ims.append((text_img(wd, FK_ if k else FW_, GK if k else (255, 255, 255), 7, (6, 20, 10), 6), k))
    L = [len(w.rstrip("*")) + 2 for w in words]; tot = sum(L); acc = 0; times = []; span = min(b - a, 1.6)
    for l in L: times.append(a + span * 0.85 * acc / tot); acc += l
    lines = [[]]; lw = 0
    for i, (im, kk) in enumerate(ims):
        w = im.width - 22
        if lines[-1] and lw + w > 640: lines.append([]); lw = 0
        lines[-1].append(i); lw += w + 6
    CAPS.append((a, b, ims, times, lines))
def draw_caps(base, ts, cx, cy):
    for a, b, ims, times, lines in CAPS:
        if not (a - 0.05 <= ts < b + 0.15): continue
        out = prog(ts, b + 0.02, 0.13) if ts > b else 0
        y = cy - (len(lines) - 1) * 42
        for ln in lines:
            ws = [ims[i][0].width - 22 for i in ln]; tw = sum(ws) + 6 * (len(ln) - 1); x = cx - tw / 2
            for i, w in zip(ln, ws):
                p = prog(ts, times[i], 0.2)
                if p > 0:
                    im, kk = ims[i]; sc = (0.55 + 0.45 * eback(p, 2.4)) * (1 - 0.15 * out)
                    paste_c(base, im, x + w / 2, y + (1 - eout(p)) * 24, sc, min(1, p * 2) * (1 - out), -4 * (1 - eout(p)) if kk else 0)
                x += w + 6
            y += 84

# ---------- helpers ----------
def persp_coeffs(src, dst):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()
def neon_path(p, cw, ch):
    pts = []
    for j in range(int(120 * p) + 1):
        u = j / 120; y = ch * (0.98 - 0.8 * u); x = cw * (0.5 + 0.28 * math.sin(u * math.pi * 2.2) * (1 - u * 0.4))
        pts.append((x, y))
    return pts
def zoom_at(ts):
    keys = [(0, 1.22), (2.85, 1.24), (2.95, 1.32), (5.05, 1.32), (5.15, 1.22), (8.8, 1.26), (8.9, 1.33), (10.95, 1.33), (11.0, 1.22),
            (21.55, 1.24), (21.65, 1.32), (24.4, 1.32), (24.5, 1.22), (30.3, 1.25), (30.4, 1.33), (33, 1.36)]
    for (t0, z0), (t1, z1) in zip(keys, keys[1:]):
        if t0 <= ts <= t1:
            d = t1 - t0; return z0 + (z1 - z0) * (einout((ts - t0) / d) if d > 0.3 else eout((ts - t0) / d))
    return keys[-1][1]

MINT_T = (10.95, 20.45)
def render(t, fr, idx):
    ts = min(t, SRC_DUR + 5)
    # background: dark green blurred frame
    sm = fr.resize((54, 96), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    arr = np.asarray(sm).astype(np.float32) * 0.32 + np.array([6, 34, 14]) * 0.68
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    # banner
    ba = eout(prog(t, 0.3, 0.5)); paste_c(out, BANNER, W / 2, 180 - (1 - ba) * 30, 1, ba)
    # ---- build card content ----
    z = zoom_at(ts); i = min(idx, NF - 1); fx = FXS[i]
    ww, wh = 1080 / z, 1920 / z
    x0 = clamp(fx * 1080 - ww / 2, 0, 1080 - ww); y0 = clamp(0.20 * 1920 - wh * 0.26, 0, 1920 - wh); box = (x0, y0, x0 + ww, y0 + wh)
    vid = fr.resize((CW0, CH0), Image.LANCZOS, box=box).convert("RGBA")
    card = vid
    behind = [(k, b) for k, b in enumerate(BEHIND) if b[0] <= ts < b[1]]
    if behind and not (MINT_T[0] <= ts < MINT_T[1]):
        m = mask_img(idx).resize((CW0, CH0), Image.BILINEAR, box=box)
        card = vid.copy()
        for k, (s0, e0, tx, col, fy) in behind:
            pi = prog(ts, s0, 0.4); po = prog(ts, e0 - 0.18, 0.18)
            paste_c(card, BIMG[k], CW0 / 2, CH0 * fy + (1 - eout(pi)) * 50, 0.9 + 0.1 * eout(pi) + 0.03 * prog(ts, s0, 2.5), min(1, pi * 2) * (1 - po), 0, (1 - eout(pi)) * 12)
        subj = vid.copy(); subj.putalpha(m); card.alpha_composite(subj)
    # in-card overlays (video scenes)
    if ts < 5.05:
        o = 1 - prog(ts, 2.75, 0.2)
        a = eback(prog(ts, 1.0, 0.35)); paste_c(card, CH_CAP, 170, 560 + math.sin(ts * 3) * 6, a, o, 6)
        a = eback(prog(ts, 1.7, 0.35)); paste_c(card, CH_ASG, CW0 - 190, 610 - math.sin(ts * 3) * 6, a, o, -6)
        if ts >= 3.0:
            o2 = 1 - prog(ts, 4.9, 0.15); a = eback(prog(ts, 3.05, 0.4)); paste_c(card, GENERIC, CW0 / 2, 250, a, o2, -3)
            sa = prog(ts, 3.95, 0.25)
            if sa > 0: paste_c(card, ST_GEN, CW0 / 2 + 150, 360, 1.6 - 0.6 * eout(sa), min(1, sa * 2) * o2, -12)
    if 5.1 <= ts < 7.2:
        p = eout(prog(ts, 5.15, 1.1)); o = 1 - prog(ts, 7.0, 0.2)
        if p > 0.01:
            L = Image.new("RGBA", (CW0, CH0)); d = ImageDraw.Draw(L); pts = neon_path(p, CW0, CH0)
            if len(pts) > 1:
                d.line(pts, fill=(80, 255, 140, int(255 * o)), width=26, joint="curve"); L = L.filter(ImageFilter.GaussianBlur(14))
                d = ImageDraw.Draw(L); d.line(pts, fill=(200, 255, 215, int(255 * o)), width=8, joint="curve")
                card.alpha_composite(L)
    if 8.8 <= ts < 11.1:
        o = 1 - prog(ts, 10.95, 0.15)
        pos = [(185, 470, 5), (CW0 - 185, 560, -5), (185, 760, -4), (CW0 - 185, 850, 4)]
        for k, st in enumerate([8.86, 9.43, 9.89, 10.61]):
            a = eback(prog(ts, st, 0.35), 2.0); x, y, r = pos[k]
            paste_c(card, PTILES[k], x, y + math.sin(ts * 3 + k) * 5, a * 0.82, min(1, a * 2) * o, r)
    if 21.6 <= ts < 24.45:
        o = 1 - prog(ts, 24.3, 0.15)
        a = eback(prog(ts, 21.7, 0.35)); paste_c(card, CH_CLEAR, 230, 190, a, o, 4)
        a = eback(prog(ts, 23.1, 0.35)); paste_c(card, ARROW, CW0 / 2, 270, a, o)
        a = eback(prog(ts, 23.35, 0.35), 2.2); paste_c(card, CH_REL, CW0 - 230, 350, a, o, -4)
    if 25.3 <= ts < 27.1:
        o = 1 - prog(ts, 26.95, 0.15); a = eback(prog(ts, 25.4, 0.45)); paste_c(card, SKILL, CW0 / 2, 860, a * 0.95, o, -3)
    if 28.15 <= ts:
        pos = [(160, 560, 6), (CW0 - 170, 600, -5), (170, 790, -4), (CW0 - 160, 830, 5)]
        o = 1 - prog(ts, 30.3, 0.2)
        for k in range(4):
            a = eback(prog(ts, 28.2 + k * 0.22, 0.35), 2.0); x, y, r = pos[k]
            paste_c(card, OPTS[k], x, y + math.sin(ts * 3 + k) * 6, a, o, r)
    # captions inside card
    if not (MINT_T[0] <= ts < MINT_T[1]): draw_caps(card, ts, CW0 / 2, CH0 - 250)
    # ---- mint scene ----
    if MINT_T[0] - 0.01 <= ts < MINT_T[1]:
        mc = MINTBG.copy()
        a = eback(prog(ts, 11.0, 0.45), 1.3); paste_c(mc, chat_window(ts), CW0 / 2, 110 + (chat_window_h(ts)) / 2 + (1 - a) * 60, 0.88 + 0.12 * a, min(1, a * 1.5))
        # PiP of speaker
        pa = eback(prog(ts, 11.2, 0.45))
        pip = fr.resize((250, 380), Image.LANCZOS, box=(x0 + ww * 0.12, y0, x0 + ww * 0.88, y0 + wh * 0.62)).convert("RGBA")
        pip.putalpha(rrect(250, 380, 26, (255, 255, 255, 255)).split()[3])
        fr_ = rrect(262, 392, 32, (255, 255, 255, 255)); fr_.alpha_composite(pip, (6, 6)); fr_ = shadow(fr_, 18, (0, 12), 110, 40)[0]
        paste_c(mc, fr_, CW0 - 170, CH0 - 260, pa, min(1, pa * 1.5), -3)
        lab = chip("● LIVE", (255, 255, 255), (235, 70, 60), 22); paste_c(mc, lab, CW0 - 225, CH0 - 445, pa, min(1, pa * 1.5))
        # label "Jaise" example tag
        ea = eback(prog(ts, 11.05, 0.35)); paste_c(mc, chip("Example prompt", (255, 255, 255), (20, 24, 22), 30), 190, CH0 - 400, ea, min(1, ea * 1.5), 4)
        card = mc
    # transitions: white flash into mint, hologram out of mint
    tr_in = ts - MINT_T[0]
    if -0.18 < tr_in < 0.25:
        k = 1 - abs(tr_in) / (0.18 if tr_in < 0 else 0.25); card.alpha_composite(Image.new("RGBA", card.size, (255, 255, 255, int(255 * k))))
    tr_out = ts - MINT_T[1]
    if 0 <= tr_out < 0.4:
        k = 1 - tr_out / 0.4
        a = np.asarray(card).astype(np.float32); g = a[..., :3].mean(-1, keepdims=True)
        holo = np.concatenate([g * 0.35, g * 0.85 + 30, g * 1.1 + 50], -1)
        holo[::4] *= 0.55
        sh = int(18 * k * math.sin(tr_out * 80)); holo = np.roll(holo, sh, axis=1)
        a[..., :3] = a[..., :3] * (1 - k) + holo * k; card = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    card.putalpha(CMASK)
    # ---- place card (intro perspective) ----
    sc = 1.0; ip = einout(prog(t, 0.0, 0.7)); cx = CCX; cy = CCY
    shsrc = card
    if ip < 1:
        tilt = (1 - ip); w2, h2 = CW0, CH0
        pad = 200; canvas = (CW0 + 2 * pad, CH0 + 2 * pad)
        inset = 130 * tilt; drop = 60 * tilt
        dst = [(pad + inset, pad + drop + 40 * tilt), (pad + CW0 - inset * 0.6, pad + drop), (pad + CW0 + 30 * tilt, pad + CH0 - 20 * tilt), (pad - 30 * tilt, pad + CH0)]
        src = [(0, 0), (CW0, 0), (CW0, CH0), (0, CH0)]
        coeffs = persp_coeffs(src, dst)
        shsrc = card.transform(canvas, Image.PERSPECTIVE, coeffs, Image.BICUBIC)
        sc = 0.9 + 0.1 * ip
        shsrc = shsrc.resize((int(canvas[0] * sc), int(canvas[1] * sc)), Image.BICUBIC)
        cy += 80 * tilt
    # shadow
    a_ = shsrc.split()[3]; sh = a_.resize((a_.width // 4, a_.height // 4)).filter(ImageFilter.GaussianBlur(10)).resize(a_.size).point(lambda v: v * 150 // 255)
    shl = Image.new("RGBA", a_.size, (0, 0, 0, 0)); shl.putalpha(sh)
    out.alpha_composite(shl, (int(cx - a_.width / 2), int(cy - a_.height / 2 + 26)))
    out.alpha_composite(shsrc, (int(cx - shsrc.width / 2), int(cy - shsrc.height / 2)))
    # subtle green glow border
    return out.convert("RGB")
def chat_window_h(ts):
    return 220 + PH + (330 if ts >= 19.45 else 0) + 100

def main():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf",
        "eq=contrast=1.06:saturation=1.1:brightness=0.005,colorbalance=rs=0.01:gm=0.01:bs=-0.02,hqdn3d=1:1:2:2",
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
