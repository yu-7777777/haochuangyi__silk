import cv2 as c,numpy as np,sys
from refined8 import refine,mask,alpha
c.setNumThreads(2)
H,W=180,432
grid=np.dstack(np.meshgrid(np.arange(W),np.arange(H))).astype('float32')
area=np.s_[-132:,-350:]
occ=np.zeros((H,W),np.uint8);occ[area]=mask
occ[48+6:48+48,82+210:82+321]=np.maximum(occ[48+6:48+48,82+210:82+321],60)
valid=1-occ.astype('float32')/255
valid=c.erode(valid,np.ones((3,3),np.uint8))
blend=c.GaussianBlur(c.dilate(np.uint8(occ>0)*255,np.ones((5,5),np.uint8)),(7,7),1.4).astype('float32')/255
y,x=np.where(blend>0)
bw=blend[y,x,None]
dis=c.DISOpticalFlow_create(c.DISOPTICAL_FLOW_PRESET_FAST)
dis.setFinestScale(1);dis.setVariationalRefinementIterations(2)
def gray(im):return c.cvtColor(im,c.COLOR_BGR2GRAY)
def warp(im,F):return c.remap(im,F,None,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def init(name):
 global raw,guide,lum,ref,src
 src=name;raw=[];guide=[];lum=[]
 v=c.VideoCapture('Silk-free/h'+name+'.mp4')
 ref=c.resize(c.imread('Silk-free/shot'+name+'.png'),(int(v.get(3)),768),interpolation=c.INTER_LANCZOS4)[-H:,-W:].copy()
 for j in range(141):
  ok,im=v.read();r=im[-H:,-W:].copy();raw.append(r)
  g=r.copy();g[area]=refine(r);guide.append(g);lum.append(gray(g))
 v.release()
def restore(j):
 im=raw[j].copy();g=guide[j];base=g[y,x].astype('float32')
 if src=='00':
  wt=np.minimum(1,np.minimum(grid[:,:,0]/44,grid[:,:,1]/40))[:,:,None]
  return np.uint8(im*(1-wt)+ref*wt)
 acc=np.zeros_like(base);weights=np.zeros((len(x),1),np.float32)
 best=np.zeros_like(base);scores=weights.copy()
 offsets=[1,2,4,7] if src=='07b' else [1,3,6,11,18]
 for dt in offsets:
  for k in [j-dt,j+dt]:
   if k<0 or k>=len(raw):continue
   flow=dis.calc(lum[j],lum[k],None);m=grid+flow
   coords=m[y,x]
   good=warp(valid,m)[y,x]*((coords[:,0]>1)&(coords[:,0]<W-2)&(coords[:,1]>1)&(coords[:,1]<H-2))
   err=c.absdiff(lum[j],warp(lum[k],m)).astype('float32')
   local=c.boxFilter(np.minimum(65,err),( -1),(11,11))[y,x]
   rgb=warp(guide[k],m)[y,x].astype('float32')
   col=np.mean(np.abs(rgb-base),axis=1)
   cost=local/12+col/45+dt/18
   wt=(good*np.exp(-cost)*np.exp(-np.square(local/30))*np.exp(-np.square(col/85)))[:,None]
   best=np.where(wt>scores,rgb,best);scores=np.maximum(scores,wt)
   acc+=rgb*wt;weights+=wt
 if src=='14':
  guideblur=c.medianBlur(g,7)
  weak=np.clip((.45-weights)*2.3,0,1)
  base=base*(1-weak)+weak*guideblur[y,x].astype('float32')
 prior=.025 if src!='14' else .13
 mixed=(acc+best*scores*1.4+prior*base)/(weights+1.4*scores+prior)
 mixed+=.20*(mixed-c.GaussianBlur(g,(5,5),1.35)[y,x].astype('float32'))*np.minimum(1,weights)
 mixed=np.where((weights<.01),base,mixed)
 im[y,x]=np.clip(mixed*bw+base*(1-bw),0,255)
 sharpen=c.addWeighted(im,1.42,c.GaussianBlur(im,(7,7),1.1),-.42,0)
 soft=c.GaussianBlur(blend,(17,17),3.4)[:,:,None]
 im=np.uint8(sharpen*soft+im*(1-soft))
 return im
if __name__=='__main__':
 for name in sys.argv[1:]:
  init(name);rows=[]
  for j in (17,65,109):
   out=restore(j)
   rows.append(np.hstack([img[area] for img in (guide[j],out)]))
  c.imwrite('work/alt9-'+name+'.png',np.vstack(rows));print(name,flush=True)
