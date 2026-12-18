from zipfile import ZipFile
from pathlib import Path
with ZipFile('Silk-local-source.zip','w') as z:
 for mask in ['sheet*.png','Aling-Ink-original.mp4','Aling-Ink.png','music.wav','narr*.wav','story.txt','score.py','silk_final.py','voice_local.ps1','voice_short.ps1']:
  for a in Path('.').glob(mask):z.write(a)
 z.writestr('README.txt','Windows / Python 3.8 / numpy scipy pillow opencv-python imageio-ffmpeg. Run python silk_final.py in the extracted folder. The narration WAVs and score are included. To regenerate narration, run voice_local.ps1 then voice_short.ps1 using Microsoft Huihui. Original animation clip included for editing. The remaining character scenes are illustrated stills with programmatic effects.')
