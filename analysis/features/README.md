# Recurrent falls • feature discovery and engineering

[Six-page report](Falls-Features.pdf) · [Methods](METHODS.md) · [Features](source/additions.csv) · [Vector panels](figures/) · [Model table](results/models.csv)

This exploratory extension follows the 17-input phase-one analysis. It keeps the original model as a reference. The two public BRFSS data files are fetched automatically by the original cohort code, or can be supplied in a directory named by the FALLS_DATA environment variable. File hashes are checked. See source/sources.json for source URLs. The Brazilian file is unused. No individual data are included.

## Instructor run

Use a fresh extraction with Python 3.12. In this directory on Linux or macOS run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
python run.py
```

On Windows create the environment with `py -3.12 -m venv .venv` and use `.\.venv\Scripts\python.exe` in place of python. Stop after verify.py for a table-only check. run.py creates a separate rerun directory and requires internet access for data unless both original archives are available locally. Use a new extraction to repeat a full run. Keep the working folder private. Never load pickle files from an untrusted source. Only use the intermediate data produced by prepare.py. The packaged analysis scripts were run in Linux on original local files. The fresh-install wrapper, Windows and network downloads were not separately tested. Report text describes this specific run and requires review if results change.

## What to inspect

- profiles.csv contains unstandardized survey-weighted prevalence with raw group sizes. In burdens, the first digit is the condition count and the second is the difficulty count, capped at 3. For age_sex, 0–3 denote 45–54, 55–64, 65–74 and 75+, with sex 0 male and 1 female.
- joint_prevalence.csv and additive_interactions.csv contain the standardized joint estimates. standardized.csv covers individual binary features. 
- pca.csv fold 0 is the full 2020 fit. coefficients.csv stores component directions, loadings.csv stores input-component correlations. correlations.csv is the weighted 24-variable input matrix.
- models.csv includes pooled development values with cv_ prefixes, and the 2023 results. comparisons.csv contains paired tests. importance.csv reports absolute SHAP and mean shuffling loss. ablation.csv, dropped_inputs.csv and single_additions.csv document the incremental checks.
- For visual interpretation, figures/ contains PDF and SVG versions of each page and a standalone predictor correlation heatmap.
