import sherpa_onnx as so, numpy as np, subprocess, sys, wave, time
inp, out_v, out_m = sys.argv[1:4]
cfg = so.OfflineSourceSeparationConfig(model=so.OfflineSourceSeparationModelConfig(uvr=so.OfflineSourceSeparationUvrModelConfig(model="sep/UVR-MDX-NET-Voc_FT.onnx"), num_threads=8))
sp = so.OfflineSourceSeparation(cfg)
a = subprocess.run(["ffmpeg", "-v", "error", "-i", inp, "-ac", "2", "-ar", "44100", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(a, np.float32).reshape(-1, 2).T.copy()
t = time.time(); r = sp.process(44100, x); print("sec", time.time() - t, len(r.stems))
for st, fn in zip(r.stems, [out_v, out_m]):
    d = np.array(st.data)
    if d.ndim == 1: d = d.reshape(2, -1) if d.size == x.size else d[None]
    m = d.mean(0)
    w = wave.open(fn, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
