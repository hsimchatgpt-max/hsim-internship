import re, json, numpy as np, wave
w=wave.open("raw16.wav");a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
hop=160; e=np.array([np.sqrt((a[i:i+400]**2).mean()) for i in range(0,len(a)-400,hop)]); db=20*np.log10(e+1e-9)
voiced=db>-34
TXT="""She dreamed. | She believed. | She built an empire. | Calling all inspiring women entrepreneurs, | founders and business leaders! | Chandigarh Talks | invites you | to share your achievements, | challenges | and remarkable journey. | Your story could empower thousands of aspiring women. | It's your time | to shine. | Be our next podcast guest."""
anchors=[0.05,0.95,1.77,3.28,5.99,7.84,8.9,9.98,11.64,12.71,14.19,17.42,18.28,19.12,20.78]
blocks=[b.split() for b in TXT.split("|")]
def syl(wd): return max(1,len(re.findall(r"[aeiouy]+",wd.lower())))+(0.6 if wd[-1] in ",.!" else 0)
out=[]
for bi,ws in enumerate(blocks):
    s,en=anchors[bi],anchors[bi+1]
    fr=np.arange(int(s*100),int(en*100)); v=voiced[fr].astype(float)+0.05
    cum=np.concatenate([[0],np.cumsum(v)]); cum/=cum[-1]
    sy=np.array([syl(x) for x in ws]); cs=np.concatenate([[0],np.cumsum(sy)])/sy.sum()
    for i,wd in enumerate(ws):
        st=s+np.searchsorted(cum,cs[i])/100; et=s+np.searchsorted(cum,cs[i+1])/100
        out.append((round(st,2),round(et,2),wd))
json.dump(out,open("words.json","w"))
for o in out: print(o)
