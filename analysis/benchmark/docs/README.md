# Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data

**Execution bundle for an independent computing agent. Read AGENT_INSTRUCTIONS.md first.**

Extract the outer ZIP completely. Keep the two US ZIP archives inside data/raw compressed. In this directory, run the following once using Python 3.12.

```bash
python run_all.py
```

The command creates a private .venv, installs the listed libraries and runs all analyses sequentially. It can use an existing Node.js installation and otherwise attempts to install a Node runtime in the virtual environment. No login, API token, cloud drive, GPU, GitHub account, Colab session or data download is required. The dependency installer needs access to a Python package index unless a local package cache is configured. Use an isolated CPU machine with a writable folder. Linux x86-64 and Python 3.12 are recommended. Budget 16 GB RAM and several GB of scratch space as a precaution. No runtime guarantee is implied.

If dependencies are already installed in a trusted Python environment with Node on PATH, run `python run_all.py --current-env` instead. On Windows, `py -3.12 run_all.py` is equivalent to the default entry point. LightGBM requires the system OpenMP runtime. Select a host with that runtime installed.

## Included files

- run_all.py coordinates input checks, environment setup, analysis, verification, recovery and ZIP export.
- Falls.py handles the original 80/20 split, four baseline models, 2023 evaluation, the reduced Brazilian comparison, SHAP and original descriptive plots. src/build_dashboard.py builds the standalone Arabic dashboard.
- benchmark.py uses the same field positions and preprocessing prefix in Falls.py. It runs the full 216-fit experiment. It requires the runner's environment settings.
- src/age.js and src/cost.js reproduce the supplementary grouped age analysis and threshold sensitivity analysis from embedded aggregate tables. They do not train additional 17-input models.
- verify.py and tests/compare.py enforce completeness and reference comparisons. reference/tables contains the 17 historical reference tables only. Never report them as fresh outputs.
- data/raw contains the three public inputs. data/sources.json and data/raw/NOTICE.md identify the data, official sources, hashes and attribution. Retain original data notices.
- METHODS.md explains populations, model inputs, analysis arms and interpretation.

## Recovery

Rerun the original command in the same folder after interruption. Leave RESULTS in place. The benchmark reconstructs each fold's training inputs and skips saved model checkpoints. Partial models are retrained. Signatures prevent silently mixing different code, inputs or major software changes. To change code or dependencies, start in a fresh extraction and record the change. If an external process forcibly ended the job, use `python run_all.py --pack-partial` after the job has stopped to archive its available evidence. Avoid concurrent runs in the same directory.

## For the project team

أرسل الحزمة كاملة إلى وكيل قادر على تشغيل Python. اطلب منه اتباع AGENT_INSTRUCTIONS.md. بعد انتهاء العمل أعد ملف Falls-RESULTS.zip إلى المحادثة. إذا تعذّر الإكمال أعد Falls-PARTIAL.zip فقط مع سبب التوقف. لا حاجة إلى إرسال ملفات البيانات مرة ثانية.
