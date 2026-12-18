from queue_free import jobs
import sys
exec(open('cut5.py',encoding='utf-8-sig').read().split('for i in [8,10]:')[0])
for k in sys.argv[1:]:
 i=int(k)
 a=jobs[i][0][0];b=jobs[i][-1][1];n=(b-a)*24
 src=open('cut5.py',encoding='utf-8-sig').read()
 exec('for i in [i]:'+src.split('for i in [8,10]:')[1])
 inputs=[];g=''
 for j in range(1 if i==7 and not Path("Silk-free/shot07b.mp4").exists() else len(jobs[i])):
  inputs+=['-i','Silk-free/shot%02d%s.mp4'%(i,'b' if j else '')]
  g+=f'[{j}:v]trim=end_frame=80,setpts=PTS-STARTPTS[v{j}];'
 m=len(inputs)//2
 g+= ''.join('[v%d]'%j for j in range(m))+f'concat=n={m}:v=1:a=0,settb=AVTB,setpts=N*{(b-a)*1e6/(80*m)},'
 g+=src.split(" g+='")[1].split("'")[0].replace('216',str(n)).replace('[1:v]',f'[{m}:v]').replace('211:5',f'{n-4}:4')
 go(*inputs,'-i','text%d.png'%i,'-filter_complex',g,'-map','[v]','-an',*enc,'scene%d.mp4'%i)
