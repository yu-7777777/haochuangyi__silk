from pathlib import Path
s=Path('silk_final.py').read_text(encoding='utf-8-sig').split('lines=Path')[0]
s=s.replace("read('narr%d.wav'%i)","read('newvoice2.wav' if i==2 else 'narr%d.wav'%i)").replace('Silk-mix.wav','mix4.wav').replace('add(a+.4','add(a+(.92 if i==2 else .4)')
exec(s)
print(read('newvoice2.wav')[1].shape,read('newvoice2.wav')[0])
s=Path('make4.py').read_text(encoding='utf-8-sig')
s=s.replace(' for i in (1,2,13,14):\n',""" lines[2]='她顺着金线，轻轻一触。另一只鸟，显出了轮廓。|Her fingertip traced the gold thread. A second bird came into view.'
 Path('story-v4.txt').write_text('\\n'.join(lines),encoding='utf8')
 for i in (1,2,13,14):
""")
s=s.replace(" graph=''",""" args+=['-i','mix4.wav']
 graph="[0:v]drawbox=x=0:y=855:w=iw:h=225:color=black:t=fill:enable='between(t,20,21.99)'[clean];[clean][4:v]overlay=enable='between(t,20,21.89)'[base];" """).replace('[0:v][o0]','[base][o0]').replace("'0:a','-c:a','copy'","'7:a','-c:a','aac','-b:a','192k'").replace('fade=out:355:5','fade=out:358:2')
Path('make4.py').write_text(s,encoding='utf8')
