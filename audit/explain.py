"""Generate aggregate, signed local SHAP profiles for model errors."""
from pathlib import Path
import sys,os,json
cal,feat,dest=[Path(i).resolve() for i in sys.argv[1:4]]
sys.path.insert(0,str(feat))
from shared import *
X,V=impute(D,T)
m=model(42);m.load_model(feat/'private/XGB_Base.ubj')
s=m.predict_proba(V[base].to_numpy(float))[:,1]
assert np.allclose(s,np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy'))
co=json.loads((cal/'results/platt_check.json').read_text())
p=expit(co['intercept']+co['slope']*logit(np.clip(s.astype(float),1e-7,1-1e-7)))
t=json.loads((cal/'results/policy.json').read_text())['threshold']
ii=np.random.default_rng(502).choice(len(z),20000,replace=False)
dm=xgb.DMatrix(V[base].iloc[ii].to_numpy(float),nthread=2)
bo=m.get_booster()
phi=bo.predict(dm,pred_contribs=True).astype(float)
assert np.allclose(phi.sum(1),bo.predict(dm,output_margin=True),atol=1e-4)
phi*=co['slope'];phi[:,-1]+=co['intercept']
assert np.max(abs(expit(phi.sum(1))-p[ii]))<.0001
rows=[]
for k in range(4):
 mask=(2*z[ii]+(p[ii]>=t))==k
 vals=np.average(phi[mask],axis=0,weights=q[ii][mask])
 for col,val in zip(base+['Intercept'],vals):rows.append(dict(cell=['TN','FP','FN','TP'][k],n=mask.sum(),feature=col,mean_logit_contribution=val))
pd.DataFrame(rows).to_csv(dest/'signed_contributions.csv',index=False)
print('SHAP sum check passed')
