"""Course workflow. Keep frozen evidence separate from new computations."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("mode", choices=["quick","compare","balance","cv","benchmark","full","audit"])
mode=parser.parse_args().mode
if not __debug__: raise RuntimeError("Disable Python optimization before running.")
base=Path("analysis/benchmark")
data=base/"code/data"
raw=data/"raw"
source=root.parent/"Original-Data"
raw.mkdir(parents=True,exist_ok=True)
for name,item in json.loads((data/"sources.json").read_text()).items():
    f=raw/name
    origin=source/name
    candidate=f if f.exists() else origin
    if candidate.exists():
        with candidate.open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=item['sha256']:
                raise ValueError(f"Different input at {candidate}. Use a fresh extraction.")
        if not f.exists(): shutil.copyfile(origin,f)
os.environ.update(FALLS_DATA=str(raw.resolve()),MPLBACKEND="Agg",PYTHONNOUSERSITE="1")
os.environ.setdefault("FALLS_WORKERS","2")
def call(*args):
    print("Running",*args,flush=True)
    subprocess.run([sys.executable,*args],check=True)
cal=Path("analysis/calibration")
feat=Path("analysis/features")
if mode in ("benchmark","full") and not shutil.which("node"):
    raise SystemExit("Install Node.js and check node --version first.")
if mode=="full" and (feat/"rerun").exists():
    raise SystemExit("Use a fresh extraction for full or choose audit after successful fits.")
if mode!="audit":
    call(base/"reproduce.py","full" if mode=="benchmark" else mode)
if mode=="full":
    call(cal/"run.py")
    call(feat/"run.py")
if mode in ("full","audit"):
    inputs=[cal/"rerun",feat/"rerun"]
    call("audit/bias.py",*inputs,raw,"rerun")
    call("audit/explain.py",*inputs,"rerun")
    call("audit/plots.py")
