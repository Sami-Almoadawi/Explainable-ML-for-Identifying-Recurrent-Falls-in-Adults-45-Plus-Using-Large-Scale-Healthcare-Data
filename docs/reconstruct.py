from pathlib import Path
import numpy as np,pandas as pd,json,hashlib
from scipy.special import expit,logit
from sklearn.metrics import *
r=Path('analysis/calibration/rerun')
d=np.load(r/'private/benchmark/design.npz')
y=d['z'];w=d['q']
raw=np.load(r/'private/benchmark/checkpoints/0_weighted_XGB.npy').astype(float)
c=json.loads((r/'results/platt_check.json').read_text())
m=json.loads((r/'results/policy.json').read_text())
v=r/'results/development.csv'
assert hashlib.sha256(v.read_bytes()).hexdigest()==m['sha256']
t=pd.read_csv(v);win=t.loc[t.brier.idxmin()]
assert win.tag==m['tag'] and win.calibration==m['calibration'] and np.isclose(win.f1_opt,m['threshold'])
p=expit(c['intercept']+c['slope']*logit(np.clip(raw,1e-7,1-1e-7)))
h=p>=m['threshold']
print('Raw confusion counts',confusion_matrix(y,h).tolist())
assert confusion_matrix(y,h).tolist()==[[211379,36890],[19053,21656]]
print('weighted results')
for f in [roc_auc_score,average_precision_score,brier_score_loss,recall_score,precision_score,f1_score,matthews_corrcoef]:
 print(f.__name__, f(y,p if f in [roc_auc_score,average_precision_score,brier_score_loss] else h,sample_weight=w))
print('specificity',recall_score(y,h,sample_weight=w,pos_label=0))
print('unweighted sensitivity',recall_score(y,h))
