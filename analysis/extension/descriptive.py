"""Recompute weighted survey summaries after the full run, using only trusted local intermediates."""
import pandas as pd,numpy as np,json,zipfile,os
from pathlib import Path
from scipy.special import expit,logit

pr=Path(__file__).resolve().parents[2]
orig=pr/'analysis/benchmark/code/data/raw'
out=Path(__file__).resolve().parent
cfg=json.load(open(out/'linux-selected.json'))
F=cfg['features']
dct={}; desc=[];data=[]
for yr in [2020,2023]:
 d=pd.read_pickle(pr/'analysis/features/rerun/private/%s.pkl'%yr)
 data.append(d)
 zp=orig/f'LLCP{yr}ASC.zip'
 with zipfile.ZipFile(zp) as z:
  mem=z.infolist()[0];print(yr,zp.stat().st_size,mem.file_size)
  with z.open(mem) as fp:
   j={2020:225,2023:220}[yr];a={2020:1982,2023:2067}[yr]
   vals=np.array([(r[j:j+2],r[a:a+2],r[1470:1472],r[:2])for r in fp])
 raw=pd.DataFrame(vals.astype(str)).apply(pd.to_numeric,errors='coerce')
 ix=raw[0].between(1,76)|raw[0].eq(88)
 keep=ix&raw[1].ge(45)
 assert np.array_equal(d.index,raw.index[keep])
 assert np.array_equal(d.Y,raw.loc[keep,0].between(2,76))
 assert raw[2].isin(range(1,7)).all()
 print('flow',len(raw),raw[0].isna().sum(),sum(raw[0]==77),sum(raw[0]==99),ix.sum(),sum(ix&~keep),len(d),d.Y.sum(),sum(~d.Y.astype(bool)),raw[0].isna().mean(),1-ix.mean(),raw.loc[keep,3].isin([21,42]).sum())
 for k in F:
  v=d[k];valid=v.notna();row=[yr,k,(~valid).sum(),(~valid).mean(),v.min(),v.max()]
  for g in (valid,valid&d.Y.eq(0),valid&d.Y.eq(1),valid&~raw.loc[keep,3].isin([21,42])):
   m=np.average(v[g],weights=d.Weight[g]);sd=np.sqrt(np.average((v[g]-m)**2,weights=d.Weight[g]));row.extend([m,sd])
  desc.append(row)
 print('bytes',d[F].to_numpy(float).nbytes,'any',d[F].isna().any(axis=1).mean())
b=pd.read_excel(orig/'BDSinfo.xlsx');br=b.drop_duplicates('Subject').query('Age>=45')
print('Brazil',b.shape,(orig/'BDSinfo.xlsx').stat().st_size,b.Subject.nunique(),len(br),sum(br.Falls12m>=2))
D,T=data
ds=pd.DataFrame(desc,columns='yr name miss pct min max mu sd m0 s0 m1 s1 mx sx'.split())
ds.to_csv(out/'stats.csv',index=False)
l,r=[ds.query('yr==@g').set_index('name') for g in (2020,2023)]
u=(r.mu-l.mu)/np.sqrt((l.sd**2+r.sd**2)/2)
us=(r.mu-l.mx)/np.sqrt((l.sx**2+r.sd**2)/2)
print(pd.concat([u,us,l['min'],l['max'],r['min'],r['max']],axis=1))
X=D[F+['Y']].fillna(cfg['fill']).to_numpy(float)
W=D.Weight.to_numpy(float);X-=np.average(X,axis=0,weights=W);C=(X.T*W)@X;C/=np.sqrt(np.outer(C.diagonal(),C.diagonal()))
np.savetxt(out/'cor.csv',C,delimiter=',');print('max',[(F[i],F[j],C[i,j]) for i,j in zip(*np.where(np.tril(abs(C[:17,:17]),-1)>.35))])
s=np.load(pr/'analysis/calibration/rerun/private/benchmark/checkpoints/0_weighted_XGB.npy').astype(float)
p=expit(cfg['intercept']+cfg['slope']*logit(np.clip(s,1e-7,1-1e-7)))
y=T.Y.to_numpy();w=T.Weight.to_numpy()
rows=[]
for n,v,t in [('Original',s,.2),('Platt fixed',p,.2),('Platt F1',p,cfg['threshold'])]:
 h=v>=t
 rows.append([n,t,sum(h),sum(h*y),sum(h*(1-y)),np.average(h,weights=w),np.average(h[y==1],weights=w[y==1]),np.average(~h[y==0],weights=w[y==0]),np.average(y[h],weights=w[h]),np.average((y-v)**2,weights=w)])
pd.DataFrame(rows,columns='method cut flags tp fp flagged sensitivity specificity precision brier'.split()).to_csv(out/'policies.csv',index=False)
print(rows)
print('times',pd.read_csv(pr/'analysis/benchmark/results/benchmark/temporal.csv').seconds.agg(['min','max','sum']))
