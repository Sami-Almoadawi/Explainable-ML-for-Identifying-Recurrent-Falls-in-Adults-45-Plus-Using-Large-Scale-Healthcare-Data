# Recurrent falls | End-to-end replication passed

13 December 2026 • Linux x86-64 • Python 3.12.16 • Node.js v24.24.0

A fresh extraction of the original Falls-Complete.zip and a new virtual environment were used. See timeline.log for the original ZIP SHA-256, elapsed time and exit status. The delivered code ran unchanged with the three local inputs. The single command `python run.py full` exited successfully after 27 min 20.785 s. Setup, preflight and subsequent checks brought total time to approximately 28 min 12 s. No prior training cache was reused. This run supplements the earlier separate runs described in the original archive.

## What the evidence covers

- launch.sh records the executed Linux commands. It expects an empty working directory directly below the folder containing Falls-Complete.zip. Run with bash launch.sh and redirect both output streams to timeline.log. Local workspace paths in the collected logs were shortened. The launcher logs and code are included for transparency.
- before.log and after.log record the checks of the supplied files. STATUS.json describes only the benchmark. execution.log covers the whole pipeline including calibration, features, subgroup audit, SHAP reconstruction and plot export.
- metrics.csv contains 864 new rows across 216 fitted benchmark models and four cutoffs. In comparison.csv the AUROC, AP and raw confusion counts match exactly. The largest numerical difference in benchmark measures is below 1.2e-14. Performance timing and memory columns are excluded. The calibration, feature and bias measures compared by tests/compare_run.py agree exactly.
- The supplementary check_extra.py ran from Recurrent-Falls after completion. All 23 feature and calibration CSV tables matched exactly after parsing. All eight PNG exports were byte-identical and 24 plot files were present. See additional.csv and extra.log.
- Library warnings concerned single-worker fallback for nested jobs and ignored regularization settings for unpenalized logistic regression. No discrepancy in the 23 parsed tables was observed. Agreement demonstrates reproducibility in this configuration. It cannot rule out shared methodological errors or establish clinical validity.

## Optional local run on Windows

Place Run-Local.py next to the unchanged original Falls-Complete.zip in a short writable path. Install Python 3.12 and Node.js. From that directory run `py -3.12 Run-Local.py`. This optional helper creates a new folder and writes run.log there. It sets FALLS_WORKERS=1 outside Linux to avoid the fork-only branch in analysis/calibration/fit.py. Alternatively set `$env:FALLS_WORKERS="1"` before running the original full command in PowerShell. See https://docs.python.org/3.12/library/multiprocessing.html#contexts-and-start-methods

Only the original Linux workflow was executed end to end. The optional helper was syntax-checked only. No personal machine, Windows, Colab or Kaggle session was accessed. Remote dataset retrieval was not tested. The original project archive, Word document and presentation were not modified.
