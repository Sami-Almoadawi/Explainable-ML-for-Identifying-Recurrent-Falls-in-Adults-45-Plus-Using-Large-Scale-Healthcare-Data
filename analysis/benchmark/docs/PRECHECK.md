# Packaging checks

The full-source baseline ran locally on Python 3.12. The 17 tables matched the archived reference and 36 figure files were present. A separate full-size test of the survey-weighted logistic and XGBoost models reproduced 2023 AUROCs of 0.780383 and 0.783326. These are reference checks only.

In a separate, deliberately reduced test copy, all 216 code paths ran on 1,600 sampled development and 5,200 evaluation records, including SMOTENC and tree explanations. We checked restart behavior, supplementary computations and archive assembly in that copy. The production validator rejected these reduced results as intended. No small-sample checkpoint, sampled training file or result archive is bundled. The full benchmark still needs an independent run on all eligible responses. Local checks used an existing Linux environment with the required modules. Automatic installation and other operating systems may depend on package access and platform compatibility.
