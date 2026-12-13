# Release 1.0 update

The [full execution](evidence/README.md) supersedes the earlier separate-run status below. The original Linux run completed successfully in one command. Release changes cover documentation and audit evidence. Model code and inputs are unchanged.

# Execution record • 13 December 2026

The independent computational rerun used a new Linux x86-64 Python 3.12 virtual environment with user-site packages disabled and PYTHONPATH unset. The inputs were locally available public data verified against the source manifest. See environment.json, linux-lock.txt and node-version.txt. Times and memory from the original archived tables describe the earlier host. Full dependencies and the computer's advertised CPU count do not guarantee identical speed or memory availability.

The three pipelines ran separately in isolated working folders in this environment. The original benchmark completed all 216 fits. The calibration pipeline repeated the fits for out-of-fold scoring. These are repeated computations of the same configurations. It evaluated 108 score sets and 432 operating rules. The extension evaluated 10 model specifications across five folds and one refit each, plus 18 targeted refits. A further explanatory refit reconstructed the reference score. The wrapper's quick and audit modes were executed separately, including the eight chart exports. The combined full command assembles those steps sequentially. Windows, hosted notebooks, fresh remote data downloads and remote publishing were not tested.

## How to inspect the evidence

1. Follow the root README. Run verify.py in the pinned environment without Python optimization. It checks the frozen SHA-256 inventory and consistency of the three analyses and subgroup tables. It does not certify code correctness or authenticate authorship.
2. For an independent rerun, use run.py full. Keep new respondent-level outputs local. Use a new extraction before restarting a full run. Set FALLS_WORKERS=1 if CPU resources are constrained. Node.js is needed by the age and cost supplements. Node v24.24.0 was used here.
3. Compare new files to the archive with python tests/compare_run.py after full completion. The supplied comparison.csv records numeric differences for 864 benchmark rows, 108 temporal estimates, 432 threshold rows, ten feature model summaries and three audit tables. AUROC, AP and raw confusion counts matched exactly in the benchmark. The largest remaining absolute benchmark difference was below 1.2e-14. Time and memory columns were excluded. A mismatch on a different platform warrants investigation.
4. Use run.py audit only after both rerun folders and the full benchmark exist. It regenerates tables in rerun/ and figures in rerun/figures/. The other benchmark-only modes are quick, compare, cv, balance and benchmark. They do not repeat calibration or extended feature modeling.

| Stage | Archived | New |
|---|---|---|
| Benchmark | analysis/benchmark/results/ | analysis/benchmark/code/RESULTS/ |
| Calibration | analysis/calibration/results/ | analysis/calibration/rerun/results/ |
| Features | analysis/features/results/ | analysis/features/rerun/results/ |
| Audit | results/ | rerun/ |

The logs in this folder use a placeholder for the local workspace. No intermediate caches or respondent scores are distributed. Keep the three original inputs outside the Git tree. Publish from the clean repository archive. Compile overleaf/main.tex with pdfLaTeX twice. The report PDF comes from LaTeX. Word pagination depends on fonts and the viewing application. Individual figure files preserve vector artwork. The Word file embeds SVG with PNG fallbacks.
