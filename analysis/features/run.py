from pathlib import Path
import os,sys,subprocess,shutil
root=Path(__file__).resolve().parent
dest=root/'rerun'
dest.mkdir()
if 'FALLS_DATA' in os.environ:os.environ['FALLS_DATA']=str(Path(os.environ['FALLS_DATA']).resolve())
shutil.copytree(root/'source',dest/'source')
for f in root.glob('*.py'):shutil.copy2(f,dest/f.name)
(dest/'results').mkdir()
for name in ['prepare','describe','interaction','train','drop','analyze','sensitivity','explain','verify','report']:
 print(name,flush=True)
 subprocess.run([sys.executable,name+'.py'],cwd=dest,check=True)
