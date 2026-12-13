"""Run from the Recurrent-Falls folder after the full command."""
from pathlib import Path
import pandas as pd
r=Path('analysis')
checks=[]
for phase in ('features','calibration'):
    for f in sorted((r/phase/'results').glob('*.csv')):
        a,b=[pd.read_csv(path) for path in (f,r/phase/'rerun/results'/f.name)]
        pd.testing.assert_frame_equal(a,b,check_dtype=False,atol=1e-8,rtol=1e-10)
        checks.append([phase,f.name,len(a),len(a.columns),a.equals(b)])
for f in sorted(Path('figures').glob('*.png')):
    assert (Path('rerun')/f).read_bytes()==f.read_bytes(),f
    print(f.name,'PNG identical')
assert len(list(Path('rerun/figures').glob('*')))==24
t=pd.DataFrame(checks,columns=['phase','file','rows','columns','exact_dataframe_match'])
t.to_csv('rerun/additional.csv',index=False)
print(t.to_string(index=False))
