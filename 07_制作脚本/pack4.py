from zipfile import ZipFile,ZIP_STORED
from pathlib import Path
with ZipFile('Silk-v4-edit.zip','w',ZIP_STORED) as z:
 for n in ['Shen.mp4','Naya.mp4','Shen-source.png','Naya-source.png','Silk-Canva-v3.mp4','sheet0.png','mix4.wav','make4.py','story.txt','story-v4.txt','newvoice2.wav','check_v4.py']:
  z.write(n)
 z.writestr('README.txt','锦缎的背面 V4 | 本地合成工程\n保留两段即梦生成原片、参考帧、第三版底片、混音及中英台词。Windows 安装 Python、opencv-python、numpy、Pillow、imageio-ffmpeg 后在解压目录运行 python make4.py render。运行 python check_v4.py 检查关键镜头。\n片段入点为 00:05 和 01:49。画面和配音已合成，可画内为单轨工作片。')
with ZipFile('Silk-v4-edit.zip') as z:print(z.testzip())
