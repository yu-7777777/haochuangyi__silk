import cv2
import numpy as np
from pathlib import Path

# Near eye positions and scale sampled on a 170px-wide working crop.
keys = np.array([
 [0,126,50,10],[10,128,50,10],[20,128,48,10],[30,125,46,10],[40,120,43,10],
 [50,118,42,10],[60,118,40,10],[70,125,37,10],[80,125,35,10],[90,120,34,9],
 [100,114,35,9],[110,108,34,9],[120,99,32,9],[130,90,31,9],[140,85,31,9],
 [150,82,31,9],[159,81,31,9],[160,65,49,23],[170,65,49,23],[180,65,50,23],
 [190,72,50,22],[200,87,51,21],[210,97,56,20],[220,102,58,19],[230,102,58,19],
 [240,104,58,19],[250,110,62,18],[260,111,64,18],[270,108,63,18],[280,108,63,18],
 [290,106,64,17],[300,104,64,16],[310,101,64,15],[320,102,64,15],
 [330,103,65,14],[340,100,66,14],[350,99,66,14],[361,99,66,14]])
# Interpolate the hand-tracked landmarks between poses.
def render_face(frame, image):
    if 245<=frame<287:
        return
    x,y,r=[np.interp(frame,keys[:,0],keys[:,i])*5 for i in (1,2,3)]
    profile=np.clip((frame-60)/21,0,1) if frame<160 else np.clip((frame-184)/29,0,1)
    away=np.clip((frame-83)/15,0,1) if frame<160 else np.clip((frame-307)/25,0,1)
    left,top=max(0,int(x-3.3*r)),max(0,int(y-3.6*r))
    section=image[top:int(y+2.55*r),left:int(x+1.7*r)]
    h,w=section.shape[:2]
    u=(np.arange(w,dtype=np.float32)[None,:]+left-x)/r
    v=(np.arange(h,dtype=np.float32)[:,None]+top-y)/r
    def oval(a,b,s,t):
        return ((u-a)/s)**2+((v-b)/t)**2
    face=oval(-.34-.48*profile,.05,1.37-.16*profile,1.72)
    hair=oval(-1.1-.46*profile,-.92,1.66,2.13)
    alpha=np.clip((1-np.minimum(face,hair))*4,0,1)
    # Align a gentle enlargement with the moving eyes, leaving speech intact.
    warp=np.exp(-oval(0,0,.54,.31))
    far=np.exp(-oval(.81,-.065,.32,.24))*(1-profile)
    mapx=np.arange(w,dtype=np.float32)[None,:]-.15*r*(1-away)*(warp*u+far*(u-.81))
    mapy=np.arange(h,dtype=np.float32)[:,None]-.13*r*(1-away)*(warp*v+far*(v+.065))
    base=cv2.remap(section,mapx.astype('f'),mapy.astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    smooth=cv2.bilateralFilter(cv2.bilateralFilter(base,9,38,6),7,26,5)
    grey=cv2.cvtColor(smooth,cv2.COLOR_BGR2GRAY).astype('f')
    ink=np.clip(cv2.GaussianBlur(grey,(0,0),2.2)-grey,0,34)
    blush=np.exp(-oval(-.34,.47,.63,.32))*(1-away)
    mid=np.clip((grey-38)/70,0,1)*np.clip((242-grey)/48,0,1)
    tint=np.array([6,7,7],dtype='f')+blush[:,:,None]*np.array([1,-2,5],dtype='f')
    paint=smooth.astype('f')+mid[:,:,None]*tint-ink[:,:,None]*.85
    paint+=.12*(base.astype('f')-smooth)
    alpha=alpha[:,:,None]
    section[:]=np.clip(section*(1-alpha)+paint*alpha+.5,0,255).astype('uint8')


import subprocess
import imageio_ffmpeg
cv2.setNumThreads(2)
source = cv2.VideoCapture('Aling-live.mp4')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
out = 'Aling-Painted.mp4'
proc = subprocess.Popen([ffmpeg,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1344x600','-r','24','-i','-','-i','Aling-live.mp4','-map','0:v','-map','1:a','-map_metadata','1','-vf','scale=1920:858:flags=lanczos,unsharp=5:5:0.42:3:3:0,pad=1920:1080:0:110','-c:v','libx264','-crf','15','-threads','3','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart+use_metadata_tags',out],stdin=subprocess.PIPE)
for frame in range(362):
    success,original = source.read()
    assert success
    render_face(frame, original)
    shot = original[76:676]
    if 78 <= frame < 127:
        # Track the turn, leaving room in front of the eyes.
        x = round(166-142*(frame-78)/49)
        shot = original[76:380,x:x+680]
    if 245 <= frame < 287:
        shot = original[160:464,664:1344]
    if shot.shape[0] != 600:
        shot = cv2.resize(shot,(1344,600),interpolation=cv2.INTER_CUBIC)
    proc.stdin.write(shot.tobytes())
proc.stdin.close()
assert proc.wait()==0
def audio(path):
    return subprocess.check_output([ffmpeg,'-loglevel','error','-i',path,'-vn','-c:a','copy','-f','adts','-'])
assert audio(out)==audio('Aling-live.mp4')
cap=cv2.VideoCapture(out)
print([cap.get(i) for i in [3,4,5,7]])
frames=[]
for i in range(362):
    ok,f=cap.read()
    assert ok
    if i in [0,77,80,103,126,127,160,219,252,264,286,318]:
        frames.append(cv2.resize(f,(280,158),interpolation=cv2.INTER_AREA))
cv2.imwrite('Aling-Painted-preview.jpg',np.vstack([np.hstack(frames[i:i+3]) for i in range(0,12,3)]))
