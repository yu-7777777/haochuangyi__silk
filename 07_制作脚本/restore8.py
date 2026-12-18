from repair8 import *
def alpha(src):
 x,y=[cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('float32') for r in np.vsplit(src,3)[:2]]
 return (x-y)/np.maximum(244-y,32)
al=alpha(base)
al[al<.055]=0
al[:60]=np.minimum(al[:60],.40)
al[60:]=np.minimum(al[60:],.88)
al[mask==0]=0
al=al[:,:,None]
def clean(img):
 r=img[-132:,-350:]
 q=np.clip((r.astype(np.float32)-al*244)/(1-al),0,255).astype('uint8')
 inside=cv2.inpaint(r,mask,4,cv2.INPAINT_NS)
 med=cv2.medianBlur(q,5)
 w=np.minimum(1,np.abs(q.astype(float)-inside).mean(2,keepdims=True)/55)
 m=(mask[:,:,None]>0)*np.minimum(1,al*3+.1)
 r[:]=np.clip(r*(1-m)+m*((q*.42+med*.58)*(1-w)+inside*w),0,255)
 return img
if __name__=='__main__':
 samples=[]
 for i in ['00','03','07b','14','28']:
  cap=cv2.VideoCapture('Silk-free/h'+i+'.mp4');cap.set(1,68);im=cap.read()[1];cap.release()
  samples.append(clean(im)[-132:,-350:])
 cv2.imwrite('repairB.png',np.vstack(samples))
