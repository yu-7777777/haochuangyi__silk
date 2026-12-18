from pathlib import Path
s=Path('flow9.py').read_text()
s=s.replace("blend=c.GaussianBlur(occ,(5,5),.95).astype('float32')/255","blend=c.GaussianBlur(c.dilate(np.uint8(occ>0)*255,np.ones((5,5),np.uint8)),(7,7),1.4).astype('float32')/255")
s=s[:s.index('  wt=c.GaussianBlur')]+'''  wt=np.minimum(1,np.minimum(grid[:,:,0]/44,grid[:,:,1]/40))[:,:,None]
  return np.uint8(im*(1-wt)+ref*wt)
'''+s[s.index(' acc=np.zeros_like'):]
s=s.replace('rgb=warp(raw[k]','rgb=warp(guide[k]').replace('wt=(good*np.exp(-cost))','wt=(good*np.exp(-cost)*np.exp(-np.square(local/30))*np.exp(-np.square(col/85)))')
s=s.replace('mixed=(acc+best*scores*2+.035*base)/(weights+2*scores+.035)','''prior=.04 if src!='14' else .2
 mixed=(acc+best*scores*1.4+prior*base)/(weights+1.4*scores+prior)
 mixed+=.32*(mixed-c.GaussianBlur(g,(5,5),1.35)[y,x].astype('float32'))*np.minimum(1,weights)
 mixed=np.where((weights<.01),base,mixed)''').replace('im[y,x]*(1-bw)','base*(1-bw)').replace('work/test9-','work/alt9-')
Path('alt9.py').write_text(s)
