import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = "/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/a03b4d07-02.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else "video_only.mp4"
W, H, FPS = 1080, 1920, 30
DUR = 28.14
ONLY = None
if len(sys.argv) > 2:  # preview frames: comma separated seconds
    ONLY = [float(x) for x in sys.argv[2].split(",")]

FD = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(FD + {"black": "InterDisplay-Black.otf", "blacki": "InterDisplay-BlackItalic.otf",
    "bold": "InterDisplay-Bold.otf", "semi": "InterDisplay-SemiBold.otf", "med": "InterDisplay-Medium.otf",
    "xbi": "InterDisplay-ExtraBoldItalic.otf", "reg": "Inter-Regular.otf"}[w], s)

GREEN = (74, 222, 128); LIME = (190, 255, 80); ORANGE = (255, 106, 61); NAVY = (14, 22, 58)
INK = (22, 24, 33)

# ---------------- easing ----------------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def einout(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.9): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

# ---------------- asset helpers ----------------
SS = 3
def rrect(w, h, r, fill, outline=None, ow=0):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], r * SS, fill=fill, outline=outline, width=ow * SS)
    return im.resize((w, h), Image.LANCZOS)
def grad_rrect(w, h, r, c1, c2, horiz=False):
    g = np.linspace(0, 1, w if horiz else h)
    arr = np.zeros((h, w, 4), np.uint8)
    for i in range(3):
        v = (c1[i] * (1 - g) + c2[i] * g).astype(np.uint8)
        arr[..., i] = v[None, :] if horiz else v[:, None]
    arr[..., 3] = 255
    im = Image.fromarray(arr, "RGBA"); m = rrect(w, h, r, (255, 255, 255, 255)).split()[3]
    im.putalpha(m); return im
def shadow(im, blur=30, off=(0, 18), alpha=90, pad=80):
    a = im.split()[3]
    sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", sh.size, 0); m.paste(a, (pad + off[0], pad + off[1]))
    m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh.putalpha(m); sh.alpha_composite(im, (pad, pad)); return sh, pad
def text_img(txt, font, fill, stroke=0, sfill=(0, 0, 0), shadow_px=0):
    bb = font.getbbox(txt, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 20 + shadow_px, bb[3] - bb[1] + 20 + shadow_px
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow_px:
        d.text((10 - bb[0] + shadow_px, 10 - bb[1] + shadow_px), txt, font=font, fill=(0, 0, 0, 120), stroke_width=stroke, stroke_fill=(0, 0, 0, 120))
        im = im.filter(ImageFilter.GaussianBlur(3)); d = ImageDraw.Draw(im)
    d.text((10 - bb[0], 10 - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im
def paste_c(base, im, cx, cy, scale=1., alpha=1., rot=0.):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    base.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))

# ---------------- static assets ----------------
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = 244 - 10 * ((x - W / 2) ** 2 / W ** 2 + (y - H / 2) ** 2 / H ** 2)
    arr = np.stack([base, base, base + 2], -1)
    for cx, cy, r, col, s in [(150, 300, 420, ORANGE, .10), (950, 1500, 520, GREEN, .10), (900, 250, 300, (120, 140, 255), .08)]:
        g = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))[..., None] * s
        arr = arr * (1 - g) + np.array(col) * g
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for gx in range(30, W, 60):
        for gy in range(30, H, 60): d.ellipse([gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5], fill=(205, 205, 212, 255))
    return im
BG = make_bg()

def make_pill():
    t = text_img("Digital Marketing 101", F("semi", 30), (255, 255, 255))
    w = t.width + 80; p = rrect(w, 64, 32, (20, 20, 26, 255))
    d = ImageDraw.Draw(p); d.ellipse([22, 22, 42, 42], fill=ORANGE)
    p.alpha_composite(t, (52, (64 - t.height) // 2)); return shadow(p, 14, (0, 8), 70, 40)[0]
PILL = make_pill()

def make_cta():
    im = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
    a = text_img("Follow & Save karo", F("bold", 44), INK)
    b1 = text_img("aise aur ", F("med", 36), (90, 92, 104)); b2 = text_img("Digital Marketing tips", F("xbi", 36), ORANGE)
    b3 = text_img(" ke liye", F("med", 36), (90, 92, 104))
    im.alpha_composite(a, ((W - a.width) // 2, 10))
    tw = b1.width + b2.width + b3.width - 40; x = (W - tw) // 2
    im.alpha_composite(b1, (x, 72)); im.alpha_composite(b2, (x + b1.width - 20, 72)); im.alpha_composite(b3, (x + b1.width + b2.width - 40, 72))
    return im
CTA = make_cta()

# card
CW0, CH0 = 780, 1386
CARD_MASK_FULL = rrect(CW0, CH0, 54, (255, 255, 255, 255)).split()[3]

# title panels for each point
def make_panel(num, title, sub):
    w, h = CW0 - 120, 520
    p = grad_rrect(w, h, 46, (30, 46, 140), (8, 12, 40))
    arr = np.array(p).astype(np.float32)
    xs = np.arange(w); stripe = (np.sin(xs / w * np.pi * 14) * 0.5 + 0.5) ** 6 * 26
    arr[..., :3] = np.clip(arr[..., :3] + stripe[None, :, None], 0, 255); p = Image.fromarray(arr.astype(np.uint8), "RGBA")
    hl = rrect(w, h, 46, (0, 0, 0, 0), (120, 150, 255, 140), 3); p.alpha_composite(hl)
    d = ImageDraw.Draw(p)
    n = text_img(num, F("black", 150), (255, 255, 255, 40)); p.alpha_composite(n, (w - n.width - 20, 10))
    tag = text_img(f"SKILL {num} / 04", F("semi", 30), (170, 185, 255)); p.alpha_composite(tag, (50, 60))
    lines = title.split("\n"); y = 170 if len(lines) == 1 else 130
    for ln in lines:
        tt = text_img(ln, F("xbi", 104 if len(lines) == 1 else 88), LIME); p.alpha_composite(tt, ((w - tt.width) // 2, y)); y += tt.height - 18
    s = text_img(sub, F("semi", 38), (255, 255, 255)); p.alpha_composite(s, ((w - s.width) // 2, h - 120))
    return shadow(p, 30, (0, 24), 120, 80)[0]
PANELS = {1: make_panel("01", "SEO", "Google pe free mein upar"), 2: make_panel("02", "Paid Ads", "paise do, ad dikhao"),
          3: make_panel("03", "Social Media", "Insta + FB pe brand"), 4: make_panel("04", "Content", "videos + articles = trust")}
PANEL_T = {1: (3.48, 4.55), 2: (6.55, 7.98), 3: (10.12, 11.40), 4: (14.15, 15.55)}

# chips (skill tags)
def icon_seo(s):
    im = Image.new("RGBA", (s * SS, s * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = SS
    d.ellipse([s * .18 * k, s * .14 * k, s * .66 * k, s * .62 * k], outline=(255, 255, 255), width=int(s * .1 * k))
    d.line([s * .58 * k, s * .56 * k, s * .82 * k, s * .82 * k], fill=(255, 255, 255), width=int(s * .13 * k))
    return im.resize((s, s), Image.LANCZOS)
def icon_ads(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); t = text_img("₹", F("black", int(s * .8)), (255, 255, 255))
    im.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2)); return im
def icon_social(s):
    im = Image.new("RGBA", (s * SS, s * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = SS * s
    d.rounded_rectangle([.15 * k, .15 * k, .85 * k, .85 * k], int(.22 * k), outline=(255, 255, 255), width=int(.09 * k))
    d.ellipse([.33 * k, .33 * k, .67 * k, .67 * k], outline=(255, 255, 255), width=int(.09 * k))
    d.ellipse([.66 * k, .24 * k, .74 * k, .32 * k], fill=(255, 255, 255))
    return im.resize((s, s), Image.LANCZOS)
def icon_play(s):
    im = Image.new("RGBA", (s * SS, s * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = SS * s
    d.polygon([(.32 * k, .2 * k), (.32 * k, .8 * k), (.82 * k, .5 * k)], fill=(255, 255, 255))
    return im.resize((s, s), Image.LANCZOS)
SKILLS = [("SEO", icon_seo, (66, 133, 244), (52, 168, 83)), ("Paid Ads", icon_ads, (255, 140, 0), (255, 70, 70)),
          ("Social Media", icon_social, (240, 60, 140), (130, 60, 230)), ("Content", icon_play, (20, 184, 166), (14, 116, 144))]
def make_app_icon(i, s=150):
    _, ic, c1, c2 = SKILLS[i]
    b = grad_rrect(s, s, int(s * .26), c1, c2); b.alpha_composite(ic(int(s * .62)), (int(s * .19), int(s * .19)))
    gl = rrect(s, s, int(s * .26), (0, 0, 0, 0), (255, 255, 255, 90), 3); b.alpha_composite(gl)
    return shadow(b, 18, (0, 12), 110, 50)[0]
APP = [make_app_icon(i) for i in range(4)]
def make_chip(i, checked=False):
    name, ic, c1, c2 = SKILLS[i]
    t = text_img(name, F("bold", 38), INK); w = t.width + 120; h = 84
    c = rrect(w, h, 42, (255, 255, 255, 255)); ib = grad_rrect(64, 64, 32, c1, c2); ib.alpha_composite(ic(40), (12, 12))
    c.alpha_composite(ib, (10, 10)); c.alpha_composite(t, (84, (h - t.height) // 2))
    if checked:
        w2 = w + 64; c2i = rrect(w2, h, 42, (255, 255, 255, 255)); c2i.alpha_composite(c, (0, 0))
        ck = rrect(48, 48, 24, (34, 197, 94, 255)); d = ImageDraw.Draw(ck)
        ck2 = text_img("✓", F("black", 34), (255, 255, 255)); ck.alpha_composite(ck2, ((48 - ck2.width) // 2, (48 - ck2.height) // 2 + 1))
        c2i.alpha_composite(ck, (w - 6, 18)); c = c2i
    return shadow(c, 16, (0, 10), 80, 40)[0]
CHIP = [make_chip(i) for i in range(4)]; CHIPC = [make_chip(i, True) for i in range(4)]

# SEO search UI
def make_search(txt):
    b = rrect(640, 92, 46, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    ic = icon_seo(44); ic2 = Image.new("RGBA", ic.size); ic2.paste((120, 120, 130, 255), (0, 0), ic.split()[3]); b.alpha_composite(ic2, (26, 24))
    t = text_img(txt, F("med", 32), (40, 40, 50)); b.alpha_composite(t, (84, (92 - t.height) // 2))
    return shadow(b, 18, (0, 10), 80, 40)[0]
QUERY = "digital marketing course"
SEARCH = [make_search(QUERY[:k] + ("|" if k < len(QUERY) else "")) for k in range(len(QUERY) + 1)]
def make_result(title, url, mine=False):
    b = rrect(600, 96, 22, (255, 255, 255, 255), (34, 197, 94, 255) if mine else (225, 225, 232, 255), 4 if mine else 2)
    t1 = text_img(url, F("med", 22), (30, 130, 60) if mine else (110, 110, 120)); t2 = text_img(title, F("bold", 30), (26, 60, 200) if not mine else INK)
    b.alpha_composite(t1, (24, 6)); b.alpha_composite(t2, (24, 38))
    if mine:
        bd = rrect(84, 44, 22, (34, 197, 94, 255)); tt = text_img("#1", F("black", 28), (255, 255, 255)); bd.alpha_composite(tt, ((84 - tt.width) // 2, (44 - tt.height) // 2))
        b.alpha_composite(bd, (600 - 100, 26))
    return shadow(b, 14, (0, 8), 60, 30)[0]
RES = [make_result("Top 10 Marketing Tips", "blog.example.com"), make_result("Learn Marketing Online", "courses.example.in"),
       make_result("Aapka Business", "aapkabusiness.com", True)]

# Ads card
def make_ad():
    b = rrect(560, 250, 30, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    sp = rrect(150, 40, 20, (255, 236, 200, 255)); tt = text_img("Sponsored", F("semi", 22), (200, 110, 0)); sp.alpha_composite(tt, ((150 - tt.width) // 2, (40 - tt.height) // 2)); b.alpha_composite(sp, (24, 22))
    img = grad_rrect(150, 150, 20, (255, 160, 60), (255, 80, 80)); img.alpha_composite(icon_ads(100), (25, 25)); b.alpha_composite(img, (24, 78))
    t1 = text_img("Aapka Product", F("bold", 36), INK); b.alpha_composite(t1, (196, 74))
    t2 = text_img("Flat 50% OFF", F("xbi", 34), (230, 70, 40)); b.alpha_composite(t2, (196, 122))
    bt = rrect(200, 58, 29, (20, 20, 26, 255)); t3 = text_img("Shop Now", F("bold", 26), (255, 255, 255)); bt.alpha_composite(t3, ((200 - t3.width) // 2, (58 - t3.height) // 2)); b.alpha_composite(bt, (196, 172))
    return shadow(b, 20, (0, 14), 90, 50)[0]
AD = make_ad()
def make_coin():
    s = 86; c = grad_rrect(s, s, s // 2, (255, 214, 80), (230, 150, 20)); r = rrect(s, s, s // 2, (0, 0, 0, 0), (255, 240, 170, 255), 4); c.alpha_composite(r)
    t = text_img("₹", F("black", 54), (150, 80, 0)); c.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 + 2)); return shadow(c, 8, (0, 6), 80, 20)[0]
COIN = make_coin()
def stat_pill(txt, col):
    t = text_img(txt, F("bold", 32), (255, 255, 255)); b = rrect(t.width + 40, 64, 32, col + (255,)); b.alpha_composite(t, (20, (64 - t.height) // 2))
    return shadow(b, 12, (0, 8), 80, 30)[0]

# social
def make_heart(s=70, col=(255, 60, 100)):
    im = Image.new("RGBA", (s * SS, s * SS)); d = ImageDraw.Draw(im); k = s * SS
    d.ellipse([.05 * k, .12 * k, .53 * k, .6 * k], fill=col); d.ellipse([.47 * k, .12 * k, .95 * k, .6 * k], fill=col)
    d.polygon([(.08 * k, .45 * k), (.92 * k, .45 * k), (.5 * k, .92 * k)], fill=col)
    return im.resize((s, s), Image.LANCZOS)
def bubble(icon_im, col):
    b = rrect(110, 110, 55, col + (255,)); b.alpha_composite(icon_im, ((110 - icon_im.width) // 2, (110 - icon_im.height) // 2 + 4)); return shadow(b, 12, (0, 8), 90, 30)[0]
HEART = bubble(make_heart(58, (255, 255, 255)), (255, 60, 100))
def make_fb_like():
    t = text_img("f", F("black", 80), (255, 255, 255)); b = rrect(150, 150, 75, (24, 119, 242, 255)); b.alpha_composite(t, ((150 - t.width) // 2 + 4, (150 - t.height) // 2 + 6))
    return shadow(b, 18, (0, 12), 110, 50)[0]
def make_insta():
    b = Image.new("RGBA", (150, 150)); g = np.zeros((150, 150, 4), np.uint8); yy, xx = np.mgrid[0:150, 0:150] / 150.
    tt = np.clip((xx + (1 - yy)) / 2, 0, 1)[..., None]
    c = np.array([255, 200, 60]) * (1 - tt) + np.array([200, 40, 170]) * tt
    g[..., :3] = c; g[..., 3] = 255; b = Image.fromarray(g, "RGBA"); b.putalpha(rrect(150, 150, 40, (255, 255, 255, 255)).split()[3])
    b.alpha_composite(icon_social(104), (23, 23)); return shadow(b, 18, (0, 12), 110, 50)[0]
FB, IG = make_fb_like(), make_insta()

# content
def make_video_tile():
    b = grad_rrect(260, 170, 26, (40, 40, 60), (15, 15, 25)); pc = rrect(76, 76, 38, (255, 50, 50, 255)); pc.alpha_composite(icon_play(50), (13, 13))
    b.alpha_composite(pc, (92, 47)); bar = rrect(220, 8, 4, (255, 255, 255, 80)); b.alpha_composite(bar, (20, 150)); bar2 = rrect(120, 8, 4, (255, 50, 50, 255)); b.alpha_composite(bar2, (20, 150))
    return shadow(b, 18, (0, 12), 100, 50)[0]
def make_doc():
    b = rrect(190, 230, 22, (255, 255, 255, 255)); d = ImageDraw.Draw(b)
    d.rounded_rectangle([22, 24, 168, 44], 8, fill=(30, 30, 40)); [d.rounded_rectangle([22, 66 + i * 30, 168 - (i % 3) * 30, 80 + i * 30], 6, fill=(205, 208, 220)) for i in range(5)]
    return shadow(b, 18, (0, 12), 100, 50)[0]
def make_trust():
    t = text_img("Bharosa", F("black", 40), (255, 255, 255)); st = text_img("★★★★★", F("black", 34), (255, 210, 60))
    b = rrect(max(t.width, st.width) + 60, 130, 30, (34, 160, 90, 255)); b.alpha_composite(t, ((b.width - t.width) // 2, 14)); b.alpha_composite(st, ((b.width - st.width) // 2, 66))
    return shadow(b, 16, (0, 10), 100, 40)[0]
VTILE, DOC, TRUST = make_video_tile(), make_doc(), make_trust()

def make_career():
    a = text_img("CAREER IN", F("semi", 26), (180, 190, 255)); b2 = text_img("Digital Marketing", F("xbi", 48), LIME)
    w = max(a.width, b2.width) + 70; b = grad_rrect(w, 130, 34, (30, 46, 140), (8, 12, 40)); b.alpha_composite(a, ((w - a.width) // 2, 14)); b.alpha_composite(b2, ((w - b2.width) // 2, 48))
    return shadow(b, 22, (0, 14), 120, 50)[0]
CAREER = make_career()
def make_combo():
    t = text_img("SEO + Ads + Social + Content", F("bold", 30), (255, 255, 255)); b = rrect(t.width + 50, 64, 32, (20, 20, 26, 255)); b.alpha_composite(t, (25, (64 - t.height) // 2))
    return shadow(b, 14, (0, 8), 90, 30)[0]
COMBO = make_combo()

# ---------------- captions ----------------
GROUPS = [
    (0.52, 1.10, "Digital* Marketing*"), (1.10, 1.88, "ek cheez nahi,"),
    (2.33, 2.85, "chaar* cheezon"), (2.85, 3.35, "ka naam hai"),
    (4.69, 5.50, "Google ki free listing"), (5.50, 6.27, "mein upar* aana"),
    (8.33, 9.05, "paise dekar"), (9.05, 9.80, "ad dikhana*"),
    (11.77, 12.85, "Instagram aur Facebook"), (12.85, 13.89, "par brand* banana"),
    (16.00, 17.15, "kaam ke videos aur articles"), (17.15, 18.26, "se bharosa* banana"),
    (18.65, 19.85, "Har business ko"), (19.85, 21.20, "in chaaron skills ke"), (21.20, 22.53, "combination* ki zaroorat"),
    (23.13, 23.80, "aur agar tum"), (23.80, 24.65, "Digital Marketing mein"), (24.65, 25.75, "career* banana chahte ho"),
    (26.08, 26.95, "toh tumhe bhi"), (26.95, 28.10, "ye chaaron* skills* aani chahiye"),
]
FW = F("black", 74); FK = F("blacki", 80)
CAPS = []
for a, b, txt in GROUPS:
    words = txt.split(); ims = []
    for wd in words:
        k = wd.endswith("*"); wd = wd.rstrip("*")
        ims.append((text_img(wd, FK if k else FW, LIME if k else (255, 255, 255), 7, (10, 10, 16), 6), k))
    L = [len(w.rstrip("*")) + 2 for w in words]; tot = sum(L); acc = 0; times = []
    for l in L: times.append(a + (b - a) * 0.85 * acc / tot); acc += l
    # line layout (wrap at 700px)
    lines = [[]]; lw = 0
    for i, (im, k) in enumerate(ims):
        w = im.width - 22
        if lines[-1] and lw + w > 700: lines.append([]); lw = 0
        lines[-1].append(i); lw += w + 6
    CAPS.append((a, b, ims, times, lines))

def draw_caps(base, t, cx, cy):
    for a, b, ims, times, lines in CAPS:
        if not (a - 0.05 <= t < b + 0.18): continue
        # end: hold until next group start or b+0.18
        out = prog(t, b + 0.02, 0.16) if t > b else 0
        y = cy - (len(lines) - 1) * 46
        for ln in lines:
            ws = [ims[i][0].width - 22 for i in ln]; tw = sum(ws) + 6 * (len(ln) - 1); x = cx - tw / 2
            for i, w in zip(ln, ws):
                p = prog(t, times[i], 0.2)
                if p > 0:
                    im, k = ims[i]
                    sc = (0.55 + 0.45 * eback(p, 2.4)) * (1 - 0.15 * out)
                    paste_c(base, im, x + w / 2, y + (1 - eout(p)) * 26, sc, min(1, p * 2) * (1 - out), -4 * (1 - eout(p)) if k else 0)
                x += w + 6
            y += 92

# ---------------- timeline helpers ----------------
def zoom_at(t):
    keys = [(0, 1.18), (0.45, 1.0), (2.3, 1.0), (2.45, 1.12), (3.4, 1.12), (3.5, 1.0), (4.6, 1.04), (8.3, 1.04), (8.45, 1.12), (9.9, 1.12),
            (10.1, 1.0), (11.7, 1.04), (12.9, 1.04), (13.05, 1.13), (14.1, 1.13), (14.2, 1.0), (16.9, 1.05), (17.15, 1.14), (18.5, 1.14),
            (18.65, 1.0), (24.5, 1.03), (24.65, 1.13), (25.9, 1.13), (26.05, 1.02), (28.2, 1.1)]
    for (t0, z0), (t1, z1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            d = t1 - t0; return z0 + (z1 - z0) * (einout((t - t0) / d) if d > 0.3 else eout((t - t0) / d))
    return keys[-1][1]
def card_geom(t):
    # returns center x, center y, scale
    p = einout(prog(t, 18.45, 0.6)); s = 1.0 - 0.17 * p
    intro = eback(prog(t, 0.0, 0.55), 1.4); s *= 0.82 + 0.18 * intro
    cy = 1010 - 10 * p
    return W / 2, cy, s
def shake(t):
    o = 0
    for tt in (0.0, 2.33, 24.65):
        p = t - tt
        if 0 <= p < 0.25: o += math.sin(p * 90) * 14 * (1 - p / 0.25)
    return o

# ---------------- frame loop ----------------
def render(t, vf):
    fr = BG.copy()
    # top pill
    pp = eback(prog(t, 0.1, 0.5)); paste_c(fr, PILL, W / 2, 150 - (1 - pp) * 40, 0.7 + 0.3 * pp, pp)
    # progress tracker
    if 3.4 <= t:
        for i in range(4):
            st = [3.6, 6.62, 10.24, 14.27][i]; a = eout(prog(t, 3.4 + i * 0.06, 0.4))
            x0 = 300 + i * 125; y0 = 228
            bar = Image.new("RGBA", (110, 10)); d = ImageDraw.Draw(bar); d.rounded_rectangle([0, 0, 109, 9], 5, fill=(205, 207, 216, int(255 * a)))
            f = eout(prog(t, st, 0.5));
            if f > 0: d.rounded_rectangle([0, 0, max(10, int(109 * f)), 9], 5, fill=ORANGE + (int(255 * a),))
            fr.alpha_composite(bar, (x0, y0))
    # card
    cx, cy, s = card_geom(t); cx += shake(t)
    cw, ch = int(CW0 * s), int(CH0 * s)
    z = zoom_at(t)
    src = vf; sw, sh = src.size
    cwz, chz = sw / z, sh / z; fx, fy = 0.5, 0.42
    box = (sw * fx - cwz / 2, max(0, sh * fy - chz / 2), 0, 0); box = (box[0], box[1], box[0] + cwz, box[1] + chz)
    vid = src.resize((cw, ch), Image.BILINEAR, box=box).convert("RGBA")
    m = CARD_MASK_FULL if s == 1 else CARD_MASK_FULL.resize((cw, ch), Image.BILINEAR)
    vid.putalpha(m)
    # shadow
    sh_im = Image.new("L", (cw + 160, ch + 160), 0); sh_im.paste(m, (80, 110)); sh_im = sh_im.resize(((cw + 160) // 4, (ch + 160) // 4)).filter(ImageFilter.GaussianBlur(9)).resize((cw + 160, ch + 160))
    shl = Image.new("RGBA", sh_im.size, (0, 0, 20, 0)); shl.putalpha(sh_im.point(lambda v: v * 110 // 255))
    alpha_in = clamp(t / 0.25)
    fr.alpha_composite(shl, (int(cx - cw / 2 - 80), int(cy - ch / 2 - 80)))
    fr.alpha_composite(vid, (int(cx - cw / 2), int(cy - ch / 2)))
    # flash at start
    top = cy - ch / 2; bot = cy + ch / 2; left = cx - cw / 2; right = cx + cw / 2

    # ---------- hook extras ----------
    p4 = prog(t, 2.33, 0.35)
    if 2.33 <= t < 3.5:
        o = 1 - prog(t, 3.3, 0.2)
        big = text_img("4", F("blacki", 260), ORANGE, 10, (255, 255, 255), 10)
        paste_c(fr, big, right - 40, top + 260, eback(p4, 2.2), o, 8)
    # ---------- SEO ----------
    if 4.55 <= t < 6.75:
        o = 1 - prog(t, 6.45, 0.25); a = eback(prog(t, 4.6, 0.4))
        k = int(clamp((t - 4.72) / 0.75) * len(QUERY))
        paste_c(fr, SEARCH[k], cx, top + 120 - (1 - a) * 40, 0.8 + 0.2 * a, a * o)
        # results: order 0,1,2(mine) -> mine moves to top at 5.62
        mv = einout(prog(t, 5.62, 0.45))
        slots = [0 + mv, 1 + mv, 2 - 2 * mv]
        for i in range(3):
            ra = eout(prog(t, 5.2 + i * 0.08, 0.3))
            sc = 1 + (0.08 * math.sin(math.pi * mv) if i == 2 else 0)
            paste_c(fr, RES[i], cx + (i == 2) * 10 * math.sin(math.pi * mv), top + 245 + slots[i] * 106 + (1 - ra) * 30, sc, ra * o)
    # ---------- Paid ads ----------
    if 8.2 <= t < 10.15:
        o = 1 - prog(t, 9.9, 0.25); a = eback(prog(t, 8.25, 0.45))
        ay = top + 190
        paste_c(fr, AD, cx, ay + (1 - a) * 60, 0.7 + 0.3 * a, min(1, a * 1.5) * o, -3 * (1 - a))
        for i, (sx, sy) in enumerate([(-420, -40), (420, 30), (-380, 200), (400, 220)]):
            st = 8.4 + i * 0.12; p = prog(t, st, 0.4)
            if 0 < p < 1:
                e = eout(p); paste_c(fr, COIN, cx + sx * (1 - e), ay + sy * (1 - e) - math.sin(math.pi * p) * 60, 1 - 0.5 * e, 1 - e ** 4, p * 360)
        pv = prog(t, 9.1, 0.6)
        if pv > 0:
            n = int(12480 * eout(pv)); paste_c(fr, stat_pill(f"Reach  {n:,}", (37, 99, 235)), cx + 150, ay + 165, eback(prog(t, 9.1, 0.3)), o)
    # ---------- Social ----------
    if 11.6 <= t < 14.15:
        o = 1 - prog(t, 13.9, 0.25)
        a1 = eback(prog(t, 11.77, 0.4)); a2 = eback(prog(t, 12.35, 0.4))
        bob = math.sin(t * 4) * 8
        paste_c(fr, IG, left + 150, top + 200 + bob, a1, o, -10 * (1 - a1) + 6)
        paste_c(fr, FB, right - 150, top + 230 - bob, a2, o, 10 * (1 - a2) - 6)
        for i in range(6):
            st = 12.85 + i * 0.16; p = prog(t, st, 1.1)
            if 0 < p < 1:
                xx = cx + (-200 + i * 80) + math.sin(p * 6 + i) * 20
                paste_c(fr, HEART, xx, top + 520 - p * 330, 0.5 + 0.4 * eback(min(1, p * 4)), (1 - p ** 3) * o)
        pf = prog(t, 12.95, 0.8)
        if pf > 0: paste_c(fr, stat_pill(f"+{int(1200 * eout(pf)):,} followers", (225, 48, 108)), cx, top + 110, eback(prog(t, 12.95, 0.3)), o)
    # ---------- Content ----------
    if 15.85 <= t < 18.5:
        o = 1 - prog(t, 18.2, 0.25)
        a1 = eback(prog(t, 16.05, 0.4)); a2 = eback(prog(t, 16.6, 0.4)); bob = math.sin(t * 3.5) * 7
        paste_c(fr, VTILE, left + 200, top + 220 + bob, a1, o, 5 - 8 * (1 - a1))
        paste_c(fr, DOC, right - 160, top + 230 - bob, a2, o, -6 + 8 * (1 - a2))
        a3 = eback(prog(t, 17.35, 0.45), 2.5)
        if a3 > 0: paste_c(fr, TRUST, cx, top + 420, a3, o)
    # ---------- chip on card corner (current skill) ----------
    cur = None
    for i, (a_, b_) in enumerate([(4.4, 6.5), (7.85, 10.0), (11.3, 13.95), (15.45, 18.3)]):
        if a_ <= t < b_ + 0.2: cur = (i, a_, b_)
    if cur:
        i, a_, b_ = cur; p = eback(prog(t, a_, 0.35)); o = 1 - prog(t, b_, 0.2)
        ch_im = CHIP[i]; paste_c(fr, ch_im, left + ch_im.width * 0.4 + 10, bot - 70, 0.8 * p, o)
    # ---------- captions ----------
    panel_on = any(a <= t < b for a, b in PANEL_T.values())
    draw_caps(fr, t, cx, bot - (300 if t < 18.4 else 250) * s)
    # ---------- title panels ----------
    for k, (a, b) in PANEL_T.items():
        if a <= t < b:
            pi = eback(prog(t, a, 0.32), 1.6); po = einout(prog(t, b - 0.22, 0.22))
            sc = (0.5 + 0.5 * pi) * (1 - 0.6 * po)
            paste_c(fr, PANELS[k], cx + po * (-260), cy - 120 + (1 - pi) * 120 + po * 300, sc, min(1, pi * 2) * (1 - po), (1 - pi) * -6)
    # ---------- takeaway ----------
    if t >= 18.5:
        pos = [(-1, -0.33, 0), (1, -0.18, 1), (-1, 0.02, 2), (1, 0.17, 3)]
        final = einout(prog(t, 26.95, 0.5))
        for j, (side, fy, i) in enumerate(pos):
            st = 19.85 + j * 0.28; p = eback(prog(t, st, 0.45), 2.0)
            if p <= 0: continue
            bob = math.sin(t * 2.5 + j) * 10
            ox = cx + side * (cw / 2 - 10); oy = cy + fy * ch + bob
            # final: line up in 2x2 grid below pill
            gx = cx + (-1 if j % 2 == 0 else 1) * 215; gy = top - 0 + (j // 2) * 0  # placeholder
            if final > 0:
                tx = cx + (-1 if j % 2 == 0 else 1) * 175; ty = top + 175 + (j // 2) * 95
                ox = ox + (tx - ox) * final; oy = oy + (ty - oy) * final
            ckd = t >= 27.1 + j * 0.2
            im = CHIPC[i] if ckd else CHIP[i]
            pulse = 1 + 0.08 * math.exp(-max(0, t - (27.1 + j * 0.2)) * 10) if ckd else 1
            paste_c(fr, im, ox, oy, 0.86 * p * pulse, 1, side * -4 * (1 - final))
        pc = eback(prog(t, 21.2, 0.4))
        if 21.2 <= t < 23.2: paste_c(fr, COMBO, cx, top - 40, pc, 1 - prog(t, 22.9, 0.25))
        pk = eback(prog(t, 24.65, 0.45), 2.2)
        if pk > 0: paste_c(fr, CAREER, cx, top + 10, pk, 1, -4 * (1 - pk))
    # CTA bottom
    ca = eout(prog(t, 0.6, 0.6)); paste_c(fr, CTA, W / 2, 1820 + (1 - ca) * 30, 1, ca)
    # white flash on start + on takeaway
    for ft in (0.0, 18.55):
        fp = t - ft
        if 0 <= fp < 0.2:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - fp / 0.2)))); fr.alpha_composite(fl)
    return fr.convert("RGB")

def main():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf",
        "eq=contrast=1.07:saturation=1.18:brightness=0.01:gamma=0.98,colorbalance=rs=0.03:bs=-0.03:rm=0.02,unsharp=5:5:0.6",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    nfr = int(DUR * FPS)
    if ONLY:
        want = {int(round(x * FPS)) for x in ONLY}
        for i in range(nfr):
            buf = dec.stdout.read(1080 * 1920 * 3)
            if not buf: break
            if i in want:
                vf = Image.frombytes("RGB", (1080, 1920), buf); render(i / FPS, vf).resize((540, 960)).save(f"prev_{i / FPS:05.2f}.jpg", quality=85)
            if i > max(want): break
        dec.kill(); return
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    last = None
    for i in range(nfr):
        buf = dec.stdout.read(1080 * 1920 * 3)
        if len(buf) == 1080 * 1920 * 3: last = Image.frombytes("RGB", (1080, 1920), buf)
        enc.stdin.write(render(i / FPS, last).tobytes())
        if i % 60 == 0: print(i, flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()

main()
