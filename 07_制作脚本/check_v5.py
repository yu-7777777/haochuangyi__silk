import cv2,numpy as np,subprocess,imageio_ffmpeg as f
v=cv2.VideoCapture('Silk-v5-final.mp4')
print([v.get(n) for n in [3,4,5,7]])
q=[]
for t in (64,67.44,67.55,71,82,84,86,89,91,267):
 v.set(0,t*1000)
 ok,b=v.read()
 assert ok
 q.append(cv2.resize(b,(400,225),interpolation=cv2.INTER_AREA))
cv2.imwrite('Silk-v5-preview.jpg',np.vstack([np.hstack(q[j:j+2]) for j in range(0,10,2)]))
print(subprocess.run([f.get_ffmpeg_exe(),'-i','Silk-v5-final.mp4'],capture_output=True).stderr.decode(errors='ignore')[-730:])






