from timing8 import *
from pathlib import Path
import cv2, numpy as np, imageio_ffmpeg as ff,subprocess
f='Silk-v8-195s.mp4'
v=cv2.VideoCapture(f)
print('video',[v.get(k) for k in [3,4,5,7]],flush=True)
assert v.get(7)==4680
v.release()
ts=[round((a+t/2)*24) for a,t in zip(at,lengths)]
sel='+'.join('eq(n\\,%d)'%x for x in ts)
raw=subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-xerror','-i',f,'-an','-vf','select='+sel+',scale=288:162','-vsync','0','-pix_fmt','bgr24','-f','rawvideo','-'])
pics=np.frombuffer(raw,np.uint8).reshape(32,162,288,3)
for i in [0,16]:
 cv2.imwrite('work/check8-%d.jpg'%i,np.vstack([np.hstack(pics[j:j+4]) for j in range(i,i+16,4)]))
samples=subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-xerror','-i',f,'-vn','-ac','1','-ar','48000','-f','s16le','-'])
print('duration',len(samples)/96000,'min brightness',pics.mean((1,2,3)).min())
assert abs(len(samples)/96000-195)<.04
