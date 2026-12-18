import csv
from timing8 import *
names='金线断裂 沈织修复 金鸟显形 沈织追鸟 长安织坊 阿绫织锦 窗边送别 商队出城 驼队过沙丘 风沙追锦 画工补翼 蓝羽初现 绿洲市集 娜雅凝望 织出蓝鸟 双鸟对望 银壶花园 花瓣成纹 海上丝路 接力传锦 织机停下 古锦褪色 联珠断裂 沈织醒来 数字建档 远方回信 残锦重合 信号越山海 四人托锦 孩子添花 余线延伸 片尾'.split()
acts={int(r[3][4:6]):r[4] for r in list(csv.reader(open('Silk-free/shots.csv',encoding='utf-8-sig')))[1:] if r[3].endswith('.png')}
def ts(t):return '%02d:%04.1f'%(t//60,t%60)
done={0,1,3,5,6,7,8,9,10,13,14,28}
with open('Silk-v9-audit.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['镜号','场景','开始','结束','时长（秒）','当前状态','建议','动作','原始素材编号'])
 for i,name in enumerate(names):
  status,plan=('连续动画','保留') if i in done else ('片尾','保留淡出') if i==31 else ('末尾约1.8秒静帧','从00:16.7补特写') if i==2 else ('静态底图或局部动效','优先补人物动作' if i in [12,19,23,24,25,29] else '本地动效细化' if i in [15,20,21,22,26,27,30] else '补连续动画')
  w.writerow([i+1,name,ts(at[i]),ts(at[i+1]),lengths[i],status,plan,acts.get(i,'') if i not in done and i!=31 else '', 'shot%02d'%i])
print(len(names))
