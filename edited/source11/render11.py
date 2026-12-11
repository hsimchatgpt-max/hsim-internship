# HSIM "enter HSIM" power sequence: spin entry, iron chains, learning items, chain break, blue-suit reveal
import sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
_src = open("render10.py").read().split('if __name__ == "__main__":')[0]
R = {"__name__": "r10"}; exec(compile(_src, "render10.py", "exec"), R)
W, H, FPS = R["W"], R["H"], R["FPS"]
clamp, eout, eback, prog = R["clamp"], R["eout"], R["eback"], R["prog"]
paste_c, shadow, text_img, FT, chip, rrect = R["paste_c"], R["shadow"], R["text_img"], R["FT"], R["chip"], R["rrect"]
BLUE1, BLUE2, MAG1, MAG2, INK = R["BLUE1"], R["BLUE2"], R["MAG1"], R["MAG2"], R["INK"]
MCH, IMPL, unwm, glitch_np, set_alpha = R["MCH"], R["IMPL"], R["unwm"], R["glitch_np"], R["set_alpha"]

OFF = 34.2            # clip time T -> base.mp4 time T+OFF
CUT1, CUT2, CUT3 = 1.767, 9.033, 16.333
BRK = 18.45           # chains break
REV = 18.70           # blue-suit reveal (under flash)
DUR = 24.0
ITEMS = [5.78, 8.39, 11.25, 15.01]
ABS = 17.85           # all knowledge flies into head
rng0 = np.random.default_rng(7)

# ---------- shots: chain arcs (x0,y0,x1,y1,sag) + head ----------
SHOT = {
    "class": dict(arcs=[(55, 905, 425, 890, 34), (45, 978, 432, 990, 30), (60, 1052, 420, 1045, 26)], head=(195, 765)),
    "tA":    dict(arcs=[(45, 885, 340, 870, 32), (40, 955, 360, 965, 30), (50, 1025, 380, 1020, 26)], head=(220, 720)),
    "tB":    dict(arcs=[(-10, 905, 290, 890, 34), (-10, 995, 300, 1005, 30), (-10, 1085, 300, 1078, 26)], head=(95, 780)),
}
def shot_of(T):
    if T < CUT2: return "class"
    if T < CUT3: return "tA"
    return "tB"

# ---------- chain link sprites ----------
def link_sprite(face=True, L=64, Wd=38, th=11, S=4):
    w, h = (L, Wd) if face else (L, th + 3)
    im = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], h * S // 2, fill=255)
    if face: d.rounded_rectangle([th * S, th * S, (w - th) * S, (h - th) * S], (h - 2 * th) * S // 2, fill=0)
    m = (np.asarray(im) > 127).astype(np.uint8)
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 5).astype(np.float32)
    rad = (th * S / 2) if face else ((th + 3) * S / 2)
    sN = np.clip(dist / rad, 0, 1)
    z = np.sqrt(np.clip(1 - (1 - sN) ** 2, 0, 1))
    gy, gx = np.gradient(cv2.GaussianBlur(dist, (0, 0), S))
    gn = np.sqrt(gx * gx + gy * gy) + 1e-6
    nx, ny = -gx / gn * np.sqrt(1 - z * z), -gy / gn * np.sqrt(1 - z * z)
    lx, ly, lz = -0.45, -0.6, 0.66
    dif = np.clip(nx * lx + ny * ly + z * lz, 0, 1)
    hx, hy, hz = lx, ly, lz + 1; hn = math.sqrt(hx * hx + hy * hy + hz * hz)
    spec = np.clip((nx * hx + ny * hy + z * hz) / hn, 0, 1) ** 28
    v = 28 + 120 * dif + 210 * spec
    rgb = np.stack([v * 0.95, v * 0.98, v * 1.05], -1)
    out = np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA").resize((w, h), Image.LANCZOS)
LF, LE = link_sprite(True), link_sprite(False)
_rot = {}
def rot_link(face, ang, scale):
    k = (face, int(round(ang / 4)) * 4 % 360, round(scale, 1))
    if k not in _rot:
        im = LF if face else LE
        if k[2] != 1: im = im.resize((max(2, int(im.width * k[2])), max(2, int(im.height * k[2]))), Image.LANCZOS)
        _rot[k] = im.rotate(k[1], Image.BICUBIC, expand=True)
    return _rot[k]

def arc_links(arc, spacing=40):
    x0, y0, x1, y1, sag = arc
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + sag * 2
    ts = np.linspace(0, 1, 400)
    P = np.stack([(1 - ts) ** 2 * x0 + 2 * (1 - ts) * ts * mx + ts ** 2 * x1, (1 - ts) ** 2 * y0 + 2 * (1 - ts) * ts * my + ts ** 2 * y1], 1)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    for i, s in enumerate(np.arange(8, seg[-1] - 8, spacing)):
        j = np.searchsorted(seg, s); j = min(j, len(P) - 2)
        dx, dy = P[j + 1] - P[j]; ang = -math.degrees(math.atan2(dy, dx))
        u = s / seg[-1]; edge = min(u, 1 - u)
        out.append((P[j][0], P[j][1], ang, i % 2 == 0, u, edge))
    return out
ARCL = {k: [arc_links(a) for a in v["arcs"]] for k, v in SHOT.items()}

def heat_of(T, ai):
    h = 0.
    for k, t in enumerate(ITEMS):
        if k == ai or k == 3: h = max(h, 0.3 * prog(T, t + 0.6, 0.5) if k != 3 else 0.2 * prog(T, t + 0.6, 0.5))
    h = max(h, prog(T, ABS + 0.2, 0.4))
    return h

def draw_chains(base, T, shot):
    lay = Image.new("RGBA", (W, H))
    for ai, links in enumerate(ARCL[shot]):
        tw = 2.45 + ai * 0.17                      # wrap-in time
        n = len(links); h = heat_of(T, ai)
        for li, (x, y, ang, face, u, edge) in enumerate(links):
            appear = tw + 0.32 * (li / n)
            if T < appear: continue
            pa = eout(prog(T, appear, 0.08))
            snap = (1 - eout(prog(T, tw + 0.32, 0.18))) * 14
            sc = 0.82 + 0.18 * clamp(edge / 0.12)
            if T > ABS: x += rng0.normal() * 0 + 3 * math.sin(T * 90 + li) * prog(T, ABS, 0.4); y += 3 * math.cos(T * 77 + li) * prog(T, ABS, 0.4)
            im = rot_link(face, ang, sc)
            if h > 0.02:
                # hot / glowing metal
                hot = min(1, h * (0.5 + 0.5 * math.sin(T * 9 + li * 1.7))) * (1 if h > 0.5 else (li % 3 == 0))
                a = np.asarray(im).astype(np.float32)
                tint = np.array([255, 120 + 100 * clamp(h - 0.7) / 0.3, 40 + 200 * clamp(h - 0.8) / 0.2])
                a[..., :3] = a[..., :3] * (1 - hot * 0.6) + tint * hot * 0.6
                im = Image.fromarray(a.astype(np.uint8), "RGBA")
            dark = 1 - 0.45 * clamp(1 - edge / 0.08)          # ends go round the back
            if dark < 0.99:
                a = np.asarray(im).copy(); a[..., :3] = (a[..., :3] * dark).astype(np.uint8); im = Image.fromarray(a, "RGBA")
            lay.alpha_composite(set_alpha(im, pa), (int(x - im.width / 2), int(y - im.height / 2 - snap * (1 - pa))))
    bb = lay.getbbox()
    if not bb: return
    x0, y0, x1, y1 = max(0, bb[0] - 40), max(0, bb[1] - 40), min(W, bb[2] + 40), min(H, bb[3] + 40)
    crop = lay.crop((x0, y0, x1, y1))
    sh = Image.new("RGBA", crop.size, (0, 0, 0, 0)); sa = crop.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 150 // 255)
    sh.putalpha(sa); base.alpha_composite(sh, (x0 + 3, y0 + 9))
    hmax = max(heat_of(T, i) for i in range(3))
    if hmax > 0.05:
        g = Image.new("RGBA", crop.size, (255, 110, 20, 0)); g.putalpha(crop.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(min(255, v * 1.3 * max(0, hmax - 0.35) / 0.65))))
        base.alpha_composite(g, (x0, y0))
    base.alpha_composite(crop, (x0, y0))

# ---------- chain break debris ----------
DEB = []
for ai, links in enumerate(ARCL["tB"]):
    for (x, y, ang, face, u, edge) in links:
        cx, cy = 150, 990
        dx, dy = x - cx, y - cy; d = math.hypot(dx, dy) + 1
        sp = rng0.uniform(700, 1500)
        DEB.append(dict(x=x, y=y, vx=dx / d * sp + rng0.uniform(-250, 450), vy=dy / d * sp - rng0.uniform(300, 900), a=ang, va=rng0.uniform(-900, 900), face=face))
SPARK = [(rng0.uniform(0, 2 * math.pi), rng0.uniform(500, 2200), rng0.uniform(0.25, 0.7)) for _ in range(140)]
def draw_break(base, T):
    te = T - BRK
    if te < 0 or te > 1.1: return
    for d in DEB:
        x = d["x"] + d["vx"] * te; y = d["y"] + d["vy"] * te + 1400 * te * te
        if y > H + 60: continue
        im = rot_link(d["face"], d["a"] + d["va"] * te, 1.0)
        a = np.asarray(im).astype(np.float32); hot = clamp(1 - te * 1.3)
        a[..., :3] = a[..., :3] * (1 - hot * 0.7) + np.array([255, 200, 120]) * hot * 0.7
        base.alpha_composite(set_alpha(Image.fromarray(a.astype(np.uint8), "RGBA"), clamp(1.2 - te)), (int(x - im.width / 2), int(y - im.height / 2)))
    dr = ImageDraw.Draw(base)
    for ang, sp, life in SPARK:
        if te > life: continue
        k = te / life; x = 150 + math.cos(ang) * sp * te; y = 990 + math.sin(ang) * sp * te + 900 * te * te
        L = 26 * (1 - k)
        dr.line([(x, y), (x - math.cos(ang) * L, y - math.sin(ang) * L)], fill=(255, 220, 140, int(255 * (1 - k))), width=4)
    # shockwave ring
    if te < 0.45:
        k = te / 0.45; rr = 60 + 900 * eout(k)
        ring = Image.new("RGBA", (W, H)); ImageDraw.Draw(ring).ellipse([150 - rr, 990 - rr, 150 + rr, 990 + rr], outline=(255, 240, 210, int(230 * (1 - k))), width=int(30 * (1 - k)) + 2)
        base.alpha_composite(ring.filter(ImageFilter.GaussianBlur(3)))

# ---------- learning items beside him ----------
def item_pos(k):
    im = MCH[k][1]; return 1050 - im.width / 2, 1285 + 112 * k
def head_at(T): return SHOT[shot_of(T)]["head"]
def draw_items(base, T):
    hx, hy = head_at(T)
    dr = ImageDraw.Draw(base)
    for k, t0 in enumerate(ITEMS):
        if T < t0: continue
        cx, cy = item_pos(k)
        im = MCH[k][1] if T > t0 + 0.55 else MCH[k][0]
        p = prog(T, t0, 0.32)
        fly = prog(T, ABS + 0.08 * k, 0.42)
        if fly >= 1: continue
        # energy thread chip -> head (flowing dots)
        if T > t0 + 0.3:
            sx, sy = cx - im.width / 2 + 40, cy
            mx, my = (sx + hx) / 2, min(sy, hy) - 160
            hx2, hy2 = hx, hy - 55
            pts = []
            for j in range(40):
                u = j / 39; pts.append(((1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u * u * hx2, (1 - u) ** 2 * sy + 2 * (1 - u) * u * my + u * u * hy2))
            al = (1 - fly) * prog(T, t0 + 0.3, 0.4)
            ln = Image.new("RGBA", (W, H)); ld = ImageDraw.Draw(ln)
            ld.line(pts, fill=(90, 180, 255, int(150 * al)), width=6)
            for j in range(5):
                u = ((T * 0.8 + j / 5 + k * 0.17) % 1.0); x, y = pts[int(u * 39)]
                ld.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(150, 215, 255, int(200 * al * math.sin(math.pi * u))))
            ln2 = ln.filter(ImageFilter.GaussianBlur(6)); base.alpha_composite(ln2)
            ld2 = Image.new("RGBA", (W, H)); ImageDraw.Draw(ld2).line(pts, fill=(235, 248, 255, int(170 * al)), width=2); base.alpha_composite(ld2)
        if fly > 0:
            e = eout(fly) if fly < 1 else 1; e = fly ** 1.6
            x = cx + (hx - cx) * e; y = cy + (hy - cy) * e - 220 * math.sin(math.pi * e)
            paste_c(base, im, x, y, 1 - 0.85 * e, 1 - 0.6 * e, 0, 4 * e)
        else:
            paste_c(base, im, cx, cy, 0.55 + 0.45 * eback(p), min(1, p * 3), 0, (1 - eout(p)) * 6)

def head_glow(base, T):
    a = prog(T, ABS + 0.15, 0.45) * (1 - prog(T, BRK + 0.05, 0.25))
    for k, t0 in enumerate(ITEMS):   # small pulse each time an item lands
        a = max(a, 0.45 * math.exp(-((T - t0 - 0.9) / 0.25) ** 2))
    if a <= 0.01: return
    hx, hy = head_at(T)
    g = Image.new("RGBA", (700, 700)); d = ImageDraw.Draw(g)
    for rr, al in [(300, 60), (200, 110), (120, 170), (70, 230)]:
        d.ellipse([350 - rr, 350 - rr, 350 + rr, 350 + rr], fill=(150, 210, 255, al))
    g = g.filter(ImageFilter.GaussianBlur(50)); paste_c(base, g, hx, hy, 0.6 + 0.6 * a, a)

# ---------- spin entry (swirl) ----------
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def swirl(arr, cx, cy, A, Rr):
    dx, dy = XX - cx, YY - cy; r = np.sqrt(dx * dx + dy * dy)
    th = A * np.exp(-(r / Rr) ** 2)
    c, s = np.cos(th), np.sin(th)
    mx = (cx + dx * c - dy * s).astype(np.float32); my = (cy + dx * s + dy * c).astype(np.float32)
    return cv2.remap(arr, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def spin_fx(arr, T):
    if 0.75 <= T < CUT1:
        k = prog(T, 0.75, CUT1 - 0.75) ** 2; A = k * 7 * math.pi; Rr = 300 + 520 * k; cx, cy = 470, 860
    elif CUT1 <= T < CUT1 + 0.5:
        k = (1 - eout(prog(T, CUT1, 0.5))); A = -k * 7 * math.pi; Rr = 300 + 520 * k; cx, cy = 300, 900
    else: return arr
    if k < 0.01: return arr
    a = arr.copy()
    # golden / blue energy streaks that get twisted into a vortex
    im = Image.fromarray(a); d = ImageDraw.Draw(im, "RGBA")
    for j in range(28):
        ang = j / 28 * 2 * math.pi + T * 3
        L0, L1 = 40, 700
        col = (255, 200, 90, int(170 * k)) if j % 2 else (90, 170, 255, int(170 * k))
        d.line([(cx + L0 * math.cos(ang), cy + L0 * math.sin(ang)), (cx + L1 * math.cos(ang), cy + L1 * math.sin(ang))], fill=col, width=10)
    a = np.asarray(im)
    acc = np.zeros_like(a, np.float32)
    for f in (1.0, 0.93, 0.86, 0.79):
        acc += swirl(a, cx, cy, A * f, Rr)
    out = acc / 4
    r = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2); gl = np.exp(-(r / (260 + 300 * k)) ** 2) * 0.75 * k
    out = out * (1 - gl[..., None]) + 255 * gl[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------- hook text ----------
H1 = shadow(text_img("15 DIN", FT("Anton.ttf", 250), (255, 255, 255, 255), 8, BLUE1), 16, (0, 10), 200, 40)
H2 = chip("SAB BADAL JAYEGA", MAG1, MAG2, 60)
def hook_text(base, T):
    for im, cy, t0 in [(H1, 330, 2.05), (H2, 540, 2.35)]:
        p = prog(T, t0, 0.2); q = prog(T, 4.55, 0.25)
        if p <= 0 or q >= 1: continue
        paste_c(base, im, 540, cy, (2.2 - 1.2 * eout(p)) * (1 - 0.15 * q), min(1, p * 2.5) * (1 - q), 0, (1 - p) * 8)

def progress(base, T):
    if not (1.9 <= T < BRK + 0.25): return
    t10 = 35.95 + (T - CUT1) * (57.84 - 35.95) / (BRK - CUT1)
    t10 = min(t10, 57.83)
    R["progress"](base, t10)

# ---------- blue suit reveal (freeze) ----------
FRZ = Image.open("../v11/freeze.png").convert("RGBA")
_m = np.asarray(Image.open("../v11/freeze_mask.png").convert("L")).astype(np.float32) / 255
_m[:, :575] = 0
MASK = Image.fromarray((np.clip((_m - 0.35) / 0.3, 0, 1) * 255).astype(np.uint8))
PERSON = FRZ.copy(); PERSON.putalpha(MASK)
AURA = MASK.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22))
SPK = [(rng0.uniform(560, 1080), rng0.uniform(400, 1500), rng0.uniform(0, 6.28), rng0.uniform(8, 20)) for _ in range(40)]
def reveal(T):
    te = T - REV
    base = FRZ.copy()
    # light rays behind him
    rays = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(rays); cx, cy = 830, 700
    for j in range(18):
        ang = j / 18 * 2 * math.pi + te * 0.25
        d.polygon([(cx, cy), (cx + 1500 * math.cos(ang - .05), cy + 1500 * math.sin(ang - .05)), (cx + 1500 * math.cos(ang + .05), cy + 1500 * math.sin(ang + .05))], fill=(120, 190, 255, 60))
    rays = rays.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(set_alpha(rays, clamp(te / 0.4) * (0.75 + 0.25 * math.sin(te * 4))))
    # blue energy aura around the silhouette
    pulse = 0.7 + 0.3 * math.sin(te * 6)
    au = Image.new("RGBA", (W, H), (70, 160, 255, 0)); au.putalpha(AURA.point(lambda v: int(min(255, v * 1.5 * pulse * clamp(te / 0.3)))))
    base.alpha_composite(au); base.alpha_composite(PERSON)
    dr = ImageDraw.Draw(base)
    for x, y, ph, s in SPK:
        yy = y - (te * 120 + ph * 40) % 500
        v = 0.5 + 0.5 * math.sin(te * 6 + ph); r = s * v
        if v < 0.25: continue
        dr.polygon([(x, yy - r), (x + r * .25, yy - r * .25), (x + r, yy), (x + r * .25, yy + r * .25), (x, yy + r), (x - r * .25, yy + r * .25), (x - r, yy), (x - r * .25, yy - r * .25)], fill=(200, 230, 255, int(220 * v)))
    p = prog(T, REV + 0.75, 0.35)
    if p > 0: paste_c(base, IMPL, 540, 1520, 0.55 + 0.45 * eback(p), min(1, p * 3), 0, (1 - eout(p)) * 6)
    return base

def render(fr, T, fi):
    if T >= REV:
        base = reveal(T)
    else:
        base = Image.fromarray(unwm(fr)).convert("RGBA")
        if T >= 2.4: draw_chains(base, T, shot_of(T)) if T < BRK else None
        head_glow(base, T)
        draw_items(base, T)
        hook_text(base, T)
        progress(base, T)
    draw_break(base, T)
    arr = np.asarray(base.convert("RGB"))
    arr = spin_fx(arr, T)
    # flashes: spin landing + chain break
    fl = 0.
    if T < CUT1: fl = max(fl, prog(T, CUT1 - 0.12, 0.12) ** 2)
    if T >= CUT1: fl = max(fl, math.exp(-(T - CUT1) * 7))
    if T >= BRK - 0.05:
        fl = max(fl, prog(T, BRK - 0.05, 0.2) if T < REV + 0.04 else math.exp(-(T - REV - 0.04) * 5))
    if T < 0.12: fl = max(fl, math.exp(-T * 30))
    if fl > 0.005: arr = (arr * (1 - fl) + 255 * fl).astype(np.uint8)
    # glitch hits on the cuts
    for c in (CUT2, CUT3):
        if c - 0.07 <= T < c: arr = glitch_np(arr, 0.45, fi)
    if CUT1 - 0.2 <= T < CUT1 - 0.12: arr = glitch_np(arr, 0.5, fi)
    return np.ascontiguousarray(arr)

def frames(a, b):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{OFF + a / FPS:.4f}", "-i", "base.mp4", "-frames:v", str(b - a), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = np.zeros((H, W, 3), np.uint8)
    for i in range(b - a):
        T = (a + i) / FPS
        if T < REV:
            buf = p.stdout.read(W * H * 3)
            if len(buf) == W * H * 3: last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        yield a + i, last
    p.kill()

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for ts in sys.argv[2].split(","):
            T = float(ts); fi = int(round(T * FPS))
            for _, fr in frames(fi, fi + 1): Image.fromarray(render(fr, T, fi)).save(f"../v11/s_{T:05.2f}.jpg", quality=88)
    else:
        out = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3])
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "9", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi, fr in frames(a, b): p.stdin.write(render(fr, fi / FPS, fi).tobytes())
        p.stdin.close(); p.wait()
