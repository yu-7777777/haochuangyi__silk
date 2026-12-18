import imageio_ffmpeg as ff,subprocess,numpy as np,cv2,hashlib
exe=ff.get_ffmpeg_exe()
def call(f,*opts):
 return subprocess.check_output([exe,'-v','error','-xerror','-i',f,*opts])
f='Silk-v7-final.mp4'
v=cv2.VideoCapture(f);print([v.get(k) for k in (3,4,5,7)],flush=True);v.release()
def frames(f,ts):
 filt='+'.join('eq(n\\,%d)'%(24*t) for t in ts)
 z=call(f,'-an','-vf','select='+filt+',scale=384:216','-vsync','0','-pix_fmt','bgr24','-f','rawvideo','-')
 return np.frombuffer(z,np.uint8).reshape(-1,216,384,3)
p=frames(f,[2,26,56,60,126,248]);q=frames('Silk-v7-preview.mp4',[2,9,16,20,25,30])
print('delta',np.abs(p.astype(float)-q).mean(axis=(1,2,3)),flush=True)
cv2.imwrite('verified7.jpg',np.vstack([np.hstack(p[i:i+2]) for i in (0,2,4)]))
def au(file):return hashlib.sha256(call(file,'-vn','-acodec','pcm_s16le','-f','s16le','-')).digest()
print('audio matches',au(f)==au('Silk-v6.mp4'))
