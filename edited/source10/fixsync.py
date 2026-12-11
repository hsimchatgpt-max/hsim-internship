import numpy as np, wave
w=wave.open("dlg_orig.wav"); ch=w.getnchannels(); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32).reshape(-1,ch); w.close()
out=a.copy()
def shift(t0,t1,d,xf=0.02):
    s0,s1=int(t0*sr),int(t1*sr); D=int(round(d*sr)); X=int(xf*sr)
    seg=a[s0:s1].copy(); d0,d1=s0+D,s1+D
    ramp=np.linspace(0,1,X)[:,None]
    seg[:X]*=ramp; seg[-X:]*=ramp[::-1]
    m=np.zeros((d1-d0,1),np.float32); m[:X]=1-ramp; m[-X:]=ramp[::-1]
    out[d0:d1]=out[d0:d1]*m+seg
# girl CTA: re-align phrases to lip movement (measured with face landmarks)
shift(72.05,74.04,+0.100)
shift(76.62,80.20,-0.267)
w=wave.open("dlg.wav","wb"); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(out,-32768,32767).astype(np.int16).tobytes()); w.close()
