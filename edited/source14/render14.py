import numpy as np, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "../v10")
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
_wm = {}
exec(open("../v10/wm.py").read().replace('np.load("wm.npy")', 'np.load("../v10/wm.npy")'), _wm)
unwm = _wm["unwm"]

W, H, FPS = 1080, 1920, 24
FD = "/usr/share/fonts/opentype/inter/"
def F(name, s): return ImageFont.truetype(FD + name, s)
CHAR = (40, 42, 48); BLUE1 = (14, 86, 160); BLUE2 = (41, 182, 246); BLUE = (30, 136, 229)

# ---------------- timeline ----------------
SEG = [("01", 0.95, 4.10), ("02", 0.70, 5.25), ("03", 0.50, 5.50), (None, 0, 1.50),
       ("04", 0.85, 5.40), ("05", 1.15, 2.75), ("END", 0, 2.60)]
T0 = []; t = 0
for c, a, b in SEG: T0.append(t); t += b - a
DUR = t; NF = int(round(DUR * FPS))
def seg_at(T):
    for i in range(len(SEG) - 1, -1, -1):
        if T >= T0[i] - 1e-9: return i
    return 0

# ---------------- source readers ----------------
class Reader:
    def __init__(s, clip):
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"raw/{clip}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                               stdout=subprocess.PIPE); s.i = -1; s.fr = None
    def get(s, idx):
        while s.i < idx:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            s.fr = np.frombuffer(b, np.uint8).reshape(H, W, 3); s.i += 1
        return s.fr
readers = {}
def src(clip, ts):
    if clip not in readers: readers[clip] = Reader(clip)
    return unwm(readers[clip].get(int(round(ts * FPS))))
CROP = (90, 100, 990, 1700)
def zoomed(fr, dx=0, dy=0):
    c = (CROP[0] + dx, CROP[1] + dy, CROP[2] + dx, CROP[3] + dy)
    return Image.fromarray(fr).crop(c).resize((W, H), Image.LANCZOS)
def shake(T):
    for t0, amp in [(0.0, 10), (2.0, 7), (2.45, 13), (17.71, 8)]:
        if 0 <= T - t0 < 0.3:
            k = math.exp(-(T - t0) * 12) * amp; ph = (T - t0) * 60
            return int(round(k * math.sin(ph * 1.3))), int(round(k * math.cos(ph)))
    return 0, 0

# ---------------- helpers ----------------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eback(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def grad_img(w, h, c1, c2, horiz=True):
    g = np.linspace(0, 1, w if horiz else h)
    arr = (np.array(c1)[None] * (1 - g[:, None]) + np.array(c2)[None] * g[:, None]).astype(np.uint8)
    arr = np.tile(arr[None], (h, 1, 1)) if horiz else np.tile(arr[:, None], (1, w, 1))
    return Image.fromarray(arr)
def text_layer(txt, font, fill, grad=None, stroke=0, stroke_fill=None):
    bb = font.getbbox(txt, stroke_width=stroke); w, h = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.text((2 - bb[0], 2 - bb[1]), txt, font=font, fill=255)
    if grad: col = grad_img(w, h, *grad).convert("RGBA")
    else: col = Image.new("RGBA", (w, h), fill + (255,))
    col.putalpha(m)
    if stroke:
        sm = Image.new("L", (w, h), 0); ImageDraw.Draw(sm).text((2 - bb[0], 2 - bb[1]), txt, font=font, fill=255, stroke_width=stroke)
        base = Image.new("RGBA", (w, h), stroke_fill + (255,)); base.putalpha(sm); base.alpha_composite(col); col = base
    return col
def shadow_of(layer, r=8, a=0.5, col=(0, 0, 0)):
    al = layer.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a))
    s = Image.new("RGBA", layer.size, col + (0,)); s.putalpha(al); return s
def paste(canvas, layer, cx, cy, alpha=1.0, scale=1.0, shadow=None):
    if alpha <= 0.003: return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
    if alpha < 1:
        a = layer.getchannel("A").point(lambda v: int(v * alpha)); layer = layer.copy(); layer.putalpha(a)
    x, y = int(cx - layer.width / 2), int(cy - layer.height / 2)
    if shadow:
        pad = shadow[0] * 3; big = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(layer, (pad, pad))
        canvas.alpha_composite(shadow_of(big, *shadow), (x - pad, y - pad + shadow[0] // 2))
    canvas.alpha_composite(layer, (x, y))
def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=outline, width=ow); return im
def grad_rrect(w, h, r, c1, c2):
    g = grad_img(w, h, c1, c2).convert("RGBA"); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); g.putalpha(m); return g

LOGO = Image.open("logo.png").convert("RGBA")
def logo_w(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_CACHE = {}
def logo(w):
    if w not in LOGO_CACHE: LOGO_CACHE[w] = logo_w(w)
    return LOGO_CACHE[w]

# light brand background for cutaways
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([248, 251, 255], np.float32)[None, None] * (1 - y[..., None] / H) + np.array([224, 239, 252], np.float32)[None, None] * (y[..., None] / H)
    for cx, cy, r, col, a in [(150, 300, 520, BLUE2, 0.22), (980, 1500, 620, BLUE, 0.16), (900, 250, 380, (180, 220, 255), 0.35)]:
        d = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))[..., None] * a
        base = base * (1 - d) + np.array(col, np.float32)[None, None] * d
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
BG = make_bg()

# ---------------- captions ----------------
# each group: (t_in, t_out, lines) ; line = (words list [(word, t)], style)  style: 'n' normal, 'h' highlight, 'b' big
def L(style, *wt): return (list(wt), style)
CAPS = [
    (0.10, 2.40, [L("n", ("Kya", .17), ("aapke", .35), ("school", .63), ("mein", 1.00)), L("h", ("expected", 1.67), ("admissions", 2.00))]),
    (2.40, 3.15, [L("r", ("NAHI", 2.45), ("HO", 2.67), ("RAHE?", 2.83))]),
    (3.20, 4.95, [L("n", ("Admission", 3.27), ("season", 3.75)), L("h", ("aa", 4.10), ("gaya", 4.25), ("hai", 4.45))]),
    (4.95, 7.70, [L("n", ("lekin", 4.99), ("parents", 5.25), ("ki", 5.45), ("enquiries", 5.61)), L("h", ("abhi", 6.20), ("bhi", 6.50), ("kam", 6.80), ("hain?", 7.20))], "dark"),
    (10.30, 12.70, [L("n", ("apne", 10.40), ("school", 10.60), ("ko", 10.82)), L("h", ("sahi", 11.18), ("parents", 11.45), ("tak", 11.90)), L("n", ("pahunchaiye", 12.08))]),
    (14.25, 15.85, [L("n", ("This", 14.33), ("admission", 14.55)), L("h", ("season,", 15.05))]),
    (15.85, 17.65, [L("n", ("aapke", 15.93), ("school", 16.23), ("ke", 16.45)), L("h", ("admissions", 16.55), ("badhane", 17.09), ("ki", 17.50))]),
    (17.65, 18.75, [L("b", ("zimmedari", 17.71)), L("bh", ("HAMARI!", 18.20))]),
    (18.80, 20.35, [L("n", ("Contact", 18.92)), L("h", ("ServeVision", 19.46), ("Today", 19.90))]),
]
STY = {"n": (F("InterDisplay-SemiBold.otf", 64), (255, 255, 255), None),
       "h": (F("InterDisplay-ExtraBold.otf", 80), None, (BLUE2, (120, 210, 255))),
       "b": (F("InterDisplay-ExtraBold.otf", 92), (255, 255, 255), None),
       "r": (F("InterDisplay-Black.otf", 104), (255, 255, 255), None),
       "bh": (F("InterDisplay-Black.otf", 124), None, (BLUE2, (130, 215, 255)))}
STY_D = {"n": (F("InterDisplay-SemiBold.otf", 64), CHAR, None),
         "h": (F("InterDisplay-ExtraBold.otf", 84), None, (BLUE1, BLUE2))}
WCACHE = {}
def cap_layer(txt, font, fill, grad):
    asc, desc = font.getmetrics(); bb = font.getbbox(txt)
    w, h = bb[2] - bb[0] + 8, asc + desc + 8
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((4 - bb[0], 4), txt, font=font, fill=255)
    col = grad_img(w, h, *grad).convert("RGBA") if grad else Image.new("RGBA", (w, h), fill + (255,))
    col.putalpha(m); return col
def word_img(w, style, dark):
    k = (w, style, dark)
    if k not in WCACHE:
        f, fill, gr = (STY_D if dark else STY)[style]
        im = cap_layer(w, f, fill, gr)
        if style == "r":
            bx = grad_rrect(im.width + 36, im.height + 6, 26, (214, 40, 40), (240, 75, 60)); bx.alpha_composite(im, (18, 3)); im = bx
        WCACHE[k] = im
    return WCACHE[k]
def draw_caps(cv, T, cy=1120):
    for g in CAPS:
        t_in, t_out, lines = g[0], g[1], g[2]; dark = len(g) > 3
        if not (t_in - 0.01 <= T < t_out): continue
        fade_out = clamp((t_out - T) / 0.08)
        hs = [word_img(lines[i][0][0][0], lines[i][1], dark).height for i in range(len(lines))]
        tot = sum(hs) - 10 * (len(lines) - 1); y = (1100 if dark else cy) - tot / 2
        for (words, style), hh in zip(lines, hs):
            imgs = [word_img(w, style, dark) for w, _ in words]
            sp = 18 if style in ("n",) else 22
            tw = sum(i.width for i in imgs) + sp * (len(imgs) - 1); x = W / 2 - tw / 2
            for (w, tw0), im in zip(words, imgs):
                p = (T - tw0 + 0.04) / 0.16
                if p > 0:
                    a = clamp(p) * fade_out; dy = (1 - eo(p)) * 22
                    sc = 0.85 + 0.15 * eback(p) if style in ("h", "bh", "b", "r") else 1
                    paste(cv, im, x + im.width / 2, y + hh / 2 + dy, a, sc,
                          shadow=None if dark else (7, 0.55))
                x += im.width + sp
            y += hh - 10

# ---------------- graphic elements ----------------
def chart_card(kind, p, w=640, h=230, compact=False):
    """kind 'down' or 'up' small chart card. p = progress 0..1"""
    card = rrect(w, h, 34, (255, 255, 255, 238))
    d = ImageDraw.Draw(card)
    title = "Admissions" if kind == "down" else "Admissions"
    d.text((30, 26), title, font=F("InterDisplay-Bold.otf", 34 if compact else 40), fill=CHAR)
    col = (229, 57, 53) if kind == "down" else BLUE
    tag = "Low" if kind == "down" else "Growing"
    tl = text_layer(tag, F("InterDisplay-Bold.otf", 30), (255, 255, 255))
    pill = rrect(tl.width + 64, 52, 26, col + (255,)); pill.alpha_composite(tl, (44, (52 - tl.height) // 2))
    ImageDraw.Draw(pill).polygon([(14, 34), (30, 34), (22, 20)] if kind == "up" else [(14, 18), (30, 18), (22, 32)], fill=(255, 255, 255))
    if compact: card.alpha_composite(pill, (30, 76))
    else: card.alpha_composite(pill, (w - pill.width - 30, 26))
    pts = [0.25, 0.4, 0.3, 0.55, 0.5, 0.78, 0.95] if kind == "up" else [0.9, 0.75, 0.82, 0.55, 0.6, 0.32, 0.12]
    x0, x1, y0, y1 = (34, w - 34, 145, h - 26) if compact else (40, w - 40, 110, h - 30)
    n = len(pts); q = p * (n - 1)
    xy = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * pts[i]) for i in range(n)]
    k = int(q); fr = q - k
    vis = xy[:k + 1]
    if k < n - 1: vis.append((xy[k][0] + (xy[k + 1][0] - xy[k][0]) * fr, xy[k][1] + (xy[k + 1][1] - xy[k][1]) * fr))
    if len(vis) > 1:
        poly = vis + [(vis[-1][0], y1), (vis[0][0], y1)]
        lay = Image.new("RGBA", card.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(poly, fill=col + (40,)); card.alpha_composite(lay)
        d.line(vis, fill=col, width=8, joint="curve")
        ex, ey = vis[-1]; d.ellipse((ex - 11, ey - 11, ex + 11, ey + 11), fill=col, outline=(255, 255, 255), width=4)
    return card
def icon_pill(txt, icon, dark=False, fs=40, h=86):
    f = F("InterDisplay-Bold.otf", fs)
    tl = text_layer(txt, f, (255, 255, 255) if dark else CHAR)
    w = tl.width + h + 50
    pill = rrect(w, h, h // 2, (34, 36, 42, 240) if dark else (255, 255, 255, 240))
    ic = grad_rrect(h - 20, h - 20, (h - 20) // 2, BLUE1, BLUE2); draw_icon(ic, icon)
    pill.alpha_composite(ic, (10, 10)); pill.alpha_composite(tl, (h + 14, (h - tl.height) // 2)); return pill
def draw_icon(im, icon):
    d = ImageDraw.Draw(im); s = im.width; c = s / 2; Wt = (255, 255, 255)
    if icon == "cal":
        d.rounded_rectangle((s * .24, s * .28, s * .76, s * .76), 6, outline=Wt, width=5); d.line((s * .24, s * .42, s * .76, s * .42), fill=Wt, width=5)
        d.line((s * .36, s * .2, s * .36, s * .33), fill=Wt, width=5); d.line((s * .64, s * .2, s * .64, s * .33), fill=Wt, width=5)
    elif icon == "check":
        d.line([(s * .28, s * .52), (s * .44, s * .67), (s * .73, s * .35)], fill=Wt, width=7, joint="curve")
    elif icon == "target":
        for r, wd in [(.3, 5), (.18, 5)]: d.ellipse((c - s * r, c - s * r, c + s * r, c + s * r), outline=Wt, width=wd)
        d.ellipse((c - 5, c - 5, c + 5, c + 5), fill=Wt)
    elif icon == "g":
        d.arc((s * .26, s * .26, s * .74, s * .74), 40, 330, fill=Wt, width=7); d.line((c, c, s * .74, c), fill=Wt, width=7)
    elif icon == "meta":
        d.arc((s * .2, s * .34, s * .52, s * .66), 0, 360, fill=Wt, width=6); d.arc((s * .48, s * .34, s * .8, s * .66), 0, 360, fill=Wt, width=6)
    elif icon == "pin":
        d.ellipse((s * .33, s * .22, s * .67, s * .56), outline=Wt, width=6); d.polygon([(s * .36, s * .48), (s * .64, s * .48), (c, s * .8)], fill=Wt)
    elif icon == "share":
        for px, py in [(.32, .5), (.68, .3), (.68, .7)]: d.ellipse((s * px - 8, s * py - 8, s * px + 8, s * py + 8), fill=Wt)
        d.line([(s * .68, s * .3), (s * .32, s * .5), (s * .68, s * .7)], fill=Wt, width=5)
    elif icon == "bell":
        d.chord((s * .3, s * .26, s * .7, s * .7), 180, 360, fill=Wt); d.rectangle((s * .3, s * .48, s * .7, s * .62), fill=Wt)
        d.ellipse((c - 6, s * .64, c + 6, s * .76), fill=Wt)
PILL_CACHE = {}
def pill(txt, icon, dark=False, fs=40, h=86):
    k = (txt, icon, dark, fs, h)
    if k not in PILL_CACHE: PILL_CACHE[k] = icon_pill(txt, icon, dark, fs, h)
    return PILL_CACHE[k]

_HH = {}
def hook_head():
    if "h" not in _HH:
        f1 = F("InterDisplay-Black.otf", 58); t1 = text_layer("SCHOOL OWNERS,", f1, CHAR)
        t2 = text_layer("ATTENTION!", f1, (229, 57, 53))
        w = t1.width + t2.width + 140; h = 112
        card = rrect(w, h, 56, (255, 255, 255, 245))
        ic = rrect(76, 76, 38, (229, 57, 53, 255)); d = ImageDraw.Draw(ic)
        d.rectangle((34, 18, 42, 46), fill=(255, 255, 255)); d.ellipse((33, 52, 43, 62), fill=(255, 255, 255))
        card.alpha_composite(ic, (18, 18)); card.alpha_composite(t1, (108, (h - t1.height) // 2)); card.alpha_composite(t2, (122 + t1.width, (h - t2.height) // 2))
        _HH["h"] = card
    return _HH["h"]
def down_arrow():
    if "a" not in _HH:
        im = Image.new("RGBA", (160, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(55, 0), (105, 0), (105, 120), (150, 120), (80, 215), (10, 120), (55, 120)], fill=(229, 57, 53, 255), outline=(255, 255, 255), width=6)
        _HH["a"] = im
    return _HH["a"]
_RV = {}
def red_vignette(cv, a):
    if a <= 0.01: return
    if "v" not in _RV:
        y, x = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        m = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6
        _RV["v"] = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    lay = Image.new("RGBA", (W, H), (210, 20, 20, 0)); lay.putalpha(_RV["v"].point(lambda v: int(v * a))); cv.alpha_composite(lay)
def circle_pip(fr, d, cx=500, cy=600, side=600):
    im = Image.fromarray(fr).crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)).resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255); m = m.resize((d, d), Image.LANCZOS)
    im.putalpha(m)
    out = Image.new("RGBA", (d + 28, d + 28), (0, 0, 0, 0))
    ring = grad_img(d + 28, d + 28, BLUE1, BLUE2).convert("RGBA"); rm = Image.new("L", ((d + 28) * 4,) * 2, 0)
    ImageDraw.Draw(rm).ellipse((0, 0, (d + 28) * 4 - 1, (d + 28) * 4 - 1), fill=255); ring.putalpha(rm.resize((d + 28, d + 28), Image.LANCZOS))
    out.alpha_composite(ring); wm_ = Image.new("RGBA", (d + 12, d + 12), (0, 0, 0, 0)); ImageDraw.Draw(wm_).ellipse((0, 0, d + 11, d + 11), fill=(255, 255, 255, 255))
    out.alpha_composite(wm_, (8, 8)); out.alpha_composite(im, (14, 14)); return out
def rect_pip(fr, w, h, box):
    im = Image.fromarray(fr).crop(box).resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=255); im.putalpha(m)
    out = rrect(w + 16, h + 16, 48, (255, 255, 255, 255)); out.alpha_composite(im, (8, 8)); return out

def leak(cv, p, strength=1.0):
    """blue light leak sweeping, p 0..1"""
    if p <= 0 or p >= 1: return
    a = math.sin(math.pi * p) * strength
    y, x = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    cx = -300 + 1700 * p; cy = 1300 - 700 * p
    g = np.exp(-((x - cx) ** 2 / (2 * 520 ** 2) + (y - cy) ** 2 / (2 * 800 ** 2))) * a
    g2 = np.exp(-((x - (W - cx)) ** 2 / (2 * 380 ** 2) + (y - (H - cy)) ** 2 / (2 * 600 ** 2))) * a * 0.7
    col = np.zeros((H // 4, W // 4, 3), np.float32)
    col += g[..., None] * np.array([60, 170, 255]) + g2[..., None] * np.array([150, 225, 255])
    lay = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    base = np.asarray(cv.convert("RGB")).astype(np.float32); l = np.asarray(lay).astype(np.float32)
    out = 255 - (255 - base) * (255 - l) / 255  # screen
    cv.paste(Image.fromarray(out.astype(np.uint8)).convert("RGBA"))
def flash(cv, a, col=(255, 255, 255)):
    if a <= 0: return
    cv.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * clamp(a)),)))

# ---------------- frame ----------------
CUTS = [T0[1], 4.95, T0[2], 10.30, T0[3], T0[4], T0[5], T0[6]]
def frame(n):
    T = n / FPS; i = seg_at(T); clip, a, b = SEG[i]; ts = a + (T - T0[i])
    fr = src(clip, ts) if clip not in (None, "END") else None
    # cutaway windows (clip still plays underneath for PiP)
    cutB = 4.95 <= T < T0[2]; cutC = T0[2] <= T < 10.30
    if fr is not None and not (cutB or cutC):
        dx, dy = shake(T); cv = zoomed(fr, dx, dy).convert("RGBA")
    else:
        cv = BG.copy()

    # ---- HOOK (0 - 3.15): attention headline + falling chart + red alert ----
    if i == 0:
        hp = T / 0.28; pul = 1 + 0.03 * math.sin(T * 14) * (T > 0.35)
        paste(cv, hook_head(), W / 2, 335, eo(hp), (0.6 + 0.4 * eback(hp)) * pul, shadow=(14, 0.3))
        if T >= 1.55:
            p = (T - 1.55) / 0.3
            paste(cv, chart_card("down", clamp((T - 1.65) / 0.75), 330, 250, compact=True), 850 + (1 - eo(p)) * 300, 620, eo(p), shadow=(14, 0.3))
        if T >= 2.0:  # red arrow slam
            q = (T - 2.0) / 0.18
            paste(cv, down_arrow(), 850, 820 - (1 - eo(q)) * 260, eo(q) * clamp((3.15 - T) / 0.12), 1.0 + 0.25 * (1 - eo(q)))
        if T >= 2.45:
            red_vignette(cv, math.exp(-(T - 2.45) * 4) * 0.55 + 0.12)
    if i == 1 and not cutB:
        if T >= 3.25:
            p = (T - 3.25) / 0.3; out = clamp((4.95 - T) / 0.12)
            paste(cv, pill("Admission Season", "cal", fs=46, h=96), W / 2, 335, eo(p) * out, 0.85 + 0.15 * eback(p), shadow=(12, 0.25))
    if cutB:
        u = T - 4.95
        pp = circle_pip(fr, 400)
        paste(cv, pp, W / 2, 500, eo(u / 0.35), 0.8 + 0.2 * eback(u / 0.4), shadow=(18, 0.25))
        cc = chart_card("down", clamp((T - 5.6) / 1.4), 820, 260)
        paste(cv, cc, W / 2, 860 + (1 - eo((u - 0.25) / 0.4)) * 80, eo((u - 0.25) / 0.35), shadow=(18, 0.22))
    if cutC:
        u = T - T0[2]
        rp = rect_pip(fr, 600, 440, (200, 420, 800, 860))
        paste(cv, rp, W / 2, 520 + (1 - eo(u / 0.4)) * -60, eo(u / 0.3), shadow=(18, 0.25))
        lp = (T - 7.80) / 0.35
        paste(cv, logo(700), W / 2, 820, eo(lp), 0.7 + 0.3 * eback(lp))
        tl = (T - 8.35) / 0.3
        paste(cv, text_layer("Targeted Digital Marketing", F("InterDisplay-SemiBold.otf", 46), CHAR), W / 2, 910, eo(tl))
        for k, (txt, ic, tt) in enumerate([("Google Ads", "g", 8.50), ("Meta Ads", "meta", 8.95), ("Local SEO", "pin", 9.35), ("Social Media", "share", 9.70)]):
            q = (T - tt) / 0.3; cx = 300 if k % 2 == 0 else 780; cy = 1030 + (k // 2) * 108
            paste(cv, pill(txt, ic, dark=True, fs=40, h=88), cx, cy + (1 - eo(q)) * 60, eo(q), 0.8 + 0.2 * eback(q), shadow=(10, 0.25))
    if i == 2 and not cutC:
        p = (T - 10.35) / 0.3; out = clamp((T0[3] - T) / 0.1)
        paste(cv, pill("Sahi Parents tak", "target", fs=46, h=96), W / 2, 335, eo(p) * out, 0.85 + 0.15 * eback(p), shadow=(12, 0.25))
    if i == 3:
        u = T - T0[3] + 0.1
        t1 = text_layer("ADMISSION", F("InterDisplay-Black.otf", 116), CHAR)
        t2 = text_layer("ENQUIRIES", F("InterDisplay-Black.otf", 116), CHAR)
        t3 = text_layer("BADHAIYE", F("InterDisplay-Black.otf", 150), None, (BLUE1, BLUE2))
        paste(cv, t1, W / 2 + (1 - eo(u / 0.25)) * -300, 370, eo(u / 0.2))
        paste(cv, t2, W / 2 + (1 - eo((u - 0.08) / 0.25)) * 300, 500, eo((u - 0.08) / 0.2))
        bars = Image.new("RGBA", (760, 440), (0, 0, 0, 0)); d = ImageDraw.Draw(bars)
        hs = [0.22, 0.36, 0.5, 0.68, 0.92]
        for k, hh in enumerate(hs):
            q = eo((u - 0.15 - k * 0.07) / 0.35); bh = int(370 * hh * q)
            if bh > 2:
                g = grad_rrect(110, bh, 22, BLUE2, BLUE1); bars.alpha_composite(g, (30 + k * 150, 425 - bh))
        q = eo((u - 0.55) / 0.35)
        if q > 0:
            pts = [(85, 360), (235, 310), (385, 250), (535, 170), (685, 50)]
            m = int(q * (len(pts) - 1)); fr_ = q * (len(pts) - 1) - m
            vis = pts[:m + 1] + ([(pts[m][0] + (pts[m + 1][0] - pts[m][0]) * fr_, pts[m][1] + (pts[m + 1][1] - pts[m][1]) * fr_)] if m < len(pts) - 1 else [])
            d.line(vis, fill=CHAR, width=12, joint="curve")
            if q >= 0.99: d.polygon([(700, 12), (650, 50), (712, 82)], fill=CHAR)
        paste(cv, bars, W / 2, 810, 1, shadow=(16, 0.18))
        p3 = (u - 0.45) / 0.3
        paste(cv, t3, W / 2, 1110, eo(p3), 0.6 + 0.4 * eback(p3), shadow=(14, 0.2))
        q = (u - 0.75) / 0.3
        paste(cv, pill("New Admission Enquiry", "bell", fs=36, h=76), W / 2 + (1 - eo(q)) * 500, 1205, eo(q), shadow=(10, 0.2))
    if i == 4:
        if 16.5 <= T < 17.65:
            p = (T - 16.5) / 0.3; out = clamp((17.65 - T) / 0.12)
            paste(cv, chart_card("up", clamp((T - 16.6) / 0.9), 330, 250, compact=True), 850 + (1 - eo(p)) * 300, 620, eo(p) * out, shadow=(14, 0.3))
    if (i == 4 and T >= 17.65) or i == 5:
        p = (T - 17.68) / 0.35
        lg = logo(520); card = rrect(620, 130, 40, (255, 255, 255, 240)); card.alpha_composite(lg, (50, (130 - lg.height) // 2))
        paste(cv, card, W / 2, 335, eo(p), 0.8 + 0.2 * eback(p), shadow=(16, 0.25))
    if i == 6:
        u = T - T0[6]
        lp = (u - 0.15) / 0.45
        paste(cv, logo(900), W / 2, 700, eo(lp), 0.75 + 0.25 * eback(lp))
        tl = (u - 0.45) / 0.3
        paste(cv, text_layer("Targeted Digital Marketing for Schools", F("InterDisplay-SemiBold.otf", 46), CHAR), W / 2, 840, eo(tl))
        bp = (u - 0.7) / 0.35
        bt = text_layer("CONTACT TODAY", F("InterDisplay-ExtraBold.otf", 64), (255, 255, 255))
        btn = grad_rrect(bt.width + 150, 140, 70, BLUE1, BLUE2); btn.alpha_composite(bt, (75, (140 - bt.height) // 2))
        sx = (u - 1.2) / 0.7
        if 0 < sx < 1:
            sh = Image.new("RGBA", btn.size, (0, 0, 0, 0)); x = int(-120 + (btn.width + 240) * sx)
            ImageDraw.Draw(sh).polygon([(x, 0), (x + 60, 0), (x - 20, btn.height), (x - 80, btn.height)], fill=(255, 255, 255, 110))
            sh.putalpha(Image.fromarray(np.minimum(np.asarray(sh.getchannel("A")), np.asarray(btn.getchannel("A"))))); btn.alpha_composite(sh)
        pulse = 1 + 0.025 * math.sin(max(0, u - 1.1) * 6) if u > 1.1 else 1
        paste(cv, btn, W / 2, 1030, eo(bp), (0.7 + 0.3 * eback(bp)) * pulse, shadow=(18, 0.3, BLUE1))

    draw_caps(cv, T)

    # transitions
    for c in CUTS:
        if abs(T - c) < 0.2: leak(cv, (T - c + 0.2) / 0.4, 0.42)
    if T < 0.25: flash(cv, 1 - T / 0.25)
    if abs(T - T0[3]) < 0.1: flash(cv, 0.5 * (1 - abs(T - T0[3]) / 0.1))
    if abs(T - T0[6]) < 0.12: flash(cv, 0.6 * (1 - abs(T - T0[6]) / 0.12))
    # hook glitch
    arr = np.asarray(cv.convert("RGB"))
    if T < 0.3 or abs(T - 2.45) < 0.06 or abs(T - 17.71) < 0.06:
        arr = arr.copy(); s = 14
        arr[:, s:, 0] = arr[:, :-s, 0]; arr[:, :-s, 2] = arr[:, s:, 2]
        rng = np.random.default_rng(n)
        for _ in range(5):
            y0 = rng.integers(0, H - 80); hh = rng.integers(20, 80); sh_ = rng.integers(-40, 40)
            arr[y0:y0 + hh] = np.roll(arr[y0:y0 + hh], sh_, 1)
    return arr

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "video14.mp4"
    only = [float(x) for x in sys.argv[2:]]
    if only:
        for t in only:
            for r in list(readers): del readers[r]
            # sequential read needed: render from start of segment
            n = int(round(t * FPS)); Image.fromarray(frame(n)).save(f"chk_{t:05.2f}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "9", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(NF):
        p.stdin.write(frame(n).tobytes())
        if n % 48 == 0: print(n, NF, flush=True)
    p.stdin.close(); p.wait(); print("done", DUR)
