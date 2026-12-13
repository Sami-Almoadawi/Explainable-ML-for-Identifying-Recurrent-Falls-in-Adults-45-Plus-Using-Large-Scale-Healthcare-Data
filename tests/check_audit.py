from pathlib import Path
import pandas as pd,numpy as np
r=Path(__file__).resolve().parents[1]/"results"
b=pd.read_csv(r/"bias.csv")
c=pd.read_csv(r/"bias_contrasts.csv")
s=pd.read_csv(r/"signed_contributions.csv")
assert len(b)==51 and len(c)==36 and len(s)==72
assert not b.duplicated(['method','dimension','group']).any()
g=b.groupby(['method','dimension'])
assert g.ngroups==15 and g.n.sum().eq(288978).all() and g.cases.sum().eq(40709).all()
for k in ['gap','sensitivity','specificity','precision','brier']:
    assert ((b[k+'_lo']<=b[k]) & (b[k]<=b[k+'_hi'])).all()
t=b[b.method=='Selected'].set_index('group')
for row in c.itertuples():
    np.testing.assert_allclose(t.loc[row.group,row.metric]-t.loc[row.reference,row.metric],row.delta,atol=1e-10)
assert (c.holm>=c.p-1e-12).all() and c.holm.between(0,1).all()
assert s.groupby('cell').n.nunique().eq(1).all() and s.groupby('cell').n.first().sum()==20000
assert s.groupby('cell').feature.nunique().eq(18).all()
print("PASS | 51 profiles, 36 differences, 68 contributions and 4 intercepts")
