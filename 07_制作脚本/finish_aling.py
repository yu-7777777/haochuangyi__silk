import cv2
import subprocess
import numpy as np
import imageio_ffmpeg

cv2.setNumThreads(2)
source = cv2.VideoCapture('Aling-live.mp4')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
out = 'Aling-Cinema.mp4'
proc = subprocess.Popen([ffmpeg,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1344x600','-r','24','-i','-','-i','Aling-live.mp4','-map','0:v','-map','1:a','-map_metadata','1','-vf','scale=1920:858:flags=lanczos,unsharp=5:5:0.42:3:3:0,pad=1920:1080:0:110','-c:v','libx264','-crf','15','-threads','3','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart+use_metadata_tags',out],stdin=subprocess.PIPE)
for frame in range(362):
    success,original = source.read()
    assert success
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
cv2.imwrite('Aling-Cinema-preview.jpg',np.vstack([np.hstack(frames[i:i+3]) for i in range(0,12,3)]))
