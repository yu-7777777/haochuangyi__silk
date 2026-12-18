from pathlib import Path
import subprocess,cv2,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
times=[0,6,14,22,30,38,46,55,65,74,82,91,100,111,122,134,145,154,162,171,180,188,196,205,215,225,235,245,255,258.5,262,265.5,270]
lines=Path('story.txt').read_text(encoding='utf8').splitlines()
fps=24
def label(i):
    canvas=Image.new('RGB',(1280,720))
    pen=ImageDraw.Draw(canvas)
    def line(y,s,font,size,color='#fff6e2',x=640):
        face=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
        pen.text((x,y),s,font=face,anchor='mm',fill=color,stroke_width=2,stroke_fill='#171514')
    if i==31:
        line(292,'锦 缎 的 背 面','simkai.ttf',88,'#ffe0a2')
        line(379,'T H E   O T H E R   S I D E   O F   S I L K','georgia.ttf',22)
        line(495,'筑梦丝路 · 数启华章','simsun.ttc',28)
    else:
        zh,en=lines[i].split('|')
        line(619,zh,'simsun.ttc',30)
        line(663,en,'georgia.ttf',21)
        if i%4==0:
            line(87,'断织染遇汇失续生'[i//4],'simkai.ttf',60,'#ffdfa1',95)
            pen.line([(69,132),(121,132)],fill='#eed39e',width=2)
    return cv2.cvtColor(np.array(canvas),cv2.COLOR_RGB2BGR)
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-i','music.wav','-vf','scale=1920:1080:flags=bicubic','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-maxrate','18M','-bufsize','30M','-c:a','aac','-b:a','192k','-movflags','+faststart','Silk.mp4']
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
rng=np.random.default_rng(11)
points=rng.random((55,3))
shade=np.linspace(1,.22,174,dtype='float32')[:,None,None]*np.ones((1,1280,3),'float32')
last=None
for i in range(32):
    print(i,flush=True)
    sheet=cv2.imread('sheet%d.png'%(i//4))
    h,w=sheet.shape[0]//2,sheet.shape[1]//2
    y,x=i//2%2*h,i%2*w
    src=sheet[y+6:y+h-6,x+6:x+w-6]
    words=label(i)
    mask=cv2.cvtColor(words,cv2.COLOR_BGR2GRAY)
    frames=round((times[i+1]-times[i])*fps)
    for f in range(frames):
        t=f/fps
        p=f/frames
        z=1.035+.155*(p if i%2 else 1-p)
        scale=max(1280/src.shape[1],720/src.shape[0])*z
        dx=(1280-src.shape[1]*scale)*(.28+.44*(p if i%3 else 1-p))
        dy=(720-src.shape[0]*scale)*.47
        shot=cv2.warpAffine(src,np.array([[scale,0,dx],[0,scale,dy]]),(1280,720))
        if i==31: shot=cv2.convertScaleAbs(shot,alpha=.42)
        for a,b,c in points:
            px=int((a*1280+t*14*c)%1280)
            py=int((b*720-t*27*c)%720)
            if np.sin(14*a+t*2)>0.42:
                cv2.circle(shot,(px,py),int(c*2),(136,213,255),-1,cv2.LINE_AA)
        if last is not None and f<18:
            cv2.addWeighted(last,1-f/18,shot,f/18,0,shot)
        if f==frames-1: last=shot.copy()
        if i!=31: cv2.multiply(shot[-174:],shade,dst=shot[-174:],dtype=cv2.CV_8U)
        opacity=max(0,min(1,(t-.33)*3,(frames-f)/10))
        combined=shot.copy()
        cv2.copyTo(words,mask,combined)
        cv2.addWeighted(shot,1-opacity,combined,opacity,0,shot)
        fade=min(1,(times[i]+t)*1.5,(270-times[i]-t)*1.5)
        if fade<1: shot=cv2.convertScaleAbs(shot,alpha=fade)
        proc.stdin.write(shot.tobytes())
proc.stdin.close()
assert proc.wait()==0
