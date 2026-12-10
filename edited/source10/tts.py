import json, subprocess, re, numpy as np, onnxruntime as ort, wave, sys
m="tts/vits-piper-hi_IN-priyamvada-medium/hi_IN-priyamvada-medium.onnx"
cfg=json.load(open(m+".json")); pm=cfg["phoneme_id_map"]; sr=cfg["audio"]["sample_rate"]; inf=cfg.get("inference",{})
sess=ort.InferenceSession(m,providers=["CPUExecutionProvider"])
def phon(text):
    parts=re.split(r"([,।.?!])",text); out=""
    for p in parts:
        if p in ",।.?!": out+=("," if p=="," else ".")+" "; continue
        if not p.strip(): continue
        ip=subprocess.run(["espeak-ng","-v","hi","-q","--ipa"],input=p,capture_output=True,text=True).stdout.strip().replace("\n"," ")
        out+=ip
    return out.strip()
def synth(text, length_scale=0.84, ns=0.6, nw=0.8):
    ph=phon(text); ids=[pm["^"][0]]
    for c in ph:
        if c in pm: ids+=pm[c]+pm["_"]
    ids+=pm["$"]
    x=np.array([ids],np.int64); l=np.array([len(ids)],np.int64); sc=np.array([ns,length_scale,nw],np.float32)
    feeds={"input":x,"input_lengths":l,"scales":sc}
    if any(i.name=="sid" for i in sess.get_inputs()): feeds["sid"]=np.array([0],np.int64)
    a=sess.run(None,feeds)[0].squeeze(); return ph,a
if __name__=="__main__":
    L=json.load(open(sys.argv[1]))
    for i,t in enumerate(L):
        ph,a=synth(t); a=a/max(1e-6,np.abs(a).max())*0.9
        w=wave.open(f"v10/vo_{i}.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype(np.int16).tobytes()); w.close()
        print(i, round(len(a)/sr,2), ph[:80])
