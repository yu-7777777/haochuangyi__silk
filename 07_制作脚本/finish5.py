from pathlib import Path
import subprocess,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
ff=imageio_ffmpeg.get_ffmpeg_exe()
def go(*a):
 subprocess.run([ff,'-y','-v','error',*a],check=True)
enc=['-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p']
go('-i','new8.mp4','-i','new10.mp4','-i','mix4.wav','-filter_complex','[0:v]tpad=stop_mode=clone:stop=2,fade=out:213:3[a0];[1:v]tpad=stop_mode=clone:stop=5,fade=out:210:6[a1];[a0][a1]concat=n=2:v=1:a=0[v];[2:a]asplit=2[a][b];[a]atrim=63:72,asetpts=PTS-STARTPTS,afade=t=out:st=8.8:d=0.2[c];[b]atrim=81:90,asetpts=PTS-STARTPTS,afade=t=out:st=8.8:d=0.2[d];[c][d]concat=n=2:v=0:a=1[s]','-map','[v]','-map','[s]',*enc,'-c:a','aac','Silk-preview18.mp4')
go('-i','Silk-v4.mp4','-i','new8.mp4','-i','new10.mp4','-filter_complex',"[1:v]tpad=stop_mode=clone:stop=2,fade=out:213:3,setpts=PTS+63/TB[a];[2:v]tpad=stop_mode=clone:stop=5,fade=out:210:6,setpts=PTS+81/TB[b];[0:v][a]overlay=eof_action=pass:enable='gte(t,63)'[c];[c][b]overlay=eof_action=pass:enable='gte(t,81)'[v]",'-map','[v]','-map','0:a','-c:a','copy',*enc,'-movflags','+faststart','Silk-v5-final.mp4')
