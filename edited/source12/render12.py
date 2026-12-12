# v12: user's re-cut of the HSIM story ad. Frames come from my render (video10b) plus the user's own
# girl clip (U 2294-2380); adds the Shaktimaan spin at the HSIM door and edits the user's clip.
import sys, math, subprocess, numpy as np
from PIL import Image
sys.argv_saved = sys.argv; sys.argv = ["render11.py", "noop"]
_src = open("render11.py").read().split('\nif __name__ == "__main__":')[0]
R11 = {"__name__": "r11"}; exec(compile(_src, "render11.py", "exec"), R11)
sys.argv = sys.argv_saved
R10 = R11["R"]; W, H, FPS = 1080, 1920, 30
UFILE = "/mnt/user-data/uploads/f72775a5-4800-4303-a463-7ce99c7081f9/1211.mp4"
C0, C1 = 2294, 2380          # user's clip frames (inclusive) in U timeline
SHIFT = 24                    # after the clip: U frame u == my frame u + 24
NU = 2643
OFF = 34.2                    # render11 clip time T = v10 time - OFF
CUT1 = R11["CUT1"]            # 1.767 -> v10 35.967 (door -> classroom)

def spin_frame(arr, t):
    T = t - OFF
    a = R11["spin_fx"](arr, T)
    fl = 0.
    if T < CUT1: fl = prog(T, CUT1 - 0.12, 0.12) ** 2
    else: fl = math.exp(-(T - CUT1) * 7)
    if fl > 0.005: a = (a * (1 - fl) + 255 * fl).astype(np.uint8)
    return a
prog = R11["prog"]

def reader(path, start=0, n=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if start: cmd = ["ffmpeg", "-v", "error", "-ss", f"{start / FPS:.4f}", "-i", path]
    if n: cmd += ["-frames:v", str(n)]
    p = subprocess.Popen(cmd + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

def main(out):
    mine = reader("video10b.mp4")
    clip = reader(UFILE, C0, C1 - C0 + 1)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "9", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    mi = -1; cur = None
    def mine_at(k):
        nonlocal mi, cur
        while mi < k: cur = next(mine); mi += 1
        return cur
    for u in range(NU):
        if u < C0:
            fr = mine_at(u); t = u / FPS
            if 34.9 <= t < 36.5: fr = spin_frame(fr, t)
        elif u <= C1:
            raw = next(clip); t = u / FPS
            # same v10 overlays as the take it replaces: LEARN. BUILD. IMPLEMENT. builds up into the splice
            R10["T"] = t + 1.05
            fr = R10["render"](raw, t + 1.05, u)
            k = u - C0
            if k < 4: fr = (fr * (1 - 0.35 * (1 - k / 4)) + 255 * 0.35 * (1 - k / 4)).astype(np.uint8)   # soft flash on the cut in
        else:
            fr = mine_at(u + SHIFT)
            k = u - C1 - 1
            if k < 3: fr = (fr * (1 - 0.25 * (1 - k / 3)) + 255 * 0.25 * (1 - k / 3)).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    if sys.argv[1] == "still":
        # quick look: render a few U frames
        for us in sys.argv[2].split(","):
            u = int(us)
            if u < C0:
                fr = next(reader("video10b.mp4", u, 1)); t = u / FPS
                if 34.9 <= t < 36.5: fr = spin_frame(fr, t)
            elif u <= C1:
                raw = next(reader(UFILE, u, 1)); R10["T"] = u / FPS + 1.05; fr = R10["render"](raw, u / FPS + 1.05, u)
            else: fr = next(reader("video10b.mp4", u + SHIFT, 1))
            Image.fromarray(fr).save(f"../v12/st_{u}.jpg", quality=88)
    else: main(sys.argv[1])
