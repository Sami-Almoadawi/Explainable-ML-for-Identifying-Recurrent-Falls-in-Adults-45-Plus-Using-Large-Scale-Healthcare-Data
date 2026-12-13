"""Run from an environment with the pinned dependencies."""
from pathlib import Path
import os,sys,subprocess,argparse
parser=argparse.ArgumentParser()
parser.add_argument('mode',choices=['quick','compare','cv','balance','full'])
mode=parser.parse_args().mode
base=Path(__file__).resolve().parent
root=base/'code'
os.chdir(root)
if not __debug__: raise RuntimeError('Remove -O')
os.environ.update(FALLS_DATA=str(root/'data/raw'),RESULT_ROOT=str(base/'runs'/mode),FALLS_OUT=str(root/'outputs'),MPLBACKEND='Agg')
subprocess.run([sys.executable,'data/download_data.py'],check=True)
if mode=='full':
    subprocess.run([sys.executable,'run_all.py','--current-env'],check=True)
else:
    p=root/'benchmark.py'
    s=p.read_text('utf8')
    assert s.count('MODE="full"')==1
    exec(compile(s.replace('MODE="full"',f'MODE="{mode}"'),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
