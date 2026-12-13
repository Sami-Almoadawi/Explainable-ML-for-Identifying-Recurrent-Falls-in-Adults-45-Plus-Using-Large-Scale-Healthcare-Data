"""Run with Python 3.12 and Node.js installed. Place beside Falls-Complete.zip.
Works from a fresh directory each time. No account or credential needed.
"""
import hashlib, os, shutil, subprocess, sys, tempfile, zipfile, venv
from pathlib import Path
def main():
    if sys.version_info[:2]!=(3,12):
        raise SystemExit('Please run this launcher with Python 3.12.')
    if not shutil.which("node"):
        raise SystemExit("Install Node.js and open a fresh terminal.")
    archive=Path(__file__).resolve().with_name('Falls-Complete.zip')
    with archive.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!='425d66ddc27631e998c4c70eb191ca19e9167b5ad3d1f75f6479fe0644eaba07':
            raise SystemExit('Expected the original Falls-Complete.zip. Check file version.')
    dest=Path(tempfile.mkdtemp(dir=archive.parent,prefix='test-'))
    print('Working in',dest,flush=True)
    with zipfile.ZipFile(archive) as z:z.extractall(dest)
    venv.create(dest/'env',with_pip=True)
    py=dest/'env'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    env=os.environ.copy()
    for k in ['PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE','FALLS_DATA','FALLS_OUT','RESULT_ROOT']:env.pop(k,None)
    env.update(PYTHONNOUSERSITE='1',PYTHONUTF8='1',PYTHONUNBUFFERED='1',
               FALLS_WORKERS='2' if sys.platform.startswith('linux') else '1',
               PATH=str(py.parent)+os.pathsep+env['PATH'])
    with (dest/'run.log').open('wb') as log:
        for args in [['-m','pip','install','-r','requirements.txt'],['-m','pip','check'],['verify.py'],['run.py','full'],['tests/compare_run.py'],['verify.py']]:
            print('Running',*args,flush=True)
            p=subprocess.Popen([str(py),*args],cwd=dest/'Recurrent-Falls',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            for line in p.stdout:
                log.write(line);log.flush()
                print(line.decode('utf8','replace').rstrip(),flush=True)
            if p.wait():raise SystemExit('Stopped. Check '+str(dest/'run.log'))
    print('PASS. See',dest/'Recurrent-Falls/rerun/comparison.csv')
if __name__=='__main__':main()
