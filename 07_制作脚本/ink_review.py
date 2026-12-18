import cv2, numpy as np, imageio_ffmpeg, subprocess, sys
f='Aling-Ink-original.mp4'
ff=imageio_ffmpeg.get_ffmpeg_exe()
if 'audio' in sys.argv:
 import torch, whisper
 torch.set_num_threads(3)
 a=subprocess.check_output([ff,'-loglevel','error','-i',f,'-ss','5','-t','8','-vn','-ar','16000','-ac','1','-f','f32le','-'])
 print(whisper.load_model('base',device='cpu',download_root='.speech-check').transcribe(np.frombuffer(a,np.float32).copy(),language='zh',fp16=False,temperature=0)['text'])
else:
 v=cv2.VideoCapture(sys.argv[1] if len(sys.argv)>1 else f)
 print([v.get(n) for n in [3,4,5,7]])
 frames=[]
 for s in [0,2,4,5,6,7,8,9,10,11,12,13,14,14.8]:
  v.set(0,s*1000)
  ok,b=v.read()
  if ok: frames.append(cv2.resize(b,(320,180),interpolation=cv2.INTER_AREA))
 print(len(frames))
 cv2.imwrite('Ink-check.jpg',np.vstack([np.hstack(frames[i:i+2]) for i in range(0,len(frames)-1,2)]))
 cv2.imwrite('Aling-Ink-preview.jpg',np.vstack([np.hstack([frames[0],frames[4]]),np.hstack([frames[7],frames[-1]])]))
