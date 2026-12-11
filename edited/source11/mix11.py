# audio for the "enter HSIM" power sequence: strong VO + heavy SFX, no music
import numpy as np, wave, subprocess
src = open("mix10.py").read().split("\n")
exec("\n".join(src[0:15]))                       # SR, ld, sv, filt, add, rng
exec("\n".join(l for l in src if l.startswith(("def whoosh", "def pop", "def click", "def ding", "def shimmer", "def riser", "def impact", "def tick"))))
exec(open("mix10.py").read().split("def glitch(L=0.35):")[1].split("def tick")[0].join(["def glitch(L=0.35):", ""]))
DUR = 24.0; N = int(DUR * SR); rng = np.random.default_rng(11)
OFF = 34.2; VS = [34.15, 39.78, 42.39, 45.25, 49.01, 52.94]
CUT1, CUT2, CUT3, BRK, REV = 1.767, 9.033, 16.333, 18.45, 18.70
ITEMS = [5.78, 8.39, 11.25, 15.01]; ABS = 17.85

# ---------- strong voice ----------
vo = np.zeros(N)
for i, t in enumerate(VS):
    v = ld(f"vo48_{i}.wav"); t -= OFF
    if t < 0: v = v[int(-t * SR):]; t = 0
    add(vo, v, t)
sv("../v11/vo_raw.wav", vo * 0.9)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../v11/vo_raw.wav", "-af",
                "highpass=f=75,equalizer=f=170:t=q:w=1:g=5,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3000:t=q:w=1:g=4,equalizer=f=8000:t=q:w=1:g=2,"
                "acompressor=threshold=-22dB:ratio=5:attack=4:release=90:makeup=7,aecho=0.85:0.5:35|65:0.16|0.08,alimiter=limit=0.95,"
                "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", "48000", "-ac", "1", "../v11/vo_strong.wav"], check=True)
vo = ld("../v11/vo_strong.wav")[:N]; vo = np.pad(vo, (0, N - len(vo)))

# ---------- sfx generators ----------
def env_t(n): return np.arange(n) / SR
def clank(f0, L=0.7, g=0.5):
    n = int(L * SR); t = env_t(n); s = np.zeros(n)
    for k, (r, dcy) in enumerate([(1, 5), (2.76, 8), (5.40, 12), (8.93, 18), (13.34, 26)]):
        f = f0 * r * rng.uniform(0.98, 1.02)
        if f > 16000: continue
        s += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * dcy) / (1 + 0.5 * k)
    s += filt(rng.standard_normal(n), 2500) * np.exp(-t * 90) * 0.8
    return s * g
def rattle(L=0.35, dens=26, g=0.35):
    n = int((L + 0.4) * SR); s = np.zeros(n)
    for _ in range(dens):
        c = clank(rng.uniform(1300, 3600), 0.25, rng.uniform(0.3, 1)); p = int(rng.uniform(0, L) * SR); s[p:p + len(c)] += c[:n - p]
    return s * g
def heavy_lock():
    c = clank(420, 1.2, 0.9); c[:int(0.8 * SR)] += clank(980, 0.8, 0.5)
    n = len(c); t = env_t(n); thump = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 8) + 45) / SR) * np.exp(-t * 9) * 0.8
    return np.tanh((c + thump) * 1.2) * 0.7
def groan(L=0.7):
    n = int(L * SR); t = env_t(n); f = 70 + 25 * np.sin(2 * np.pi * 1.3 * t) + rng.uniform(-5, 5)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    s = filt(saw, 120, 900) * np.sin(np.pi * t / L) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 17 * t))
    return s * 0.35
def vortex(L):
    n = int(L * SR); t = env_t(n); k = (t / L)
    nz = rng.standard_normal(n); out = np.zeros(n); B = 2048
    for i in range(0, n, B):           # moving band-pass (rising) by block
        seg = nz[i:i + B + 512]; fc = 300 + 3500 * k[i] ** 1.6
        out[i:i + B] = filt(seg, fc * 0.6, fc * 1.6)[:min(B, n - i)]
    rate = 3 + 22 * k ** 1.5                 # spinning tremolo speeds up
    am = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    tone = np.sin(2 * np.pi * np.cumsum(110 + 700 * k ** 2) / SR) * 0.25
    return (out * am * 1.6 + tone) * k ** 1.3 * 0.6
def boom(g=1.0):
    n = int(2.4 * SR); t = env_t(n)
    sub = np.sin(2 * np.pi * np.cumsum(28 + 90 * np.exp(-t * 5)) / SR) * np.exp(-t * 1.6)
    nz = filt(rng.standard_normal(n), None, 2500) * np.exp(-t * 6) * 0.7
    crack = filt(rng.standard_normal(n), 3000) * np.exp(-t * 40) * 0.6
    return np.tanh((sub + nz + crack) * 1.6) * 0.75 * g
def slam():
    n = int(0.6 * SR); t = env_t(n)
    k = np.sin(2 * np.pi * np.cumsum(55 + 160 * np.exp(-t * 25)) / SR) * np.exp(-t * 7)
    return np.tanh((k + filt(rng.standard_normal(n), 1500) * np.exp(-t * 30) * 0.7) * 1.5) * 0.6
def zap(L=0.45):
    n = int(L * SR); t = env_t(n)
    return np.sin(2 * np.pi * np.cumsum(2400 * np.exp(-t * 6) + 300) / SR) * np.exp(-t * 6) * 0.18 + filt(rng.standard_normal(n), 4000) * np.exp(-t * 12) * 0.06
def shatter():
    n = int(1.6 * SR); s = np.zeros(n)
    for _ in range(70):
        tt = rng.exponential(0.12); p = int(min(tt, 1.2) * SR)
        c = clank(rng.uniform(900, 5000), rng.uniform(0.2, 0.6), rng.uniform(0.25, 0.8) * np.exp(-tt * 2)); s[p:p + len(c)] += c[:n - p]
    t = env_t(n); s += filt(rng.standard_normal(n), 1800) * np.exp(-t * 12) * 0.9
    return np.tanh(s * 0.9) * 0.8
def power_riser(L):
    n = int(L * SR); t = env_t(n); k = t / L
    s = riser(L)[:n] * 2 + np.sin(2 * np.pi * np.cumsum(60 + 400 * k ** 2) / SR) * k ** 2 * 0.3
    s += filt(rng.standard_normal(n), 2000) * k ** 3 * 0.4 * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(8 + 40 * k) / SR))
    return s

fx = np.zeros(N)
# hook start + vortex spin entry
add(fx, boom(0.8), 0.0); add(fx, glitch(0.3), 0.02, 1.2)
add(fx, vortex(CUT1 - 0.6), 0.6, 1.0); add(fx, whoosh(0.6), CUT1 - 0.55, 1.2); add(fx, glitch(0.25), CUT1 - 0.2, 1.1)
add(fx, boom(1.25), CUT1); add(fx, shimmer(), CUT1 + 0.05, 1.4)
add(fx, slam(), 2.05, 1.3); add(fx, slam(), 2.35, 0.9)
# chains wrap and lock
for ai in range(3):
    tw = 2.45 + ai * 0.17
    add(fx, rattle(0.32), tw, 1.0); add(fx, clank(rng.uniform(500, 800), 0.9, 0.55), tw + 0.32)
add(fx, heavy_lock(), 2.45 + 2 * 0.17 + 0.34, 1.1); add(fx, groan(0.9), 3.0, 1.0)
# learning items: in -> energy to mind -> chain strains/cracks
for t in ITEMS:
    add(fx, whoosh(0.4), t - 0.12, 0.8); add(fx, pop(), t + 0.05, 0.8)
    add(fx, zap(), t + 0.3, 1.0); add(fx, ding(1568), t + 0.55, 0.5)
    add(fx, clank(rng.uniform(1800, 2600), 0.5, 0.4), t + 0.95); add(fx, groan(0.6), t + 0.9, 0.7)
for c in (CUT2, CUT3):
    add(fx, glitch(0.2), c - 0.08, 0.9); add(fx, whoosh(0.45), c - 0.2, 0.8)
# everything into his mind -> chains explode -> flash -> blue suit
add(fx, power_riser(BRK - ABS + 0.05), ABS, 1.2)
for k in range(4): add(fx, zap(0.35), ABS + 0.08 * k, 0.8)
add(fx, shatter(), BRK, 1.3); add(fx, boom(1.4), BRK)
add(fx, boom(0.9), REV); add(fx, shimmer(), REV + 0.05, 1.8); add(fx, ding(2093), REV + 0.1, 0.6)
add(fx, pop(), REV + 0.8, 0.9); add(fx, ding(1760), REV + 0.95, 0.6)
add(fx, whoosh(0.5), DUR - 0.45, 0.7)

# keep sfx under the voice where they overlap speech
venv = np.convolve(np.abs(vo), np.ones(4800) / 4800, "same"); duck = np.where(venv > 0.02, 0.7, 1.0); duck = np.convolve(duck, np.ones(4800) / 4800, "same")
mix = vo + fx * duck * 1.0
mix = np.tanh(mix * 1.05) / np.tanh(1.05)
sv("../v11/mix11.wav", mix)
for s in range(0, 24, 3): print(s, round(20 * np.log10(np.sqrt((vo[s * SR:(s + 3) * SR] ** 2).mean()) + 1e-9)), round(20 * np.log10(np.sqrt(((fx * duck * 0.85)[s * SR:(s + 3) * SR] ** 2).mean()) + 1e-9)))
