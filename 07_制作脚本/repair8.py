import cv2,numpy as np
from pathlib import Path
cv2.setNumThreads(2)
base=cv2.imread('base00.png')
a,b=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype('float32') for x in np.vsplit(base,3)[:2]]
d=(a-b)/(255-b+1)
mask=np.zeros(d.shape,'uint8')
mask[68:104,13:324]=(d[68:104,13:324]>.18)*255
mask[6:48,209:321]=(d[6:48,209:321]>.065)*255
mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((2,2),np.uint8),anchor=(0,0),iterations=0)
mask=cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
def fix(img):
 r=img[-132:,-350:]
 corrected=cv2.inpaint(r,mask,4,cv2.INPAINT_TELEA)
 r[:]=corrected
 return img
if __name__=='__main__':
 samples=[]
 for i in ['00','03','07b','14','28']:
  cap=cv2.VideoCapture('Silk-free/h'+i+'.mp4');cap.set(1,68);im=cap.read()[1];cap.release()
  samples.append(fix(im)[-132:,-350:])
 cv2.imwrite('repair8.png',np.vstack(samples))
