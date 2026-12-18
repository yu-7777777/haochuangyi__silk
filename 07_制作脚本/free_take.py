import requests, json,sys
from pathlib import Path
u='https://zerogpu-aoti-wan2-2-fp8da-aoti-faster.hf.space/gradio_api'
s=requests.Session()
def run(f,p,d=5):
 a=s.get(u+'/info',timeout=20).json()['named_endpoints']['/generate_video']['parameters']
 with open(f,'rb') as fp:
  r=s.post(u+'/upload',files={'files':(Path(f).name,fp,'image/png')},timeout=45)
 print('upload',r.status_code,r.text[:140],flush=True);r.raise_for_status()
 file=dict(path=r.json()[0],orig_name=Path(f).name,meta={'_type':'gradio.FileData'})
 data=[file,p,4,a[3]['parameter_default'],d,1,1,812,False]
 url=u+'/call/generate_video'
 r=s.post(url,json={'data':data},timeout=30);print(r.status_code,r.text[:130],flush=True)
 r.raise_for_status()
 eid=r.json()['event_id']
 with s.get(url+'/'+eid,stream=True,timeout=240) as res:
  print('stream',res.status_code,flush=True)
  for l in res.iter_lines():
   if l.startswith(b'event: '):event=l[7:].decode();print(event,flush=True)
   if l.startswith(b'data: ') and event in ['complete','error']:
    if event=='error':print(l[:550]);return
    out=json.loads(l[6:])[0];v=out.get('video',out)['url']
    assert v.startswith(u.split('/gradio_api')[0]+'/')
    video=s.get(v,timeout=90);video.raise_for_status()
    Path(f[:-4]+'.mp4').write_bytes(video.content);print(len(video.content));return
if __name__=='__main__':
 run('Silk-free/shot08.png','Hand-painted silk road Chinese animation film. Locked wide camera. The foreground Bactrian camels walk steadily uphill to the right in profile, taking deliberate alternating steps, their padded feet press into the sand, swaying packs, gentle nods. The rider rocks in the saddle and her long dark scarf streams left. Wind sweeps sand across the dune. Preserve the painted mountain range and intricate textile patterns, stable anatomy, continuous motion, no text.')
