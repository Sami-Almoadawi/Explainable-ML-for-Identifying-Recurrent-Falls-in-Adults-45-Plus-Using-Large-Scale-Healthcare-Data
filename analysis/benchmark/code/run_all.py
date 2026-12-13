"""Run the complete analysis and produce one evidence archive. Python 3.12."""
from pathlib import Path
import csv,datetime,hashlib,json,os,platform,shutil,subprocess,sys,traceback,venv,zipfile
root=Path(__file__).resolve().parent
os.chdir(root)
base=root/'RESULTS'
base.mkdir(exist_ok=True)
log=base/'execution.log'
b=base/'benchmark'
ref=base/'baseline'
def digest(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def write(f,x):
    f.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def run(*args,output=None):
    with log.open('ab') as stream:
        print('Starting',args[-1],flush=True)
        stream.write(('\nStage '+str(args[-1])+'\n').encode());stream.flush()
        if output:
            with output.open('wb') as f:subprocess.run(args,stdout=f,stderr=stream,check=True)
        else:
            with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as p:
                for line in p.stdout:
                    stream.write(line);stream.flush()
                    if line.startswith((b'Fitting',b'Resumed',b'Finished',b'All 17',b'ERROR',b'Reading BRFSS')): print(line.decode(errors='replace').strip(),flush=True)
                if p.wait():raise RuntimeError(f"Stage failed: {args[-1]}. Check execution.log")
def pack(status,reason=''):
    checks=list((b/'checkpoints').glob('*.csv'))
    write(base/'STATUS.json',dict(status=status,completed_checkpoints=len(checks),expected=216,reason=reason,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    archive=root/('Falls-RESULTS.zip' if status=='COMPLETE' else 'Falls-PARTIAL.zip')
    files=sorted(f for f in base.rglob('*') if f.is_file() and f!=base/'SHA256SUMS.txt' and f.suffix!='.tmp')
    hashes=base/'SHA256SUMS.txt'
    hashes.write_text(''.join(digest(f)+'  '+f.relative_to(base).as_posix()+'\n' for f in files))
    with zipfile.ZipFile(archive.with_suffix('.tmp'),'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for f in files+[hashes]:z.write(f,f.relative_to(base))
    with zipfile.ZipFile(archive.with_suffix('.tmp')) as z:
        if z.testzip():raise ValueError('Archive integrity failure')
    archive.with_suffix('.tmp').replace(archive)
    print(status,archive,flush=True)
def main():
    if sys.version_info[:2] not in ((3,11),(3,12),(3,13)) or not __debug__:raise RuntimeError('Use standard Python 3.12 without -O')
    os.environ.update(FALLS_DATA=str(root/'data/raw'),FALLS_OUT=str(ref),RESULT_ROOT=str(base),PYTHONUTF8='1',PYTHONUNBUFFERED='1',MPLBACKEND='Agg',OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    files={}
    for name,meta in json.loads(Path('data/sources.json').read_text()).items():
        f=Path('data/raw')/name
        if f.stat().st_size!=meta['bytes'] or digest(f)!=meta['sha256']: raise ValueError(f'Input mismatch {name}')
        files[name]=meta['sha256']
    for f in sorted([*Path('.').glob('*.py'),*Path('src').glob('*.*'),Path('requirements.txt'),Path('tests/compare.py')]):
        files[str(f)]=digest(f)
    signature=base/'INPUTS.json'
    if signature.exists() and json.loads(signature.read_text())!=files:raise ValueError('Use a fresh extraction. Inputs changed.')
    write(signature,files)
    if '--current-env' in sys.argv: py=Path(sys.executable)
    else:
        env=root/'.venv'
        py=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        if not py.exists():venv.create(str(env),with_pip=True)
        run(py,'-m','pip','install','--disable-pip-version-check','--quiet','-r','requirements.txt')
    os.environ['PATH']=str(py.parent)+os.pathsep+os.environ.get('PATH','')
    node=shutil.which('node')
    if not node and '--current-env' not in sys.argv:
        run(py,'-m','pip','install','--quiet','nodejs-wheel==22.20.0')
        node=shutil.which('node')
    snapshot=subprocess.check_output([py,'-c','import sys,platform,psutil,json,importlib.metadata as im; print(json.dumps(dict(python=sys.version,os=platform.system(),arch=platform.machine(),cpus=psutil.cpu_count(),ram_bytes=psutil.virtual_memory().total,packages={p:im.version(p) for p in ["pandas","numpy","scipy","scikit-learn","imbalanced-learn","lightgbm","psutil","matplotlib","openpyxl","joblib","threadpoolctl","sklearn-compat"]},xgboost=__import__("xgboost").__version__)))'])
    cfg=json.loads(snapshot)
    config=base/'environment.json'
    if config.exists():
        prior=json.loads(config.read_text())
        if any(prior[k]!=cfg[k] for k in ['python','packages','xgboost','arch','os']):raise RuntimeError('Start a fresh directory after changing software')
    write(config,cfg)
    if not (base/'baseline.ok').exists():
        run(py,'-u','Falls.py')
    run(py,'tests/compare.py')
    (base/'baseline.ok').write_text('17 tables matched saved reference and 36 chart files present.')
    if node:
        for name in ['age','cost']:
            run(node,'src/'+name+'.js',output=base/(name+'.json'))
        (base/'node-version.txt').write_bytes(subprocess.check_output([node,'--version']))
    run(py,'-u','benchmark.py')
    if not node:raise RuntimeError('Missing Node.js for two supplementary audits. Install Node and resume.')
    run(py,'verify.py')
    pack('COMPLETE')
if __name__=='__main__':
    try:
        if '--pack-partial' in sys.argv: pack('PARTIAL','Manual recovery after interruption')
        else:main()
    except BaseException as e:
        with log.open('a',encoding='utf8') as f:traceback.print_exc(file=f)
        pack('PARTIAL',str(e))
        raise
