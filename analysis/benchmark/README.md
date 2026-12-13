# Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data

**549,015 eligible survey responses** · **6 classifiers** · **6 training strategies** · **216 fits** · **2020 → 2023**

[Instructor quick start](#instructor-quick-start) · [Project structure](#project-structure) · [Methods](code/METHODS.md) · [Data](code/data/README.md) · [All results](results/SUMMARY.md) · [Audit](docs/AUDIT.md) · [Notebook](notebooks/Review.ipynb)

## Research question

How does balancing the training data affect identification of adults reporting at least two falls in the past 12 months? A fall is an unintended descent to the ground or a lower level, with or without injury. The operational label comes from the BRFSS self-report item. The comparison group reported zero or one fall.

The two cross-sectional waves measure fall history. Participants were not followed forward. The age restriction reflects the survey question's target population. Among eligible respondents, 36,102 of 260,037 in 2020 and 40,709 of 288,978 in 2023 reported recurrent falls. The corresponding survey-weighted shares were 12.4% and 12.9%.

![XGBoost class weighting raised sensitivity to 99.5% while specificity fell to 4.2% at a cutoff of 0.20](docs/tradeoffs.svg)

At a fixed cutoff of 0.20, class weighting raised XGBoost sensitivity from 59.6% to 99.5%. Specificity fell from 83.4% to 4.2%. The near-universal alerts explain why sensitivity alone gives a misleading impression of improvement.

## Instructor quick start

Extract the ZIP and open a terminal in the directory containing this README. Use Python 3.12. To check the archived results without downloading the survey files or training models, run the following commands.

**Linux or macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install pandas==2.2.3 numpy==2.3.5
python check.py
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pandas==2.2.3 numpy==2.3.5
.\.venv\Scripts\python.exe check.py
```

Expect a final PASS. “Manifest only” means the source hashes were compared with the recorded manifest and the individual files have yet to be downloaded. See the [captured check](docs/check.txt).

### Train on the original data

Keep the activated environment. On Windows replace each python command below with `.\.venv\Scripts\python.exe`. In VS Code choose the same interpreter. Allow outbound access to the package index, CDC and PhysioNet. Downloads are verified before fitting. If a source changes, check the release and field definitions before proceeding.

```bash
python -m pip install -r code/requirements.txt
python reproduce.py quick
```

Check the survey-weighted AUROC in `runs/quick/benchmark/temporal.csv`. Expected values are 0.780383 for logistic regression and 0.783326 for XGBoost. Investigate differences above 0.0001 as a practical review flag. This tolerance is unrelated to statistical uncertainty.

| Argument | Fits | Scope |
|---|---:|---|
| quick | 2 | Logistic regression and XGBoost |
| compare | 6 | All survey-weighted classifiers |
| balance | 36 | Six approaches per classifier |
| cv | 36 | Five folds plus a refit per survey-weighted classifier |
| full | 216 | All folds and refits plus separate baseline and supplementary audits |

For a full run install Node.js 20 or later on PATH and use the same environment with the pinned packages installed. Linux users can alternatively install the Node wheel in the virtual environment.

```bash
node --version
python reproduce.py full
```

Repeat the same command after interruption to reuse completed checkpoints. Use a fresh extraction if settings change. Inspect `code/RESULTS/STATUS.json` for COMPLETE and collect `code/Falls-RESULTS.zip`. The original archive remains separate under results. Run the [notebook](notebooks/Review.ipynb) in Jupyter, Colab or Kaggle after extracting the repository into a writable directory and setting ROOT. Hosted runtimes need internet and compatible Python packages. The notebook and wrapper were prepared for this release. The archived run used the [original runner](code/run_all.py) on Linux. See [environment notes](docs/Execution.pdf).

## Project structure

```text
Falls/
├── README.md                  Project guide and reproducibility
├── check.py                   Check archived evidence without training
├── reproduce.py               Select the evaluation scope
├── code/
│   ├── data/                  Sources, field dictionary and downloader
│   ├── reference/tables/      Frozen baseline tables
│   ├── src/                   Dashboard, age and cost analyses
│   ├── tests/                 Baseline comparisons
│   ├── Falls.py               Cohort construction and baseline models
│   ├── benchmark.py           Training, weighting and evaluation
│   ├── run_all.py             Original execution and packaging
│   └── verify.py              Full-run validation
├── notebooks/Review.ipynb     Guided instructor run
├── docs/                      Audit and execution notes
└── results/
    ├── baseline/              Exploratory figures and reduced models
    ├── benchmark/             Metrics, curves, checkpoints and importance
    ├── execution.log          Training record
    └── SHA256SUMS.txt         File integrity manifest
```

## Explore the evidence

1. [Cohort flow](results/benchmark/audit/flow.csv) and [missingness](results/benchmark/audit/missing.csv)
2. [Class balance before and after training interventions](results/benchmark/balance.svg) and [counts](results/benchmark/training_balance.csv)
3. [Five-fold summaries](results/benchmark/cv_summary.csv) and [2023 evaluation](results/benchmark/temporal.csv)
4. [ROC, precision–recall, calibration and confusion matrix](results/benchmark/0_survey_XGB.svg) and [all thresholds](results/benchmark/metrics.csv)
5. [XGBoost explanations](results/benchmark/0_survey_XGB_importance.csv) and [Brazilian exploratory results](results/baseline/brazil.csv)

See [rights and reuse](LICENSE). This coursework snapshot excludes respondent-level data and saved model objects. Source datasets retain their own terms.
