from infer import *
A,B=impute(D,T)
rng=np.random.default_rng(502)
i=rng.choice(len(T),20000,replace=False)
rows=[]
for key in ['Base','Extended','Combined']:
 m=model(42);m.load_model('private/XGB_'+key+'.ubj');m.set_params(n_jobs=3)
 df=sets(B.iloc[i])[key]
 X=df.to_numpy(float)
 basep=m.predict_proba(X)[:,1]
 assert np.allclose(basep,np.load('private/0_XGB_'+key+'.npy')[i])
 dm=xgb.DMatrix(X,nthread=3)
 phi=m.get_booster().predict(dm,pred_contribs=True)
 assert np.allclose(phi.sum(axis=1),m.get_booster().predict(dm,output_margin=True),atol=1e-4)
 shap=np.average(abs(phi[:,:-1]),axis=0,weights=q[i])
 def score(x):return roc_auc_score(z[i],x,sample_weight=q[i])
 baseauc=score(basep)
 perms=[np.random.default_rng(727+j).permutation(len(i)) for j in range(5)]
 for j,col in enumerate(df):
  delta=[]
  for ix in perms:
   xp=X.copy();xp[:,j]=X[ix,j]
   delta.append(baseauc-score(m.predict_proba(xp)[:,1]))
  rows.append(dict(model=key,feature=col,shap=shap[j],auc_drop=np.mean(delta),sd=np.std(delta,ddof=1)))
 print(key,flush=True)
save('importance',rows)
