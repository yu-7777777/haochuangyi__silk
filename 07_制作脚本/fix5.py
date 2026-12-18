from pathlib import Path
s=Path('cut5.py').read_text(encoding='utf-8-sig')
s=s[:s.index('for i in [8,10]:')]+s[s.index('enc=['):s.index('for i in [8,10]:',s.index('enc=['))]+s[s.index("go('-i','new8.mp4'"):]
s=s.replace('[0:v][1:v]concat','[0:v]tpad=stop_mode=clone:stop=2,fade=out:213:3[a0];[1:v]tpad=stop_mode=clone:stop=5,fade=out:210:6[a1];[a0][a1]concat').replace('[1:v]setpts','[1:v]tpad=stop_mode=clone:stop=2,fade=out:213:3,setpts').replace('[2:v]setpts','[2:v]tpad=stop_mode=clone:stop=5,fade=out:210:6,setpts').replace('Silk-v5.mp4','Silk-v5-final.mp4').replace('Silk-new18.mp4','Silk-preview18.mp4')
Path('finish5.py').write_text(s,encoding='utf8')
exec(s)
