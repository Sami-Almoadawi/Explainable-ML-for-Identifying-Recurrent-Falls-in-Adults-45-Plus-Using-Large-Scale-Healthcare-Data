"""Strict validation of full-scale results only. Exits nonzero on any incomplete grid."""
import itertools,json,os
from pathlib import Path
import pandas as pd,numpy as np
root=Path(os.environ["RESULT_ROOT"])
b=root/"benchmark"
def read(name):return pd.read_csv(b/name)
d=read("metrics.csv")
arms=['survey','raw','weighted','ROS','RUS','SMOTENC']
models=['LR','CART','RF','GNB','XGB','LGBM']
cuts=[.1,.2,.3,.5]
assert len(d)==864 and set(d[['fold','arm','model','cut']].itertuples(index=False,name=None))==set(itertools.product(range(6),arms,models,cuts))
assert len(list((b/'checkpoints').glob('*.csv')))==216
assert np.isfinite(d[['auc','ap','brier','logloss','ECE10','F1','F2','seconds','peak_MiB']]).all().all()
assert d[['auc','ap','brier','ECE10','F1','F2','recall','specificity']].apply(lambda x:x.between(0,1)).all().all()
assert (d.raw_TP+d.raw_FN==d.events_eval).all()
assert (d.raw_FP+d.raw_TN==d.n_eval-d.events_eval).all()
assert np.allclose(d.TP+d.TN+d.FP+d.FN,d.n_eval)
val=d[d.fold>0].groupby(['model','arm','cut'])
assert val.n_eval.sum().eq(260037).all() and val.events_eval.sum().eq(36102).all()
t=d[d.fold==0]
assert t.n_eval.eq(288978).all() and t.events_eval.eq(40709).all()
assert np.isfinite(t[['auc_lo95','auc_hi95','brier_lo95','brier_hi95']]).all().all()
assert len(read("temporal.csv"))==36 and len(read("cv_summary.csv",))>=36
a=read("training_balance.csv")
assert len(a)==36 and not a.duplicated(['fold','arm']).any()
for x in a.itertuples():
    g=d[(d.fold==x.fold)&(d.arm==x.arm)]
    assert g.n_train.eq(x.n0+x.n1).all() and g.events_train.eq(x.n1).all()
    if x.fold:
        assert (g.n_eval+x.before0+x.before1).eq(260037).all() and (g.events_eval+x.before1).eq(36102).all()
    else:assert (x.before0,x.before1)==(223935,36102)
    if x.arm in ['ROS','SMOTENC']:assert x.n0==x.n1==x.before0
    elif x.arm=='RUS':assert x.n0==x.n1==x.before1
    else:assert (x.n0,x.n1)==(x.before0,x.before1)
    if x.arm=='weighted':assert np.isclose(x.w0,x.w1)
for arm,m in itertools.product(arms,models):
    key='0_'+arm+'_'+m
    for suffix in ['.svg','.pdf','_utility.pdf','_utility.svg']:
        assert (b/(key+suffix)).stat().st_size>1000
    assert len(read(key+'_cal.csv'))==10 and len(read(key+'_utility.csv'))==50
    if arm=='survey':assert len(read(key+'_importance.csv'))==17
for f in ['COMPLETE.txt','balance.pdf','balance.svg','manifest.json']:
    assert (b/f).stat().st_size>0
assert 'mean_abs_shap' in read('0_survey_XGB_importance.csv')
old=pd.read_csv(root/'baseline/metrics.csv')
for m,v in [('LR','Full logistic'),('XGB','XGBoost')]:
    x=t[(t.model==m)&(t.arm=='survey')].iloc[0]
    y=old[(old.Model==v)&(old.Cohort=='Temporal')].iloc[0]
    np.testing.assert_allclose([x.auc,x.ap,x.brier],[y.AUC,y.AP,y.Brier],atol=1e-5)
age=json.loads((root/'age.json').read_text())
cost=json.loads((root/'cost.json').read_text())
assert len(age['rows'])==16 and len(cost)==4
assert all(len(x['folds'])==5 for x in age['rows'])
for yr,part in [(2020,'train'),(2023,'test')]:
    a1=pd.read_csv(root/'baseline/groups.csv')
    g=a1[(a1.Year==yr)&a1.Group.isin(['45-54','55-64','65-74','75+'])]
    assert age[part]==[[x.N-x.Events,x.Events] for x in g.itertuples()]
th=pd.read_csv(root/'baseline/thresholds.csv')
for row in age['xgb']:
    v=th[(th.Cohort==row['cohort'])&(th.Cut==row['cut'])].iloc[0]
    np.testing.assert_allclose([row['fp'],row['fn'],row['rec'],row['spec']],[v.FP1000,v.FN1000,v.Sens,v.Spec],atol=1e-6)
pd.json_normalize(age['rows']).drop(columns=['s','folds']).to_csv(root/'age.csv',index=False)
pd.DataFrame(cost).to_csv(root/'cost.csv',index=False)
pd.DataFrame(age['xgb']).to_csv(root/'threshold_audit.csv',index=False)
# Keep rankings descriptive. No test-set tuning.
g=t[t.cut==.2]
with (root/'SUMMARY.md').open('w',encoding='utf-8') as f:
    print('# Recurrent falls | Execution summary\n\n216 full-feature fits verified. Separate baseline and age-only analyses excluded from this count.\n',file=f)
    print('2023 temporal evaluation on 288,978 records, including 40,709 recurrent cases. Metrics below are survey weighted. Classification metrics use a fixed threshold of 0.20.\n',file=f)
    print('| Training | Model | AUROC | AP | Brier | Recall | Precision | F1 | MCC |\n|---|---|---|---|---|---|---|---|---|',file=f)
    for r in g.sort_values(['arm','model']).itertuples():
        print(f'| {r.arm} | {r.model} | {r.auc:.5f} | {r.ap:.5f} | {r.brier:.5f} | {r.recall:.5f} | {r.precision:.5f} | {r.F1:.5f} | {r.MCC:.5f} |',file=f)
    print('\nCompare balancing arms with raw. The survey arm separately uses survey weights. Resampling can distort probability estimates. No prospective benefit follows from the threshold analysis. Only the original reduced models were evaluated in Brazil (4/80).',file=f)
print('All full-run checks passed.')
