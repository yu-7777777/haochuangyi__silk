from pathlib import Path
s=Path('make4.py').read_text(encoding='utf8').replace("'Naya.mp4'","'Shen.mp4'").replace("'270'","'22'").replace("'Silk-v4.mp4'","'Shen-opening.mp4'")
exec(s[:s.index("if __name__")])
render()
