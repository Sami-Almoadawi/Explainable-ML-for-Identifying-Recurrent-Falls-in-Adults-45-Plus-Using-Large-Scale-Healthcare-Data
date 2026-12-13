from common import *
lock=json.loads((out/'policy.json').read_text())
assert lock['sha256']==hashlib.sha256((out/'development.csv').read_bytes()).hexdigest()
dev=pd.read_csv(out/'development.csv',float_precision='round_trip')
y,w,z,q=d['y'],d['w'],d['z'],d['q']
q=q/q.mean()
n=d['nstr']
iv=d['iv'][d['idx']]
def se(x):
    a=np.bincount(iv,weights=x,minlength=len(n))
    b=np.bincount(iv,weights=x*x,minlength=len(n))
    return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def ratio(num,den):
    r=num.sum()/den.sum()
    return r,(num-den*r)/den.sum()
def auc(p,u):
    ids=np.unique(p,return_inverse=True)[1].ravel()
    a=np.bincount(ids,weights=u*z); b=np.bincount(ids,weights=u*(1-z))
    lo=(b.cumsum()-.5*b)/b.sum()
    hi=(a.sum()-a.cumsum()+.5*a)/a.sum()
    r=(a*lo).sum()/a.sum()
    return r,u*(z*(lo[ids]-r)/a.sum()+(1-z)*(hi[ids]-r)/b.sum())
def brier(p,u):return ratio(u*(p-z)**2,u)
def f1(p,t):
    h=(p>=t).astype(float)
    return ratio(2*q*z*h,q*(z+h))
def contrast(family,metric,name,ref,a,b):
    diff=a[0]-b[0]; s=se(a[1]-b[1])
    tests.append(dict(family=family,metric=metric,candidate=name,reference=ref,delta=diff,se=s,lo=diff-1.96*s,hi=diff+1.96*s,p=2*norm.sf(abs(diff)/s) if s else 1.))
def holm(g):
    p=g.p.to_numpy()
    i=np.argsort(p)
    return np.minimum(1,np.maximum.accumulate(p[i]*(len(p)-np.arange(len(p))))[np.argsort(i)])
tests=[]; scores=[]; policies=[]; curves=[]; checks=[]; subs=[]
ref=pd.read_csv('source/reference.csv').query('cut==0.2')
r0=load('raw_XGB',0)
ra=auc(r0,q); rb=brier(r0,q)
def audit_groups(key,p,t):
    age=d['age']; sex=d['sex']
    ages=dict(zip(['45-54','55-64','65-74','75+'],[np.digitize(age,[55,65,75])==i for i in range(4)]))
    sexes={'Male':sex==0,'Female':sex==1}
    both={k+' '+l:a&b for k,a in sexes.items() for l,b in ages.items()}
    for typ,groups in [('sex',sexes),('age',ages),('intersection',both)]:
        first=None
        for name,mask in groups.items():
            u=mask*q; h=(p>=t).astype(float)
            inf=dict(recall=ratio(u*h*z,u*z),specificity=ratio(u*(1-h)*(1-z),u*(1-z)),precision=ratio(u*h*z,u*h),alert=ratio(u*h,u),brier=brier(p,u),auc=auc(p,u))
            row=dict(rule=key,dimension=typ,group=name,n=mask.sum(),cases=z[mask].sum(),prevalence=np.average(z,weights=u),mean_score=np.average(p,weights=u),**assess(z[mask],p[mask],q[mask],t))
            for k,(v,x) in inf.items():
                e=1.96*se(x)
                row.update({k:v,k+'_lo':v-e,k+'_hi':v+e})
                if first is not None and key=='selected':
                    contrast('subgroups',k,name,first,inf[k],original[k])
            if first is None:first=name;original=inf
            subs.append(row)
for tag in tags:
    x=oof(tag); raw=load(tag,0)
    arm,mod=tag.split('_')
    fixed=ref[(ref.arm==arm)&(ref.model==mod)].set_index('fold')
    for fold in range(6):
        if fold:
            mask=d['ids']==fold
            a,b,c=y[mask],x[mask],w[mask]
        else:a,b,c=z,raw,q
        met=stats(a,b,c)
        count=assess(a,b,c,.2)
        checks.append(dict(tag=tag,fold=fold,**{k:met[k]-fixed.loc[fold,k] for k in ['auc','ap','brier']},**{k:count[k]-fixed.loc[fold,k.upper().replace('RAW','raw')] for k in ['raw_tn','raw_fp','raw_fn','raw_tp']}))
    baseline=brier(raw,q)
    if tag!='raw_XGB':
        contrast('discrimination','auc',tag,'raw_XGB',auc(raw,q),ra)
        contrast('original_loss','brier',tag,'raw_XGB',baseline,rb)
    for r in dev.loc[dev.tag==tag].itertuples():
        method=r.calibration
        key=dict(tag=tag,calibration=method)
        p=calibrate(method,x,y,w)(raw)
        assert np.isfinite(p).all() and p.min()>=0 and p.max()<=1
        metrics=stats(z,p,q)
        for k,(est,infl) in dict(auc=auc(p,q),brier=brier(p,q)).items():
            assert abs(metrics[k]-est)<1e-9
            margin=1.96*se(infl)
            metrics[k+'_lo']=est-margin;metrics[k+'_hi']=est+margin
        scores.append(dict(**key,**metrics))
        nm=tag+'/'+method
        if method!='original':contrast('calibration','brier',nm,tag+'/original',brier(p,q),baseline)
        contrast('cutoff','f1',nm+'/opt',nm+'/0.20',f1(p,r.f1_opt),f1(p,.2))
        for policy in ['fixed','f1_opt','youden','sens80']:
            t=getattr(r,policy)
            policies.append(dict(**key,policy=policy,**assess(z,p,q,t)))
        bins=np.minimum((p*10).astype(int),9)
        for i in np.unique(bins):
            m=bins==i
            curves.append(dict(**key,bin=i,n=m.sum(),share=q[m].sum()/q.sum(),observed=np.average(z[m],weights=q[m]),predicted=np.average(p[m],weights=q[m])))
        if tag==lock['tag'] and method==lock['calibration']:audit_groups('selected',p,r.f1_opt)
        if method=='original' and tag in ['raw_XGB','survey_LR','weighted_XGB']:audit_groups(tag,p,.2)
    print(tag,flush=True)
save('temporal',scores);save('thresholds',policies);save('reliability',curves)
save('reproduction_deltas',checks);save('subgroups',subs)
# Compare the locked development choice with fixed reference pipelines.
def pred(tag,method):return calibrate(method,oof(tag),y,w)(load(tag,0))
chosen=pred(lock['tag'],lock['calibration'])
def rule(p,t):
    h=(p>=t).astype(float)
    return {'auc':auc(p,q),'brier':brier(p,q),'f1':f1(p,t),'recall':ratio(q*z*h,q*z),'specificity':ratio(q*(1-z)*(1-h),q*(1-z)),'precision':ratio(q*z*h,q*h)}
sel=rule(chosen,lock['threshold'])
for tag in ['raw_XGB','survey_LR','survey_XGB']:
    orig=rule(load(tag,0),.2)
    for k in sel:contrast('policy',k,'selected',tag+'/0.20',sel[k],orig[k])
# Separate the effect of calibration from changing the cutoff.
for method in ['platt','isotonic']:
    for tag in tags:
        prior=load(tag,0)
        after=pred(tag,method)
        contrast('calibration_F1','f1',tag+'/'+method,tag+'/original',f1(after,.2),f1(prior,.2))

df=pd.DataFrame(tests)
for family,rows in df.groupby('family'):df.loc[rows.index,'p_holm']=holm(rows)
save('contrasts',df)
assert len(df)==35+35+72+108+66+18+72
