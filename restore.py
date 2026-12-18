from pathlib import Path
import csv,hashlib,shutil
root=Path(__file__).resolve().parent
dest=root/'restored'
with (root/'manifest.csv').open(encoding='utf-8-sig') as f:
 for row in csv.DictReader(f):
  src=root/row['archive']
  out=dest/row['original']
  src.resolve().relative_to(root)
  out.resolve().relative_to(dest.resolve())
  if hashlib.sha256(src.read_bytes()).hexdigest()!=row['sha256']:raise ValueError(src)
  out.parent.mkdir(parents=True,exist_ok=True)
  if out.exists():
   if hashlib.sha256(out.read_bytes()).hexdigest()!=row['sha256']:raise FileExistsError(out)
  else:shutil.copy2(src,out)
