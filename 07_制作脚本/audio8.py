from timing8 import *
import numpy as np,subprocess,imageio_ffmpeg as ff
from pathlib import Path
from scipy.io.wavfile import read,write
from scipy.signal import resample_poly
s=Path('score.py').read_text(encoding='utf-8-sig').replace('270*rate','195*rate').replace('music.wav','work/music8.wav')
s=s.replace('scale=[','bounds=np.interp(bounds,old,at)\nscale=[').replace('        add(at+d,','        add(warp(at)+d,').replace('    add(at,level','    add(warp(at),level').replace('    add(at,.039','    add(warp(at),.039')
warp=lambda p:float(np.interp(p,old,at))
exec(s,{'warp':warp,'old':old,'at':at})
R,m=read('work/music8.wav');m=m.astype('float32')*.24
def sound(f,rate=1):
 return np.frombuffer(subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-i',f,'-af',f'atempo={rate:.6f}','-ar',str(R),'-ac','1','-f','f32le','-']),np.float32).copy()
lines=Path('story-v4.txt').read_text(encoding='utf-8-sig').splitlines()
with open('work/timing8.tsv','w',encoding='utf-8-sig') as tab:
 for i,(a,t) in enumerate(zip(at,lengths)):
  print(i,a,t,lines[i].split('|')[0] if i<31 else 'END',sep='\t',file=tab)
  if i in (6,31):continue
  if i==5:
   b=sound('Aling-Ink-original.mp4',15/13.5)[:int(13.5*R)];gain=20800;start=0
  else:
   f='newvoice2.wav' if i==2 else 'narr%d.wav'%i
   r,x=read(f);x=x.astype(float);ix=np.where(abs(x)>abs(x).max()*.005)[0]
   lo=max(0,ix[0]-int(.065*r));hi=min(len(x),ix[-1]+int(.12*r))
   speed=max(1,(hi-lo)/r/(t-.38))
   if speed>1.01:
    write('work/tmp8.wav',r,x[lo:hi].astype('int16'));b=sound('work/tmp8.wav',speed)
   else:b=resample_poly(x[lo:hi],R,r)
   gain=16100;start=min(.38,(t-len(b)/R)*.5)
   print(i,round(speed,2),round(t-len(b)/R,2),flush=True)
  assert start>=0
  b[:600]*=np.linspace(0,1,600);b[-900:]*=np.linspace(1,0,900)
  b*=gain/max(abs(b).max(),1e-5)
  for dt,g in [(0,1),(.088,.065),(.154,.034)]:
   k=round((a+start+dt)*R);m[k:k+len(b)]+=b[:,None]*g
write('work/mix8.wav',R,np.clip(m,-32760,32760).astype('int16'))
