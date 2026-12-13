"""Rebuild in rerun/ without overwriting the supplied evidence."""
import os,subprocess,sys,hashlib,shutil,json
from pathlib import Path
base=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError("Run without -O")
dest=base/'rerun'
dest.mkdir(exist_ok=True)
steps=['fit.py','develop.py','evaluate.py','crosscheck.py','matched.py','verify.py','graphics.py']
files=[*steps,'report.py','common.py','requirements.txt',*['source/'+x.name for x in (base/'source').iterdir() if x.is_file()]]
identity={s:hashlib.sha256((base/s).read_bytes()).hexdigest() for s in files}
identity['python']=sys.version
from importlib.metadata import version
for mod in ['numpy','scipy','pandas','scikit-learn','imbalanced-learn','lightgbm','psutil']:
 identity[mod]=version(mod)
import xgboost
identity['xgb']=xgboost.__version__
mark=dest/'inputs.json'
if mark.exists() and json.loads(mark.read_text())!=identity:raise RuntimeError("Use a fresh copy after software or code changes.")
mark.write_text(json.dumps(identity,indent=2))
for s in files:
 (dest/s).parent.mkdir(exist_ok=True)
 shutil.copyfile(base/s,dest/s)
if 'FALLS_DATA' in os.environ:os.environ['FALLS_DATA']=str(Path(os.environ['FALLS_DATA']).resolve())
for s in steps:
 print('Starting',s,flush=True)
 subprocess.run([sys.executable,s],cwd=dest,check=True)
print('Complete. See',dest/'Phase1-Report.pdf')
