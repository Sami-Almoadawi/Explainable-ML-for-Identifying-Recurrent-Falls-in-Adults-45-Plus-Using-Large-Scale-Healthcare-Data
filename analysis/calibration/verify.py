from pathlib import Path
import json,hashlib,os
import pandas as pd,numpy as np
os.chdir(Path(__file__).resolve().parent)
assert __debug__
def get(f,n):
 x=pd.read_csv('results/'+f+'.csv',float_precision='round_trip')
 assert len(x)==n and x.drop_duplicates().shape==x.shape
 return x
d=get('development',108)
t=get('temporal',108)
a=get('thresholds',432)
g=get('subgroups',56)
c=get('contrasts',406)
b=get('reproduction_deltas',216)
l=json.loads(Path('results/policy.json').read_text())
assert hashlib.sha256(Path('results/development.csv').read_bytes()).hexdigest()==l['sha256']
best=d.loc[d.brier.idxmin()]
assert (l['tag'],l['calibration'],l['threshold'])==(best.tag,best.calibration,best.f1_opt)
assert d.groupby('tag').size().eq(3).all() and d.tag.nunique()==36
for r in d.itertuples():
 x=a[(a.tag==r.tag)&(a.calibration==r.calibration)]
 assert len(x)==4
 for u in x.itertuples():assert getattr(r,u.policy)==u.cut
for x in (a,g):
 tn,fp,fn,tp=[x[i] for i in ['tn','fp','fn','tp']]
 for key,test in [('recall',tp/(tp+fn)),('specificity',tn/(tn+fp)),('f1',2*tp/(2*tp+fp+fn)),('precision',tp/(tp+fp)),('alert',(tp+fp)/(tn+fp+fn+tp))]:
  np.testing.assert_allclose(x[key],test,atol=1e-10,equal_nan=True)
assert (a.raw_tp+a.raw_fn==40709).all() and (a.raw_tn+a.raw_fp==248269).all()
for _,v in g.groupby(['rule','dimension']):
 assert v.n.sum()==288978 and v.cases.sum()==40709
assert b.groupby('tag').size().eq(6).all()
assert t.auc.between(.0,1.).all() and t.brier.between(0,1).all()
assert c.p_holm.between(0,1).all() and (c.p_holm>=c.p-1e-14).all()
from scipy.stats import norm
np.testing.assert_allclose(2*norm.sf(abs(c.delta[c.se>0]/c.se[c.se>0])),c.p[c.se>0],atol=1e-10)
for _,v in c.groupby('family'):
 v=v.sort_values('p')
 assert (np.diff(v.p_holm)>=-1e-12).all()
x=pd.read_csv('results/reliability.csv')
y=x.groupby(['tag','calibration'])
assert y.n.sum().eq(288978).all()
np.testing.assert_allclose(y.share.sum(),1)
np.testing.assert_allclose(t.set_index(['tag','calibration']).sort_index().ece10,(abs(x.observed-x.predicted)*x.share).groupby([x.tag,x.calibration]).sum(),atol=1e-10)
print('PASS | 216 fit comparisons, 108 development and 108 temporal score sets, 432 decisions, 56 subgroup rows, 406 contrasts')
print('Max absolute differences vs archived fits')
print(b.drop(columns=['tag','fold']).abs().max())
m=get('matched_platt',6)
assert m.p_holm.between(0,1).all()
np.testing.assert_allclose(m.estimate-m.comparator,m.delta,atol=1e-12)
assert b[['raw_tp','raw_tn','raw_fp','raw_fn']].abs().max().max()==0
assert b[['auc','ap','brier']].abs().max().max()<1e-8
print('PASS | 6 secondary matched contrasts and archived performance tolerances')
