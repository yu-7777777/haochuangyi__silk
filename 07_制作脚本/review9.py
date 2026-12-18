import cv2 as c, numpy as np,subprocess,imageio_ffmpeg as ff
from pathlib import Path
from timing8 import *
v8=Path('work/list8-final.txt').read_text().splitlines()
v9=Path('work/list9.txt').read_text().splitlines()
proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-y','-v','error','-f','rawvideo','-s','1024x240','-pix_fmt','bgr24','-r','24','-i','-','-c:v','libx264','-crf','12','-threads','2','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','Silk-v9-compare.mp4'],stdin=subprocess.PIPE)
samples=[];prev=None
for i in [28,3,7,14,0]:
 delta=[];prev=None
 a,b=[c.VideoCapture('work/'+z[i].split("'")[1]) for z in [v8,v9]]
 for j in range(int(lengths[i]*24)):
  pair=[p.read()[1] for p in [a,b]]
  if i==7 and j<78:continue
  view=np.vstack([np.full((48,1024,3),23,np.uint8),np.hstack([p[-192:,-512:] for p in pair])])
  for x,t in [(15,'V8'),(527,'V9')]:
   c.putText(view,t,(x,33),c.FONT_HERSHEY_SIMPLEX,.78,(203,224,245),2,c.LINE_AA)
  if j=={28:61,3:67,7:113,14:73,0:40}[i]:samples.append(view)
  crop=view[48:,512:]
  if prev is not None:delta.append(c.absdiff(prev,crop).mean())
  prev=crop.copy()
  proc.stdin.write(view.tobytes())
 print(i,np.round(np.percentile(delta[5:-5],[50,95,100]),2),flush=True)
 a.release();b.release()
proc.stdin.close();assert proc.wait()==0
c.imwrite('Silk-v9-compare.png',np.vstack(samples))
