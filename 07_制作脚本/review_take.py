from pathlib import Path
import cv2, numpy as np,sys
for file in sys.argv[1:]:
 v=cv2.VideoCapture(file)
 print(file,[v.get(k) for k in [3,4,5,7]])
 a=[]
 while True:
  ok,b=v.read()
  if not ok:break
  a.append(cv2.resize(b,(352,198),interpolation=cv2.INTER_AREA))
 assert len(a)>5
 q=[a[i] for i in np.linspace(0,len(a)-1,6,dtype=int)]
 cv2.imwrite(file+'.jpg',np.vstack([np.hstack(q[i:i+2]) for i in (0,2,4)]))
