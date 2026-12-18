import fitz,zipfile,cv2
from pathlib import Path
doc=fitz.open()
page=doc.new_page(width=595,height=842)
page.draw_rect(page.rect,fill=(.99,.977,.94),color=None)
page.insert_font(fontname='song',fontfile='C:/Windows/Fonts/simsun.ttc')
ink=(.07,.22,.24)
rust=(.55,.26,.13)
def line(y,text,size,color=ink):
    page.insert_text((46,y),text,fontname='song',fontsize=size,color=color)
line(62,'锦缎的背面',29)
line(91,'筑梦丝路 · 数启华章     /     数智影像创意类     /     创作说明',12,rust)
sheet=cv2.imread('sheet3.png')
h,w=sheet.shape[:2]
page.insert_image(fitz.Rect(46,111,549,283),stream=cv2.imencode('.jpg',sheet[int(.55*h):int(.85*h),w//2+8:-8])[1].tobytes(),keep_proportion=False)
parts=[
('作品简介','数字文物修复师沈织在残锦背面发现一根金线，循着它走进古代丝路。长安织工阿绫把飞鸟织进锦缎，托它去看看山的那边。锦缎经敦煌抵达中亚，织工娜雅用一只面向东方的蓝鸟作答。千年后，沈织与远方的研究者比对两地的数字档案，让散落的双鸟在屏幕上重逢。'),
('创作理念与艺术表达','故事从唐代联珠对鸟纹锦获得灵感，人物与残锦重逢的经历均为虚构。锦面留下纹样，布背的线结记录着谁曾接过这匹锦。八章以金线引路，织机的经纬伸展成长安街巷，绸缎的褶皱起伏成沙丘。青绿与暖赭在双鸟相遇时交融。卷末，孩子在数字展屏上添了一朵花，让今天的观众也成为织工。'),
('创作工具、所用模型与技术应用','使用 ChatGPT 辅助剧本与分镜设计，采用 OpenAI 图像生成模型（ChatGPT Images）以首章画面为参考生成系列插画。通过 Python、OpenCV 和 Pillow 编排镜头运动、光点、叠化与中英字幕，用 NumPy 和 SciPy 合成配乐、织机声与鸟鸣，经 FFmpeg 编码输出。')]
y=322
for title,body in parts:
    line(y,title,16,rust)
    y+=26
    for k in range(0,len(body),37):
        line(y,body[k:k+37],13)
        y+=21
    y+=19
print(y,sum(len(a+b) for a,b in parts))
doc.subset_fonts()
doc.save('Statement.pdf',garbage=4,deflate=True)
page.get_pixmap(matrix=fitz.Matrix(.65,.65)).save('proof.png')
with zipfile.ZipFile('Silk-source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ['film.py','score.py','statement.py','story.txt','music.wav']+['sheet%d.png'%i for i in range(8)]:
        z.write(name)
