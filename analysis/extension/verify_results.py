"""Check archived aggregates or rerun results with the project environment."""
from pathlib import Path
import numpy as np
import pandas as pd
folder=Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(folder/(name+'.csv'))
risk=read('risk')
assert risk.model.nunique()==37 and len(risk)==3552
for _,g in risk.groupby('model'):
    assert np.all(np.diff(g.coverage)>=0) and np.all(g.coverage+1e-10>=g.target)
    assert np.all(g.detected<=g.cases+1e-10)
selected=risk.query("model=='Selected'").set_index('target')
np.testing.assert_allclose(selected.loc[[.8,1],'error'],[.137689,.184434],atol=.00001)
cal=read('calibration').set_index('model')
assert len(cal)==37
np.testing.assert_allclose(cal.loc['Selected'],[.022511,1.055738,-.062467],atol=.00001)
assert len(read('pairs'))==136
assert (read('dependence').groupby('feature').n.sum()==5000).all()
sets=read('sets')
np.testing.assert_allclose(sets.single+sets.both+sets['empty'],1)
np.testing.assert_allclose(sets.single+2*sets.both,sets['size'])
np.testing.assert_allclose(sets.query("year==2023 and method=='pooled'").coverage,[.892919],atol=.00001)
learn=read('learning')
assert len(learn)==25 and learn.groupby('fraction').fold.nunique().min()==5
np.testing.assert_allclose(learn.groupby('fraction').held.mean(),[.770005,.773240,.774579,.775093,.775529],atol=.00001)
print('Aggregate checks passed for all six analyses.')
