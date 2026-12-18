import subprocess,imageio_ffmpeg as ff
from pathlib import Path
files=['fix8' if i in (0,3,7,14,28) else 'v8' for i in range(32)]
files[7]='joined';Path('work/list8-final.txt').write_text(''.join("file '%s-%02d.mp4'\n"%(tag,i) for i,tag in enumerate(files)))
subprocess.run([ff.get_ffmpeg_exe(),'-y','-v','error','-f','concat','-safe','0','-i','work/list8-final.txt','-i','work/mix8.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','Silk-v8-final.mp4'],check=True)
exec(Path('verify8.py').read_text().replace('Silk-v8-195s.mp4','Silk-v8-final.mp4'))
