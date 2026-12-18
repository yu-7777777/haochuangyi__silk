import cv2,numpy as np,subprocess,imageio_ffmpeg as f
v=cv2.VideoCapture('Shen-opening.mp4')
print([v.get(n) for n in [3,4,5,7]])
q=[]
for t in (5.8,11,14,17,19.7,21):
 v.set(0,t*1000)
 ok,b=v.read()
 assert ok
 q.append(cv2.resize(b,(400,225),interpolation=cv2.INTER_AREA))
cv2.imwrite('Opening4.jpg',np.vstack([np.hstack(q[j:j+2]) for j in range(0,6,2)]))
print(subprocess.run([f.get_ffmpeg_exe(),'-i','Shen-opening.mp4'],capture_output=True).stderr.decode(errors='ignore')[-730:])




