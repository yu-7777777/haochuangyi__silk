import cv2,sys,numpy as np,subprocess,imageio_ffmpeg as ff
for f in sys.argv[1:]:
 v=cv2.VideoCapture(f); print(f,[v.get(i) for i in (3,4,5,7)])
 base=0 if '37s' in f else 53
 frames=[]
 for sec in [3,14,23,33]:
  v.set(1,(base+sec)*24);ok,im=v.read();assert ok;frames.append(cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA))
 cv2.imwrite(f+'.check.jpg',np.vstack([np.hstack(frames[:2]),np.hstack(frames[2:])]))
 v.release()
 subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-i',f,'-map','0:a','-f','null','-'],check=True)
