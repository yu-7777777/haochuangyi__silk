import numpy as np,cv2,subprocess,imageio_ffmpeg as ff
from scipy.io.wavfile import read,write
from scipy.signal import resample_poly
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from math import *
cv2.setNumThreads(2)
F=ff.get_ffmpeg_exe()
times=[0,5,13,22,30,38,45,53,63,72,81,90,99,109,119,129,139,148,157,166,175,182,190,199,207,217,227,237,246,251,258,264,270]
R,m=read('music.wav')
m=m.astype(float)*.24
def add(t,b,amp):
 b=b.astype(float);b*=amp/max(abs(b).max(),1e-6)
 for dt,g in [(0,1),(.088,.065),(.154,.034)]:
  j=round((t+dt)*R)
  m[j:j+len(b)]+=g*b[:,None]
for i,(a,z) in enumerate(zip(times,times[1:])):
 if i in (6,31):continue
 r,b=read('narr%d.wav'%i)
 if i==5:b=b[:int(r*5.7)]
 add(a+.4,resample_poly(b.astype(float),R,r),16100)
b=np.frombuffer(subprocess.check_output([F,'-v','error','-i','Aling-Ink-original.mp4','-ar',str(R),'-ac','1','-f','f32le','-']),np.float32)[:15*R].copy()
b[:8000]*=np.linspace(0,1,8000);b[-8000:]*=np.linspace(1,0,8000)
add(38,b,20800)
write('Silk-mix.wav',R,np.clip(m,-32760,32760).astype('int16'))
lines=Path('story.txt').read_text(encoding='utf8').splitlines()
def stamp(i,im):
 panel=Image.new('RGBA',(1920,1080));d=ImageDraw.Draw(panel)
 def line(x,y,txt,font,size,col='#fff2dc'):
  face=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
  d.text((x,y),txt,font=face,anchor='mm',fill=col,stroke_width=2,stroke_fill='#1c1917')
 if i==31:
  line(960,435,'锦 缎 的 背 面','simkai.ttf',134,'#ffdf98')
  line(960,573,'T H E   O T H E R   S I D E   O F   S I L K','georgia.ttf',34)
  line(960,746,'筑梦丝路 · 数启华章','simsun.ttc',46)
 else:
  zh,en=lines[i].split('|')
  if i==5:zh,en='长安，阿绫又听见了驼铃。','In Chang’an, A-Ling heard the caravan bells again.'
  line(960,940,zh,'simsun.ttc',46)
  line(960,1009,en,'georgia.ttf',32)
  if i%4==0:
   d.ellipse((81,68,193,180),fill='#173032ca',outline='#d7af71',width=2)
   line(137,123,'断织染遇汇失续生'[i//4],'simkai.ttf',74,'#ffe1a7')
 x,y,w,h=panel.getbbox();p=np.asarray(panel)[y:h,x:w];alpha=p[:,:,3:]/255
 im[y:h,x:w]=p[:,:,2::-1]*alpha+im[y:h,x:w]*(1-alpha)
def crisp(im):
 im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_LANCZOS4)
 return cv2.addWeighted(im,1.52,cv2.GaussianBlur(im,(0,0),1.65),-.52,0)
def base(i):
 s=cv2.imread('sheet%d.png'%(i//4));h,w=s.shape[0]//2,s.shape[1]//2
 y,x=i//2%2*h,i%2*w
 return crisp(s[y+5:y+h-5,x+5:x+w-5])
gold=(102,190,246);pale=(182,237,255);blue=(191,175,61);dark=(36,42,31)
def pts(x):return np.int32(x)
def path(im,x,c,w=2):cv2.polylines(im,[pts(x)],False,c,w,cv2.LINE_AA)
def dot(im,x,y,r,c):cv2.circle(im,(int(x),int(y)),r,c,-1,cv2.LINE_AA)
def bird(im,x,y,s,u,side,teal):
 c=blue if teal else gold;light=(224,251,195) if teal else pale
 def xy(a,b):return(int(x+s*a*side),int(y+s*b))
 def piece(q,color=c):
  p=pts([xy(*a) for a in q]);cv2.fillPoly(im,[p],color,cv2.LINE_AA);cv2.polylines(im,[p],True,light,max(1,int(2*s)),cv2.LINE_AA)
 def wing(back):
  a=1.17*cos(u-.18*back)
  for j in range(12):
   f=j/11;dx=-218+254*f+48*back;dy=-(120+126*sin(f*2.6))*sin(a-.22*f)-48*f-23*back
   bx=-34+67*f;by=-14
   def q(l,w):return (bx+dx*l+w*22,by+dy*l+w*10+15*sin(l*pi))
   piece([q(0,0),q(.44,-1),q(.82,-.55),q(1,0),q(.7,1),q(.35,1)],tuple(int(k*(.53+.4*f-.19*back)) for k in c))
   path(im,[xy(*q(l,0)) for l in (0,.4,.73,.96)],light,1)
 wing(1)
 for j in range(5):
  xx=np.linspace(0,1,42);q=[xy(-70-260*l,16+l*(24+j*21)+25*l*sin(6*l+u*.46+j*.24)) for l in xx]
  path(im,q,c,max(1,int(s*(10-j))));path(im,q,light,1)
 piece([(-135,9),(-72,-21),(25,-26),(66,-56),(93,-37),(66,11),(10,40),(-45,36)])
 dot(im,*xy(76,-42),max(2,int(30*s)),c);piece([(100,-48),(139,-39),(99,-32)])
 dot(im,*xy(85,-48),max(1,int(7*s)),dark);dot(im,*xy(86,-50),max(1,int(2*s)),pale)
 for j in range(6):path(im,[xy(-85,j*4),xy(-10,19+j*3),xy(47,5+j*2)],light,1)
 wing(0)
def bloom(im,x,y,r,p):
 for k in range(3):
  l=max(0,min(1,p*1.8-k*.33))
  if not l:continue
  for j in range(10):
   a=pi*(j+k*.5)/5
   t=np.linspace(0,2*pi,52)
   h=r*(1-k*.25)*l*(1-np.cos(t))*.5;w=.18*r*np.sin(t)*l
   q=pts(np.stack([x+h*cos(a)-w*sin(a),y+h*sin(a)+w*cos(a)],1))
   cv2.fillPoly(im,[q],[(62,74,154),(56,92,197),(75,135,222)][k],cv2.LINE_AA);path(im,q,gold,3)
 dot(im,x,y,int(r*.09*p),pale)
rng=np.random.default_rng(27)
dust=rng.random((85,3))
def silk(im,i,t,p):
 if i in (2,24,26):
  x=int(1050+835*p) if i==24 else int(1919*p);cv2.line(im,(x,0),(x,883),(183,224,121),2)
  for j in range(0,880,38):
   path(im,[(x-14,j),(x+14,j)],pale,1)
 if i in (0,3,7,8,9,10,11,12,14,15,16,17,18,19,20,21,22,23,26,27,28,29,30):
  for j in range(4):
   a=np.linspace(-10,1940,260)
   b=726+86*np.sin(.004*a+t*.9+j*.12)+22*np.sin(a*.011-t*2+j*.13)
   if i in (0,9,22):
    d=np.clip((p-.37)*4,0,1);n=int(130-80*d)
    for cut in (slice(None,n),slice(-n,None)):path(im,np.stack([a[cut],b[cut]],1),gold if j else pale,2)
   else:
    n=max(2,int(260*min(1,p*1.6)))
    path(im,np.stack([a[:n],b[:n]],1),gold if j else pale,2)
 if i in (11,14):
  n=int(17*p)
  for j in range(n+1):
   x=398+j*68;y=715+42*sin(j*.42)
   path(im,[(x,y),(x+28,y-33),(x+49,y-3)],blue,7)
   dot(im,x,y,5,pale)
  x=398+n*68;y=715+42*sin(n*.42)
  path(im,[(x,y),(x+120,y-100-86*sin(p*17*pi)**2)],pale,4)
 if i in (15,26,30):
  for j in range(int(72*min(1,p*1.5))):
   a=j*pi/36-pi*.5;x=960+352*cos(a);y=472+352*sin(a)
   dot(im,x,y,9,gold);dot(im,x-2,y-3,4,pale)
 if i in (17,29):bloom(im,1350 if i==17 else 1580,411 if i==17 else 298,140,min(1,p*1.28))
 if i in (7,8,9,12,18,19,22,27):
  x=-200+p*2540
  y=(640 if i in (9,19) else 290)-128*sin(p*pi)+30*sin(11*p)
  bird(im,x,y,.55+.34*sin(p*pi),t*9,1,False)
  if i in (15,18,19,27,28):bird(im,x-315,y+142,.58,t*9+1.7,1,True)
 if i in (14,30):
  bird(im,211+555*min(1,p*1.55),660+39*sin(5*t),.62,7*t,1,False)
  bird(im,1740-590*min(1,p*1.55),660+30*sin(5*t+1),.62,7*t+.8,-1,True)
 for a,b,c in dust:
  if sin(29*a+t*2)>0:dot(im,(a*1920+t*37*c)%1920,(b*880-t*41*c)%880,1+int(3*c),pale)
shade=np.tile(np.linspace(.88,.08,223,dtype=np.float32)[:,None,None],(1,1920,3))
def subs(im,i):
 if i!=31:cv2.multiply(im[-223:],shade,dst=im[-223:],dtype=cv2.CV_8U)
 stamp(i,im)
def encode(outfile,rate):
 return subprocess.Popen([F,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(rate),'-i','-','-vf','fps=24','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',outfile],stdin=subprocess.PIPE)
def finish(proc):
 proc.stdin.close();assert proc.wait()==0
def send(proc,im):
 proc.stdin.write(memoryview(im))
parts=[]
for i in range(32):
 print(i,flush=True)
 if i==6:continue
 if i in (0,5,7):
  if i:finish(proc)
  parts.append('silk-part%d.mp4'%i);proc=encode(parts[-1],24 if i==5 else 12)
 if i==5:
  v=cv2.VideoCapture('Aling-Ink-original.mp4')
  for f in range(360):
   ok,b=v.read();assert ok
   b=cv2.copyMakeBorder(cv2.resize(b[76:676],(1920,858),interpolation=cv2.INTER_LANCZOS4),110,112,0,0,cv2.BORDER_CONSTANT);b=cv2.addWeighted(b,1.45,cv2.GaussianBlur(b,(0,0),1.35),-.45,0)
   if f in (0,160,273):
    overlay=np.zeros_like(b)
    if f!=273:stamp(5 if f==0 else 6,overlay)
    mask=cv2.cvtColor(overlay,cv2.COLOR_BGR2GRAY)
   cv2.copyTo(overlay,mask,b);send(proc,b)
  v.release();continue
 bg=base(i)
 if i==31:bg=cv2.convertScaleAbs(bg,alpha=.34)
 subs(bg,i)
 count=12*(times[i+1]-times[i])
 for f in range(count):
  p=f/count;t=f/12
  im=bg.copy()
  if i==26 and p<.6:
   sep=int(450*(1-p/.6)**2)
   if sep:
    im[:865,0:960-sep]=bg[:865,sep:960]
    im[:865,960+sep:]=bg[:865,960:1920-sep]
    im[:865,960-sep:960+sep]=(33,31,17)
    for j in range(0,865,17):
     for side in [-1,1]:
      x=960+side*sep
      path(im,[(x,j),(x-side*int(11+9*sin(j)),j+3)],gold,1)
  if i!=31:silk(im,i,t,p)
  fade=min(1,(f+1)/5,(count-f)/(15 if i==31 else 5))
  if fade<1:im=cv2.convertScaleAbs(im,alpha=fade)
  send(proc,im)
finish(proc)
Path('silk-list.txt').write_text(''.join('file '+x+'\n' for x in parts))
subprocess.run([F,'-v','error','-y','-f','concat','-safe','0','-i','silk-list.txt','-i','Silk-mix.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','Silk-Local-v2.mp4'],check=True)


