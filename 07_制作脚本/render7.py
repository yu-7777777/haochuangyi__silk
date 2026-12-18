exec(open('make7.py',encoding='utf-8-sig').read().split('for i in map')[0])
import cv2
args=[];g='';mix='';full='';prev='0:v'
for j,(i,(a,t)) in enumerate(shots.items()):
 p=f'cut7-{i}.mp4';v=cv2.VideoCapture(p);num=v.get(7);v.release();print(i,num,flush=True);assert 24*t-2<=num<=24*t
 args+=['-i',p]
 g+=f'[{j}:v]tpad=stop_mode=clone:stop=2,trim=end_frame={t*24},setpts=PTS-STARTPTS[v{j}];[5:a]atrim=start={a}:duration={t},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={t-.1}:d=0.1[a{j}];'
 mix+=f'[v{j}][a{j}]'
 full+=f'[{j+1}:v]tpad=stop_mode=clone:stop=2,trim=end_frame={t*24},setpts=PTS+{a}/TB[x{j}];[{prev}][x{j}]overlay=eof_action=pass:enable=between(n\\,{a*24}\\,{(a+t)*24-1})[o{j}];'
 prev=f'o{j}'
go(*args,'-i','mix4.wav','-filter_complex',g+mix+'concat=n=5:v=1:a=1[v][a]','-map','[v]','-map','[a]',*enc,'-c:a','aac','-movflags','+faststart','Silk-v7-preview.mp4')
print('preview ready',flush=True)
go('-i','Silk-v6.mp4',*args,'-filter_complex',full[:-1],'-map','[o4]','-map','0:a','-c:a','copy',*enc,'-movflags','+faststart','Silk-v7.mp4')
