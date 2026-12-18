import cv2,numpy as np,subprocess,imageio_ffmpeg,zipfile
v=cv2.VideoCapture('Silk.mp4')
print([v.get(i) for i in (3,4,5,7)])
frames=[]
for t in (18,128,200,239,267):
    v.set(0,t*1000)
    ok,frame=v.read()
    assert ok
    frames.append(cv2.resize(frame,(448,252)))
cv2.imwrite('verify.jpg',np.vstack(frames))
print(zipfile.ZipFile('Silk-source.zip').testzip())
p=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-i','Silk.mp4'],stderr=subprocess.PIPE)
print([s for s in p.stderr.decode(errors='ignore').splitlines() if 'Duration' in s or 'Audio:' in s])
