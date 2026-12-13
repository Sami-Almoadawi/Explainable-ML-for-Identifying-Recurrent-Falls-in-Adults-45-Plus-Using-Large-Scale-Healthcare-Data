"""Secondary sensitivity analysis with the calibration method held constant."""
from common import *
z,q=d['z'],d['q']
q=q/q.mean()
iv=d['iv'][d['idx']]; n=d['nstr']
D=pd.read_csv(out/'development.csv',float_precision='round_trip')
def se(x):
    a=np.bincount(iv,weights=x,minlength=len(n))
    b=np.bincount(iv,weights=x*x,minlength=len(n))
    return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def ratio(a,b):
    v=a.sum()/b.sum()
    return v,(a-b*v)/b.sum()
def scores(tag):
    p=calibrate('platt',oof(tag),d['y'],d['w'])(load(tag,0))
    cut=D[(D.tag==tag)&(D.calibration=='platt')].iloc[0].f1_opt
    h=p>=cut
    return dict(brier=ratio(q*(p-z)**2,q),f1=ratio(q*2*z*h,q*(z+h)),recall=ratio(q*z*h,q*z))
selected=scores('weighted_XGB')
rows=[]
for tag in ['raw_XGB','survey_LR']:
    for k,(v,x) in scores(tag).items():
        val,vec=selected[k]
        df=val-v
        sd=se(vec-x)
        rows.append(dict(candidate='weighted_XGB/platt',reference=tag+'/platt',metric=k,estimate=val,comparator=v,delta=df,lo=df-1.96*sd,hi=df+1.96*sd,p=2*norm.sf(abs(df)/sd)))
f=pd.DataFrame(rows).sort_values('p')
f['p_holm']=np.minimum(1,np.maximum.accumulate(f.p.to_numpy()*np.arange(6,0,-1)))
f.to_csv(out/'matched_platt.csv',index=False)
print(f.round(7).to_string(index=False))
