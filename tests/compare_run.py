from pathlib import Path
import numpy as np,pandas as pd
import os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
rows=[]
for key,a,b,files in [('benchmark','analysis/benchmark/results/benchmark','analysis/benchmark/code/RESULTS/benchmark',['metrics']),('calibration','analysis/calibration/results','analysis/calibration/rerun/results',['temporal','thresholds']),('features','analysis/features/results','analysis/features/rerun/results',['models']),('audit','results','rerun',['bias','bias_contrasts','signed_contributions'])]:
 for f in files:
    frames=[pd.read_csv(Path(d)/(f+'.csv')) for d in (a,b)]
    if f=='metrics':
        frames=[x.set_index(['fold','arm','model','cut']).sort_index() for x in frames]
    aa,bb=frames
    assert aa.index.equals(bb.index) and aa.columns.equals(bb.columns)
    for c in aa:
        if c in ['shared_preparation_s','seconds','baseline_MiB','peak_MiB']:continue
        if aa[c].dtype=='object':
            assert aa[c].equals(bb[c]),c
            continue
        err=(aa[c]-bb[c]).abs().max()
        rows.append((key,f,c,len(aa),err))
        np.testing.assert_allclose(aa[c],bb[c],atol=1e-8,rtol=1e-10,equal_nan=True,err_msg=c)
df=pd.DataFrame(rows,columns=['phase','table','field','rows','max_absolute_difference'])
print(df.groupby('phase').max_absolute_difference.max())
print(df[df.field.isin(['auc','ap','brier','raw_TP','raw_FN','raw_TN','raw_FP'])].head(7))
df.to_csv(root/'rerun/comparison.csv',index=False)
