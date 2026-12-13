# Input data and provenance

Only the three source files actually analyzed belong here. The original inputs have no synthetic additions. Only the SMOTENC training arm creates synthetic examples in memory. The US ZIPs are read directly as fixed-width streams. The HBEDB input is the full clinical workbook used in the project. Unused force-platform signals, other BRFSS years and earlier project drafts are outside this release.

| Source | File in raw/ | Official page |
|---|---|---|
| CDC BRFSS 2020 | [LLCP2020ASC.zip](https://www.cdc.gov/brfss/annual_data/2020/files/LLCP2020ASC.zip) | [2020](https://www.cdc.gov/brfss/annual_data/annual_2020.html) |
| CDC BRFSS 2023 | [LLCP2023ASC.zip](https://www.cdc.gov/brfss/annual_data/2023/files/LLCP2023ASC.zip) | [2023](https://www.cdc.gov/brfss/annual_data/annual_2023.html) |
| Santos & Duarte, HBEDB v1.0.0 | [BDSinfo.xlsx](https://physionet.org/files/hbedb/1.0.0/BDSinfo.xlsx) | [PhysioNet](https://physionet.org/content/hbedb/1.0.0/) |

The 2022 codebook documents the absence of FALL12MN. The 2022 respondent file was not used. See [field positions](data_dictionary.csv) and [source notes](raw/NOTICE.md). CDC changed field positions between releases. The injury item is FALLINJ4 in 2020 and FALLINJ5 in 2023.

The sampling unit in BRFSS is a response. The age field is capped at 80. Codes 77, 99 and blanks are excluded for the outcome. A value of 88 means zero. The range 2 through 76 denotes recurrence, with the last code representing 76 or more. Missing predictors are imputed from training medians. Injury counts are descriptive only.

The Brazilian source has 1,930 trials from 163 volunteers. The analysis checks consistency, keeps one record per person and selects 80 people aged at least 45. Four reported recurrence. The reduced models map completed years (capped at 80), recorded sex and BMI. The Mini-BESTest summary is descriptive.

Run `python data/download_data.py` from the root to verify or restore the inputs without fitting models. This requires only Python 3.12. Existing files that fail verification are left untouched. Never replace the expected hash without first inspecting a new release and checking the fields.
