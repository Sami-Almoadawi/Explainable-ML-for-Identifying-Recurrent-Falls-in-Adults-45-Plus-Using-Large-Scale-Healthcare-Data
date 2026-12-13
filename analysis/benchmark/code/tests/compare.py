"""Check a local rerun without modifying any reference results."""

import os
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = Path(os.environ.get("FALLS_OUT", root / "outputs"))
tables = sorted((root / "reference/tables").glob("*.csv"))
assert len(tables) == 17
for ref in tables:
    pd.testing.assert_frame_equal(
        pd.read_csv(ref),
        pd.read_csv(out / ref.name),
        check_exact=False,
        rtol=1e-5,
        atol=1e-7,
    )
for k in range(1, 13):
    for ext in ["svg", "pdf", "png"]:
        assert (out / f"F{k:02}.{ext}").stat().st_size > 1000
print("All 17 CSV comparisons and 36 figure presence checks passed.")
