import cv2,numpy as np
rows=[]
for i in ['00','03','07b','14','28']:
 v=cv2.VideoCapture('Silk-free/h'+i+'.mp4');w=int(v.get(3))
 imgs=[cv2.resize(cv2.imread('Silk-free/shot'+i+'.png'),(w,768))[-165:,-400:]]
 for j in range(141):
  ok,x=v.read()
  if j in [5,65,134]:imgs.append(x[-165:,-400:])
 rows.append(np.hstack(imgs))
cv2.imwrite('raw9.png',np.vstack(rows))
