import onnxruntime as ort, numpy as np
from PIL import Image, ImageFilter
s=ort.InferenceSession("../assets/u2net_human_seg.onnx",providers=["CPUExecutionProvider"]); inp=s.get_inputs()[0].name
mean=np.array([0.485,0.456,0.406]);std=np.array([0.229,0.224,0.225])
sheet=Image.open("char_sheet.jpg").convert("RGB")
REG={"full":(40,112,375,1068),"close":(395,40,775,597),"smile":(781,70,917,312),"laugh":(921,70,1057,312),"cool":(1062,362,1197,598),"back":(543,690,693,1005)}
for k,box in REG.items():
    im=sheet.crop(box); w,h=im.size; S=max(w,h)
    sq=Image.new("RGB",(S,S),(255,255,255)); sq.paste(im,((S-w)//2,(S-h)//2))
    x=np.asarray(sq.resize((320,320),Image.BILINEAR))/255.; x=(x/x.max()-mean)/std
    y=s.run(None,{inp:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min()+1e-8)
    m=Image.fromarray((y*255).astype(np.uint8)).resize((S,S),Image.LANCZOS).crop(((S-w)//2,(S-h)//2,(S-w)//2+w,(S-h)//2+h))
    m=np.asarray(m).astype(np.float32)/255
    a=np.asarray(im).astype(np.float32)
    nonwhite=np.clip((250-a.min(2))/25,0,1)       # anything not near-white
    alpha=np.clip((m-0.3)/0.4,0,1)
    core=np.asarray(Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.MinFilter(11))).astype(np.float32)/255
    core=np.asarray(Image.fromarray((core*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
    edge_trim=np.clip(nonwhite*1.6,0,1)
    alpha=alpha*(core+(1-core)*edge_trim)
    A=Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    o=im.convert("RGBA"); o.putalpha(A)
    bb=o.getbbox(); o=o.crop(bb); o.save(f"cut_{k}.png"); print(k,o.size)
