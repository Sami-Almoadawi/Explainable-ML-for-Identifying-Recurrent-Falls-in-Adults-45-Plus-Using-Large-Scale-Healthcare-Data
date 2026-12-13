from pathlib import Path
import pandas as pd,numpy as np,os
os.chdir(Path(__file__).resolve().parent)
assert __debug__
def get(name):return pd.read_csv('results/'+name+'.csv')
p=get('pca')
for k,v in p.groupby('fold'):
 assert np.isclose(v.variance.sum(),1) and len(v)==24
 assert v.loc[v.keep,'variance'].sum()>=.9 and v.loc[v.keep,'cumulative'].iloc[-2]<.9
r=get('coefficients').iloc[:,1:].to_numpy()
np.testing.assert_allclose(r.T@r,np.eye(24),atol=1e-10)
np.testing.assert_allclose(r@np.diag(p[p.fold==0].variance*24)@r.T,get('correlations').iloc[:,1:],atol=1e-9)
for key,n in [('comparisons',36),('ablation',14),('single_additions',4),('additive_interactions',6)]:
 a=get(key).sort_values('p')
 assert len(a)==n
 np.testing.assert_allclose(a.holm,np.minimum(1,np.maximum.accumulate(a.p.to_numpy()*np.arange(n,0,-1))),atol=1e-12)
j=get('joint_prevalence')
np.testing.assert_allclose(j.iloc[:,5]-j.iloc[:,4]-j.iloc[:,3]+j.iloc[:,2],j.additive_gap)
assert len(get('importance'))==17+24+33
for year,n in [(2020,260037),(2023,288978)]:
 x=get('profiles').query("group=='age_sex' and year==@year")
 assert x.n.sum()==n
 assert x.cases.sum()==(36102 if year==2020 else 40709)
m=get('models')
assert len(m)==10
for alg in ['LR','XGB']:
 old=pd.read_csv('source/temporal.csv').query('tag=="weighted_'+alg+'" and calibration=="platt"').iloc[0]
 row=m.query('tag=="'+alg+'_Base"').iloc[0]
 for k in ['auc','ap','brier']:assert abs(row[k]-old[k])<1e-7
print('PASS | cohorts, 10 model summaries, both references, PCA, joint rates, 60 adjusted contrasts and 74 importance rows')
