import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
from scipy.special import logit,expit
from scipy.stats import norm
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,roc_auc_score
os.chdir(Path(__file__).resolve().parent)
root=Path('private/benchmark')
out=Path('results')
out.mkdir(exist_ok=True)
tags=[a+'_'+m for a in ['raw','survey','weighted','ROS','RUS','SMOTENC'] for m in ['XGB','LR','CART','RF','GNB','LGBM']]
methods=['original','platt','isotonic']
d=np.load(root/'design.npz')
def load(tag,i):return np.load(root/'checkpoints'/f'{i}_{tag}.npy')
def oof(tag):
    ids=d['ids']
    p=np.zeros(len(ids))
    for i in range(1,6):p[ids==i]=load(tag,i)
    return p
def calibrate(method,x,y,w):
    if method=='original':return lambda s:s
    if method=='isotonic':return IsotonicRegression(out_of_bounds='clip').fit(x,y,sample_weight=w).predict
    def l(v):return logit(np.clip(v,1e-7,1-1e-7))
    m=LogisticRegression(C=np.inf,tol=1e-10,max_iter=500).fit(l(x)[:,None],y,sample_weight=w/w.mean())
    return lambda s:expit(m.intercept_[0]+m.coef_[0,0]*l(s))
def stats(y,p,w):
    ws=w.sum()
    err=np.bincount(np.minimum((10*p).astype(int),9),weights=w*(p-y),minlength=10)
    pc=np.clip(p,1e-15,1-1e-15)
    return dict(auc=roc_auc_score(y,p,sample_weight=w),ap=average_precision_score(y,p,sample_weight=w),brier=np.average((y-p)**2,weights=w),ece10=abs(err).sum()/ws,mean_score=np.average(p,weights=w),logloss=-np.average(y*np.log(pc)+(1-y)*np.log1p(-pc),weights=w))
def div(a,b):return a/b if b else np.nan
def assess(y,p,w,t):
    h=p>=t
    raw=np.bincount(2*y+h,minlength=4)
    a,b,c,e=np.bincount(2*y+h,weights=w,minlength=4)
    return dict(cut=t,tn=a,fp=b,fn=c,tp=e,raw_tn=raw[0],raw_fp=raw[1],raw_fn=raw[2],raw_tp=raw[3],recall=e/(e+c),specificity=a/(a+b),precision=div(e,e+b),npv=div(a,a+c),f1=2*e/(2*e+b+c),f2=5*e/(5*e+4*c+b),mcc=div(a*e-b*c,np.sqrt((a+b)*(a+c)*(e+b)*(e+c))),alert=(e+b)/w.sum())
def save(name,rows):
    f=pd.DataFrame(rows)
    f.to_csv(out/(name+'.csv'),index=False)
    return f
