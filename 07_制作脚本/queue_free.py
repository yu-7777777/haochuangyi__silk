import csv,sys,subprocess
from pathlib import Path
from free_take import run
import imageio_ffmpeg as ff
d=Path('Silk-free')
rows=list(csv.reader((d/'shots.csv').open(encoding='utf-8-sig')))[1:]
jobs={}
for a,b,t,f,act,_ in rows:
 if f.endswith('.png'):num=int(f[4:6])
 jobs.setdefault(num,[]).append((int(a),int(b),act))
def make(i,j):
 a,b,p=jobs[i][j]
 f=d/('shot%02d%s.png'%(i,'b' if j else ''))
 if f.with_suffix('.mp4').exists():return
 if j:
  prev=d/('shot%02d.mp4'%i)
  subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-y','-sseof','-0.25','-i',str(prev),'-update','1',str(f)],check=True)
 prompt='Continuous hand painted Chinese animated feature, delicate embroidered details, anatomically natural movement, steady shot. '+p+'。保持人物脸型、衣饰和原画质感，动作流畅自然，镜头稳定，无字幕。'
 print('START',i,j,p.encode('unicode_escape')[:24],flush=True)
 run(str(f),prompt,5 if len(jobs[i])>1 else b-a)
 if not f.with_suffix('.mp4').exists():raise SystemExit('Stopped: no output')
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):
  for j in range(len(jobs[i])):make(i,j)
