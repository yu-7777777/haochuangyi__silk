import cv2, subprocess, imageio_ffmpeg, numpy as np
from pathlib import Path
import shutil
ff=imageio_ffmpeg.get_ffmpeg_exe()
for n,pattern in enumerate(['*五秒连续*','*10秒电影*']):
    src=max((Path.home()/'Downloads').glob('jimeng'+pattern+'.mp4'),key=lambda x:x.stat().st_mtime)
    video='aling%d.mp4'%n
    shutil.copyfile(src,video)
    cap=cv2.VideoCapture(video)
    print(src.name,cap.get(7),cap.get(5))
    blocks=[]
    for fraction in [.02,.25,.4,.6,.82,.98]:
        cap.set(1,int(fraction*cap.get(7)))
        ok,img=cap.read()
        if ok:blocks.append(cv2.resize(img,(224,126)))
    cv2.imwrite('review%d.jpg'%n,np.vstack([np.hstack(blocks[:3]),np.hstack(blocks[3:])]))
    a=subprocess.run([ff,'-loglevel','error','-i',video,'-vn','-ar','16000','-ac','1','-f','f32le','-'],stdout=subprocess.PIPE)
    wav=np.frombuffer(a.stdout,np.float32)
    if len(wav):
        print(len(wav),np.max(abs(wav)),flush=True)
        if n and np.max(abs(wav))>.001:
            import whisper
            print(whisper.load_model('base',device='cpu').transcribe(wav,language='zh',fp16=False)['text'])
