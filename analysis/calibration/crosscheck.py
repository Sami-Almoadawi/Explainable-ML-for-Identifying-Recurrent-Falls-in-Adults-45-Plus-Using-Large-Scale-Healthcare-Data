"""Independent numerical check of the selected Platt mapping and cutoffs."""
from common import *
from scipy.optimize import root as solve
from sklearn.metrics import precision_recall_curve,roc_curve
lock=json.loads((out/'policy.json').read_text())
assert lock['calibration']=='platt'
tag=lock['tag']
x=oof(tag);y,w,ids=d['y'],d['w'],d['ids']
def mle(x,y,w):
    l=logit(np.clip(x,1e-7,1-1e-7))
    def score(beta):
        e=(expit(beta[0]+beta[1]*l)-y)*w
        return np.array([e.sum(),e@l])/w.sum()
    b=solve(score,[0,1])
    assert b.success and np.max(np.abs(score(b.x)))<1e-8
    return b.x
p=np.zeros(len(x))
for i in range(1,6):
    m=ids!=i
    p[~m]=calibrate('platt',x[m],y[m],w[m])(x[~m])
r=pd.read_csv(out/'development.csv').query('tag==@tag and calibration=="platt"').iloc[0]
prec,rec,t=precision_recall_curve(y,p,sample_weight=w)
f=2*prec[:-1]*rec[:-1]/np.maximum(1e-15,prec[:-1]+rec[:-1])
fp,tp,u=roc_curve(y,p,sample_weight=w,drop_intermediate=False)
np.testing.assert_allclose([f.max(),t[np.argmax(f)],u[np.argmax(tp-fp)],u[np.argmax(tp>=.8)]],[r.development_f1,r.f1_opt,r.youden,r.sens80],atol=1e-8)
a,b=mle(x,y,w)
s=load(tag,0)
alt=expit(a+b*logit(np.clip(s,1e-7,1-1e-7)))
orig=calibrate('platt',x,y,w)(s)
assert np.max(abs(alt-orig))<1e-6 and b>0
assert np.array_equal(alt>=r.f1_opt,orig>=r.f1_opt)
print('Independent checks passed')
print(a,b,np.max(abs(alt-orig)))
(out/'platt_check.json').write_text(json.dumps(dict(model=tag,intercept=a,slope=b,raw_equivalent_cut=expit((logit(r.f1_opt)-a)/b),max_difference=float(np.max(abs(alt-orig))),thresholds_verified=True),indent=2))
