import numpy as np, wave
w=wave.open("voice16.wav"); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
hop=160; n=len(a)//hop
e=np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2)+1e-12) for i in range(n)])
db=20*np.log10(e); 
k=np.ones(15)/15; dbs=np.convolve(db,k,'same')
thr=np.percentile(dbs,30)+8
print("thr",thr, np.percentile(dbs,[10,30,50,90]))
sp=dbs>thr
# segments
segs=[];s=None
for i,v in enumerate(sp):
    if v and s is None: s=i
    if not v and s is not None:
        segs.append([s/100,i/100]); s=None
if s is not None: segs.append([s/100,n/100])
# merge gaps < .25s
m=[]
for x in segs:
    if m and x[0]-m[-1][1]<0.25: m[-1][1]=x[1]
    else: m.append(x)
for x in m:
    if x[1]-x[0]>0.15: print(f"{x[0]:6.2f} {x[1]:6.2f}")
