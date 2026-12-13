# Feature analysis record

## Definitions and provenance

Source releases are the CDC BRFSS 2020 and 2023 annual public-use surveys. The corresponding codebooks are bundled under source. The original fields are in data_dictionary.csv and additions in additions.csv. We checked the codebook question wording for the change in COPD item name. Self-reported conditions represent a history of professional diagnosis, not severity or current treatment. Education is ordinal and partner status is not a measure of living alone. Unknown, blank and refused responses are missing. We found no common direct measure of psychiatric drug use in these codebooks. Do not use a depression diagnosis, mental distress or an unrelated medication question to assign exposure.

The outcome is reporting at least two falls in the prior 12 months, among adults aged 45 or older with valid responses. These are repeated cross-sections. Results describe recurrence history, not prospective risk. Exposure and outcome windows can overlap. Physical limitations may also follow falls. The objective is exploratory coursework. The 2023 wave was previously inspected. Replication on a new population is needed. No clinical scoring instrument or globally novel biomarker is claimed.

## Constructed inputs

The seven derivatives available from the original 17 variables are as follows.

1. Limitations sums six binary difficulties involving hearing, vision, cognition, walking or climbing stairs, dressing or bathing, and doing errands alone.
2. Conditions4 counts stroke, arthritis, diabetes and depression.
3. Walk_Cognition multiplies walking and cognitive difficulties.
4. Walk_Depression multiplies walking difficulty and depression history.
5. Walk_Female multiplies walking difficulty and recorded female sex.
6. Walk_Age multiplies walking difficulty by (age minus 45) divided by ten. The survey age variable is top coded at 80.
7. DualDistress marks at least 14 poor physical days AND at least 14 poor mental days in the past 30 days. It does not imply that those days coincided.

Combined adds Conditions8, the four-domain count plus asthma, kidney disease, COPD and one cardiac domain for heart attack or coronary disease. JointBurden is Conditions8 × Limitations. Equal weights and the product are hypotheses. Individual conditions remain available. Correlated domains can substitute for each other.

## Survey comparisons

Descriptive results use observed data, excluding missing components per comparison. LowEducation denotes less than high school completion. MultipleLimitations and MultipleConditions require two or more domains. For age and sex standardization, within each year we used that year's eligible survey-weighted distribution across eight age-by-sex cells. The cell proportions are held fixed for uncertainty estimation. Standardization does not remove confounding by other factors.

For walking W and another factor X, the standardized additive prevalence contrast is P11 − P10 − P01 + P00. It is measured on an absolute scale. A large contrast indicates departure from an additive prevalence pattern, not a causal mechanism. The standardized prevalence and PCA loading heatmaps answer different questions. Profiles and descriptive differences have 2023 pointwise intervals. Earlier estimates provide descriptive context.

## Learning and assessment

Five stratified folds within 2020 used seed 42. Missing inputs were filled using training medians with a mode fallback for nonobserved categorical medians. Derivatives were computed after imputation. Weighted PCA used training survey weights, centered and scaled each measured field, decomposed the correlation matrix, and kept the fewest components meeting 90% variance. Directions have arbitrary sign. Binary and ordinal coding and an assumed linear geometry limit interpretation. PCA is an exploratory comparator. No labels or later-year measurements enter its fit.

Training used inverse class weights and fixed Phase 1 XGBoost and logistic regression specifications. There were ten feature/model combinations, each fitted five times plus one refit on all 2020 responses. Platt mappings used survey-weighted logistic regression on clipped log odds of out-of-fold predictions. Calibration was cross-fitted over these scores for development cutoff selection by maximum weighted F1. Base learners share training observations across folds, so development performance is not a nested estimate. Final mappings fit all development out-of-fold scores. Evaluation used 2023 survey weights. Individual thresholds differ between models. Differences in recall reflect both the score and the cutoff.

TreeSHAP values use the original XGBoost margin before Platt calibration. The additive reconstruction was checked. Mean absolute contributions are survey weighted and have no direction. Permutation importance reports mean weighted AUROC loss across five shuffles of the same column on a common random sample of 20,000 temporal responses, seed 502. Shuffling individual derived features can break internal consistency. Therefore, 14 group removals refitted the model without dependent features. Four additional post hoc fits tested isolated additions. These 18 diagnostic refits use uncalibrated ranking on the full later wave and no cutoff. Model fitting totals 78 excluding calibration fits. These are a separate extension with some repeated reference fits.

## Uncertainty

The paired design uses differences of respondent influence contributions. For ratios, contributions are (numerator contribution − estimate × denominator contribution) divided by the total denominator. AUROC uses weighted case and control placements with half credit for ties. Within each original stratum, center contributions including zero contributions outside the domain and sum squared deviations times n/(n−1). Singleton strata use the squared contribution. Respondents approximate independent sampling units. Intervals are normal, pointwise and conditional on fitted models. They omit retraining variability, multiplicity across analyses and selection uncertainty.

Holm adjustment is separate for 36 model contrasts, 14 removal tests, four post hoc additions and six additive gaps. The threshold for interpreting a corrected test was 0.05. AUROC, Brier and F1 are tested. Average precision (AP) is descriptive. Small changes can be statistically detectable in large surveys. These findings do not establish clinical value.

## Further reading
- [CDC 2020 BRFSS](https://www.cdc.gov/brfss/annual_data/annual_2020.html) and [CDC 2023 BRFSS](https://www.cdc.gov/brfss/annual_data/annual_2023.html)
- [Principal component analysis](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)
- [Permutation importance and correlated features](https://scikit-learn.org/stable/modules/permutation_importance.html)
