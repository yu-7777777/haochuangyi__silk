import subprocess,imageio_ffmpeg as ff
from pathlib import Path
import csv,zipfile
d=Path('Silk-free');d.mkdir(exist_ok=True)
t=[0,5,13,22,30,38,45,53,63,72,81,90,99,109,119,129,139,148,157,166,175,182,190,199,207,217,227,237,246,251,258,264,270]
lines=Path('story-v4.txt').read_text(encoding='utf8').splitlines()+['锦缎的背面|End title']
acts=['金线两端绷紧，断裂后向两侧回弹，纤维颤动','','金光沿针脚点亮第二只鸟','沈织向前伸手，衣袖和发梢向后扬起，金鸟振翼穿过经线','织机木梭穿行，远处行人沿巷口走过','','','商队穿过城门，金鸟向城外飞去','前景双峰驼向右上坡，交替迈步，鞍包轻晃，骑手披巾向左飘，远山不动','沙尘卷起布边，旅人迎风伸手抓住锦缎','画工捻起石青丝线，低头穿针，灯焰轻摇','蓝色丝线缝合翅尖，金鸟抖开双翼','商贩掀起织物，行人穿过拱门，檐下织毯轻摆','','双手交替引线，在空白处缝出蓝鸟羽翼','两只鸟沿联珠环相向飞行，翅膀渐收','画师提笔沿壶身描出卷枝，银壶倒影移动','织工抬手，绣花丝绸被海风撑开','海浪拍击船首，船帆鼓起，船体起伏','双手递送锦缎，布料随重力下垂','木梭滑行后减速停下，灰尘落下','金线逐根松散，蓝色羽毛褪色','联珠环裂开，金鸟转头寻找，碎线下落','沈织捧起断线，抬头醒来，手指慢慢合拢','沈织抬眼看屏幕，手指移动鼠标标出线结','修复员将另一半锦缎举向镜头，指向断边','两片残锦沿断边拼合，双鸟同时显色','信号沿山脊抵达灯火亮起的绿洲，双鸟并飞','众人共同抬起锦缎，相视微笑','孩子伸手描出花瓣，花沿指尖绽开','指尖离开花心，丝线沿花瓣伸向画外','金线在晨光中向地平线延伸，片名后期添加']
rows=[]
for i,act in enumerate(acts):
 if not act:continue
 name='shot%02d.png'%i
 subprocess.run([ff.get_ffmpeg_exe(),'-y','-v','error','-i','sheet%d.png'%(i//4),'-vf','crop=832:468:%d:%d'%(2+i%2*836,470*(i//2%2)),'-frames:v','1',str(d/name)],check=True)
 a={2:20,14:124}.get(i,t[i]);b=t[i+1];n=(b-a+4)//5
 for j in range(n):
  l=a+round(j*(b-a)/n);r=a+round((j+1)*(b-a)/n)
  rows.append([l,r,r-l,name if not j else '接上段末帧',act,lines[i].split('|')[0]])
with open(d/'shots.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['起秒','止秒','时长','首帧','连续动作','旁白或片名']);w.writerows(rows)
print(len(rows),sum(r[2] for r in rows))
with zipfile.ZipFile('Silk-free.zip','w') as z:
 for p in d.iterdir():z.write(p)
