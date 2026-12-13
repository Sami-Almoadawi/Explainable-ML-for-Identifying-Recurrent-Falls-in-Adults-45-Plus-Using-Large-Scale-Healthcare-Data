# Recurrent falls in adults aged 45 years and older
### Phase 1 • Recalibration, threshold selection, paired comparisons and subgroup assessment

[Read the eight-page report](Phase1-Report.pdf) · [Selection record](results/policy.json) · [Methods](METHODS.md) · [Estimates](results/temporal.csv) · [Comparisons](results/contrasts.csv)

## Instructor verification

Extract the archive and open a terminal in this folder. Use Python 3.12. On Linux or macOS run the following.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
python run.py
```

On Windows PowerShell use the following.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe run.py
```

Stop after verify.py for an aggregate check without fitting. It needs only pandas, scipy and numpy. The last command rebuilds all 216 models and analyses in rerun/ and leaves the supplied results unchanged. It fetches **only** LLCP2020ASC.zip and LLCP2023ASC.zip from CDC and checks their hashes. Alternatively set FALLS_DATA to the absolute directory containing both original ZIPs. No cloud account, Node.js or GPU is needed. On Linux, FALLS_WORKERS=3 enables three concurrent fold workers as in our run. Use the default of one when memory is limited. Rerun the same command after an interruption. Use a fresh extraction for changed settings. Keep rerun/private local. It contains survey files and row-level scores.

The four core scripts fit.py, develop.py, evaluate.py and verify.py were run with the original local BRFSS ZIPs on Linux. The report was built with report.py. The single-command wrapper, automatic network retrieval, clean installation and Windows path were not separately exercised end to end. The archived environment records actual versions. A random forest worker warning concerned parallelism. See reproduction_deltas.csv for the numerical comparison with the prior run.

## Where to look

| Question | File |
|---|---|
| What did 2020 select? | [Development](results/development.csv) and [frozen choice](results/policy.json) |
| Did previously reported scores reproduce? | [New minus archived](results/reproduction_deltas.csv) |
| How did calibration affect probability error? | [Temporal scores](results/temporal.csv) and [bin reliability](results/reliability.csv) |
| What changes at a different cutoff? | [432 operating points](results/thresholds.csv) |
| Which differences survive correction? | [406 paired contrasts](results/contrasts.csv) |
| Who was missed most frequently? | [Subgroup estimates](results/subgroups.csv) |
| Can I edit the figures? | [Eight vector pages and two standalone charts](figures/) |

The original BRFSS sources and study team retain their respective rights. See [source metadata](source/sources.json), [field definitions](source/data_dictionary.csv) and [license](LICENSE). The Brazilian workbook is listed for provenance only. This extension assesses the full-feature US models exclusively. The source reference file is the earlier benchmark metrics table. Reference inputs and audit outputs are aggregates. Do not publish the private working directory.

## Main interpretation

The development-selected model is class-weighted XGBoost followed by Platt calibration. Apply the exact threshold in policy.json to calibrated scores. The corresponding raw threshold is approximately 0.63687. The gain in probability accuracy primarily reflects recalibration. A [secondary matched comparison](results/matched_platt.csv) found no clear F1 or Brier advantage over unweighted XGBoost with the same calibration. The score identifies reported fall history. Do not infer prospective benefit or deploy the selected cutoff as a clinical rule.

Check the full [verification log](results/verification.txt) and [calibration coefficient check](results/platt_check.json). Logs retain model progress and warnings with installation prefixes removed. The aggregate report is in English. The two standalone PDF and SVG charts are available in figures/.
