import cv2,numpy as np,subprocess,imageio_ffmpeg as ff
from pathlib import Path
from timing8 import *
F=ff.get_ffmpeg_exe()
def go(*args):subprocess.run([F,'-nostdin','-v','error','-y',*args],check=True)
oldlines=Path('work/list8-final.txt').read_text().splitlines()
new=oldlines.copy()
for i in [28,7,3,14,0]:
 p=f'work/v9-{i:02d}.mp4';v=cv2.VideoCapture(p);count=v.get(7);v.release()
 n=int(lengths[i]*24)
 print(i,count,n,flush=True)
 if count==n-1:
  alt=f'work/padded9-{i:02d}.mp4'
  go('-i',p,'-vf','settb=AVTB,setpts=N*1000000/24,tpad=stop_mode=clone:stop=4,fps=24','-frames:v',str(n),'-c:v','libx264','-threads','4','-preset','veryfast','-crf','13','-video_track_timescale','24000',alt)
  p=alt
 else:assert n==count
 new[i]="file '"+Path(p).name+"'"
Path('work/list9.txt').write_text('\n'.join(new)+'\n')
go('-f','concat','-safe','0','-i','work/list9.txt','-i','Silk-v8-final.mp4','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','Silk-v9-final.mp4')
print('merged',flush=True)
exec(Path('verify8.py').read_text().replace('Silk-v8-195s.mp4','Silk-v9-final.mp4').replace('check8-','check9-'))
