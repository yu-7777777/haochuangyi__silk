from repair8 import *
import imageio_ffmpeg as ff, subprocess
mask[5:49,209:322]=255
mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
for i in ['00','03','07b','14','28']:
 cap=cv2.VideoCapture('Silk-free/h'+i+'.mp4')
 w=int(cap.get(3));p=subprocess.Popen([ff.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',str(w)+'x768','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-threads','3','-crf','12','-pix_fmt','yuv420p','work/clean'+i+'.mp4'],stdin=subprocess.PIPE)
 j=0
 while True:
  ok,x=cap.read()
  if not ok:break
  r=x[-132:,-350:]
  out=cv2.inpaint(r,mask,6,cv2.INPAINT_NS)
  r[:]=out
  if j==65:cv2.imwrite('work/sample'+i+'.png',r)
  p.stdin.write(x.tobytes());j+=1
 cap.release();p.stdin.close();assert p.wait()==0 and j==141
 print(i,j,flush=True)
