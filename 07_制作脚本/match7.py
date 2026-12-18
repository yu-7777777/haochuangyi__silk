import cv2,numpy as np,sys
for f in sys.argv[1:]:
 v=cv2.VideoCapture(f);w=cv2.VideoCapture('Silk-v7-preview.mp4')
 print(f,v.get(7),flush=True)
 for a,b in [(2,2),(26,9),(56,16),(60,20),(126,25),(248,30)]:
  v.set(1,a*24);w.set(1,b*24);p=v.read()[1];q=w.read()[1];print(a,round(cv2.absdiff(p,q).mean(),2),flush=True)
