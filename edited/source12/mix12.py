# v12 audio: raw AI music removed (vocal separation), one consistent soft music bed for the whole video,
# louder VO from the door entry, spin SFX at the door, user's re-cut timeline (88.1 s).
import numpy as np, wave, subprocess
src = open("mix10.py").read()
head = src.split("section(0.5,29.78")[0]
head = head.replace('dlg=ld("dlg.wav")', 'dlg=ld("../v12/dlg12_v10.wav")')
# ---------- dialogue without the raw clips' music ----------
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../v12/base_voc.wav", "-af",
                "highpass=f=80,equalizer=f=3200:t=q:w=1:g=3,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,alimiter=limit=0.9",
                "-ar", "48000", "-ac", "1", "../v12/dlg_tmp.wav"], check=True)
w = wave.open("../v12/dlg_tmp.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close()
# lip-sync fix from v10 (girl's first phrase 0.1 s later)
sr = 48000; s0, s1, D, X = int(72.05 * sr), int(74.04 * sr), int(0.1 * sr), int(0.02 * sr)
seg = a[s0:s1].copy(); r = np.linspace(0, 1, X); seg[:X] *= r; seg[-X:] *= r[::-1]
m = np.zeros(s1 - s0); m[:X] = 1 - r; m[-X:] = r[::-1]; a[s0 + D:s1 + D] = a[s0 + D:s1 + D] * m + seg
w = wave.open("../v12/dlg12_v10.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(a, -32768, 32767).astype(np.int16).tobytes()); w.close()
exec(head)                                     # SR, N(88.9), ld, add, filt, generators, dlg, vo(placed at VS), voice ...

# ---------- louder, punchier VO (door entry onwards) ----------
vo = np.zeros(N)
# the user's own recorded voiceover (from their re-cut, 34.3-57.6 s), raw music removed by separation
_w = wave.open("../v12/Uvo_voc.wav"); _u = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).astype(np.float32) / 32768; _sr = _w.getframerate(); _w.close()
_u = np.interp(np.arange(0, len(_u) * SR / _sr) * _sr / SR, np.arange(len(_u)), _u)
_t0 = 33.5; _a, _b = int((34.3 - _t0) * SR), int((57.6 - _t0) * SR); _u = _u[_a:_b]
_f = int(0.08 * SR); _u[:_f] *= np.linspace(0, 1, _f); _u[-_f:] *= np.linspace(1, 0, _f)
add(vo, _u, 34.3)
sv("../v12/vo_raw.wav", vo * 0.9)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../v12/vo_raw.wav", "-af",
                "highpass=f=75,equalizer=f=170:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1:g=3,"
                "acompressor=threshold=-22dB:ratio=4:attack=5:release=90:makeup=6,alimiter=limit=0.95", "-ar", "48000", "-ac", "1", "../v12/vo_strong.wav"], check=True)
vo = ld("../v12/vo_strong.wav")[:N]; vo = np.pad(vo, (0, N - len(vo)))
def arms(x): q = x[np.abs(x) > 0.02]; return np.sqrt((q ** 2).mean()) if len(q) else 1
dlg = ld("../v12/dlg12_v10.wav")[:N]; dlg = np.pad(dlg, (0, N - len(dlg)))
dlg *= 0.30 / max(arms(dlg), 1e-6) * 0.5
vo *= arms(dlg) / arms(vo) * 1.4                # ~3 dB louder than the dialogue
fo = np.ones(N); e = int(86.64 * SR); fo[e:] = 0; fo[e - int(0.2 * SR):e] = np.linspace(1, 0, int(0.2 * SR)); dlg *= fo

# ---------- SFX on the v10 timeline (door glitch/impact replaced by the spin) ----------
sfx_src = src.split("# ---- sfx ----")[1].split("# ---- mix ----")[0]
sfx_src = sfx_src.replace("add(fx,riser(2.6),33.35,0.9); add(fx,impact(),35.95,0.6); add(fx,shimmer(),35.95,0.8)", "")
sfx_src = sfx_src.replace("CUTS=[7.55,15.72,29.78,35.95,57.84,71.69]", "CUTS=[7.55,15.72,29.78,57.84,71.69]")
sfx_src = sfx_src.replace("for k in range(3): add(fx,impact()*0.4,79.5+k*0.28,0.7)", "")
exec(sfx_src)
m11 = open("mix11.py").read()
def env_t(n): return np.arange(n) / SR
for name in ["def vortex", "def boom"]:
    blk = m11.split(name)[1].split("\ndef ")[0]; exec(name + blk)
CUT1 = 35.967
add(fx, vortex(CUT1 - 34.8), 34.8, 1.6); add(fx, whoosh(0.6), CUT1 - 0.55, 1.6); add(fx, glitch(0.25), CUT1 - 0.2, 1.2)
add(fx, boom(1.0) * 1.2, CUT1); add(fx, shimmer(), CUT1 + 0.05, 1.6)

# ---------- remap v10 timeline -> user's timeline ----------
A0, A1, B0 = 76.467, 80.167, 79.367           # drop v10 [A0,A1), insert user's clip at U [A0,B0)
def remap(x, clip=None):
    i0, i1 = int(A0 * SR), int(A1 * SR)
    mid = clip if clip is not None else np.zeros(int((B0 - A0) * SR))
    y = np.concatenate([x[:i0], mid, x[i1:]])
    return y
cw = wave.open("../v12/Uclip_voc.wav"); c = np.frombuffer(cw.readframes(cw.getnframes()), np.int16).astype(np.float32) / 32768; cw.close()
c = np.interp(np.arange(0, len(c) * 48000 / 44100) * 44100 / 48000, np.arange(len(c)), c)
c = c[int((A0 - 76.2) * SR):int((A0 - 76.2) * SR) + int((B0 - A0) * SR)]
c = filt(c, 80, None) * (arms(dlg) / max(arms(c), 1e-6)) * 0.8
NU = int(88.1 * SR)
dlgU = remap(dlg, c)[:NU]; voU = remap(vo)[:NU]; fxU = remap(fx)[:NU]
X = int(0.03 * SR)
for p in (int(A0 * SR), int(B0 * SR)):          # tiny fades at the splice points
    for arr in (dlgU, fxU): arr[p - X:p] *= np.linspace(1, 0, X); arr[p:p + X] *= np.linspace(0, 1, X)
for k in range(3): add(fxU, impact() * 0.4, 78.45 + k * 0.28, 0.7)     # LEARN. BUILD. IMPLEMENT. hits in the user's clip
add(fxU, whoosh(0.4), A0 - 0.2, 0.6); add(fxU, whoosh(0.35), B0 - 0.18, 0.5)
voiceU = dlgU + voU

# ---------- one consistent soft music bed for the whole video ----------
N = NU; mus = np.zeros(N)
PROG = [([220, 261.6, 329.6], 55), ([174.6, 220, 261.6], 43.65), ([261.6, 329.6, 392], 65.4), ([196, 246.9, 293.7], 49)]  # Am F C G
section(0.4, 88.1, PROG, 1, True, 0.9)
env = np.convolve(np.abs(voiceU), np.ones(4800) / 4800, "same"); duck = np.where(env > 0.012, 0.22, 0.55); duck = np.convolve(duck, np.ones(12000) / 12000, "same")
mf = np.minimum(1, np.arange(N) / (0.4 * SR)) * np.minimum(1, (N - np.arange(N)) / (0.8 * SR))
mix = voiceU + fxU * 0.5 + mus * duck * mf * 0.22
mix = np.tanh(mix * 1.05) / np.tanh(1.05)
sv("../v12/mix12b.wav", mix)
db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9))
for s in range(0, 88, 4): print(s, "voice", db(voiceU[s * SR:(s + 4) * SR]), "music", db((mus * duck * mf * 0.22)[s * SR:(s + 4) * SR]), "fx", db(fxU[s * SR:(s + 4) * SR] * 0.5))
