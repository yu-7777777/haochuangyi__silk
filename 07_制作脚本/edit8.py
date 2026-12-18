import subprocess,imageio_ffmpeg as ff,sys,time
from pathlib import Path
from timing8 import *
F=ff.get_ffmpeg_exe()
def run(*args):
 subprocess.run([F,'-hide_banner','-loglevel','error','-y','-filter_complex_threads','2',*args],check=True)
def scene(i):
 path=Path('work/v8-%02d.mp4'%i)
 if path.exists():return
 n=int(lengths[i]*24);a=old[i];dur=old[i+1]-a
 tmp='work/stage8.mp4'
 def rate(count,seconds):
  return f'settb=AVTB,setpts=N*{seconds*1000000/count:.6f},tpad=stop_mode=clone:stop_duration=0.3,fps=24,trim=end_frame={round(seconds*24)},setpts=PTS-STARTPTS'
 if i in [0,3,7,14,28]:
  tag='07b' if i==7 else '%02d'%i
  inputs=['-i',f'work/clean{tag}.mp4','-i',f't7{i}.png']
  if i==7:
   inputs+=['-i','Silk-free/shot07.mp4']
   p='[2:v]trim=end_frame=80,'+rate(80,3.25)+',scale=1920:1080:flags=lanczos,setsar=1[l];[0:v]'+rate(141,3.25)+',scale=1920:1080:flags=lanczos,setsar=1[r];[l][r]concat=n=2:v=1:a=0,'
  else:
   p='[0:v]'+rate(141,lengths[i])+',scale=1920:1080:flags=lanczos,setsar=1,'
  g=p+'unsharp=5:5:0.68:3:3:0.16,setsar=1[v];[v][1:v]overlay,fade=in:0:3,fade=out:%d:4[out]'%(n-4)
 else:
  inputs=['-ss','%.8f'%a,'-t','%.8f'%dur,'-i','Silk-v7-final.mp4']
  g='[0:v]'+rate(round(dur*24),lengths[i])+',unsharp=5:5:0.56:3:3:0.10,setsar=1[out]'
 run(*inputs,'-filter_complex',g,'-map','[out]','-an','-frames:v',str(n),'-pix_fmt','yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','4','-video_track_timescale','24000',tmp)
 import cv2
 v=cv2.VideoCapture(tmp);num=v.get(7);v.release();assert num==n,(i,num,n)
 Path(tmp).replace(path);print(i,n,flush=True)
for i in [0,3,1,2,4,5,6]+list(range(7,32)):scene(i)
Path('work/join8.txt').write_text(''.join("file 'v8-%02d.mp4'\n"%i for i in range(32)))
run('-f','concat','-safe','0','-i','work/join8.txt','-i','work/mix8.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','Silk-v8-195s.mp4')
