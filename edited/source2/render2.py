import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SRC = "/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/5dbe4ef6-03.mp4"
A = "../assets/"
W, H, FPS = 1080, 1920, 30
SRC_DUR = 40.867
HOLD = 1.1
OUT = sys.argv[1] if len(sys.argv) > 1 else "video2.mp4"
ONLY = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None

# ---------- jump cuts: removed source ranges ----------
CUTS = [(2.95, 3.10), (6.65, 7.18), (10.07, 10.25), (10.80, 10.96), (12.64, 12.82), (26.92, 27.10), (34.80, 35.02), (39.63, 40.07)]
SEGS = []; s = 0.0
for a, b in CUTS: SEGS.append((s, a)); s = b
SEGS.append((s, SRC_DUR))
OUT_DUR = sum(b - a for a, b in SEGS) + HOLD
def src_time(t):
    acc = 0
    for a, b in SEGS:
        if t < acc + (b - a): return a + (t - acc)
        acc += b - a
    return SRC_DUR - 0.034  # hold
def out_time(ts):
    acc = 0
    for a, b in SEGS:
        if ts <= b: return acc + max(0, ts - a)
        acc += b - a
    return acc

# ---------- fonts ----------
FD = "/usr/share/fonts/opentype/inter/"
def F(name, size):
    p = {"anton": A + "Anton.ttf", "bebas": A + "Bebas.ttf", "marker": A + "Marker.ttf", "serif": A + "InstrSerifI.ttf",
         "caveat": A + "Caveat.ttf", "semi": FD + "Inter-SemiBold.otf", "bold": FD + "Inter-Bold.otf", "med": FD + "Inter-Medium.otf",
         "black": FD + "InterDisplay-Black.otf"}[name]
    f = ImageFont.truetype(p, size)
    if name == "caveat":
        try: f.set_variation_by_axes([700])
        except Exception: pass
    return f
ACC = (255, 138, 61); INK = (18, 18, 22); PAPER = (236, 234, 229)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def einout(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.7): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

SS = 3
def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], r * SS, fill=fill, outline=outline, width=ow * SS)
    return im.resize((w, h), Image.LANCZOS)
def shadow(im, blur=24, off=(0, 14), alpha=90, pad=60):
    a = im.split()[3]
    sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", sh.size, 0); m.paste(a, (pad + off[0], pad + off[1]))
    m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh.putalpha(m); sh.alpha_composite(im, (pad, pad)); return sh
def text_img(txt, font, fill, glow=0, stroke=0, sfill=(0, 0, 0)):
    bb = font.getbbox(txt, stroke_width=stroke); pad = 20 + glow * 2
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow:
        d.text((pad - bb[0], pad - bb[1] + 4), txt, font=font, fill=(0, 0, 0, 150), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 150))
        im = im.filter(ImageFilter.GaussianBlur(glow)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im
def set_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a))); return im
def paste_c(base, im, cx, cy, scale=1., alpha=1., rot=0., blur=0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if blur > 0.4: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = set_alpha(im, alpha)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    base.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def pop_in(t, st, dur=0.35):
    """standard smooth entrance: returns (scale, alpha, blur)"""
    p = prog(t, st, dur); return 0.85 + 0.15 * eback(p, 1.4), min(1, p * 2.2), (1 - eout(p)) * 10

# ---------- masks / face tracking ----------
M320 = np.load("masks320.npy")  # (N,320,320)
NF = len(M320)
def face_track():
    xs, ys = [], []
    for m in M320:
        b = m > 128
        rows = np.where(b.any(1))[0]
        if len(rows) == 0: xs.append(xs[-1] if xs else 0.45); ys.append(ys[-1] if ys else 0.3); continue
        top = rows[0]; head = b[top:top + 30]
        cols = np.where(head.any(0))[0]
        xs.append(cols.mean() / 320 if len(cols) else 0.45); ys.append((top + 22) / 320)
    k = np.ones(21) / 21
    xs = np.convolve(np.pad(xs, 10, mode="edge"), k, "valid"); ys = np.convolve(np.pad(ys, 10, mode="edge"), k, "valid")
    return xs, ys
FX, FY = face_track()
def mask_full(i):
    i = min(i, NF - 1)
    m = (M320[max(0, i - 1)].astype(np.float32) + 2 * M320[i] + M320[min(NF - 1, i + 1)]) / 4
    m = np.clip((m - 70) * 2.2, 0, 255).astype(np.uint8)
    return Image.fromarray(m).resize((1080, 1920), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))

# ---------- shots (source times) : (start, end, zoom0, zoom1, kind) ----------
SHOTS = [
    (0.00, 2.95, 2.05, 2.25, "cam"),
    (2.95, 5.00, 1.00, 1.10, "cam"),
    (5.00, 6.65, 1.45, 1.55, "cam"),
    (6.65, 10.07, 1.18, 1.26, "collage1"),
    (10.07, 12.64, 2.05, 2.2, "cam"),
    (12.64, 14.15, 1.45, 1.52, "cam"),
    (14.15, 18.70, 1.15, 1.22, "collage3"),
    (18.70, 22.75, 1.40, 1.55, "cam"),
    (22.75, 24.55, 2.0, 2.15, "cam"),
    (24.55, 26.92, 1.3, 1.38, "cam"),
    (26.92, 29.22, 1.95, 2.1, "cam"),
    (29.22, 31.12, 1.0, 1.08, "cam"),
    (31.12, 34.80, 2.05, 2.35, "cam"),
    (34.80, 37.30, 1.15, 1.22, "collage4"),
    (37.30, 39.63, 1.95, 2.1, "cam"),
    (39.63, 99, 1.4, 1.5, "cam"),
]
WHIPS = {2.95, 6.65, 14.15, 22.75, 34.80, 37.30}
def shot_at(ts):
    for sh in SHOTS:
        if sh[0] <= ts < sh[1]: return sh
    return SHOTS[-1]

def cam_frame(fr, i, z, ts):
    """crop source frame around tracked face with zoom z -> (img 1080x1920, mask)"""
    fx, fy = FX[min(i, NF - 1)], FY[min(i, NF - 1)]
    cw, ch = 1080 / z, 1920 / z
    x0 = clamp(fx * 1080 - cw / 2, 0, 1080 - cw); y0 = clamp(fy * 1920 - ch * 0.30, 0, 1920 - ch)
    box = (x0, y0, x0 + cw, y0 + ch)
    return fr.resize((W, H), Image.BICUBIC, box=box), box

# ---------- static layers ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.42 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2), 0.55, 1)
VIG = Image.fromarray((VIG * 255).astype(np.uint8)).convert("RGB")
rng = np.random.default_rng(3)
GRAIN = [Image.fromarray(np.clip(128 + rng.normal(0, 9, (H // 2, W // 2)), 0, 255).astype(np.uint8)).resize((W, H)).convert("RGB") for _ in range(4)]

def paper_bg():
    im = Image.new("RGBA", (W, H), PAPER + (255,)); d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line([x, 0, x, H], fill=(222, 220, 214, 255), width=1)
    for y in range(0, H, 54): d.line([0, y, W, y], fill=(222, 220, 214, 255), width=1)
    n = Image.fromarray(np.clip(rng.normal(0, 6, (H, W)), -20, 20).astype(np.int16).astype(np.uint8) + 0).convert("L")
    return im
PAPERBG = paper_bg()

def label(txt, dark=True, size=30):
    t = text_img(txt, F("bebas", size), (255, 255, 255) if dark else INK)
    b = rrect(t.width - 10, int(size * 1.25), 6, (14, 14, 16, 255) if dark else (255, 255, 255, 255))
    b.alpha_composite(t, (-5, (b.height - t.height) // 2 + 2)); return b
def search_pill(txt, w=720, cursor=True):
    b = rrect(w, 104, 52, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    d.ellipse([34, 30, 70, 66], outline=(120, 120, 128), width=6); d.line([64, 62, 80, 78], fill=(120, 120, 128), width=7)
    t = text_img(txt + ("|" if cursor else ""), F("med", 38), (30, 30, 36)); b.alpha_composite(t, (92, (104 - t.height) // 2))
    d.ellipse([w - 76, 34, w - 40, 70], fill=(66, 133, 244))
    return shadow(b, 20, (0, 12), 80, 40)
_pill_cache = {}
def typed_pill(txt, t, st, cps=16, w=720):
    k = int(clamp((t - st) * cps, 0, len(txt))); key = (txt, k, w)
    if key not in _pill_cache: _pill_cache[key] = search_pill(txt[:k], w, True)
    return _pill_cache[key]
def card(w, h, r=22, fill=(255, 255, 255, 255)): return rrect(w, h, r, fill)
def sticky(txt, col=(255, 224, 102), w=330, h=200, size=56):
    b = Image.new("RGBA", (w, h), col + (255,)); d = ImageDraw.Draw(b)
    tape = Image.new("RGBA", (120, 34), (255, 255, 255, 140)); b.alpha_composite(tape, ((w - 120) // 2, 0))
    y = 40
    for ln in txt.split("\n"):
        tt = text_img(ln, F("caveat", size), INK); b.alpha_composite(tt, ((w - tt.width) // 2, y - 10)); y += size
    return shadow(b, 14, (4, 10), 90, 40)
def result_card(url, title, w=620, hl=False):
    b = card(w, 120, 20); d = ImageDraw.Draw(b)
    b.alpha_composite(text_img(url, F("med", 24), (40, 130, 70) if hl else (110, 110, 120)), (12, 0))
    b.alpha_composite(text_img(title, F("bold", 34), (26, 60, 200)), (12, 42))
    if hl:
        o = rrect(w, 120, 20, (0, 0, 0, 0), ACC + (255,), 4); b.alpha_composite(o)
    return shadow(b, 16, (0, 10), 70, 40)
def product(name, price, stars, col):
    b = card(330, 420, 26); d = ImageDraw.Draw(b)
    sc = rrect(290, 190, 16, col + (255,)); dd = ImageDraw.Draw(sc)
    dd.rounded_rectangle([55, 30, 235, 140], 8, fill=(30, 30, 36)); dd.rounded_rectangle([70, 42, 220, 128], 4, fill=(120, 170, 255))
    dd.polygon([(35, 150), (255, 150), (235, 165), (55, 165)], fill=(40, 40, 46))
    b.alpha_composite(sc, (20, 20))
    b.alpha_composite(text_img(name, F("bold", 36), INK), (12, 210))
    b.alpha_composite(text_img(price, F("black", 44), (20, 140, 70)), (12, 262))
    b.alpha_composite(text_img(stars, F("bold", 32), (240, 170, 20)), (12, 330))
    return shadow(b, 20, (0, 14), 90, 50)
def vs_badge():
    b = rrect(130, 130, 65, (14, 14, 16, 255)); t = text_img("VS", F("anton", 64), ACC); b.alpha_composite(t, ((130 - t.width) // 2, (130 - t.height) // 2))
    return shadow(b, 14, (0, 8), 100, 30)
def type_card(num, name, q, col):
    b = card(400, 210, 24); d = ImageDraw.Draw(b)
    nb = rrect(84, 84, 18, col + (255,)); nt = text_img(num, F("anton", 54), (255, 255, 255)); nb.alpha_composite(nt, ((84 - nt.width) // 2, (84 - nt.height) // 2))
    b.alpha_composite(nb, (20, 20)); b.alpha_composite(text_img(name, F("anton", 46), INK), (106, 14))
    p = rrect(360, 64, 32, (240, 240, 244, 255)); p.alpha_composite(text_img(q, F("med", 28), (60, 60, 70)), (14, 2)); b.alpha_composite(p, (20, 124))
    return shadow(b, 18, (0, 12), 90, 40)
def chip(txt, col=(14, 14, 16), fg=(255, 255, 255), size=46):
    t = text_img(txt, F("anton", size), fg); b = rrect(t.width + 10, int(size * 1.75), int(size * 0.875), col + (255,)); b.alpha_composite(t, (5, (b.height - t.height) // 2))
    return shadow(b, 16, (0, 10), 90, 40)
def price_tag():
    b = card(380, 250, 26); b.alpha_composite(text_img("Laptop X1", F("bold", 34), INK), (14, 8))
    b.alpha_composite(text_img("₹52,990", F("black", 60), (20, 140, 70)), (14, 56))
    bt = rrect(340, 70, 35, (14, 14, 16, 255)); tt = text_img("BUY NOW", F("anton", 40), (255, 255, 255)); bt.alpha_composite(tt, ((340 - tt.width) // 2, (70 - tt.height) // 2)); b.alpha_composite(bt, (20, 160))
    return shadow(b, 20, (0, 14), 90, 50)
def pin_pill():
    b = rrect(300, 80, 40, (234, 67, 53, 255)); d = ImageDraw.Draw(b)
    d.ellipse([24, 18, 56, 50], fill=(255, 255, 255)); d.polygon([(26, 40), (54, 40), (40, 64)], fill=(255, 255, 255)); d.ellipse([34, 28, 46, 40], fill=(234, 67, 53))
    b.alpha_composite(text_img("2 km away", F("bold", 34), (255, 255, 255)), (60, 2)); return shadow(b, 14, (0, 10), 90, 30)
def poll_card(opts, sel=-1):
    b = card(820, 120 + 96 * len(opts), 30); b.alpha_composite(text_img("Aap kaunsa search zyada karte ho?", F("bold", 38), INK), (14, 14))
    return b
def poll_row(i, txt, col):
    b = rrect(760, 82, 41, (244, 244, 247, 255)); nb = rrect(62, 62, 31, col + (255,)); nt = text_img(str(i), F("anton", 38), (255, 255, 255)); nb.alpha_composite(nt, ((62 - nt.width) // 2, (62 - nt.height) // 2)); b.alpha_composite(nb, (10, 10))
    b.alpha_composite(text_img(txt, F("bold", 36), INK), (78, 2)); return shadow(b, 10, (0, 6), 60, 30)
def comment_box(txt):
    b = rrect(820, 110, 55, (255, 255, 255, 255)); d = ImageDraw.Draw(b); d.ellipse([18, 18, 92, 92], fill=ACC)
    b.alpha_composite(text_img(txt, F("med", 38), (40, 40, 46)), (104, (110 - 60) // 2 - 6))
    sb = text_img("Post", F("bold", 36), (66, 133, 244)); b.alpha_composite(sb, (820 - sb.width - 10, (110 - sb.height) // 2))
    return shadow(b, 20, (0, 12), 90, 40)

TCOL = [(66, 133, 244), (52, 168, 83), (251, 140, 0), (234, 67, 53)]
TYPES = [("01", "INFORMATIONAL", "seo kya hai?"), ("02", "NAVIGATIONAL", "nike shoes"), ("03", "COMMERCIAL", "best laptop under 50k"), ("04", "TRANSACTIONAL", "laptop price near me")]
TYPECARDS = [type_card(n, nm, q, TCOL[i]) for i, (n, nm, q) in enumerate(TYPES)]
STICKY1 = sticky("jaanne\nke liye"); STICKY3 = sticky("compare\nkarne ke liye", (255, 190, 210))
PROD_A = product("Laptop A", "₹48,990", "★★★★☆ 4.3", (200, 215, 240)); PROD_B = product("Laptop B", "₹49,499", "★★★★★ 4.6", (240, 220, 200))
VS = vs_badge(); PRICE = price_tag(); PIN = pin_pill()
RES_SEO = [result_card("example.com › seo-guide", "SEO kya hai? Beginner Guide"), result_card("blog.example.in", "SEO ke 10 basics")]
RES_NAV = result_card("nike.com", "Official Website — Shoes", 620, True)
LBL = {k: label(f"TYPE {n}  •  {nm}", True, 40) for k, (n, nm, q) in enumerate(TYPES)}
TITLE = {k: text_img(nm, F("anton", 128), INK) for k, (n, nm, q) in enumerate(TYPES)}
POLL_ROWS = [poll_row(i + 1, nm.title(), TCOL[i]) for i, (n, nm, q) in enumerate(TYPES)]
POLL_HEAD = shadow(rrect(820, 100, 30, (255, 255, 255, 255)), 18, (0, 10), 80, 40)
_ph = text_img("Aap sabse zyada kaunsa search karte ho?", F("bold", 34), INK)
POLL_HEAD.alpha_composite(_ph, ((POLL_HEAD.width - _ph.width) // 2, (POLL_HEAD.height - _ph.height) // 2 - 6))
CHIP_TIPS = chip("KAISE  →  TIPS"); CHIP_BUY = chip("KHAREEDNA  →  PRICE + OPTIONS", ACC, (255, 255, 255), 40)

# ---------- captions (source time) ----------
STY = {"s": (F("semi", 62), (255, 255, 255), 0.62), "i": (F("serif", 88), (255, 255, 255), 0.75),
       "b": (F("anton", 150), (255, 255, 255), 0.84), "a": (F("marker", 84), ACC, 0.8), "bd": (F("anton", 150), INK, 0.84),
       "sd": (F("semi", 62), INK, 0.62), "id": (F("serif", 88), INK, 0.75)}
GROUPS = [
    (0.24, 1.55, [("aap Google pe", "s", 0.24), ("NIKE SHOES", "b", 0.75)]),
    (1.55, 2.85, [("search karte ho ya", "s", 1.55), ("best laptop?", "a", 2.0)]),
    (3.18, 4.73, [("ye dono", "i", 3.18), ("alag tarah ke", "s", 3.5), ("searches hain", "a", 4.05)]),
    (5.00, 6.60, [("search", "i", 5.0), ("CHAAR", "b", 5.3), ("tarah ke hote hain", "s", 5.85)]),
    (7.26, 8.35, [("ek,", "id", 7.26), ("JAANNE", "bd", 7.5), ("ke liye", "sd", 7.95)]),
    (8.35, 9.97, [("jaise", "sd", 8.4), ("“SEO kya hai?”", "a", 8.75)]),
    (10.33, 12.54, [("do,", "i", 10.33), ("kisi", "s", 11.04), ("BRAND", "b", 11.3), ("ko dhoondhne ke liye", "s", 11.85)]),
    (12.90, 14.09, [("jaise", "i", 12.9), ("Nike shoes", "a", 13.25)]),
    (14.20, 15.75, [("teen,", "id", 14.2), ("COMPARE", "bd", 14.55), ("karne ke liye", "sd", 15.2)]),
    (15.75, 18.70, [("jaise", "id", 15.8), ("best laptop", "a", 16.25), ("UNDER 50,000", "bd", 17.35)]),
    (18.72, 20.58, [("chaar,", "i", 18.75), ("KHAREEDNE", "b", 19.6), ("ke liye", "s", 20.15)]),
    (20.83, 22.63, [("jaise", "i", 20.85), ("laptop price near me", "a", 21.2)]),
    (22.89, 24.50, [("jo", "i", 22.9), ("“KAISE”", "b", 23.2), ("search karta hai", "s", 23.75)]),
    (24.62, 25.45, [("use", "i", 24.62), ("TIPS", "b", 24.8), ("chahiye", "s", 25.1)]),
    (25.53, 26.85, [("aur jo", "i", 25.55), ("KHAREEDNA", "b", 25.85), ("chahta hai", "s", 26.4)]),
    (27.18, 29.17, [("use", "i", 27.18), ("PRICE", "b", 27.45), ("aur options", "a", 27.95), ("chahiye", "s", 28.65)]),
    (29.28, 31.05, [("ek", "i", 29.3), ("digital marketer", "a", 29.6), ("ke liye", "s", 30.55)]),
    (31.17, 32.90, [("ye samajhna", "s", 31.2), ("ZAROORI", "b", 31.75), ("hai ki", "i", 32.45)]),
    (32.90, 34.75, [("customer kya", "s", 32.95), ("SEARCH", "b", 33.45), ("kar raha hai", "s", 34.0)]),
    (35.10, 37.20, [("aur use", "sd", 35.1), ("kis tarah ka", "id", 35.55), ("CONTENT", "bd", 36.0), ("chahiye", "sd", 36.65)]),
    (37.40, 39.60, [("aap sabse zyada", "s", 37.4), ("kis TYPE ki", "b", 38.05), ("search karte ho?", "a", 38.75)]),
    (40.10, 99.0, [("COMMENT", "b", 40.12), ("karo!", "a", 40.45)]),
]
CAPIMG = {}
for g in GROUPS:
    for txt, st, _ in g[2]:
        f, col, _l = STY[st]
        CAPIMG[(txt, st)] = text_img(txt, f, col, glow=8 if col == (255, 255, 255) or col == ACC else 0)
CAP_Y = {"cam": 1290, "collage1": 1560, "collage3": 1600, "collage4": 1560}
def draw_caps(base, ts, kind, cut_out_time):
    for a, b, lines in GROUPS:
        if not (a - 0.05 <= ts < b + 0.12): continue
        out = prog(ts, b - 0.02, 0.14)
        hs = [CAPIMG[(tx, st)].height * STY[st][2] for tx, st, _ in lines]
        tot = sum(hs); y = (1640 if 37.3 <= ts < 39.63 else CAP_Y.get(kind, 1290)) - tot / 2
        for (tx, st, tt), h in zip(lines, hs):
            im = CAPIMG[(tx, st)]
            p = prog(ts, tt, 0.28)
            if p > 0:
                sc = (0.9 + 0.1 * eout(p)) * (1 + 0.04 * out)
                paste_c(base, im, W / 2, y + h / 2 + (1 - eout(p)) * 18, sc, min(1, p * 1.8) * (1 - out), 0, (1 - eout(p)) * 9 + out * 8)
            y += h

# ---------- behind-subject text ----------
BEHIND = [  # (start, end, text, font, size, color, alpha, cy)
    (3.35, 4.83, "ALAG", "anton", 560, (255, 255, 255), 0.92, 700),
    (5.30, 6.65, "4", "anton", 980, ACC, 0.95, 640),
    (19.55, 22.75, "BUY", "anton", 640, (255, 255, 255), 0.9, 700),
    (29.55, 31.12, "MARKETER", "anton", 300, (255, 255, 255), 0.9, 640),
    (33.40, 34.80, "INTENT", "anton", 380, ACC, 0.9, 520),
]
BIMG = {i: text_img(tx, F(fn, sz), col) for i, (_, _, tx, fn, sz, col, _, _) in enumerate(BEHIND)}

# ---------- frame render ----------
def render(t, fr, idx, last_cut):
    ts = src_time(t); sh = shot_at(ts); a0, b0, z0, z1, kind = sh
    p = einout((ts - a0) / max(0.1, (min(b0, SRC_DUR) - a0))); z = z0 + (z1 - z0) * p
    # punch on shot start
    since = ts - a0
    if a0 > 0 and since < 0.25: z *= 1 + 0.05 * (1 - eout(since / 0.25))
    hold = t > OUT_DUR - HOLD
    img, box = cam_frame(fr, idx, z, ts)
    need_mask = kind.startswith("collage") or any(s <= ts < e for s, e, *_ in BEHIND)
    if need_mask:
        m = mask_full(idx).resize((W, H), Image.BILINEAR, box=box)
    base = img.convert("RGBA")

    if kind.startswith("collage"):
        cp = eout(prog(ts, a0, 0.35))
        bg = img.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(4)).resize((W, H)).convert("RGBA")
        paper = set_alpha(PAPERBG, 0.9 * cp)
        bg.alpha_composite(paper); base = bg
        subj = img.convert("RGBA"); subj.putalpha(m)
        # subject drop shadow
        shm = m.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H)).point(lambda v: v * 0.45)
        sl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sl.putalpha(shm)
        k = int(kind[-1]) - 1
        draw_collage_back(base, ts, kind, a0)
        base.alpha_composite(sl, (18, 22)); base.alpha_composite(subj)
        draw_collage_front(base, ts, kind, a0)
    else:
        # behind text
        for i, (s, e, *_r) in enumerate(BEHIND):
            if s <= ts < e:
                _, _, tx, fn, sz, col, al, cy = BEHIND[i]
                pi = prog(ts, s, 0.45); po = prog(ts, e - 0.2, 0.2)
                paste_c(base, BIMG[i], W / 2, cy + (1 - eout(pi)) * 60, 0.92 + 0.08 * eout(pi) + 0.03 * prog(ts, s, 3), al * min(1, pi * 2) * (1 - po), 0, (1 - eout(pi)) * 14)
                subj = img.convert("RGBA"); subj.putalpha(m); base.alpha_composite(subj)
        draw_overlays(base, ts, kind)
    # captions
    draw_caps(base, ts, kind, 0)
    rgb = base.convert("RGB")
    # whip transition blur
    for wt in WHIPS:
        tw = t - out_time(wt)
        if -0.12 < tw < 0.16:
            k = 1 - abs(tw) / (0.16 if tw > 0 else 0.12)
            small = rgb.resize((W // 4, H // 4)); arr = np.asarray(small).astype(np.float32); acc = np.zeros_like(arr); n = 9
            sh_px = int(28 * k)
            for j in range(n): acc += np.roll(arr, int((j - n // 2) * sh_px / n * 2), axis=1)
            mb = Image.fromarray((acc / n).astype(np.uint8)).resize((W, H), Image.BILINEAR)
            rgb = Image.blend(rgb, mb, min(1, k * 1.2))
    # end hold: darken + CTA handled in captions
    if hold:
        hp = eout(prog(t, OUT_DUR - HOLD, 0.5))
        rgb = Image.blend(rgb, rgb.filter(ImageFilter.GaussianBlur(10)), hp * 0.0)
    # grade finishing: vignette + grain
    rgb = ImageChops.multiply(rgb, VIG)
    rgb = ImageChops.overlay(rgb, GRAIN[idx % 4]) if False else Image.blend(rgb, ImageChops.overlay(rgb, GRAIN[int(t * 30) % 4]), 0.5)
    # opening fade from black
    if t < 0.25: rgb = Image.blend(Image.new("RGB", (W, H)), rgb, eout(t / 0.25))
    return rgb

def draw_overlays(base, ts, kind):
    # hook search bar
    if 0.2 <= ts < 2.95:
        st = 0.45 if ts < 1.85 else 1.95; txt = "nike shoes" if ts < 1.85 else "best laptop"
        s_, a_, bl = pop_in(ts, 0.3)
        sw = 1 - 0.25 * math.sin(math.pi * prog(ts, 1.8, 0.2))
        paste_c(base, typed_pill(txt, ts, st, 14), W / 2, 330, s_ * sw, a_ * (1 - prog(ts, 2.8, 0.15)), 0, bl)
    # navigational
    if 10.25 <= ts < 14.15:
        o = 1 - prog(ts, 13.95, 0.2)
        s_, a_, bl = pop_in(ts, 10.35); paste_c(base, LBL[1], W / 2, 250, s_, a_ * o, 0, bl)
        if ts >= 12.82:
            s_, a_, bl = pop_in(ts, 12.85); paste_c(base, typed_pill("nike shoes", ts, 12.95, 16), W / 2, 380, s_, a_ * o, 0, bl)
            s_, a_, bl = pop_in(ts, 13.45); paste_c(base, RES_NAV, W / 2, 510, s_, a_ * o, 0, bl)
    # transactional
    if 18.70 <= ts < 22.75:
        o = 1 - prog(ts, 22.55, 0.2)
        s_, a_, bl = pop_in(ts, 18.8); paste_c(base, LBL[3], W / 2, 250, s_, a_ * o, 0, bl)
        if ts >= 20.8:
            s_, a_, bl = pop_in(ts, 20.85); paste_c(base, typed_pill("laptop price near me", ts, 20.95, 18), W / 2, 380, s_, a_ * o, 0, bl)
            s_, a_, bl = pop_in(ts, 21.7); paste_c(base, PRICE, 250, 1030, s_, a_ * o, -4 + 4 * (1 - s_), bl)
            s_, a_, bl = pop_in(ts, 22.0); paste_c(base, PIN, 830, 1000, s_, a_ * o, 3, bl)
    # takeaway chips
    if 23.2 <= ts < 24.55:
        s_, a_, bl = pop_in(ts, 23.75); paste_c(base, CHIP_TIPS, W / 2, 330, s_, a_ * (1 - prog(ts, 24.4, 0.15)), 0, bl)
    if 25.85 <= ts < 29.22:
        s_, a_, bl = pop_in(ts, 27.45); paste_c(base, CHIP_BUY, W / 2, 330, s_, a_ * (1 - prog(ts, 29.05, 0.15)), 0, bl)
    # poll
    if 37.30 <= ts < 39.63:
        o = 1 - prog(ts, 39.5, 0.13)
        s_, a_, bl = pop_in(ts, 37.45); paste_c(base, POLL_HEAD, W / 2, 910, s_, a_ * o, 0, bl)
        for i in range(4):
            s_, a_, bl = pop_in(ts, 37.75 + i * 0.18); paste_c(base, POLL_ROWS[i], W / 2, 1025 + i * 98, s_, a_ * o, 0, bl)
    if ts >= 39.63:
        s_, a_, bl = pop_in(ts, 40.12)
        paste_c(base, comment_box_cached(ts), W / 2, 330, s_, a_, 0, bl)
_cb = {}
def comment_box_cached(ts):
    txt = "Type 3 — Commercial!"; k = int(clamp((ts - 40.3) * 22, 0, len(txt)))
    if k not in _cb: _cb[k] = comment_box(txt[:k] + "|" if k < len(txt) else txt)
    return _cb[k]

def draw_collage_back(base, ts, kind, a0):
    if kind == "collage1":
        s_, a_, bl = pop_in(ts, 6.75); paste_c(base, LBL[0], W / 2, 175, s_, a_, 0, bl)
        s_, a_, bl = pop_in(ts, 6.85, 0.45); paste_c(base, TITLE[0], W / 2, 300, s_, a_, 0, bl)
        s_, a_, bl = pop_in(ts, 7.55); paste_c(base, STICKY1, 860, 640, s_, a_, -8, bl)
    if kind == "collage3":
        s_, a_, bl = pop_in(ts, 14.2); paste_c(base, LBL[2], W / 2, 175, s_, a_, 0, bl)
        s_, a_, bl = pop_in(ts, 14.3, 0.45); paste_c(base, TITLE[2], W / 2, 300, s_, a_, 0, bl)
    if kind == "collage4":
        s_, a_, bl = pop_in(ts, 34.85); paste_c(base, label("4 TYPES OF SEARCH INTENT", True, 44), W / 2, 190, s_, a_, 0, bl)
def draw_collage_front(base, ts, kind, a0):
    if kind == "collage1":
        if ts >= 8.4:
            s_, a_, bl = pop_in(ts, 8.45); paste_c(base, typed_pill("seo kya hai?", ts, 8.6, 15, 680), W / 2, 1010, s_, a_, 0, bl)
            for i in range(2):
                s_, a_, bl = pop_in(ts, 9.1 + i * 0.15); paste_c(base, RES_SEO[i], W / 2 + (i * 2 - 1) * 20, 1150 + i * 130, s_, a_, (i * 2 - 1) * 2, bl)
    if kind == "collage3":
        s_, a_, bl = pop_in(ts, 14.75); paste_c(base, STICKY3, 175, 640, s_, a_, 7, bl)
        s_, a_, bl = pop_in(ts, 16.2, 0.45); paste_c(base, PROD_A, 215, 1060, s_, a_, 6, bl)
        s_, a_, bl = pop_in(ts, 16.45, 0.45); paste_c(base, PROD_B, 865, 1060, s_, a_, -6, bl)
        s_, a_, bl = pop_in(ts, 16.8, 0.3); paste_c(base, VS, W / 2, 1120, s_ * (1 + 0.1 * math.sin(ts * 6)), a_, 0, bl)
        if ts >= 15.8:
            s_, a_, bl = pop_in(ts, 15.85); paste_c(base, typed_pill("best laptop under 50000", ts, 15.95, 20, 760), W / 2, 1335, s_, a_, 0, bl)
    if kind == "collage4":
        pos = [(260, 470, -5), (820, 470, 5), (260, 1060, 4), (820, 1060, -4)]
        for i in range(4):
            x, y, r = pos[i]; s_, a_, bl = pop_in(ts, 35.1 + i * 0.22, 0.4)
            bob = math.sin(ts * 2.2 + i) * 6
            paste_c(base, TYPECARDS[i], x, y + bob, s_ * 0.88, a_, r, bl)

def main():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf",
        "eq=contrast=1.12:saturation=0.80:brightness=-0.025:gamma=0.97,colorbalance=rs=-0.03:gs=-0.01:bs=0.04:rh=0.04:bh=-0.04,curves=all='0/0.02 0.25/0.21 0.75/0.79 1/0.98',unsharp=5:5:0.5",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    nout = int(OUT_DUR * FPS)
    want = None if ONLY is None else sorted(int(round(x * FPS)) for x in ONLY)
    enc = None
    if ONLY is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    cur_idx = -1; frame = None
    for o in range(nout):
        t = o / FPS
        si = min(int(round(src_time(t) * FPS)), NF - 1)
        while cur_idx < si:
            buf = dec.stdout.read(1080 * 1920 * 3)
            if len(buf) < 1080 * 1920 * 3: si = cur_idx; break
            cur_idx += 1; frame = buf
        if want is not None and o not in want:
            if o > want[-1]: break
            continue
        im = Image.frombytes("RGB", (1080, 1920), frame)
        out = render(t, im, cur_idx, 0)
        if enc: enc.stdin.write(out.tobytes())
        else: out.resize((540, 960)).save(f"p_{t:05.2f}.jpg", quality=85)
        if o % 90 == 0: print(o, nout, flush=True)
    if enc: enc.stdin.close(); enc.wait()
    dec.kill()
main()
