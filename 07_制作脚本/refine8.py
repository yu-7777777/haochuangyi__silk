from repair8 import *
def refine(im):
 r=im[-132:,-350:]
 alpha=np.clip((a-b)/np.maximum(255-b,45),0,.92)
 alpha[mask==0]=0
 alpha[alpha<.055]=0
 alpha=alpha[:,:,None]
 est=np.clip((r.astype(np.float32)-alpha*255)/(1-alpha),0,255).astype(np.uint8)
 h=cv2.cvtColor(est,cv2.COLOR_BGR2GRAY)
 err=cv2.absdiff(h,cv2.medianBlur(h,5))
 hard=((alpha[:,:,0]>.77)|((err>22)&(mask>0))).astype('uint8')*255
 out=cv2.inpaint(est,hard,3,cv2.INPAINT_TELEA)
 out=cv2.bilateralFilter(out,5,44,3)
 w=cv2.GaussianBlur(mask,(5,5),1)[:,:,None]/255
 return (r*(1-w)+out*w).astype('uint8')
if __name__=='__main__':
 samples=[]
 for i in ['00','03','07b','14','28']:
  cap=cv2.VideoCapture('Silk-free/h'+i+'.mp4');cap.set(1,65);im=cap.read()[1];cap.release()
  samples.append(refine(im))
 cv2.imwrite('repairC.png',np.vstack(samples))
