"""Run from the project root after run.py full. Only aggregates are exported."""
from pathlib import Path
import sys,json
out=Path(__file__).resolve().parent
out.mkdir(exist_ok=True)
cal=Path('analysis/calibration/rerun').resolve()
feat=Path('analysis/features/rerun').resolve()
sys.path.insert(0,str(feat))
from shared import *
from sklearn.model_selection import train_test_split
ds=np.load(cal/'private/benchmark/design.npz')
assert np.array_equal(ds['y'],y) and np.array_equal(ds['z'],z)
def write(name,rows): pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
def fit(a,b):
 A,B=impute(D.iloc[a],b)
 M=model(42).fit(A[base].to_numpy(float),y[a],sample_weight=len(a)/(2*np.bincount(y[a])[y[a]]))
 return [M.predict_proba(i[base].to_numpy(float))[:,1] for i in [A,B]]
ids=ds['ids']
print(base,np.unique(ids),len(ids))
if 'learn' in sys.argv:
 rows=[]
 for i in np.unique(ids):
  tr=np.random.default_rng(42+int(i)).permutation(np.flatnonzero(ids!=i))
  v=np.flatnonzero(ids==i)
  for f in [.1,.25,.5,.75,1]:
   a=tr[:int(f*len(tr))]
   r,s=fit(a,D.iloc[v])
   rows.append(dict(fold=i,fraction=f,n=len(a),train=roc_auc_score(y[a],r,sample_weight=w[a]),held=roc_auc_score(y[v],s,sample_weight=w[v])))
   print(rows[-1])
 write('learning',rows)
if 'sets' in sys.argv:
 a,b=train_test_split(np.arange(len(y)),test_size=.30,random_state=941)
 c,h=np.array_split(b,2)
 _,s=fit(a,pd.concat([D.iloc[c],D.iloc[h],T]))
 u,v,t=np.split(s,[len(c),len(b)])
 nc=np.where(y[c],1-u,u)
 def qt(x):return np.sort(x)[int(np.ceil(.9*(len(x)+1)))-1]
 rows=[]
 for method,(l,r) in [('pooled',(qt(nc),)*2),('conditional',tuple(qt(nc[y[c]==k]) for k in (0,1)))]:
  for year,p,g in [(2020,v,y[h]),(2023,t,z)]:
   neg=p<=l;pos=1-p<=r;hit=np.where(g,pos,neg)
   rows.append(dict(method=method,year=year,train=len(a),cal=len(c),n=len(g),q0=l,q1=r,coverage=hit.mean(),negative=hit[g==0].mean(),positive=hit[g==1].mean(),both=(neg&pos).mean(),single=(neg^pos).mean(),empty=(~neg&~pos).mean(),size=(neg.astype(int)+pos).mean()))
 write('sets',rows)
if 'explain' in sys.argv or 'scores' in sys.argv:
 X,V=impute(D,T)
 m=model(42);m.load_model(feat/'private/XGB_Base.ubj')
 s=m.predict_proba(V[base].to_numpy(float))[:,1]
 assert np.allclose(s,np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy'))
 co=json.loads((cal/'results/platt_check.json').read_text())
 p=expit(co['intercept']+co['slope']*logit(np.clip(s.astype(float),1e-7,1-1e-7)))
 t=json.loads((cal/'results/policy.json').read_text())['threshold']
if 'explain' in sys.argv:
 ii=np.random.default_rng(593).choice(len(z),5000,replace=False)
 dm=xgb.DMatrix(V[base].iloc[ii].to_numpy(float),nthread=3)
 bo=m.get_booster()
 phi=bo.predict(dm,pred_contribs=True).astype(float)
 H=bo.predict(dm,pred_interactions=True).astype(float)
 assert np.allclose(phi.sum(1),bo.predict(dm,output_margin=True),atol=1e-4)
 assert np.allclose(H.sum(2),phi,atol=1e-5) and np.allclose(H,H.transpose(0,2,1),atol=1e-5)
 H*=co['slope'];phi*=co['slope']
 pairs=[];dep=[]
 for j,k in enumerate(base):
  for l in range(j):
   pairs.append(dict(first=base[l],second=k,strength=np.average(abs(H[:,l,j]+H[:,j,l]),weights=q[ii])))
  x=V[k].to_numpy()[ii]
  cut={'Age':[54,64,74],'BMI':[24.999,29.999,34.999],'Mental':[0,6,13],'Physical':[0,6,13]}.get(k)
  bins=np.digitize(x,cut,right=True) if cut else x
  for b in np.unique(bins):
   a=bins==b
   dep.append(dict(feature=k,group=b,n=a.sum(),value=np.average(phi[a,j],weights=q[ii][a]),lo=np.percentile(phi[a,j],10),hi=np.percentile(phi[a,j],90)))
 write('pairs',sorted(pairs,key=lambda r:-r['strength']))
 write('dependence',dep)
if 'scores' in sys.argv:
 risk=[]; reg=[]
 for path in [None]+sorted((cal/'private/benchmark/checkpoints').glob('0_*.npy')):
  name=path.stem[2:] if path else 'Selected'
  prob=np.load(path).astype(float) if path else p
  cut=.20 if path else t
  x=logit(np.clip(prob,1e-6,1-1e-6))
  A=np.stack([np.ones(len(z)),x],axis=1)
  def solve(offset):
   B=A[:,:1] if offset else A
   beta=np.zeros(B.shape[1])
   for _ in range(60):
    mu=expit(B@beta+(x if offset else 0))
    step=np.linalg.solve((B.T*(q*mu*(1-mu)))@B,B.T@(q*(z-mu)))
    beta+=step
    if max(abs(step))<1e-8:return beta
   raise ArithmeticError(name)
  a,b=solve(False)
  reg.append(dict(model=name,intercept=a,slope=b,offset=solve(True)[0]))
  d=prob>=cut
  order=np.argsort(-abs(prob-cut),kind='stable')
  def cum(x):return np.cumsum((q*x)[order])
  mass=cum(1);err=cum(d!=z);pos=cum(z);tp=cum(z*d);dist=abs(prob-cut)[order]
  for f in np.arange(5,101)/100:
   i=np.searchsorted(mass,mass[-1]*f)
   i=np.searchsorted(-dist,-dist[i],side='right')-1
   risk.append(dict(model=name,target=f,coverage=mass[i]/mass[-1],error=err[i]/mass[i],cases=pos[i]/pos[-1],detected=tp[i]/pos[-1],distance=dist[i]))
 write('risk',risk);write('calibration',reg)
