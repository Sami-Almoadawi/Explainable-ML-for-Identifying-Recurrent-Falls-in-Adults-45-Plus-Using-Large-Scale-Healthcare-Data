from pathlib import Path
import os,zipfile,numpy as np,pandas as pd
os.chdir(Path(__file__).resolve().parent)
Path('private').mkdir(exist_ok=True)
os.environ['FALLS_OUT']=str(Path('private/audit').resolve())
os.environ.setdefault('FALLS_DATA',str(Path('private/data').resolve()))
Path(os.environ['FALLS_DATA']).mkdir(parents=True,exist_ok=True)
file=Path('source/Falls.py').resolve()
ctx=dict(__file__=str(file),__name__='cohort')
exec(file.read_text().split('# %% 03 | Frozen specifications')[0],ctx)
data=[]
for year,key in [(2020,'dev'),(2023,'tem')]:
 d=ctx[key]
 a=d[ctx['features']+['Weight','Y']].copy()
 pos=[115,116,118,122,125,167,168] if year==2020 else [138,139,141,145,147,186,187]
 names=['HeartAttack','Coronary','Asthma','COPD','Kidney','Marital','Education']
 with zipfile.ZipFile(Path(os.environ['FALLS_DATA'])/f'LLCP{year}ASC.zip') as z,z.open(z.namelist()[0]) as f:
  x=np.fromiter((float(row[j-1:j].strip() or b'nan') for row in f for j in pos),float).reshape(-1,7)
 assert len(x)==len(ctx['raw'][year])
 for j,k in enumerate(names):
  val=pd.Series(x[:,j],index=ctx['raw'][year].index)
  if j<5:
   assert (val.isin([1,2,7,9])|val.isna()).all()
   a[k]=val.map({1:1,2:0})
  elif j==5:
   a['Partnered']=val.map({1:1,6:1,2:0,3:0,4:0,5:0})
  else:a[k]=val.where(val.between(1,6))
 assert a.Y.sum()==(36102 if year==2020 else 40709)
 a.to_pickle(f'private/{year}.pkl')
 for col in a:
  data.append(dict(year=year,feature=col,n=len(a),missing=int(a[col].isna().sum())))
 if year==2023:
  _,iv,n=np.unique(ctx['raw'][year].Stratum.to_numpy(),return_inverse=True,return_counts=True)
  np.savez('private/strata.npz',iv=iv.ravel()[a.index],n=n)
pd.DataFrame(data).to_csv('results/missing.csv',index=False)
