from pathlib import Path
import subprocess,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
ff=imageio_ffmpeg.get_ffmpeg_exe()
def go(*a):
 subprocess.run([ff,'-y','-v','error',*a],check=True)
for i in [8,10]:
 im=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(im)
 zh,en=Path('story-v4.txt').read_text(encoding='utf-8-sig').splitlines()[i].split('|')
 for y,t,f,z in [(928,zh,'simsun.ttc',44),(1018,en,'georgia.ttf',32)]:
  d.text((960,y),t,font=ImageFont.truetype('C:/Windows/Fonts/'+f,z),anchor='mm',fill='#fff5df',stroke_width=3,stroke_fill='#151216')
 if i==8:
  d.ellipse((81,68,193,180),fill='#173032ca',outline='#d7af71',width=2)
  d.text((137,123),'染',font=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',74),anchor='mm',fill='#ffe1a7')
 im.save('text%d.png'%i)
enc=['-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p']
for i in [8,10]:
 inputs=['-i','Silk-free/shot%02d.mp4'%i,'-i','text%d.png'%i]
 if i==8:
  inputs+=['-i','Silk-free/shot08b.mp4']
  g='[0:v]trim=end_frame=80,setpts=PTS-STARTPTS[a];[2:v]trim=end_frame=80,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,setpts=0.9*PTS,'
 else:g='[0:v]trim=end_frame=80,setpts=1.8*PTS,'
 g+='tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:search_param=8:vsbmc=1,trim=end_frame=216,crop=832:442:0:18,scale=1920:1020:flags=lanczos,setsar=1,unsharp=5:5:0.4:3:3:0,pad=1920:1080:0:0,drawbox=x=0:y=880:w=iw:h=200:color=black@0.55:t=fill[scene];[scene][1:v]overlay,fade=in:0:4,fade=out:211:5[v]'
 go(*inputs,'-filter_complex',g,'-map','[v]','-an',*enc,'new%d.mp4'%i)
 print('done',i,flush=True)
go('-i','new8.mp4','-i','new10.mp4','-i','mix4.wav','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]asplit=2[a][b];[a]atrim=63:72,asetpts=PTS-STARTPTS,afade=t=out:st=8.8:d=0.2[c];[b]atrim=81:90,asetpts=PTS-STARTPTS,afade=t=out:st=8.8:d=0.2[d];[c][d]concat=n=2:v=0:a=1[s]','-map','[v]','-map','[s]',*enc,'-c:a','aac','Silk-new18.mp4')
go('-i','Silk-v4.mp4','-i','new8.mp4','-i','new10.mp4','-filter_complex',"[1:v]setpts=PTS+63/TB[a];[2:v]setpts=PTS+81/TB[b];[0:v][a]overlay=eof_action=pass:enable='gte(t,63)'[c];[c][b]overlay=eof_action=pass:enable='gte(t,81)'[v]",'-map','[v]','-map','0:a','-c:a','copy',*enc,'-movflags','+faststart','Silk-v5.mp4')
