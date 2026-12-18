exec(open('make7.py',encoding='utf-8-sig').read().split('for i in map')[0])
args=[];graph='';labs='';j=0
for (i,(a,t)),end in zip(shots.items(),[22,53,124,246,270]):
 args+=['-i',f'cut7-{i}.mp4','-ss',str(a+t),'-t',str(end-a-t),'-i','Silk-v6.mp4']
 for length in (t,end-a-t):
  graph+=f'[{j}:v]tpad=stop_mode=clone:stop=2,trim=end_frame={length*24},settb=AVTB,setpts=N*1000000/24,setsar=1[v{j}];'
  labs+=f'[v{j}]';j+=1
go(*args,'-i','Silk-v6.mp4','-filter_complex',graph+labs+'concat=n=10:v=1:a=0[v]','-map','[v]','-map','10:a','-c:a','copy','-r','24','-c:v','libx264','-preset','superfast','-threads','4','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','Silk-v7-final.mp4')
