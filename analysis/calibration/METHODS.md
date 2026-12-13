# Statistical analysis record

## Target and design

The estimand is weighted identification of a history of two or more falls in the prior year among eligible respondents aged at least 45 with a valid answer. An unintentional descent to the ground or a lower surface counts regardless of injury. The survey item operationalizes this construct. Reported falls are not independently observed. Features and outcome refer to overlapping periods, so correct classification does not imply a prospective forecast. No causal interpretation is justified.

We reused the original CDC release digests, numeric conventions, 17 inputs, model hyperparameters, fold allocation, random seeds and preprocessing. The 2020 event count was 36,102 of 260,037. There were 40,709 events among 288,978 eligible 2023 responses. The 549,015 records are responses across waves. They are not a verified longitudinal cohort. The earlier 2023 results were available when this extension was designed. Treat the exercise as an exploratory temporal assessment. No new independent confirmatory wave is claimed.

## Generation of scores

fit.py imports a fixed portion of the archived benchmark source up to the checkpoint branch. It uses the original training matrix transformation and probability call in place of the archived aggregate-only branch. The LightGBM prediction frame is assigned the fitted column names in original order. The development script reads only 2020 scores, labels, weights and fold IDs. No evaluation scores enter any development decision.

| Code | Meaning |
|---|---|
| raw | Natural training frequency with unit weights |
| survey | BRFSS sampling weights, normalized within training |
| weighted | Inverse class frequencies with no resampling |
| ROS | Random minority oversampling |
| RUS | Random majority undersampling |
| SMOTENC | Mixed-feature synthesis in training only |
| XGB, LR, CART, RF, GNB, LGBM | XGBoost, logistic regression, decision tree, random forest, Gaussian naive Bayes, LightGBM |

All evaluations use BRFSS weights. Five stratified development folds use seed 42. Training uses seed 42 plus fold number, then 42 for refits. The five held-out vectors form one out-of-fold (OOF) vector per training configuration. There are 180 fold fits and 36 full-data refits. Each fit is compared with the previous benchmark at 0.20 using AUROC, AP, Brier loss and the four raw confusion cells. Differences are new minus archived. No archive score is used for model selection.

## Probability mapping and policy selection

1. Compare the identity map, logistic (Platt-style) calibration of the log odds clipped at probabilities 1e-7 and 1−1e-7, and weighted isotonic regression with endpoint clipping. Logistic calibration has an intercept and no regularization. Isotonic plateaus can introduce ranking ties.
2. For each configuration and fold, fit the calibration mapping on OOF scores of the other four folds. Apply to the excluded fold. Development labels never directly calibrate their own predictions. Some underlying base learners share training data across folds. This two-stage procedure is not a fully nested estimate of development error. The selected setting can be optimistic on 2020. Reassess only on the separate wave.
3. Choose the smallest pooled survey-weighted OOF Brier loss among 108 candidates. The goal is probability accuracy after prior distortion. Apply the rule even if the Brier loss difference is small. Selection is a coursework decision, not evidence of unique superiority.
4. Score every distinct nonempty OOF cutoff using an inclusive decision. Maximize F1, maximize Youden's J, or take the highest threshold attaining at least 80% sensitivity. Break ties toward the higher cutoff. Also retain 0.20. The primary F1 rule is a compromise that does not directly penalize true-negative errors as a cost function would. The 80% target is illustrative.
5. Freeze the development file digest and policy, fit the final mapping on all OOF scores, and apply to the predictions of the 2020 refit. The score distribution of a refit can shift. This is one reason a development sensitivity target is not guaranteed to hold in 2023.

## Statistical inference

All 2023 comparisons are paired on the same responses. For a weighted ratio R = sum(A)/sum(B), each contribution is (Aᵢ − R Bᵢ)/sum(B). This covers recall, specificity, precision, alert rate, F1 and Brier. For AUROC, a positive observation contributes its normalized positive weight times the weighted proportion of negatives it outranks minus AUROC, with the difference inside the weight. Negative observations use the complementary case ranking. Ties count one half. Variances use differences of contributions, preserving correlation.

Contributions outside each eligible domain are zero. Within each original 2023 stratum with n > 1, the variance contribution is n/(n−1) times the sum of squared deviations from the stratum mean. Singleton strata use the squared uncentered contribution. The respondent approximates the sampling unit. This is a working stratified linearization, without replicate weights, household linkage or finite population correction. Intervals condition on fitted parameters and exclude model selection, retraining and threshold variability. Normal intervals are pointwise at 95%. Two-sided normal tests use Holm adjustment separately in the following families. Very small p-values can round to zero numerically.

| Family | Size | Candidate minus reference |
|---|---:|---|
| discrimination | 35 | Original AUROC vs raw XGBoost |
| original_loss | 35 | Original Brier vs raw XGBoost |
| calibration | 72 | Brier after mapping vs original |
| calibration_F1 | 72 | F1 after mapping vs original at 0.20 |
| cutoff | 108 | F1 at development optimum vs 0.20 on the same score |
| policy | 18 | Selected rule vs raw XGBoost, survey LR and survey XGBoost at 0.20, six metrics |
| subgroups | 66 | Selected rule, six metrics across eleven group contrasts |

Lower Brier, log loss and ECE are better. AP is noninterpolated average precision. ECE10 sums absolute weighted bin residuals over ten equal-width bins and divides by total weight. Empty bins are omitted. Statistical significance does not imply a useful magnitude. No joint familywise guarantee is made across all seven families.

## Equity and audit boundaries

The recorded binary sex variable and age bands 45–54, 55–64, 65–74, 75+ were analyzed separately and jointly, with one shared cutoff. Reference categories are male, 45–54, and male 45–54. Subgroup denominators are observed counts. Rates are survey weighted. Gaps are absolute probability differences. Group-specific true outcomes, self-report error, heterogeneous exposures, missingness and selection can all affect comparisons. A parity test is not an overall fairness certificate. No protected-group-specific thresholds were optimized. Additional characteristics and fresh populations remain future work.

For thresholds.csv, raw_ indicates integer observations. Other confusion cells use mean-normalized 2023 weights. Undefined denominators are left blank. In subgroups.csv, normalized weights use the same full-cohort scale. F1 and MCC are distinct. High sensitivity with near-zero specificity can represent an almost universal positive decision.

The previously reported Brazilian evidence used reduced models and only four events. No recalibration, threshold training or additional claim for Brazil is made here.

## Numerical cross-check

For the selected class-weighted XGBoost pipeline, crosscheck.py independently solves the two weighted logistic score equations using SciPy. The equation is p = expit(intercept + slope × logit(clipped model score)). Coefficients and the equivalent threshold on the uncalibrated scale are in platt_check.json. Do not apply the calibrated threshold directly to the uncalibrated scores. We compared the calibrated probabilities and decisions with the original logistic fit and independently obtained the three development cutoffs from scikit-learn precision–recall and ROC curves. A strictly increasing Platt transform preserves ranking. Its improvement in Brier does not imply higher AUROC. A shift in confusion counts at a given nominal threshold reflects a change in the decision boundary.

The logistic solver reported that its unpenalized mode ignores C. The implementation sets the effective C to infinity as intended. In parallel fold workers the random forest estimator reduced its internal parallelism to one. These warnings are preserved in the logs. The original test reported a different feature-name warning for LightGBM. The new prediction frame supplies matching column labels.

## Secondary matched-calibration analysis

After inspecting the primary contrasts, we added a separate sensitivity check to distinguish the contribution of weighting from that of calibration. matched.py compares the selected class-weighted XGBoost with unweighted XGBoost and survey-weighted logistic regression. Each uses Platt calibration and its own development-selected F1 cutoff. Brier, F1 and sensitivity form six additional paired contrasts, Holm-corrected together. These are post hoc and stored separately in matched_platt.csv. The primary 406 comparisons are unchanged. The narrative of the report describes this archived run and should be reviewed after any change to the data or methodology.
