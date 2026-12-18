import numpy as np,cv2
for i in ['00','03','07b','14','28']:
 p='Silk-free/'
 x=cv2.VideoCapture(p+'h'+i+'.mp4').read()[1]
 y=cv2.resize(cv2.imread(p+'shot'+i+'.png'),(x.shape[1],768),interpolation=cv2.INTER_CUBIC)
 print(i,np.abs(x[:600].astype(float)-y[:600]).mean())
 cv2.imwrite('base'+i+'.png',np.vstack([z[-132:,-350:] for z in [x,y,cv2.absdiff(x,y)]]))
