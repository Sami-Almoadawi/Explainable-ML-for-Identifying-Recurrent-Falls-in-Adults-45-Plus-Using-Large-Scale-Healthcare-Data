# Independent consistency review • 13 December 2026

**Decision** — Accept the submitted aggregate results for exploratory coursework comparisons. Reserve claims of statistical superiority, future fall prediction and clinical deployment.

## Evidence and checks

The supplied Falls-RESULTS.zip had SHA-256 `3a33c9eb644ffe144cc4d2e71f986c9745d412cfa2ac120a11725cd51b216c27`. All 522 listed hashes passed. The three original source files and recorded code hashes matched the supplied execution package. The original verifier passed on a separate working copy. The 17 reference tables agreed within the source tolerances and all 36 baseline figure files were present. The log contains 122 LightGBM feature-name warnings. No direct background exit code was recorded. The COMPLETE marker and archived outputs support completion.

The [independent checker](../check.py) reconciled 216 checkpoints with 864 distinct rows, the 36 temporal summaries and the 36 five-fold summaries. We recomputed threshold metrics from weighted confusion cells and checked the unweighted totals. Each row represents one cutoff applied to a fit. The 180 development fits and 36 refits exclude the separate baseline and grouped age analyses.

Individual scores are absent. The checks establish internal consistency. They cannot independently regenerate discrimination curves, Brier scores, SHAP values or paired uncertainty from aggregates. The full grid was not retrained in this audit. Running the same code in another environment checks reproducibility. It does not establish external validity.

## Interpreting the 2023 results

All evaluations use survey weights, including the raw training arm. The raw arm keeps the original class mix without training weights. Survey weights address population representation. Inverse class weights alter the training loss. ROS duplicates minority records, RUS discards majority records and SMOTENC creates synthetic minority examples within training only.

| Training approach | AUROC | AP | Brier | Sensitivity | Specificity | F1 |
|---|---:|---:|---:|---:|---:|---:|
| XGBoost, raw | .7854 | .4115 | .0937 | .5958 | .8338 | .4383 |
| XGBoost, survey | .7833 | .4047 | .0938 | .5692 | .8496 | .4402 |
| XGBoost, class weights | .7855 | .4105 | .2016 | .9951 | .0415 | .2349 |
| Logistic regression, survey | .7804 | .4015 | .0941 | .5299 | .8704 | .4406 |

Sensitivity, specificity and F1 use 0.20. AUROC, average precision (AP) and Brier use continuous scores. LightGBM with ROS had the highest observed AUROC (.785595), only .000189 above raw XGBoost. Raw XGBoost had the highest temporal AP and lowest Brier. Survey logistic regression led F1 and MCC (.348325) at 0.20. Class-weighted XGBoost led mean development AP (.389580). Rankings vary by goal. The 2023 results have already been inspected and cannot support unbiased post-hoc model selection.

## Findings that affect reporting

- In 125 of 864 rows every prediction was positive. This includes 16 of 36 temporal configurations at 0.10 and 7 at 0.20. Keep MCC and NPV undefined. Report the number of defined folds with any mean that skips missing values.
- Before resampling, 2020 had 223,935 controls and 36,102 cases. ROS and SMOTENC reached 223,935 per class. RUS retained 36,102 per class. Class weighting preserved the sample size. The evaluation distribution remained unchanged.
- Probabilities were not recalibrated after resampling. Future work should fit calibration and threshold rules on development-only out-of-fold predictions and assess them on a new wave. Compare paired differences with survey-design-aware uncertainty.
- The six permutation analyses cover the survey arm. Extended TreeSHAP covers survey XGBoost on 5,000 sampled observations. Walking difficulty had the largest mean absolute contribution. Concurrent self-reports cannot establish causal direction.
- Brazil supplied 80 eligible participants and four recurrent cases. Age–sex and age–sex–BMI models yielded AUROCs of .337 and .474. These unstable exploratory results give no evidence of transportability for the 17-feature models.
