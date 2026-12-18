from timing8 import *
import cv2,numpy as np
v=cv2.VideoCapture('Silk-v9-final.mp4');print(v.get(7))
for i,t in enumerate(lengths):
 z=[]
 for j in range(round(t*24)):
  ok=v.grab();assert ok
  if j%6==3:
   x=v.retrieve()[1]
   z.append(cv2.resize(cv2.cvtColor(x[140:850],cv2.COLOR_BGR2GRAY),(160,64),interpolation=cv2.INTER_AREA))
 diff=np.abs(np.diff(np.array(z).astype(float),axis=0))
 print(i+1,round(100*(diff>5).mean(),1),np.round(100*(diff[-4:]>5).mean(),1),flush=True)
print(sum(lengths[i] for i in [4,11,12,*range(15,28),29,30]))
