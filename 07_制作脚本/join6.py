exec(open('finish5.py',encoding='utf-8-sig').read().split("go('-i'")[0])
import cv2
inputs=[];graph='';labels=''
for j,i in enumerate([7,8,9,10]):
 p='new8.mp4' if i==8 else 'scene%d.mp4'%i
 n=240 if i==7 else 216
 v=cv2.VideoCapture(p);count=v.get(7);v.release();print(p,count,flush=True);assert n-5<=count<=n
 inputs+=['-i',p]
 graph+=f'[{j}:v]tpad=stop_mode=clone:stop=5,trim=end_frame={n},fade=out:{n-4}:4,setpts=PTS-STARTPTS[v{j}];'
 labels+=f'[v{j}]'
go(*inputs,'-ss','53','-t','37','-i','mix4.wav','-filter_complex',graph+labels+'concat=n=4:v=1:a=0[v]','-map','[v]','-map','4:a',*enc,'-c:a','aac','-movflags','+faststart','Silk-37s.mp4')
go('-i','Silk-v5-final.mp4','-i','Silk-37s.mp4','-filter_complex',"[1:v]setpts=PTS+53/TB[b];[0:v][b]overlay=eof_action=pass:enable='between(n,1272,2159)'[v]",'-map','[v]','-map','0:a','-c:a','copy',*enc,'-movflags','+faststart','Silk-v6.mp4')
