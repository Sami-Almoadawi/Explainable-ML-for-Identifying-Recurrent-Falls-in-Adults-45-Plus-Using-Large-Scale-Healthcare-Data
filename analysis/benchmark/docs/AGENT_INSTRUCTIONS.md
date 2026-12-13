# Independent execution request

Run the entire bundled analysis in your own isolated computation environment. The owner requests real execution and the original machine-readable results for independent review. Do not merely describe the code. Do not send data to a public repository or a third-party service. Do not attempt identification or linkage. Do not purchase compute or request credentials.

1. Extract the outer ZIP. Read README.md and METHODS.md. Use Python 3.12, preferably on a Linux CPU host. Preserve filenames and original data. Check available memory, disk, Python and package access.
2. Run `python run_all.py` in the extracted directory. If fully provisioned, `python run_all.py --current-env` is allowed. Keep the process running until exit. For time-limited workers, use the same persistent working directory and repeat the command to resume. Do not switch to a smaller dataset, fewer trees, fewer folds or fewer arms. Do not edit thresholds, seeds, verification checks or source hashes to obtain a pass.
3. Confirm exit code 0, STATUS.json status COMPLETE, 216 completed benchmark checkpoints, 864 cutoff rows, 36 temporal configurations and 36 model-by-arm cross-validation summaries. Check that the ZIP opens and verify SHA256SUMS.txt against its contents. Check the baseline, age and threshold analyses separately. Inspect logs for warnings and anomalies, especially convergence, memory, libraries and numerical issues.
4. Return **one file named Falls-RESULTS.zip**, exactly as generated, with a short text message giving execution status, elapsed time, warnings and any deviations. The archive must contain the original CSV, JSON, PDF and SVG outputs, execution log, version information and checksums. Keep the HTML dashboard and supporting PNGs. Never return only screenshots, a reformatted report or the input package. Do not add the original microdata, person-level scores, .venv, credentials or environment dumps to the returned file.
5. If blocked, report the exact stage, cause, checkpoint count, error and what can be resumed. Return Falls-PARTIAL.zip from the same run. If no interpreter is available, state that execution never began. Never infer unrun performance from the reference tables or a subset. Keep the output private.

## Output map

- STATUS.json, INPUTS.json, environment.json, execution.log, node-version.txt, SHA256SUMS.txt and SUMMARY.md at archive root.
- baseline/ for the original analysis, including flow.csv, metrics.csv, thresholds.csv, intervals.csv, calibration.csv, brazil.csv, shap.csv, model files, 12 illustrated figures in three formats and Dashboard-AR.html.
- benchmark/metrics.csv for every fit and cutoff. benchmark/temporal.csv for the 36 full-data refits at 0.20. benchmark/cv_summary.csv for fold means and standard deviations. benchmark/training_balance.csv records class counts and weight mass. balance.pdf and balance.svg visualize them.
- Each 0_ARM_MODEL prefix identifies a 2023 evaluation. Its PDF and SVG show ROC, precision–recall, calibration and raw confusion counts at 0.20. The _utility files show exploratory net benefit, and _cal.csv records ten calibration groups. The survey arm includes six _importance.csv files with permutation scores and XGBoost SHAP magnitudes. Preserve benchmark/checkpoints/*.csv for audit.
- age.json, age.csv, cost.json, cost.csv and threshold_audit.csv for supplementary analyses.
