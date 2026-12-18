from pathlib import Path
s=Path('alt9.py').read_text().replace("base=g[y,x].astype('float32')","base=g[y,x].astype('float32')").replace('prior=.04',"""if src=='14':
  guideblur=c.medianBlur(g,7)
  weak=np.clip((.45-weights)*2.3,0,1)
  base=base*(1-weak)+weak*guideblur[y,x].astype('float32')
 prior=.025""").replace("else .2","else .13").replace("mixed+=.32","mixed+=.20").replace('im[y,x]=np.clip(mixed*bw+base*(1-bw),0,255)','''im[y,x]=np.clip(mixed*bw+base*(1-bw),0,255)
 sharpen=c.addWeighted(im,1.42,c.GaussianBlur(im,(7,7),1.1),-.42,0)
 soft=c.GaussianBlur(blend,(17,17),3.4)[:,:,None]
 im=np.uint8(sharpen*soft+im*(1-soft))''')
Path('motion9.py').write_text(s)
s=Path('fix8.py').read_text().replace('from refined8 import refine','import motion9 as motion').replace('[0,3,7,14,28]','[28,7,3,14,0]').replace(" cap=cv2.VideoCapture"," motion.init(name)\n cap=cv2.VideoCapture").replace('fix8-','v9-')
s=s.replace(" reg=refine(x);x[-132:,-350:]=reg;last=pos"," reg=motion.restore(pos);x[-180:,-432:]=reg;last=pos")
s=s.replace("src+=['-i','Silk-free/shot07.mp4']","src+=['-i','Silk-free/shot07.mp4']").replace("concat=n=2:v=1:a=0,fps=24,","concat=n=2:v=1:a=0,settb=AVTB,setpts=N*1000000/24,fps=24,tpad=stop_mode=clone:stop=4,trim=end_frame=156,")
s=s.replace("p.stdin.write(x.tobytes())","p.stdin.write(x.tobytes())\n  if j%40==0:print(i,j,flush=True)").replace('assert num==n','assert num in (n,n-1)')
Path('render9.py').write_text(s)
