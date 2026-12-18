from pathlib import Path
import subprocess,imageio_ffmpeg
from PIL import Image,ImageFont,ImageDraw
ff=imageio_ffmpeg.get_ffmpeg_exe()
p=next((Path.home()/'Downloads').glob('jimeng*五秒*.mp4'))
a=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(a)
for y,t,font,size in [(325,'锦 缎 的 背 面','simkai.ttf',114),(433,'T H E   O T H E R   S I D E   O F   S I L K','georgia.ttf',27)]:
 d.text((960,y),t,font=ImageFont.truetype('C:/Windows/Fonts/'+font,size),anchor='mm',fill='#ffe7b6',stroke_width=3,stroke_fill='#191713')
d.line((724,402,1196,402),fill='#cd9958',width=2)
a.save('opening-title.png')
def run(*args):
 subprocess.run([ff,'-y','-loglevel','error',*args],check=True)
run('-i','Silk-Local-v2.mp4','-i',str(p),'-loop','1','-framerate','24','-t','5','-i','opening-title.png','-filter_complex',"[2:v]format=rgba,fade=t=in:st=0:d=0.6:alpha=1,fade=t=out:st=3.9:d=0.65:alpha=1[tt];[0:v][tt]overlay=enable='between(t,0,4.6)'[x];[1:v]trim=start=3:end=5,setpts=PTS-STARTPTS,crop=1280:552:0:80,scale=1920:828:flags=lanczos,pad=1920:1080:0:126,setsar=1,fps=24,setpts=PTS+43/TB[q];[x][q]overlay=eof_action=pass:enable='between(t,43,44.95)'[out]",'-map','[out]','-map','0:a','-c:a','copy','-t','270','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','Silk-Canva-v3.mp4')


