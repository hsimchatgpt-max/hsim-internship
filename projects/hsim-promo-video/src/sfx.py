"""Synthesise a beat-synced sound-effects track for the HSIM promo reel.

Every effect is generated procedurally (no samples), and the event times match
the text/transition timings in index.html. Output: stereo 44.1 kHz WAV.
Usage: python3 sfx.py out.wav
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
DUR = 38.4
rng = np.random.default_rng(7)
L = np.zeros(int(SR * DUR))
R = np.zeros(int(SR * DUR))


def t_axis(d):
    return np.arange(int(SR * d)) / SR


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f):
    return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f):
    return sosfilt(butter(2, f, btype="high", fs=SR, output="sos"), x)


def sweep(f0, f1, d, curve=4.0):
    t = t_axis(d)
    f = f1 + (f0 - f1) * np.exp(-t * curve / d * 3)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i < 0:
        sig, i = sig[-i:], 0
    n = min(len(sig), len(L) - i)
    L[i:i + n] += sig[:n] * gain * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + n] += sig[:n] * gain * np.sqrt((1 + pan) / 2) * 1.414


def env(d, a, decay):
    t = t_axis(d)
    return np.minimum(t / a, 1) * np.exp(-t * decay)


# ---------- effects ----------
def text_hit():
    """Punchy word slam: sub thump + click + short noise snap."""
    d = 0.35
    thump = sweep(220, 48, d, 5) * env(d, 0.002, 14)
    click = hp(rng.standard_normal(int(SR * d)), 2500) * env(d, 0.0005, 90)
    snap = bp(rng.standard_normal(int(SR * d)), 800, 5000) * env(d, 0.001, 35)
    return 0.9 * thump + 0.35 * click + 0.25 * snap


def whoosh(d=0.45, lo=300, hi=6000, rev=False):
    n = rng.standard_normal(int(SR * d))
    t = t_axis(d) / d
    shape = np.sin(np.pi * t) ** 2
    out = np.zeros_like(n)
    bands = np.linspace(lo, hi, 8)
    for k in range(7):  # moving band = pitch sweep feel
        w = np.exp(-((t - k / 6) ** 2) / 0.02)
        out += bp(n, bands[k], bands[k + 1]) * w
    out *= shape
    return out[::-1] if rev else out


def boom(d=2.6):
    sub = sweep(95, 28, d, 2.2) * env(d, 0.003, 2.2)
    crack = lp(rng.standard_normal(int(SR * d)), 3000) * env(d, 0.001, 9)
    rumble = lp(rng.standard_normal(int(SR * d)), 180) * env(d, 0.02, 1.8) * 2.5
    debris = hp(rng.standard_normal(int(SR * d)), 3000) * env(d, 0.05, 4) * 0.25
    return 1.0 * sub + 0.6 * crack + 0.5 * rumble + debris


def riser(d):
    t = t_axis(d)
    tone = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 3 * (t / d) ** 2)) / SR) for f0 in (180, 271, 362)) / 3
    n = rng.standard_normal(len(t))
    noise = np.zeros_like(n)
    for k in range(6):
        seg = slice(int(len(t) * k / 6), len(t))
        noise[seg] += bp(n, 400 + 900 * k, 1400 + 1500 * k)[seg] * 0.3
    vol = (t / d) ** 2.2
    return (0.5 * tone + noise) * vol


def glitch(d=0.4):
    out = np.zeros(int(SR * d))
    pos = 0
    while pos < len(out):
        seg = int(SR * rng.uniform(0.012, 0.045))
        f = rng.choice([220, 440, 880, 1760, 3520])
        t = np.arange(seg) / SR
        s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 if rng.random() < 0.6 else rng.standard_normal(seg)
        s = np.round(s * 4) / 4  # bitcrush
        out[pos:pos + seg] = s[: len(out) - pos] * rng.uniform(0.3, 1)
        pos += seg + int(SR * rng.uniform(0, 0.015))
    return out * np.linspace(1, 0.3, len(out))


def shimmer(d=0.9):
    t = t_axis(d)
    s = np.zeros_like(t)
    for i, f in enumerate([1568, 2093, 2637, 3136, 4186]):
        s += np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(t - i * 0.05, 0) * 6) * (t >= i * 0.05)
    return s * 0.25


def tick():
    d = 0.12
    return (sweep(1800, 600, d, 6) * env(d, 0.0005, 45)) * 0.6


def ding():
    d = 1.4
    t = t_axis(d)
    return sum(np.sin(2 * np.pi * f * t) * a for f, a in [(1046, 1), (2093, 0.5), (3140, 0.25)]) * env(d, 0.002, 3.5) * 0.45


# ---------- timeline (matches index.html) ----------
# intro words slam on beats
for i, tt in enumerate([0.07, 0.53, 1.0, 1.53, 2.02, 2.65, 3.2, 4.3, 4.83]):
    add(text_hit(), tt, 0.55, pan=(-0.25 if i % 2 else 0.25))
add(shimmer(), 2.05, 0.5)                    # "dhamaka" script
add(whoosh(0.5, 400, 7000), 3.62, 0.9, 0.0)  # pink swipe
add(shimmer(1.2), 5.39, 0.55)                # "karo yahan se..."
add(riser(1.07), 5.92, 0.6)                  # build to logo
add(whoosh(0.35, 500, 8000, rev=True), 6.64, 0.6)
add(boom(), 6.99, 0.95)                      # logo explosion
add(shimmer(1.0), 7.6, 0.45)                 # logo light sweep
add(tick(), 8.13, 0.6)                       # tagline
add(whoosh(0.5), 10.15, 0.8)                 # logo moves up

FEAT = [(10.84, "boom", False), (14.65, "glitch", False), (18.46, "orb", True),
        (21.73, "gift", True), (25.31, "slam", True), (28.56, "zoom", True)]
for s, fx, scr in FEAT:
    add(whoosh(0.32, 600, 9000, rev=True), s - 0.32, 0.55)   # exit/transition swoosh
    if fx == "boom":
        add(boom(2.0), s, 0.8)
    elif fx == "glitch":
        add(glitch(0.45), s - 0.05, 0.45)
        add(text_hit(), s, 0.5)
    elif fx == "orb":
        add(boom(2.0), s, 0.7)
        add(shimmer(0.8), s + 0.05, 0.4)
    elif fx == "gift":
        add(boom(1.6), s, 0.6)
        add(ding(), s + 0.05, 0.5)
    elif fx == "slam":
        add(boom(1.8), s, 0.65)
        add(text_hit(), s + 0.02, 0.6)
    elif fx == "zoom":
        add(whoosh(0.3, 300, 5000), s - 0.05, 0.7)
        add(boom(1.8), s, 0.6)
    for k in range(3):                       # each text line lands
        add(text_hit(), s + 0.08 + k * 0.06, 0.18, pan=(k - 1) * 0.4)
    add(tick(), s + 0.12, 0.5)               # icon pop
    if scr:
        add(shimmer(), s + 0.55, 0.35)       # script write-on
add(glitch(0.3), 32.12, 0.35)                # last card glitches out

# CTA
add(riser(0.47), 32.39, 0.55)
add(whoosh(0.47, 800, 9000, rev=True), 32.39, 0.5)
add(boom(), 32.86, 0.95)
add(text_hit(), 32.88, 0.5)
add(text_hit(), 32.96, 0.4)
add(tick(), 33.39, 0.7)                      # button pops in
add(ding(), 33.45, 0.7)
for k in range(3):                           # button shimmer sweeps
    add(shimmer(0.6), 32.86 + 1.6 * (k + 1) - 0.2, 0.18)

# ---------- master ----------
st = np.stack([L, R], 1)
st = np.tanh(st * 1.1) / np.tanh(1.1)       # soft clip
st *= 0.85 / max(1e-9, np.abs(st).max())
pcm = (st * 32767).astype("<i2")
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "sfx.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok")
