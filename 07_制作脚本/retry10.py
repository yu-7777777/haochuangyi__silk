from free_take import *
import uuid
base=u.split('/gradio_api')[0]
cfg=s.get(base+'/config',timeout=20).json()
fn=next(a['id'] for a in cfg['dependencies'] if a.get('api_name')=='generate_video')
a=s.get(u+'/info',timeout=20).json()['named_endpoints']['/generate_video']['parameters']
file=dict(path='/tmp/gradio/708dd6019abb5a7201396f322ab274fa9d06a111ec8321e6f402f3959dabf232/shot10b.png',orig_name='shot10b.png',meta={'_type':'gradio.FileData'})
data=[file,'The embroidery worker gently lifts the blue thread through a golden feather. His head tilts slightly. Quiet lamp light flickers on the woven bird. Steady camera, consistent hand drawn character anatomy and detailed brocade.',4,a[3]['parameter_default'],5,1,1,812,False]
session=uuid.uuid4().hex
r=s.post(u+'/queue/join',json=dict(data=data,fn_index=fn,session_hash=session),timeout=25)
print(r.status_code,r.text[:140]);r.raise_for_status()
with s.get(u+'/queue/data',params={'session_hash':session},stream=True,timeout=200) as res:
 for l in res.iter_lines():
  if not l.startswith(b'data: '):continue
  obj=json.loads(l[6:])
  if obj['msg']=='process_completed':
   print(ascii(str(obj['output'])[:500]))
   if obj['success']:
    v=obj['output']['data'][0]['video']['url'];assert v.startswith(base+'/')
    b=s.get(v,timeout=90);b.raise_for_status();Path('Silk-free/shot10b.mp4').write_bytes(b.content)
   break
  if obj['msg'] in ['log','unexpected_error']:print(ascii(str(obj)[:240]))
