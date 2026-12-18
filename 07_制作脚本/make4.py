import cv2,subprocess,numpy as np,imageio_ffmpeg as ff,shutil,sys
from pathlib import Path
from PIL import Image, ImageFont,ImageDraw
F=ff.get_ffmpeg_exe()
names=['Shen','Naya']
def check(n):
 target=Path(n+'.mp4')
 if not target.exists():
  opts=sorted((Path.home()/'Downloads').glob('jimeng*'+('沈织寻线' if n=='Shen' else '娜雅的回信')+'*.mp4'),key=lambda x:x.stat().st_mtime)
  if not opts:print('not downloaded',n);return
  shutil.copyfile(opts[-1],target)
 v=cv2.VideoCapture(str(target));print(n,[v.get(i) for i in [3,4,5,7]])
 a=[]
 for k in range(360):
  ok,b=v.read()
  if ok and k in (2,51,92,140,196,241,293,355):a.append(cv2.resize(b,(352,198),interpolation=cv2.INTER_AREA))
 cv2.imwrite(n+'-look.jpg',np.vstack([np.hstack(a[i:i+2]) for i in range(0,8,2)]))
def render():
 lines=Path('story.txt').read_text(encoding='utf8').splitlines()
 lines[2]='她顺着金线，轻轻一触。另一只鸟，显出了轮廓。|Her fingertip traced the gold thread. A second bird came into view.'
 Path('story-v4.txt').write_text('\n'.join(lines),encoding='utf8')
 for i in (1,2,13,14):
  img=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(img)
  zh,en=lines[i].split('|')
  for y,t,f,z in [(940,zh,'simsun.ttc',42),(1019,en,'georgia.ttf',32)]:
   d.text((960,y),t,font=ImageFont.truetype('C:/Windows/Fonts/'+f,z),anchor='mm',fill='#fff5df',stroke_width=3,stroke_fill='#151216')
  img.save('sub%d.png'%i)
 args=[F,'-y','-v','error','-i','Silk-Canva-v3.mp4','-i','Shen.mp4','-i','Naya.mp4']
 for i in (1,2,13,14):args+=['-i','sub%d.png'%i]
 args+=['-i','mix4.wav','-loop','1','-t','2','-i','sheet0.png']
 graph="[8:v]crop=410:182:412:486,scale=1920:858:flags=lanczos,setsar=1,pad=1920:1080:0:110,fade=out:42:8,setpts=PTS+20/TB[birds];[0:v][birds]overlay=eof_action=pass:enable='between(t,20,21.99)'[clean];[clean][4:v]overlay=enable='between(t,20,21.89)'[base];" 
 for k,(a,split) in enumerate([(5,8),(109,10)]):
  graph+=f'[{k+1}:v]fps=24,trim=end_frame=360,crop=iw:trunc(ih*0.78/2)*2:0:trunc(ih*0.1/2)*2,scale=1920:858:flags=lanczos,setsar=1,unsharp=5:5:0.45:3:3:0,pad=1920:1080:0:110,fade=in:0:5,fade=out:358:2[f{k}];'
  graph+=f"[f{k}][{3+2*k}:v]overlay=enable='between(t,0.19,{split-.1})'[b{k}];[b{k}][{4+2*k}:v]overlay=enable='gte(t,{split+.1})',setpts=PTS-STARTPTS+{a}/TB[o{k}];"
 graph+="[base][o0]overlay=eof_action=pass:enable='between(t,5,19.99)'[s];[s][o1]overlay=eof_action=pass:enable='between(t,109,123.99)'[v]"
 subprocess.run(args+['-filter_complex',graph,'-map','[v]','-map','7:a','-c:a','aac','-b:a','192k','-t','270','-pix_fmt','yuv420p','-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-movflags','+faststart','Silk-v4.mp4'],check=True)
if __name__=='__main__':
 if len(sys.argv)>1:render()
 else:
  for n in names:check(n)

