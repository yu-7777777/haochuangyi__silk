import motion9 as motion
from timing8 import *
from pathlib import Path
import cv2,subprocess,imageio_ffmpeg as ff
cv2.setNumThreads(1)
F=ff.get_ffmpeg_exe()
for i in [28,7,3,14,0]:
 name='07b' if i==7 else '%02d'%i
 motion.init(name)
 cap=cv2.VideoCapture('Silk-free/h'+name+'.mp4')
 wid=int(cap.get(3));n=int(24*lengths[i]);count=n if i!=7 else n//2
 src=['-f','rawvideo','-pix_fmt','bgr24','-s',f'{wid}x768','-r','24','-i','-','-i',f't7{i}.png']
 g='[0:v]scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,'
 if i==7:
  src+=['-i','Silk-free/shot07.mp4']
  g+='settb=AVTB[r];[2:v]trim=end_frame=78,settb=AVTB,setpts=N*1000000/24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p[l];[l][r]concat=n=2:v=1:a=0,settb=AVTB,setpts=N*1000000/24,fps=24,tpad=stop_mode=clone:stop=4,trim=end_frame=156,'
 g+='unsharp=5:5:0.68:3:3:0.16[v];[v][1:v]overlay,fade=in:0:3,fade=out:%d:4[o]'%(n-4)
 dst=f'work/v9-{i:02d}.mp4'
 p=subprocess.Popen([F,'-v','error','-y','-filter_complex_threads','2',*src,'-filter_complex',g,'-map','[o]','-an','-pix_fmt','yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','3','-video_track_timescale','24000',dst],stdin=subprocess.PIPE)
 prev=-1
 for j in range(count):
  pos=round(140*j/(count-1))
  while prev<pos:
   ok,x=cap.read();prev+=1;assert ok
  if j==0 or pos!=last:
   reg=motion.restore(pos);x[-180:,-432:]=reg;last=pos
  p.stdin.write(x.tobytes())
  if j%40==0:print(i,j,flush=True)
 cap.release();p.stdin.close();assert p.wait()==0
 v=cv2.VideoCapture(dst);num=v.get(7);v.release();print(i,num,flush=True);assert num in (n,n-1)
