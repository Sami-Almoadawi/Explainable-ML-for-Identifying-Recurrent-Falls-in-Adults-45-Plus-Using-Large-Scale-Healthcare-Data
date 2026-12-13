# Methods and interpretation

Adults aged 45 or older with valid self-reported 12-month falls data form the analytical sample. A case reports two or more falls. A comparison respondent reports zero or one. These are cross-sectional surveys of past events. No prospective prediction, individual follow-up, clinical screening recommendation or causal effect is established.

## Data boundaries

BRFSS 2020 has 401,958 original records and 260,037 eligible responses with 36,102 recurrent cases. BRFSS 2023 has 433,323 original records and 288,978 eligible responses with 40,709 recurrent cases. The releases have a common FALL12MN field. Counts refer to survey responses across years. Compare the definitions and code positions in the data dictionary. Code 88 means no falls. Exclude invalid counts and ineligible ages. Neither injury nor the outcome enters the predictors.

Baseline development uses a stratified 80/20 split of 2020 with seed 42, then refits on all eligible 2020 responses. The original models are age and sex logistic, age, sex and BMI logistic, 17-input logistic and XGBoost. The 2023 records enter evaluation only. These releases have been examined previously, so all new comparisons are exploratory.

HBEDB contains 1,930 measurement records for 163 volunteers. Deduplication and restriction to age 45 or older yield 80 people, including four cases. Apply only the two reduced logistic models without retraining or balancing. No reliable claim of external validation of all 17 inputs can be made.

## Full benchmark

Six classifiers (LR, CART, RF, GNB, XGB and LGBM) × six arms × five stratified training folds plus one full 2020 refit per combination = 216 fits. Folds 1–5 evaluate the held-out portion of 2020. Fold 0 evaluates 2023 only. A fold-specific seed is 42 plus the fold number. Fit medians and scaling within training only. The survey arm scales and fits using survey weights. Other arms use ordinary scaling. LR uses standardized inputs. Tree and Gaussian models use original feature units after preprocessing.

- survey uses mean-normalized CDC weights. This targets survey representation.
- raw uses the observed sample without survey or class weights.
- weighted uses inverse class frequency at unchanged row counts.
- ROS repeats minority records. RUS samples the majority without replacement.
- SMOTENC generates minority examples using five neighbors, standardized continuous variables and 13 categorical fields. Its synthetic records may have fractional ages or unhealthy-day counts. Do not interpret them as people. Compare balancing methods with raw. No synthetic record receives an invented CDC survey weight.

All assessment samples keep their original class mix. Metrics use mean-normalized evaluation survey weights. TN, FP, FN and TP are weighted totals. raw_ columns are integer counts. Thresholds are 0.10, 0.20, 0.30 and 0.50. AP is average precision. ECE uses ten equal-width probability bins, while the displayed calibration groups contain approximately equal numbers of records. Blank metrics with zero denominators are undefined. Approximate 95% temporal AUROC and Brier intervals condition on fitted models, center influence contributions within survey strata and assume a respondent per sampling unit with zero contributions outside the domain and a singleton approximation. Fold standard deviations are not confidence intervals.

Post-balancing probabilities are not recalibrated. Utility curves are illustrations for reported history. Do not select a cutoff on the later wave for use as a validated clinical rule. Permutation scores use five repeats on a common 5,000-record sample. The extended TreeSHAP sample uses NumPy seed 352 and can differ from the baseline pandas sample. Timing excludes shared preprocessing. Process RSS is sampled every 50 milliseconds, includes data already in memory and may miss short peaks.

The separate age-only audit uses exact unweighted age-band counts. It covers 96 additional grouped fits. Its AUROCs are not comparable to the survey-weighted, full-feature models. The cost audit uses four hypothetical ratios, chooses among stored cutoffs and two constant policies on the internal holdout and applies that choice to the 2023 results.
