import numpy as np, subprocess, mediapipe as mp, sys
from mediapipe.tasks.python import vision, BaseOptions
opt=vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="../mpm/face_landmarker.task"),running_mode=vision.RunningMode.VIDEO,num_faces=1,min_face_detection_confidence=0.3,min_tracking_confidence=0.3)
lm=vision.FaceLandmarker.create_from_options(opt)
t0,t1,x0,y0,S=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
Z=640
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(t0),"-i","base.mp4","-t",str(t1-t0),"-vf",f"crop={S}:{S}:{x0}:{y0},scale={Z}:{Z}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
out=[];i=0
while True:
    b=p.stdout.read(Z*Z*3)
    if len(b)<Z*Z*3: break
    f=np.frombuffer(b,np.uint8).reshape(Z,Z,3)
    r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)),int(i*1000/30))
    if r.face_landmarks:
        L=np.array([[q.x*Z,q.y*Z] for q in r.face_landmarks[0]])*S/Z+[x0,y0]
        out.append(L)
    else: out.append(np.full((478,2),np.nan))
    i+=1
np.save(sys.argv[6],np.array(out)); print(i)
import os; os._exit(0)
