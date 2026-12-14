# Identifying Self-Reported Recurrent Falls in Adults Aged 45 Years and Older: A Cross-Sectional Comparison of Classifiers in Two US Survey Waves


**Taibah University · Information Systems · Big Data Analytics**  
Abdullah Alanazi, Ahmad Silmi Alofi, Hassan Hashem, Ahmed Aljohani and Sami Almoadawi

[Report (PDF)](reports/Falls-Report.pdf) · [Word](reports/Falls-Report.docx) · [PowerPoint](presentation/Falls-Presentation.pptx) · [Overleaf ZIP](overleaf/Falls-Overleaf.zip) · [Python source and frozen model](falls_source.py)

**549,015 eligible responses** · **76,811 recurrent cases** · **6 classifiers** · **6 training strategies** · **2020 development → 2023 evaluation**

[All 26 report tables and extended results](analysis/extension) · [Full Linux execution](docs/evidence/README.md) · [Reconstructed metrics](docs/reconstruction.txt)

## Research question

Which adults aged 45 or older report two or more falls in the past 12 months, and whose history does a classifier overlook? A fall is an unintended descent to the ground or a lower surface, with or without injury. The comparison group reported zero or one fall. The age limit follows the BRFSS questionnaire.

![Sensitivity and specificity by clinical status and data availability](figures/bias.svg)

At the same cutoff, the model identified 90.0% of recurrent cases with serious walking difficulty and 19.1% without it. See the [uncertainty estimates](results/bias.csv) before interpreting this difference.

## Contents

[Instructor quick start](#instructor-quick-start) · [Project structure](#project-structure) · [Data](#data) · [Methods](#methods) · [Results](#results) · [Limitations](#limitations) · [References and credit](#references-and-credit)

## Instructor quick start

Extract the archive first. Open the folder containing this README in VS Code. Use a terminal with Python 3.12. The first command sequence checks the archived tables and file digests. It requires no training. Dependency installation requires internet access.

**Windows PowerShell**

```powershell
$env:FALLS_WORKERS="1"
$env:PYTHONUTF8="1"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe run.py quick
```

**Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
python run.py quick
```

Quick trains survey-weighted logistic regression and XGBoost. Inspect `analysis/benchmark/runs/quick/benchmark/metrics.csv` at fold 0 and cutoff 0.20. Expected AUROCs are 0.78038 and 0.78333. This run leaves out recalibration and feature expansion.

On Windows keep the one-worker setting for the full run. The calibration code uses fork when workers exceed one. The Windows replication used separate checks. See the platform comparison below.

For the full experiment, put Node.js on PATH for two supplementary checks. In the same environment use `python run.py full` or on Windows `.\.venv\Scripts\python.exe run.py full`. Use a fresh extraction for each full run. [Execution details and checks](docs/REPRODUCIBILITY.md) · [Clean-run comparison](docs/comparison.csv).

## Python analysis and platform comparison

Run `python falls_source.py` to verify 83 source modules and the frozen Linux model without fitting. Use `python falls_source.py --list` to inspect the module index and `python falls_source.py --show 8` to read the extended analysis. The [notebook](notebooks/Review.ipynb) offers a second entry point.

The Linux reference selected class-weighted XGBoost with Platt scaling at 0.199205. The [Windows calibration](analysis/extension/windows-Calibration-Review.json) selected raw XGBoost with Platt scaling at 0.202987. Within-Windows checks passed. [Six benchmark files differed across platforms](analysis/extension/windows-comparison.csv). Keep each model with its own calibration and threshold. The [feature recheck](analysis/extension/windows-Features-Recheck.json) records the initial failure and subsequent checks.

[Survey summaries](analysis/extension/stats.csv) · [Scoring policies](analysis/extension/policies.csv) · [Interaction ranking](analysis/extension/pairs.csv) · [Learning curves](analysis/extension/learning.csv) · [Prediction sets](analysis/extension/sets.csv)

Run `python analysis/extension/verify_results.py` to check the extended aggregates. After a full Linux run, use `python analysis/extension/descriptive.py` and `python analysis/extension/six.py` in a fresh working copy to regenerate summaries. These commands overwrite corresponding CSVs. The exported table01–table26 CSVs preserve the manuscript's display precision, with blank cells for some merged headings. The Arabic dashboard is generated HTML. Python implements the analysis and Node.js supports supplementary checks.

## Project structure

```text
Recurrent-Falls/
├── README.md                 Study guide and commands
├── verify.py                 Offline checks of archived evidence
├── run.py                    One entry point for experiments
├── requirements.txt          Pinned Python packages
├── analysis/
│   ├── benchmark/            Baseline, model comparison and balancing
│   │   └── code/data/        Sources, dictionary, loader and raw cache
│   ├── calibration/          Score mappings, thresholds and contrasts
│   └── features/             Interactions, PCA and ablations
├── audit/                    Subgroup evaluation, TreeSHAP and plots
├── results/                  Aggregate audit tables
├── figures/                  Eight figures in SVG, PDF and PNG
├── reports/                  Final manuscript in Word and PDF
├── overleaf/                 XeLaTeX archive, pages and vector figures
├── presentation/             PowerPoint (older PDF archived)
├── notebooks/                Hosted or local notebook launcher
├── references/               Bibliography and links
├── docs/                     Execution evidence and limitations
└── tests/                    Additional consistency checks
```

## Data

Keep the optional Original-Data folder beside Recurrent-Falls. The runner verifies and copies the inputs. With the repository alone it retrieves missing files from the [official locations](analysis/benchmark/code/data/sources.json). Keep the source ZIP files compressed. The Brazilian input is the participant spreadsheet only. The study uses no force-platform signal files.

| Source | Eligible | Recurrent | Purpose |
|---|---:|---:|---|
| CDC BRFSS 2020 | 260,037 | 36,102 | Development |
| CDC BRFSS 2023 | 288,978 | 40,709 | Temporal evaluation |
| PhysioNet HBEDB | 80 | 4 | Reduced-model transport check |

## Methods

Five stratified folds within 2020 produced development scores. Each configuration was refitted on all eligible 2020 records. Imputation, scaling and any resampling were confined to training. All 2023 evaluations retain the original class distribution. The earlier 80/20 baseline is a separate experiment.

![Training counts and weight shares](figures/balance.svg)

The [benchmark](analysis/benchmark/README.md) covers logistic regression, CART, random forest, Gaussian naive Bayes, XGBoost and LightGBM. Strategies include raw training, survey weights, class weights, random oversampling, random undersampling and SMOTENC. [Calibration](analysis/calibration/METHODS.md) and [feature experiments](analysis/features/METHODS.md) add probability mapping, interactions, PCA and refits.

## Results

| 2023 weighted metric | Class-weighted XGBoost after Platt scaling |
|---|---:|
| AUROC | 0.78545 |
| Average precision | 0.41047 |
| Brier loss | 0.09328 |
| Sensitivity at 0.199205 | 56.7% |
| Specificity | 85.2% |
| Precision | 36.2% |
| F1 | 0.44218 |

The raw counts yield sensitivity of 21,656 / 40,709 = 53.20%. Survey weighting gives 56.71%. Run `python docs/reconstruct.py` from this directory after full replication to check both values.

![Performance of the classifier](figures/performance.svg)

[Original comparisons](analysis/benchmark/results/SUMMARY.md) · [Thresholds](analysis/calibration/results/thresholds.csv) · [Feature models](analysis/features/results/models.csv) · [Bias audit](docs/BIAS.md) · [Explanation details](results/signed_contributions.csv)

## Limitations

Self-reported cross-sectional histories cannot establish future prediction or causality. The 2023 wave had been inspected previously. Follow-up analyses are exploratory. Four cases in Brazil cannot validate the full model. No screening or care decision is supported. Independent prospective evaluation and measurement of medication exposures remain future work.

## References and credit

[52 references](references/references.txt) · [Data attribution](analysis/benchmark/code/data/raw/NOTICE.md) · [Terms](LICENSE) · [Citation](CITATION.cff)

The release documents a separate computational rerun. The archived phase reports preserve earlier analyses. Use the manuscript in reports/ for the integrated interpretation.
