import sys; sys.argv=["x"]
src=open("../v10/tts.py").read().split('if __name__')[0]
import json, numpy as np, wave
TXT="Ye aapke liye. Comment DEMO karo, main aapko free demo class ki detail bhej dunga. Merry Christmas!"
TXT_HI="ये आपके लिए। कमेंट डेमो करो, मैं आपको फ्री डेमो क्लास की डिटेल भेज दूँगा। मेरी क्रिसमस!"
for v in ["rohan"]:
    g={}; exec(src.replace('m="tts/vits-piper-hi_IN-priyamvada-medium/hi_IN-priyamvada-medium.onnx"',f'm="../tts/hi_IN-{v}/hi_IN-{v}-medium.onnx"'),g)
    ph,a=g["synth"](TXT_HI,0.86); a=a/max(1e-6,np.abs(a).max())*0.9; sr=g["sr"]
    w=wave.open(f"tts/cta_{v}.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close()
    print(v, round(len(a)/sr,2), ph[:90])
