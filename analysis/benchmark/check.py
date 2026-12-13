from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
import os,sys,subprocess
os.chdir(Path(__file__).resolve().parent)
if not __debug__: raise RuntimeError('Remove -O')
r=Path('results')
for l in (r/'SHA256SUMS.txt').read_text().splitlines():
 h,n=l.split(maxsplit=1)
 assert hashlib.sha256((r/n).read_bytes()).hexdigest()==h
for n,h in json.loads((r/'INPUTS.json').read_text()).items():
 f=Path('code')/n
 if not f.exists(): f=Path('code/data/raw')/n
 if not f.exists():
  assert json.loads(Path('code/data/sources.json').read_text())[n]['sha256']==h
  print('Manifest only',n)
  continue
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h,n
print('Hashes OK')
b=r/'benchmark'
d=pd.read_csv(b/'metrics.csv')
keys=['fold','arm','model','cut']
def match(x,y):
 pd.testing.assert_frame_equal(x.set_index(keys).sort_index().sort_index(axis=1),y.set_index(keys).sort_index().sort_index(axis=1),check_dtype=False,atol=1e-9,rtol=1e-10)
match(d,pd.concat([pd.read_csv(p) for p in (b/'checkpoints').glob('*.csv')]))
assert len(d)==864 and not d.duplicated(keys).any() and d.groupby(keys[:-1]).size().eq(4).all()
assert (d.raw_TP+d.raw_FN==d.events_eval).all() and (d.raw_TN+d.raw_FP+d.events_eval==d.n_eval).all()
a,c,e,f=d.TN,d.FP,d.FN,d.TP
n=a+c+e+f
rec=f/(f+e);sp=a/(a+c)
for k,v in dict(accuracy=(a+f)/n,recall=rec,specificity=sp,precision=f/(f+c),F1=2*f/(2*f+c+e),F2=5*f/(5*f+4*e+c),MCC=(f*a-c*e)/np.sqrt((f+c)*(f+e)*(a+c)*(a+e)),NPV=a/(a+e),balanced=(rec+sp)/2,GMean=np.sqrt(rec*sp),FNR=1-rec,FPR=1-sp,kappa=2*(a*f-c*e)/((a+c)*(c+f)+(a+e)*(e+f)),prevalence=(e+f)/n,n_eval=n).items():
 np.testing.assert_allclose(d[k],v,atol=1e-9,equal_nan=True,err_msg=k)
t=d.query('fold==0 and cut==0.2')
match(t,pd.read_csv(b/'temporal.csv'))
v=pd.read_csv(b/'cv_summary.csv',header=[0,1],index_col=[0,1])
g=d.query('fold>0 and cut==0.2').groupby(['arm','model'])
pd.testing.assert_frame_equal(v,g[list(v.columns.get_level_values(0).unique())].agg(['mean','std']),atol=1e-9)
bad=d.MCC.isna()
assert (bad==d.NPV.isna()).all() and (bad==(d.raw_TN+d.raw_FN==0)).all()
print('all checks passed',bad.sum(),d[bad].groupby(['fold','cut']).size())
print(t[t.MCC.isna()][['arm','model']])
for k in ['auc','ap','brier','F1','MCC','ECE10']:
 print(k, t.loc[(t[k].idxmin() if k in ['brier','ECE10'] else t[k].idxmax()),['arm','model',k]].tolist())
print(v['ap','mean'].nlargest(4))
print(t[t.model=='XGB'][['arm','auc','ap','brier','recall','precision','specificity','F1','MCC']].round(4).to_string(index=False))
subprocess.run([sys.executable,'code/tests/compare.py'],env=dict(os.environ,FALLS_OUT=str(r.resolve()/'baseline')),check=True)
assert len(list((b/'checkpoints').glob('*.csv')))==216
assert len((r/'SHA256SUMS.txt').read_text().splitlines())==522
assert len(t)==36 and len(v)==36 and bad.sum()==125
assert set(d.cut)=={.1,.2,.3,.5}
assert json.loads((r/'STATUS.json').read_text())['status']=='COMPLETE'
print('PASS | archived results and code checked. No models trained.')
