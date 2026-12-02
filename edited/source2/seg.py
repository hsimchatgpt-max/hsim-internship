import onnxruntime as ort, numpy as np, subprocess, time
s=ort.InferenceSession("../assets/u2net_human_seg.onnx",providers=["CPUExecutionProvider"])
inp=s.get_inputs()[0].name
dec=subprocess.Popen(["ffmpeg","-v","error","-i","/root/.claude/uploads/53550e3f-f426-52e8-8a53-cab15b6136e0/5dbe4ef6-03.mp4","-vf","scale=320:320","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
mean=np.array([0.485,0.456,0.406]);std=np.array([0.229,0.224,0.225])
out=[];t0=time.time()
while True:
    b=dec.stdout.read(320*320*3)
    if len(b)<320*320*3: break
    x=np.frombuffer(b,np.uint8).reshape(320,320,3)/255.
    x=(x/x.max()-mean)/std
    y=s.run(None,{inp:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    y=(y-y.min())/(y.max()-y.min()+1e-8)
    out.append((y*255).astype(np.uint8))
    if len(out)%100==0: print(len(out),time.time()-t0,flush=True)
np.save("masks320.npy",np.stack(out)); print("done",len(out))
