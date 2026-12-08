import re, json, numpy as np, wave
w=wave.open("raw16.wav");a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
hop=160; e=np.array([np.sqrt((a[i:i+400]**2).mean()) for i in range(0,len(a)-400,hop)]); db=20*np.log10(e+1e-9)
voiced=db>-34
TXT="""Behind every successful business, | there is a story | the world deserves to hear. | Calling all businessmen, entrepreneurs, startup founders, CEOs and industry leaders! Chandigarh Talks invites you to be our special podcast guest. Share your journey, your struggles, your achievements and the vision that transformed your dreams into reality. Showcase your business, | build your personal brand and inspire | the next generation of entrepreneurs. Because your journey is more | than a success story. It could be | someone else's inspiration. Your Journey. Your Voice. Your Legacy. Be the next face of Chandigarh Talks. Connect with us | today to book your podcast session."""
anchors=[0.13,2.63,4.13,5.85,23.05,26.09,30.66,32.94,40.84,42.52]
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
