from shared import *
pca=[]
ids=np.zeros(len(y),int)
for fold,(a,b) in enumerate(list(StratifiedKFold(n_splits=5,shuffle=True,random_state=42).split(D,y))+[(np.arange(len(y)),None)],1):
 k=fold%6
 if k:ids[b]=k
 tr=D.iloc[a];te=T if not k else D.iloc[b]
 X,V=impute(tr,te)
 A=sets(X);B=sets(V)
 sc=StandardScaler().fit(X,sample_weight=w[a])
 sx=sc.transform(X);sv=sc.transform(V)
 cor=sx.T@(sx*w[a,None])/w[a].sum()
 eigen,R=np.linalg.eigh(cor)
 eigen=eigen[::-1];R=R[:,::-1]
 R*=np.sign(R[np.argmax(abs(R),axis=0),range(R.shape[1])])
 var=eigen/eigen.sum()
 n=int((var.cumsum()<.9).sum()+1)
 for i,v in enumerate(var):
  pca.append(dict(fold=k,component=i+1,variance=v,cumulative=var[:i+1].sum(),keep=i<n))
 if not k:
  for name,values in [('correlations',cor),('coefficients',R),('loadings',R*np.sqrt(eigen))]:
   pd.DataFrame(values,index=fields,columns=fields if name=='correlations' else ['PC'+str(i+1) for i in range(len(var))]).to_csv('results/'+name+'.csv')
  assert np.allclose(R@np.diag(eigen)@R.T,cor)
 A['PCA90']=pd.DataFrame(sx@R[:,:n]);B['PCA90']=pd.DataFrame(sv@R[:,:n])
 u=len(a)/(2*np.bincount(y[a])[y[a]])
 for group in A:
  xa=A[group].to_numpy(float); xb=B[group].to_numpy(float)
  scale=StandardScaler().fit(xa)
  for alg in ['XGB','LR']:
   tag=alg+'_'+group
   path=Path(f'private/{k}_{tag}.npy')
   if path.exists():continue
   if alg=='XGB':m=model(42+k);U=scale.inverse_transform(scale.transform(xa));V=xb
   else:m=LogisticRegression(max_iter=1000,tol=1e-8);U=scale.transform(xa);V=scale.transform(xb)
   m.fit(U,y[a],sample_weight=u)
   p=m.predict_proba(V)[:,1].astype(float)
   if k==0 and alg=='XGB':m.save_model('private/'+tag+'.ubj')
   np.save(path,p)
   print(k,tag,len(p),flush=True)
save('pca',pca)
np.save('private/folds.npy',ids)
