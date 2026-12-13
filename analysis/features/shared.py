import os
for k in ['MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
import numpy as np,pandas as pd,xgboost as xgb
from scipy.special import expit,logit
from scipy.stats import norm
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score
D,T=[pd.read_pickle(f'private/{i}.pkl') for i in [2020,2023]]
base=list(D.columns[:17]); added=list(D.columns[19:]); fields=base+added
func=['Hearing','Vision','Cognition','Walking','Dressing','Errands']
ch=['Stroke','Arthritis','Diabetes','Depression']
def enrich(x,full=True):
 r=pd.DataFrame(index=x.index)
 r['Limitations']=x[func].sum(axis=1,skipna=False)
 r['Conditions4']=x[ch].sum(axis=1,skipna=False)
 for c in ['Cognition','Depression','Female']:
  r['Walk_'+c]=x.Walking*x[c]
 r['Walk_Age']=x.Walking*(x.Age-45)/10
 r['DualDistress']=(x.Physical>=14).astype(float)*(x.Mental>=14)
 r.loc[x.Physical.isna()|x.Mental.isna(),'DualDistress']=np.nan
 if full:
  r['Conditions8']=r.Conditions4+x[['Asthma','COPD','Kidney']].sum(axis=1,skipna=False)+x[['HeartAttack','Coronary']].max(axis=1,skipna=False)
  r['JointBurden']=r.Conditions8*r.Limitations
 return r
def impute(tr,te):
 med=tr[fields].median()
 for c in fields:
  if c not in ['Age','BMI','Physical','Mental'] and med[c] not in tr[c].dropna().unique():med[c]=tr[c].mode()[0]
 return tr[fields].fillna(med),te[fields].fillna(med)
def sets(x):
 return dict(Base=x[base],Derived=pd.concat([x[base],enrich(x,False)],axis=1),Extended=x[fields],Combined=pd.concat([x[fields],enrich(x)],axis=1))
def save(n,x):pd.DataFrame(x).to_csv('results/'+n+'.csv',index=False)
def model(seed):
 return xgb.XGBClassifier(n_estimators=160,max_depth=4,learning_rate=.05,min_child_weight=20,subsample=.9,colsample_bytree=.9,random_state=seed,n_jobs=3,tree_method='hist')
y=D.Y.to_numpy(int); z=T.Y.to_numpy(int)
w=D.Weight.to_numpy()/D.Weight.mean();q=T.Weight.to_numpy()/T.Weight.mean()
