import numpy as np, subprocess
exec(open("../v17/fx_lib.py").read())
def S(n): return ld(f"../v18/src/{n}.w48.wav")
HEAD=1798/30; TL=190/30
subprocess.run(["ffmpeg","-v","error","-y","-i","in.mp4","-t",f"{HEAD:.4f}","-vn","-ac","1","-ar","48000","head.wav"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i","tail_mus.wav","-ar","48000","mus48.wav"],check=True)
head=ld("head.wav"); mus=ld("mus48.wav")
N=len(head)+int(TL*SR)+SR//10; out=np.zeros(N); out[:len(head)]=head
o=len(head)
def seg(a,b): return mus[int(a*SR):int(b*SR)].copy()
s1=seg(0.033,2.833)*2.2; f=int(0.05*SR); s1[:f]*=np.linspace(0,1,f); s1[-f:]*=np.linspace(1,0,f)
out[o:o+len(s1)]+=s1
s2=seg(9.43,9.43+58/30); f=int(0.05*SR); s2[:f]*=np.linspace(0,1,f)
o2=o+int(2.8*SR); out[o2:o2+len(s2)]+=s2
# fill the 1.6 s hold with a soft pad and fade
add(out,pad([261.6,329.6,392,523.3],TL-2.8+0.3)*0.25,HEAD+2.8)
fx=np.zeros(N)
add(fx,S("fastwhoosh"),HEAD-0.1,0.6); add(fx,S("impact"),HEAD+0.04,0.55); add(fx,pop(),HEAD+0.2,0.6)
add(fx,pop(),HEAD+0.75,0.7); add(fx,S("click"),HEAD+1.83,0.9); add(fx,S("ting"),HEAD+1.86,0.4)
add(fx,S("woosh2"),HEAD+2.7,0.6); add(fx,shimmer(),HEAD+2.85,0.9); add(fx,S("ting"),HEAD+2.8+1.0,0.45)
out+=filt(fx,60,None)*0.5
e=int((HEAD+TL-1.2)*SR); out[e:]*=np.linspace(1,0,N-e)**1.5
sv("mix28.wav",np.tanh(out*1.05)/1.05); print("ok",len(out)/SR)
