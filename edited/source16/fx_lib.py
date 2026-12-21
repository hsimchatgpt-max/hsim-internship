import numpy as np, wave
SR=48000; rng=np.random.default_rng(21)
def ld(n):
    w=wave.open(n); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return a.reshape(-1,w.getnchannels()).mean(1)

def sv(n,a):
    w=wave.open(n,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes()); w.close()

def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones_like(f)
    if lo: m*=1/(1+(lo/np.maximum(f,1))**4)
    if hi: m*=1/(1+(f/hi)**4)
    return np.fft.irfft(X*m,len(x))

def add(buf,s,t,g=1.):
    p=int(t*SR)
    if p>=len(buf) or p<0: return
    e=min(len(buf),p+len(s)); buf[p:e]+=s[:e-p]*g

def piano(fr,L=1.4):
    n=int(L*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*fr*h*t)*a*np.exp(-t*(2.8+h*1.3)) for h,a in [(1,1),(2,.4),(3,.18)])
    return s*np.minimum(1,t/0.004)*0.11

def pad(freqs,L):
    n=int(L*SR); t=np.arange(n)/SR; s=sum(2*((t*f*d)%1)-1 for f in freqs for d in (0.995,1.005)); s=filt(s,150,1400)
    e=np.minimum(1,t/0.4)*np.minimum(1,np.maximum(0,(L-t))/0.3); return s*e*0.018

def kick():
    n=int(.4*SR); t=np.arange(n)/SR; return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(48+90*np.exp(-t*30))/SR)*np.exp(-t*8))*0.55

def clap():
    n=int(.25*SR); s=np.zeros(n)
    for d in (0,.01,.02): add(s,filt(rng.standard_normal(int(.2*SR)),1000,7000)*np.exp(-np.arange(int(.2*SR))/SR/0.05),d)
    return s*0.2

def hat(): n=int(.05*SR); return filt(rng.standard_normal(n),6500)*np.exp(-np.arange(n)/SR/0.015)*0.07

def bass(fr,L): n=int(L*SR); t=np.arange(n)/SR; return np.tanh(1.5*np.sin(2*np.pi*fr*t))*np.minimum(1,t/0.01)*np.exp(-t*1.2)*0.17

def whoosh(L=0.5): n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),500,5000)*np.sin(np.pi*t/L)**2*0.32

def pop(): n=int(.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(900-500*t/.12)/SR)*np.exp(-t*40)*0.5

def click(): n=int(.05*SR); t=np.arange(n)/SR; return (filt(rng.standard_normal(n),2000)*np.exp(-t*150)+np.sin(2*np.pi*1800*t)*np.exp(-t*120))*0.5

def ding(f=1320): n=int(1.2*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*3.5)*0.25

def shimmer(): n=int(1.6*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*(0.5+0.5*np.sin(2*np.pi*(3+i)*t)) for i,f in enumerate([2093,2637,3136,4186]))*np.minimum(1,t/0.05)*np.exp(-t*1.4)*0.06

def riser(L=1.2): n=int(L*SR); t=np.arange(n)/SR; return filt(rng.standard_normal(n),900)*(t/L)**2.5*0.25+np.sin(2*np.pi*np.cumsum(220+880*(t/L)**2)/SR)*(t/L)**2*0.05

def impact(): n=int(1.8*SR); t=np.arange(n)/SR; return np.tanh(1.5*(np.sin(2*np.pi*np.cumsum(30+80*np.exp(-t*6))/SR)*np.exp(-t*2.5)+filt(rng.standard_normal(n),None,1200)*np.exp(-t*5)*0.6))*0.6

def glitch(L=0.35):
    n=int(L*SR); t=np.arange(n)/SR; s=np.zeros(n); k=0
    while k<n:
        seg=int(rng.uniform(0.01,0.04)*SR); f=rng.choice([180,440,880,1600,3200]); typ=rng.integers(0,3)
        tt=np.arange(min(seg,n-k))/SR
        s[k:k+len(tt)]= (np.sign(np.sin(2*np.pi*f*tt)) if typ==0 else (rng.standard_normal(len(tt)) if typ==1 else np.sin(2*np.pi*f*tt)*np.sign(np.sin(2*np.pi*37*tt))))*rng.uniform(0.3,0.9)
        k+=seg
    s=np.round(s*6)/6; return filt(s,100,9000)*0.32*np.minimum(1,(L-t)/0.05)

def tick(): n=int(.03*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*2400*t)*np.exp(-t*200)*0.22
