import cv2,sys,subprocess,imageio_ffmpeg as ff,numpy as np
for name in sys.argv[1:]:
 p='Silk-v7'+name+'.mp4';v=cv2.VideoCapture(p)
 print(p,[v.get(k) for k in (3,4,5,7)])
 assert v.get(7)==24*(33 if name else 270)
 samples=[]
 for s in ([2,9,16,20,25,30] if name else [2,26,56,60,126,248]):
  v.set(1,24*s);ok,img=v.read();assert ok
  samples.append(cv2.resize(img,(384,216),interpolation=cv2.INTER_AREA))
 v.release()
 cv2.imwrite(p+'.jpg',np.vstack([np.hstack(samples[j:j+2]) for j in [0,2,4]]))
 subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-i',p,'-map','0:a','-f','null','-'],check=True)
