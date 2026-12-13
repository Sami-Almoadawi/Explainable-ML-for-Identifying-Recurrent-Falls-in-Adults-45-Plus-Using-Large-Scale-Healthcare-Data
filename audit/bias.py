"""Audit the Phase 1 operating rule from its out-of-sample scores. No respondent output."""
from pathlib import Path
import numpy as np,pandas as pd,sys,zipfile,os,json
from scipy.special import expit,logit
from scipy.stats import norm
from sklearn.metrics import roc_auc_score
cal,feat,raw,dest=map(Path,sys.argv[1:5])
dest.mkdir(exist_ok=True,parents=True)
t=pd.read_pickle(feat/'private/2023.pkl')
d=np.load(cal/'private/benchmark/design.npz')
assert np.array_equal(d['idx'],t.index) and np.array_equal(d['z'],t.Y)
y=d['z'];w=d['q']/d['q'].mean()
n=d['nstr'];idx=d['iv'][d['idx']]
def se(x):
 a=np.bincount(idx,weights=x,minlength=len(n));b=np.bincount(idx,weights=x*x,minlength=len(n))
 return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def est(x,u):
 a=np.average(x,weights=u)
 return a,u*(x-a)/u.sum()
with zipfile.ZipFile(raw/'LLCP2023ASC.zip') as z,z.open(z.namelist()[0]) as f:
 race=np.fromiter((int(row[1470:1472]) for row in f),int)
assert np.bincount(race)[1:].tolist()==[321255,33461,12244,6930,43382,16051]
race=race[t.index]
imp=t.iloc[:,:17].isna().any(axis=1).to_numpy()
com=t[['Stroke','Arthritis','Depression','Diabetes']].sum(axis=1,skipna=False).to_numpy()
grp={'Recorded or imputed ethnicity':dict(zip(['White NH','Black NH','Asian NH','AI/AN NH','Hispanic','Other NH'],[race==i for i in range(1,7)])),'Clinical burden':{'0 conditions':com==0,'1 condition':com==1,'2+ conditions':com>=2,'Incomplete history':np.isnan(com)},'Feature availability':{'Complete':~imp,'Missing input':imp},'Mobility':{'No difficulty':t.Walking.values==0,'Difficulty':t.Walking.values==1,'Unreported':t.Walking.isna().values},'Recorded sex':{'Male':d['sex']==0,'Female':d['sex']==1}}
config=json.loads((cal/'results/platt_check.json').read_text())
cut=json.loads((cal/'results/policy.json').read_text())['threshold']
p0=np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy')
p=expit(config['intercept']+config['slope']*logit(np.clip(p0,1e-7,1-1e-7)))
assert ((p>=cut)&(y==1)).sum()==21656
rows=[];tests=[]
for method,prob,c in [('Uncalibrated',p0,.2),('Platt at fixed cutoff',p,.2),('Selected',p,cut)]:
 h=(prob>=c).astype(int)
 for typ,groups in grp.items():
  assert np.all(np.sum(list(groups.values()),axis=0)==1)
  ref={}
  for label,m in groups.items():
   u=w*m
   r=dict(method=method,dimension=typ,group=label,n=m.sum(),cases=y[m].sum(),share=u.sum()/w.sum(),missing=np.average(imp,weights=u),auc=roc_auc_score(y[m],prob[m],sample_weight=w[m]))
   for key,x,v in [('prevalence',y,u),('gap',prob-y,u),('sensitivity',h,y*u),('specificity',1-h,(1-y)*u),('precision',y,h*u),('flagged',h,u),('brier',(prob-y)**2,u)]:
    val,ic=est(x,v);s=se(ic)
    r.update({key:val,key+'_lo':val-1.96*s,key+'_hi':val+1.96*s})
    if label==next(iter(groups)):ref[key]=(val,ic)
    elif method=='Selected' and key in ('sensitivity','specificity','gap'):
     diff=val-ref[key][0];sd=se(ic-ref[key][1])
     tests.append(dict(group=label,reference=next(iter(groups)),metric=key,delta=diff,lo=diff-1.96*sd,hi=diff+1.96*sd,p=2*norm.sf(abs(diff)/sd)))
   rows.append(r)
x=pd.DataFrame(rows)
a=pd.DataFrame(tests).sort_values('p')
a['holm']=np.minimum(1,np.maximum.accumulate(a.p.values*np.arange(len(a),0,-1)))
x.to_csv(dest/'bias.csv',index=False);a.to_csv(dest/'bias_contrasts.csv',index=False)
print(x.query("method=='Selected'")[['group','n','cases','missing','prevalence','gap','sensitivity','specificity','precision']].round(4).to_string(index=False))
