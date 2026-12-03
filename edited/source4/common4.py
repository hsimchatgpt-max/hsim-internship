import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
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
def paste_c(base, im, cx, cy, scale=1., alpha=1., rot=0., blur=0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if blur > 0.4: im = im.filter(ImageFilter.GaussianBlur(blur))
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
    t = text_img("SEO Basics", F("semi", 30), (255, 255, 255))
    w = t.width + 80; p = rrect(w, 64, 32, (20, 20, 26, 255))
    d = ImageDraw.Draw(p); d.ellipse([22, 22, 42, 42], fill=ORANGE)
    p.alpha_composite(t, (52, (64 - t.height) // 2)); return shadow(p, 14, (0, 8), 70, 40)[0]
PILL = make_pill()
