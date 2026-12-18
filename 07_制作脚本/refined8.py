from repair8 import *
alpha=np.clip((a-b)/np.maximum(255-b,40),0,.91)
alpha[mask==0]=0
alpha[alpha<.055]=0
w=cv2.GaussianBlur(mask,(7,7),1.35).astype('float32')/255
hard=np.uint8(alpha>.7)*255
def refine(im):
 r=im[-132:,-350:]
 y,u,v=cv2.split(cv2.cvtColor(r,cv2.COLOR_BGR2YCrCb))
 est=np.clip((y.astype('float32')-255*alpha)/(1-alpha),0,255).astype('uint8')
 core=cv2.inpaint(est,hard,3,cv2.INPAINT_TELEA)
 mid=cv2.medianBlur(core,5)
 rec=cv2.bilateralFilter(mid,7,39,3)
 cr=[]
 for c in [u,v]:
  cc=cv2.inpaint(c,mask,3,cv2.INPAINT_TELEA)
  cr.append(cv2.GaussianBlur(cc,(9,9),2.2))
 img=cv2.cvtColor(cv2.merge((rec,*cr)),cv2.COLOR_YCrCb2BGR)
 return (r*(1-w[:,:,None])+img*w[:,:,None]).astype('uint8')
if __name__=='__main__':
 samples=[]
 for i in ['00','03','07b','14','28']:
  cap=cv2.VideoCapture('Silk-free/h'+i+'.mp4');cap.set(1,65);im=cap.read()[1];cap.release();samples.append(refine(im))
 cv2.imwrite('repairD.png',np.vstack(samples))
