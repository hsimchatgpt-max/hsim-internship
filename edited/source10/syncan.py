import numpy as np, subprocess, sys
def analyze(npy,t0,dur,pr=True):
    L=np.load(npy); n=len(L)
    fh=np.linalg.norm(L[:,10]-L[:,152],axis=1)
    f1=np.linalg.norm(L[:,13]-L[:,14],axis=1)/fh
    f2=np.linalg.norm(L[:,0]-L[:,17],axis=1)/fh
    f=(f1-np.nanmean(f1))/np.nanstd(f1)+(f2-np.nanmean(f2))/np.nanstd(f2)
    f=np.convolve(f,np.ones(3)/3,'same')
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-t",str(dur),"-i","base.wav","-ac","1","-ar","16000","-af","highpass=200,lowpass=3500","-f","s16le","-"],capture_output=True).stdout
    a=np.frombuffer(r,np.int16).astype(float)
    env=20*np.log10(np.array([np.sqrt(np.mean(a[int(i*16000/30):int((i+1)*16000/30)]**2)+1) for i in range(n)]))
    v=env>env.max()-22
    env=np.convolve(env,np.ones(3)/3,'same')
    seg=[];i=0
    while i<n:
        if v[i]:
            j=i
            while j<n and v[j:j+5].any(): j+=1
            if j-i>6: seg.append((i,j))
            i=j
        else: i+=1
    res=[]
    for (s,e) in seg:
        sc={}
        for lag in range(-10,11):
            a0,a1=s+lag-5,e+lag+5
            if a0<0 or a1>n: continue
            ee=np.full(a1-a0,env[max(0,s-8):s].min() if s>0 else env.min()); ee[5:5+e-s]=env[s:e]
            sc[lag]=np.corrcoef(f[a0:a1],ee)[0,1]
        if not sc: res.append((s,e,0,0,0));continue
        best=max(sc,key=sc.get); c0=sc.get(0,np.nan)
        res.append((s,e,best,sc[best],c0))
        if pr: print(f"{t0+s/30:6.2f}-{t0+e/30:6.2f} lag {best:+3d} c={sc[best]:.2f} c0={c0:.2f}")
    return res
if __name__=="__main__": analyze(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]))
