from infer import *
ids=np.load('private/folds.npy')
def platt(x,y,w,p):
 l=lambda x:logit(np.clip(x,1e-7,1-1e-7))[:,None]
 m=LogisticRegression(C=np.inf,tol=1e-10,max_iter=500).fit(l(x),y,sample_weight=w/w.mean())
 return m.predict_proba(l(p))[:,1]
def perf(y,p,w,t):
 h=p>=t
 tn,fp,fn,tp=np.bincount(2*y+h,weights=w)
 return dict(auc=roc_auc_score(y,p,sample_weight=w),ap=average_precision_score(y,p,sample_weight=w),brier=np.average((y-p)**2,weights=w),f1=2*tp/(2*tp+fp+fn),recall=tp/(tp+fn),specificity=tn/(tn+fp),precision=tp/(tp+fp))
def decision(p):
 i=np.argsort(-p);k=np.r_[np.diff(p[i])!=0,True]
 f=2*(w*y)[i].cumsum()[k]/(w[i].cumsum()[k]+w@y)
 return p[i][k][f.argmax()]
scores=[];tests=[]
for alg in ['XGB','LR']:
 for group in ['Base','Derived','Extended','Combined','PCA90']:
  tag=alg+'_'+group
  x=np.empty(len(y));dev=np.empty(len(y))
  for i in range(1,6):x[ids==i]=np.load(f'private/{i}_{tag}.npy')
  for i in range(1,6):
   m=ids!=i
   dev[~m]=platt(x[m],y[m],w[m],x[~m])
  t=decision(dev)
  p=platt(x,y,w,np.load(f'private/0_{tag}.npy'))
  row=dict(tag=tag,cut=t,**{'cv_'+k:v for k,v in perf(y,dev,w,t).items()},**perf(z,p,q,t))
  scores.append(row)
  h=(p>=t).astype(float)
  r=dict(auc=auc(p),brier=ratio(q*(p-z)**2,q),f1=ratio(2*q*z*h,q*(z+h)))
  assert abs(row['auc']-r['auc'][0])<1e-8
  if group=='Base':ref=r
  else:
   for key in r:tests.append(compare(tag+' - Base / '+key,r[key],ref[key]))
  if group=='Extended':ext=r
  if group in ['Combined','PCA90']:
   for key in r:tests.append(compare(tag+' - Extended / '+key,r[key],ext[key]))
  print(tag,flush=True)
save('models',scores);adjusted('comparisons',tests)
scores=pd.DataFrame(scores)
for alg in ['XGB','LR']:
 old=pd.read_csv('source/temporal.csv').query('tag=="weighted_'+alg+'" and calibration=="platt"').iloc[0]
 row=scores.query('tag=="'+alg+'_Base"').iloc[0]
 for k in ['auc','brier','ap']:assert abs(row[k]-old[k])<1e-7
ref=auc(np.load('private/0_XGB_Combined.npy'))
rows=[]
for name in pd.read_csv('results/dropped_inputs.csv').group:
 rows.append(compare(name,ref,auc(np.load('private/drop_'+name+'.npy'))))
adjusted('ablation',rows)
