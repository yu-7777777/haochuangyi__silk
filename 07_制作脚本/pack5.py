from pathlib import Path
import csv,zipfile
d=Path('Silk-free')
rows=list(csv.reader((d/'shots.csv').open(encoding='utf-8-sig')))
with open('remaining.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(rows[0]+['状态'])
 for r in rows[1:]:
  if 63<=int(r[0])<72 or int(r[0])==81:continue
  w.writerow(r+['已由画工慢镜头覆盖，可补新动作' if int(r[0])==85 else '待生成'])
with zipfile.ZipFile('Silk-v5-update.zip','w') as z:
 for f in ['cut5.py','finish5.py','remaining.csv','story-v4.txt','check_v5.py','mix4.wav','Silk-v4.mp4','new8.mp4','new10.mp4','Silk-free/shot08.mp4','Silk-free/shot08b.mp4','Silk-free/shot10.mp4']:
  z.write(f)
 z.writestr('说明.txt','保留三段原始视频及两段合成素材。使用 Windows、Python、Pillow 和 imageio-ffmpeg，在解压目录运行 python finish5.py 重新生成全片。检查脚本另需 opencv-python。')

