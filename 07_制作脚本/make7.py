exec(open('finish5.py',encoding='utf-8-sig').read().split("go('-i'")[0])
import sys
shots={0:(0,5),3:(22,8),7:(53,10),14:(124,5),28:(246,5)}
for i in map(int,sys.argv[1:]):
 a,t=shots[i];n=t*24
 zh,en=Path('story-v4.txt').read_text(encoding='utf-8-sig').splitlines()[i].split('|')
 im=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(im)
 for y in range(840,1080):d.line((0,y,1920,y),fill=(5,10,14,min(139,(y-840)*2)))
 def label(x,y,s,f,z):
  d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+f,z),anchor='mm',fill='#fff2ce',stroke_width=2,stroke_fill='#201e19')
 label(960,928,zh,'simsun.ttc',44);label(960,1018,en,'georgia.ttf',32)
 if i in (0,28):
  d.ellipse((81,68,193,180),fill='#173032ca',outline='#d7af71',width=2)
  label(137,123,'断' if i==0 else '生','simkai.ttf',74)
 if i==0:
  label(960,315,'锦 缎 的 背 面','simkai.ttf',104)
  label(960,420,'T H E   O T H E R   S I D E   O F   T H E   S I L K','georgia.ttf',29)
 im.save('t7%d.png'%i)
 args=['-i','Silk-free/h%02d.mp4'%i];base='[0:v]trim=end_frame=120,setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos,setsar=1'
 if i==3:base='[0:v]settb=AVTB,setpts=N*8000000/141,tpad=stop_mode=clone:stop_duration=1,minterpolate=fps=24:me=epzs:search_param=8,trim=end_frame=192,scale=1920:1080:flags=lanczos,setsar=1'
 if i==7:
  args=['-i','Silk-free/shot07.mp4','-i','Silk-free/h07b.mp4']
  base='[0:v]tpad=stop_mode=clone:stop_duration=1,minterpolate=fps=24:me=epzs:search_param=8,trim=end_frame=120,scale=1920:1080:flags=lanczos,setsar=1[p];[1:v]trim=end_frame=120,scale=1920:1080:flags=lanczos,setsar=1[q];[p][q]concat=n=2:v=1:a=0'
 g=base+f'[v];[v][{len(args)//2}:v]overlay,fade=in:0:4,fade=out:{n-4}:4[out]'
 go(*args,'-i','t7%d.png'%i,'-filter_complex',g,'-map','[out]',*enc,'cut7-%d.mp4'%i)
 print('done',i,flush=True)
