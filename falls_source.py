# -*- coding: utf-8 -*-
"""Identifying Self-Reported Recurrent Falls in Adults Aged 45 Years and Older
Python 3.12 | Recurrent falls analysis

  01–08  Cohort definition, training, calibration and interpretation
  09–14  Windows replication
  15–77  Supporting modules and replication scripts
  78–83  Sensitivity analyses, model verification and scoring

The source index preserves module boundaries. The default entry point checks
source integrity, Python syntax and the frozen model checksum. Full training
requires the original datasets, supporting files and Node.js.
"""
from pathlib import Path
import argparse, base64, hashlib, tempfile, zlib
SOURCES = {}
# 01  Project/run.py
# 02  Project/analysis/benchmark/code/Falls.py
# 03  Project/analysis/benchmark/code/benchmark.py
# 04  Project/analysis/calibration/run.py
# 05  Project/analysis/features/run.py
# 06  Project/audit/bias.py
# 07  Project/audit/explain.py
# 08  Extended/analysis/six.py
# 09  Windows-Check/Windows-Replication.py
# 10  Windows-Next/Windows-Calibration.py
# 11  Windows-Features/Windows-Features.py
# 12  Windows-Recheck/Resume-Features.py
# 13  Windows-Six/Run-Six.py
# 14  Windows-Audit/Run-Audit.py
# 15  Extended/analysis/evaluate.py
# 16  Extended/analysis/plots.py
# 17  Extended/analysis/verify_results.py
# 18  Project/analysis/benchmark/check.py
# 19  Project/analysis/benchmark/code/data/download_data.py
# 20  Project/analysis/benchmark/code/run_all.py
# 21  Project/analysis/benchmark/code/src/age.js
# 22  Project/analysis/benchmark/code/src/build_dashboard.py
# 23  Project/analysis/benchmark/code/src/cost.js
# 24  Project/analysis/benchmark/code/tests/compare.py
# 25  Project/analysis/benchmark/code/verify.py
# 26  Project/analysis/benchmark/reproduce.py
# 27  Project/analysis/calibration/common.py
# 28  Project/analysis/calibration/crosscheck.py
# 29  Project/analysis/calibration/develop.py
# 30  Project/analysis/calibration/evaluate.py
# 31  Project/analysis/calibration/fit.py
# 32  Project/analysis/calibration/graphics.py
# 33  Project/analysis/calibration/matched.py
# 34  Project/analysis/calibration/report.py
# 35  Project/analysis/calibration/source/Falls.py
# 36  Project/analysis/calibration/source/benchmark.py
# 37  Project/analysis/calibration/verify.py
# 38  Project/analysis/features/analyze.py
# 39  Project/analysis/features/describe.py
# 40  Project/analysis/features/drop.py
# 41  Project/analysis/features/explain.py
# 42  Project/analysis/features/infer.py
# 43  Project/analysis/features/interaction.py
# 44  Project/analysis/features/prepare.py
# 45  Project/analysis/features/report.py
# 46  Project/analysis/features/sensitivity.py
# 47  Project/analysis/features/shared.py
# 48  Project/analysis/features/source/Falls.py
# 49  Project/analysis/features/source/benchmark.py
# 50  Project/analysis/features/train.py
# 51  Project/analysis/features/verify.py
# 52  Project/audit/plots.py
# 53  Project/docs/evidence/Run-Local.py
# 54  Project/docs/evidence/check_extra.py
# 55  Project/docs/reconstruct.py
# 56  Project/overleaf/print_figures.py
# 57  Project/tests/check_audit.py
# 58  Project/tests/compare_run.py
# 59  Project/verify.py
# 60  Windows-Audit/bias.py
# 61  Windows-Audit/explain.py
# 62  Windows-Audit/plots.py
# 63  Windows-Audit/verify.py
# 64  Windows-Check/evidence/audit.py
# 65  Windows-Check/evidence/experiment.py
# 66  Windows-Features/audit/check.py
# 67  Windows-Features/audit/solver.py
# 68  Windows-Next/proof/audit.py
# 69  Windows-Next/proof/light.py
# 70  Windows-Recheck/Review-First.py
# 71  Windows-Recheck/probe.py
# 72  Windows-Six/check_six.py
# 73  Windows-Six/evaluate.py
# 74  Windows-Six/plots.py
# 75  Windows-Six/sensitivity_checks.py
# 76  Windows-Six/six.py
# 77  Windows-Six/solver.py
# 78  Analysis-v5/cohort.py
# 79  Analysis-v5/plots_v5.py
# 80  Analysis-v5/reselect.py
# 81  Analysis-v5/score.py
# 82  Analysis-v5/sensitivity.py
# 83  Analysis-v5/verify_extra.py

# %% 01  Project/run.py
SOURCES['Project/run.py'] = ("0fe8fd16564ad7994fb0d01340fb934aaac1ce4197beedd4dcac5e5808ac01fa", r'''"""Course workflow. Keep frozen evidence separate from new computations."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("mode", choices=["quick","compare","balance","cv","benchmark","full","audit"])
mode=parser.parse_args().mode
if not __debug__: raise RuntimeError("Disable Python optimization before running.")
base=Path("analysis/benchmark")
data=base/"code/data"
raw=data/"raw"
source=root.parent/"Original-Data"
raw.mkdir(parents=True,exist_ok=True)
for name,item in json.loads((data/"sources.json").read_text()).items():
    f=raw/name
    origin=source/name
    candidate=f if f.exists() else origin
    if candidate.exists():
        with candidate.open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=item['sha256']:
                raise ValueError(f"Different input at {candidate}. Use a fresh extraction.")
        if not f.exists(): shutil.copyfile(origin,f)
os.environ.update(FALLS_DATA=str(raw.resolve()),MPLBACKEND="Agg",PYTHONNOUSERSITE="1")
os.environ.setdefault("FALLS_WORKERS","2")
def call(*args):
    print("Running",*args,flush=True)
    subprocess.run([sys.executable,*args],check=True)
cal=Path("analysis/calibration")
feat=Path("analysis/features")
if mode in ("benchmark","full") and not shutil.which("node"):
    raise SystemExit("Install Node.js and check node --version first.")
if mode=="full" and (feat/"rerun").exists():
    raise SystemExit("Use a fresh extraction for full or choose audit after successful fits.")
if mode!="audit":
    call(base/"reproduce.py","full" if mode=="benchmark" else mode)
if mode=="full":
    call(cal/"run.py")
    call(feat/"run.py")
if mode in ("full","audit"):
    inputs=[cal/"rerun",feat/"rerun"]
    call("audit/bias.py",*inputs,raw,"rerun")
    call("audit/explain.py",*inputs,"rerun")
    call("audit/plots.py")
''')

# %% 02  Project/analysis/benchmark/code/Falls.py
SOURCES['Project/analysis/benchmark/code/Falls.py'] = ("e31257231c41e61a53d555b5b091a0871559bda70dd41f53576070ea602ea554", r'''# Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data
# %% 01 | Sources and version checks
from pathlib import Path
import hashlib, zipfile, json, urllib.request
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    roc_curve,
    precision_recall_curve,
)
from sklearn.model_selection import train_test_split
from scipy.special import expit
from scipy.stats import binomtest
import xgboost as xgb

import os, shutil, tempfile
print("Starting the fall history analysis. Large survey files can take a few minutes.",flush=True)

# Run from any directory as a script, or from the project root / notebooks in Jupyter.
here = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
root = next((x for x in [here, *here.parents] if (x/'data'/'raw').is_dir()), here)
data_dir = Path(os.environ.get('FALLS_DATA', root/'data'/'raw'))
out = Path(os.environ.get('FALLS_OUT',root/'outputs'))
out.mkdir(exist_ok=True, parents=True)

def digest(path):
    with path.open('rb') as fh:
        return hashlib.file_digest(fh, 'sha256').hexdigest()

def fetch(f, url, h):
    p = data_dir/f
    if p.exists():
        if digest(p) != h:
            raise ValueError('Source changed. Check codebook and hash for '+str(p))
        return p
    parts = sorted(data_dir.glob(f+'.part*'))
    target = data_dir if os.access(data_dir,os.W_OK) else out/'cache'
    target.mkdir(exist_ok=True,parents=True)
    p = target/f
    if p.exists() and digest(p)==h:
        return p
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        stage=Path(tmp)/f
        if parts:
            with stage.open('wb') as dest:
                for part in parts:
                    with part.open('rb') as src:
                        shutil.copyfileobj(src,dest)
        else:
            urllib.request.urlretrieve(url,stage)
        if digest(stage)!=h:
            raise ValueError('Incomplete parts or unexpected upstream version for '+f)
        stage.replace(p)
    return p


def save(name, rows, cols=None):
    a = pd.DataFrame(rows, columns=cols.split() if cols else None)
    a.to_csv(out / (name + ".csv"), index=False)
    print(a.round(5).head(16).to_string(index=False))
    return a


hashes = {
    2020: "da383cf09366baba214f56cc3172f972c5afe0432d440e8a419d3f90b053214f",
    2023: "2de39782455d2c365cbfcb5e69a7935685fb1399b08ff1c2d99068a0358bfa46",
}
fields = "State Stratum Weight Age Sex BMI Falls Injury General Physical Mental Exercise Stroke Depression Arthritis Diabetes Hearing Vision Cognition Walking Dressing Errands".split()
codes = " _STATE _STSTR _LLCPWT _AGE80 SEXVAR _BMI5 FALL12MN FALLINJ4/5 GENHLTH PHYSHLTH MENTHLTH EXERANY2 CVDSTRK3 ADDEPEV3 HAVARTH4 DIABETE4 DEAF BLIND DECIDE DIFFWALK DIFFDRES DIFFALON".split()
pos = {
    2020: [
        1,
        1410,
        1751,
        1983,
        91,
        1997,
        226,
        228,
        101,
        102,
        104,
        112,
        117,
        124,
        123,
        126,
        196,
        197,
        198,
        199,
        200,
        201,
    ],
    2023: [
        1,
        1410,
        1749,
        2068,
        88,
        2082,
        221,
        223,
        101,
        102,
        104,
        113,
        140,
        146,
        148,
        149,
        215,
        216,
        217,
        218,
        219,
        220,
    ],
}
width = [2, 6, 10, 2, 1, 4, 2, 2, 1, 2, 2] + [1] * 11
save(
    "dictionary",
    list(zip(fields, codes, pos[2020], pos[2023], width)),
    "Name Field Start2020 Start2023 Width",
)


def read(y):
    name = f"LLCP{y}ASC.zip"
    path = fetch(
        name, f"https://www.cdc.gov/brfss/annual_data/{y}/files/" + name, hashes[y]
    )
    sl = [slice(i - 1, i - 1 + j) for i, j in zip(pos[y], width)]
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        vals = np.fromiter(
            (float(r[s].strip() or b"nan") for r in f for s in sl), float
        )
    a = pd.DataFrame(vals.reshape(-1, len(fields)), columns=fields)
    assert len(a) == {2020: 401958, 2023: 433323}[y]
    assert (
        a.Sex.isin([1, 2]).all()
        and a.Age.between(18, 80).all()
        and a.Weight.gt(0).all()
    )
    return a


print("Reading BRFSS 2020 and 2023 ...",flush=True)
raw = {yr: read(yr) for yr in hashes}
# %% 02 | Recode the outcome and inspect the cohort
flows = []
miss = []
distrib = []
inj = []
stats = []
cells = []
profiles = []
features = [
    "Age",
    "Female",
    "BMI",
    "General",
    "Physical",
    "Mental",
    "Inactive",
    "Stroke",
    "Depression",
    "Arthritis",
    "Diabetes",
    "Hearing",
    "Vision",
    "Cognition",
    "Walking",
    "Dressing",
    "Errands",
]


def clean(a, yr):
    r = a.Falls
    assert (r.between(1, 76) | r.isin([77, 88, 99]) | r.isna()).all()
    valid = r.between(1, 76) | (r == 88)
    assert valid.sum() == {2020: 260678, 2023: 289487}[yr]
    keep = valid & (a.Age >= 45)
    d = a.loc[keep].copy()
    d["Falls"] = d.Falls.replace(88, 0)
    d["Y"] = (d.Falls >= 2).astype(int)
    d["Female"] = d.Sex - 1
    d["BMI"] = d.BMI / 100
    d["General"] = d.General.where(d.General.between(1, 5))
    for c in ["Physical", "Mental"]:
        d[c] = d[c].replace(88, 0).where(d[c].between(1, 30) | d[c].eq(88))
    d["Inactive"] = d.Exercise.map({1: 0, 2: 1})
    d["Diabetes"] = d.Diabetes.map({1: 1, 2: 0, 3: 0, 4: 0})
    for c in features[7:]:
        if c != "Diabetes":
            d[c] = d[c].map({1: 1, 2: 0})
    d["Inj"] = d.Injury.replace(88, 0).where(d.Injury.between(1, 76) | d.Injury.eq(88))
    bad = (d.Inj > d.Falls) & (d.Falls > 0)
    d.loc[bad, "Inj"] = np.nan
    flows.append(
        [
            yr,
            len(a),
            r.isna().sum(),
            sum(r == 77),
            sum(r == 99),
            sum(valid & ~keep),
            len(d),
            sum(d.Y),
            sum(bad),
        ]
    )
    for c in features:
        miss.append([yr, c, d[c].isna().sum(), d[c].isna().mean()])
    for n in range(6):
        g = d.Falls.clip(upper=5) == n
        distrib.append([yr, n, g.sum(), np.average(g, weights=d.Weight)])
    for k in [1, 2]:
        g = d.loc[(d.Falls.clip(upper=2) == k) & d.Inj.notna()]
        inj.append(
            [yr, k, len(g), sum(g.Inj > 0), np.average(g.Inj > 0, weights=g.Weight)]
        )
    for label, mask in [
        ("All", d.Age >= 45),
        ("Female", d.Female == 1),
        ("Male", d.Female == 0),
        ("45-54", d.Age < 55),
        ("55-64", d.Age.between(55, 64)),
        ("65-74", d.Age.between(65, 74)),
        ("75+", d.Age >= 75),
    ]:
        g = d[mask]
        stats.append(
            [
                yr,
                label,
                len(g),
                g.Y.sum(),
                g.Y.mean(),
                np.average(g.Y, weights=g.Weight),
            ]
        )
    for k in range(4):
        for j in range(1, 6):
            g = d[(np.digitize(d.Age, [55, 65, 75]) == k) & (d.General == j)]
            cells.append([yr, k, j, len(g), np.average(g.Y, weights=g.Weight)])
    for col in features[6:]:
        for level in [0, 1]:
            g = d[d[col] == level]
            profiles.append([yr, col, level, len(g), np.average(g.Y, weights=g.Weight)])
    return d


dev, tem = [clean(raw[y], y) for y in hashes]
flow = save(
    "flow",
    flows,
    "Year Total Blank Unknown Refused Under45 Eligible Events InjuryConflicts",
)
missing = save("missing", miss, "Year Feature Count Fraction")
freq = save("counts", distrib, "Year Falls N Share")
injury = save("injury", inj, "Year Group Known Injured Proportion")
summary = save("groups", stats, "Year Group N Events Raw Weighted")
heat = save("heat", cells, "Year AgeBand Health N Rate")
profile = save("profiles", profiles, "Year Feature Level N Rate")


# %% 03 | Frozen specifications and internal holdout
def weights(d):
    return d.Weight.to_numpy() / d.Weight.mean()


def fit(d):
    med = d[features].median()
    X = d[features].fillna(med).values
    y = d.Y.values
    w = weights(d)
    sc = StandardScaler().fit(X, sample_weight=w)
    Z = sc.transform(X)
    models = [
        LogisticRegression(C=1.0, max_iter=1000, tol=1e-8).fit(
            Z[:, :k], y, sample_weight=w
        )
        for k in [2, 3, len(features)]
    ]
    tree = xgb.XGBClassifier(
        n_estimators=160,
        max_depth=4,
        learning_rate=0.05,
        min_child_weight=20,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=42,
        n_jobs=3,
        tree_method="hist",
        objective="binary:logistic",
    )
    tree.fit(X, y, sample_weight=w)
    return med, sc, models, tree


def predict(pack, d):
    med, sc, models, tree = pack
    X = d[features].fillna(med).values
    Z = sc.transform(X)
    return [
        lr.predict_proba(Z[:, :k])[:, 1] for lr, k in zip(models, [2, 3, len(features)])
    ] + [tree.predict_proba(X)[:, 1].astype(float)]


train, test = train_test_split(dev, test_size=0.2, stratify=dev.Y, random_state=42)
assert not set(train.index) & set(test.index)
print("Train / test / cases", len(train), len(test), train.Y.sum(), test.Y.sum())
inside = predict(fit(train), test)
# %% 04 | Full refit, out-of-year scores and diagnostics
pack = fit(dev)
future = predict(pack, tem)
med, sc, models, tree = pack
pd.DataFrame(
    {"feature": features, "median": med.values, "mean": sc.mean_, "scale": sc.scale_}
).to_csv(out / "transform.csv", index=False)
names = ["Age + sex", "Shared BMI", "Full logistic", "XGBoost"]
params = {}
for name, m in zip(names, models):
    k = m.coef_.size
    beta = m.coef_[0] / sc.scale_[:k]
    params[name] = dict(
        zip(
            ["intercept"] + features[:k],
            [m.intercept_[0] - sc.mean_[:k] @ beta] + list(beta),
        )
    )
(out / "coefficients.json").write_text(json.dumps(params, indent=2))
tree.save_model(out / "model.json")
metrics = []
cal = []
sub = []
thresholds = []


def calc(y, p, w):
    return [
        np.average(y, weights=w),
        np.average(p, weights=w),
        roc_auc_score(y, p, sample_weight=w),
        average_precision_score(y, p, sample_weight=w),
        np.average((y - p) ** 2, weights=w),
    ]


for cohort, d, pr in [("Internal", test, inside), ("Temporal", tem, future)]:
    y = d.Y.values
    w = weights(d)
    for name, p in zip(names, pr):
        metrics.append([cohort, name, len(y), sum(y), *calc(y, p, w)])
        for k, ind in enumerate(np.array_split(np.argsort(p), 10)):
            cal.append(
                [
                    cohort,
                    name,
                    k + 1,
                    len(ind),
                    np.average(p[ind], weights=w[ind]),
                    np.average(y[ind], weights=w[ind]),
                ]
            )
    for cut in [0.1, 0.2, 0.3, 0.5]:
        a = pr[-1] >= cut
        tn, fp, fn, tp = [
            w[(y == i) & (a == j)].sum() for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]
        ]
        thresholds.append(
            [
                cohort,
                cut,
                a.sum(),
                np.average(a, weights=w),
                tp / (tp + fn),
                tn / (tn + fp),
                tp / (tp + fp),
                1000 * fp / w.sum(),
                1000 * fn / w.sum(),
            ]
        )
    for label, ix in [
        ("Female", d.Female == 1),
        ("Male", d.Female == 0),
        ("45-64", d.Age < 65),
        ("65+", d.Age >= 65),
        ("Complete", d[features].notna().all(axis=1)),
        ("Shared areas", d.State.isin(set(dev.State) & set(tem.State))),
    ]:
        sub.append(
            [cohort, label, ix.sum(), y[ix].sum(), *calc(y[ix], pr[-1][ix], w[ix])]
        )
    sub.append(
        [cohort, "Unweighted", len(y), sum(y), *calc(y, pr[-1], np.ones(len(y)))]
    )
met = save("metrics", metrics, "Cohort Model N Events Rate Mean AUC AP Brier")
calib = save("calibration", cal, "Cohort Model Bin N Score Observed")
subs = save("sensitivity", sub, "Cohort Group N Events Rate Mean AUC AP Brier")
thr = save(
    "thresholds", thresholds, "Cohort Cut Count Flag Sens Spec PPV FP1000 FN1000"
)


# %% 05 | Design-based uncertainty in the 2023 sample
# Each state + sequence is a respondent PSU. Retain zeros outside domain.
def auc_if(t, p, w):
    v = np.unique(p, return_inverse=True)[1]
    yes = np.bincount(v, weights=t * w)
    no = np.bincount(v, weights=(1 - t) * w)
    l = (no.cumsum() - 0.5 * no) / no.sum()
    r = (yes.sum() - yes.cumsum() + 0.5 * yes) / yes.sum()
    a = np.dot(yes, l) / yes.sum()
    assert np.isclose(a, roc_auc_score(t, p, sample_weight=w))
    return a, w * (t * (l[v] - a) / yes.sum() + (1 - t) * (r[v] - a) / no.sum())


def design(c):
    yr = 2023
    a = raw[yr]
    v = np.zeros(len(a))
    v[tem.index] = c
    _, iv, n = np.unique(a.Stratum, return_inverse=True, return_counts=True)
    z = np.bincount(iv, weights=v)
    q = np.bincount(iv, weights=v * v)
    return np.sqrt(np.sum((q - z**2 / n) * n / np.maximum(n - 1, 1)) + q[n == 1].sum())


t = tem.Y.values
w = weights(tem)
ci = []


def add(k, a, z):
    se = design(z)
    ci.append([k, a, se, a - 1.96 * se, a + 1.96 * se])


A = []
for name, p in zip(names, future):
    A.append(auc_if(t, p, w))
    add(name, *A[-1])
add("AUC tree minus logistic", A[-1][0] - A[-2][0], A[-1][1] - A[-2][1])
for lab, v in [
    ("Recurrence", t),
    ("Brier tree minus logistic", (t - future[-1]) ** 2 - (t - future[-2]) ** 2),
    ("Tree score minus observed", future[-1] - t),
]:
    a = np.average(v, weights=w)
    add(lab, a, w * (v - a) / w.sum())
unc = save("intervals", ci, "Metric Estimate SE Lower Upper")
# %% 06 | Reduced-model evaluation in Brazil and secondary balance analysis
hb = fetch(
    "BDSinfo.xlsx",
    "https://physionet.org/files/hbedb/1.0.0/BDSinfo.xlsx",
    "50054c31c9a1ff349bf1ec17fc48f9703d89c135f4a12b5d4ff39d1222b2152c",
)
h = pd.read_excel(hb)
assert (
    h.groupby("Subject")[["Age", "Gender", "BMI", "Best_T", "Falls12m"]]
    .nunique(dropna=False)
    .max()
    .max()
    == 1
)
h = h.drop_duplicates("Subject")
h = h[h.Age >= 45].copy()
assert h[["Age", "Gender", "BMI", "Best_T", "Falls12m"]].notna().all().all()
H = np.column_stack([np.minimum(80, np.floor(h.Age)), h.Gender == "F", h.BMI])
hy = (h.Falls12m >= 2).to_numpy(int)
brazil = []
for j in [0, 1]:
    k = j + 2
    p = models[j].predict_proba(((H - sc.mean_[:3]) / sc.scale_[:3])[:, :k])[:, 1]
    for l, mask in [("45+", h.Age >= 45), ("45-79", h.Age < 80)]:
        brazil.append(
            [
                names[j],
                l,
                sum(mask),
                hy[mask].sum(),
                *calc(hy[mask], p[mask], np.ones(sum(mask))),
            ]
        )
br = save("brazil", brazil, "Model Ages N Events Rate Mean AUC AP Brier")
hbrows = []
for i in [0, 1]:
    g = h.Best_T[hy == i]
    hbrows.append([i, len(g), *g.quantile([0.25, 0.5, 0.75])])
hbsummary = save("balance", hbrows, "Recurrent N Q1 Median Q3")
print(binomtest(int(hy.sum()), len(hy)).proportion_ci())
# %% 07 | Exact TreeSHAP on fixed sample from the later survey
sample = tem.sample(n=5000, random_state=352)
matrix = xgb.DMatrix(sample[features].fillna(med).values)
booster = tree.get_booster()
phi = booster.predict(matrix, pred_contribs=True)
diff = np.abs(phi.sum(1) - booster.predict(matrix, output_margin=True)).max()
assert diff < 1e-4
print("Largest SHAP residual", diff)
importance = save(
    "shap",
    [
        [c, np.average(abs(phi[:, j]), weights=sample.Weight)]
        for j, c in enumerate(features)
    ],
    "Feature MeanAbs",
).sort_values("MeanAbs", ascending=False)
print(importance.head(8))
# %% 08 | Plot inputs and exports
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

navy, teal, orange, blue = "#163654", "#00746B", "#B64920", "#497DB0"
cm = LinearSegmentedColormap.from_list(
    "pool", ["#f0f7fa", "#9ed8ce", "#167b79", "#133854"]
)
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#b0c4cc",
        "text.color": navy,
        "axes.labelcolor": navy,
        "axes.titleweight": "bold",
        "svg.fonttype": "none",
        "legend.frameon": False,
    }
)


def pair(height=3.35):
    return plt.subplots(1, 2, figsize=(10, height), layout="constrained")[1]


def finish(n):
    for ext in ["svg", "png", "pdf"]:
        plt.savefig(out / f"F{n:02}.{ext}", dpi=220, bbox_inches="tight")
    plt.close()


def compare(ax, labels, arr, title, unit):
    for j, c in enumerate([navy, teal]):
        ax.bar(
            np.arange(len(labels)) + (2 * j - 1) * 0.185,
            arr[j],
            0.37,
            color=c,
            label=["2020", "2023"][j],
        )
    ax.set(xticks=np.arange(len(labels)), xticklabels=labels, title=title, ylabel=unit)
    ax.legend()


# %% 09 | Raw response codes, exclusions and missingness
a, b = pair()
compare(
    a,
    ["None", "1–76", "Blank", "77 / 99"],
    [
        [
            sum(x.Falls == 88) / 1000,
            sum(x.Falls.between(1, 76)) / 1000,
            x.Falls.isna().sum() / 1000,
            x.Falls.isin([77, 99]).sum() / 1000,
        ]
        for x in raw.values()
    ],
    "A   Raw fall responses",
    "Records (thousands)",
)
compare(
    b,
    ["Raw", "Valid count", "Age 45+", "Recurrent"],
    [
        [
            v.Total / 1000,
            (v.Eligible + v.Under45) / 1000,
            v.Eligible / 1000,
            v.Events / 1000,
        ]
        for v in flow.itertuples()
    ],
    "B   Sequential restrictions",
    "Records (thousands)",
)
b.legend(loc="upper right", fontsize=8)
a.legend(loc="upper right", fontsize=8)
finish(1)
a, b = pair()
order = missing.groupby("Feature").Fraction.mean().nlargest(7).index[::-1]
for i, c in enumerate([navy, teal]):
    g = missing[missing.Year == [2020, 2023][i]].set_index("Feature").loc[order]
    a.barh(
        np.arange(7) + 0.17 * (2 * i - 1),
        100 * g.Fraction,
        0.34,
        color=c,
        label=str([2020, 2023][i]),
    )
a.set(
    yticks=range(7),
    yticklabels=order,
    title="A   Missing before imputation",
    xlabel="Eligible respondents (%)",
)
a.legend(loc="lower right")
for i, (d, col) in enumerate([(dev, navy), (tem, teal)]):
    vals = [
        d[features].isna().any(axis=1).mean(),
        d[features].fillna(med).isna().any(axis=1).mean(),
    ]
    assert vals[1] == 0
    b.plot([0, 1], np.array(vals) * 100, "o-", color=col, label=str([2020, 2023][i]))
    b.text(0.03, vals[0] * 100 + 0.65 + 1.25*i, f"{[2020,2023][i]}   {vals[0]*100:.2f}%", color=col)
b.set(
    xticks=[0, 1],
    xticklabels=["Before", "After"],
    ylabel="Rows with missing inputs (%)",
    title="B   Training medians applied",
    ylim=(-0.6, 17),
)
b.legend()
finish(2)
# %% 10 | Weighted recurrence, injury and functional profiles
a, b = pair()
compare(
    a,
    ["0", "1", "2", "3", "4", "5+"],
    freq.Share.values.reshape(2, 6) * 100,
    "A   Number of falls",
    "Weighted share (%)",
)
compare(
    b,
    ["One fall", "Recurrent"],
    injury.Proportion.values.reshape(2, 2) * 100,
    "B   At least one qualifying injury",
    "Weighted share of known responses (%)",
)
b.set_ylim(0, 65)
b.legend(ncol=2)
finish(3)
a, b = pair()
for yr, c in [(2020, navy), (2023, teal)]:
    g = summary[summary.Year == yr]
    a.plot(
        g.Group.values[-4:], 100 * g.Weighted.values[-4:], "o-", label=str(yr), color=c
    )
    b.plot(
        ["Female", "Male", "All"],
        100 * g.Weighted.values[[1, 2, 0]],
        "o",
        label=str(yr),
        color=c,
        ms=9,
    )
for ax, ti in zip([a, b], ["A   Age group", "B   Recorded sex"]):
    ax.set(ylim=(9, 17), ylabel="Weighted recurrence (%)", title=ti)
    ax.legend(ncol=2)
finish(4)
a, b = pair(3)
for ax, yr in zip([a, b], [2020, 2023]):
    z = heat[heat.Year == yr].Rate.values.reshape(4, 5) * 100
    ax.pcolormesh(np.arange(6)-0.5,np.arange(5)-0.5,z,cmap=cm,vmin=0,vmax=45)
    ax.invert_yaxis()
    ax.set(
        xticks=range(5),
        xticklabels=["Excellent", "Very good", "Good", "Fair", "Poor"],
        yticks=range(4),
        yticklabels=["45–54", "55–64", "65–74", "75+"],
        title=f"{yr}   Recurrence by self-rated health",
    )
    ax.tick_params(labelsize=9)
    for (i, j), v in np.ndenumerate(z):
        ax.text(
            j,
            i,
            f"{v:.1f}%",
            ha="center",
            va="center",
            color="white" if v > 22 else navy,
        )
finish(5)
a, b = pair(4)
for ax, yr in zip([a, b], [2020, 2023]):
    z = (
        profile[profile.Year == yr].pivot(
            index="Feature", columns="Level", values="Rate"
        )
        * 100
    )
    ax.hlines(z.index, z[0], z[1], color="#9fbac4")
    for j, c in enumerate([navy, orange]):
        ax.scatter(z[j], z.index, c=c, label=["Absent", "Present"][j])
    ax.set(
        xlim=(0, 50),
        title=f"{yr}   Functional and health indicators",
        xlabel="Weighted recurrence (%)",
    )
    ax.legend(ncol=2, fontsize=8, loc="lower right", bbox_to_anchor=(1, -0.31))
finish(6)
# %% 11 | Ranking, calibration and operational trade-offs
a, b = pair(3.75)
for i, (p, c) in enumerate(zip(future, [blue, orange, navy, teal])):
    f, r, _ = roc_curve(t, p, sample_weight=w)
    prec, rec, _ = precision_recall_curve(t, p, sample_weight=w)
    for ax, u, v in [(a, f, r), (b, rec, prec)]:
        ax.plot(u, v, label=names[i], color=c, lw=1.6, ls=[":", "--", "-.", "-"][i])
a.plot([0, 1], [0, 1], ":", color="grey")
b.axhline(np.average(t, weights=w), ls=":", color="grey")
a.set(title="A   2023 ROC", xlabel="False positive rate", ylabel="Sensitivity")
a.legend(loc="lower right", fontsize=8)
b.set(title="B   2023 precision and recall", xlabel="Recall", ylabel="Precision")
b.legend(fontsize=8)
finish(7)
a, b = pair()
for ax, l in [(a, "Internal"), (b, "Temporal")]:
    ax.plot([0, 0.55], [0, 0.55], ":", color="grey")
    for name, c, m in zip(names[2:], [navy, teal], ["s", "o"]):
        g = calib[(calib.Cohort == l) & (calib.Model == name)]
        ax.plot(g.Score, g.Observed, marker=m, lw=1.3, ms=5, color=c, label=name)
    ax.set(
        title=l + "   |   Calibration",
        xlabel="Mean score",
        ylabel="Observed proportion",
    )
    ax.legend()
finish(8)
a, b = pair()
g = thr.tail(4)
for k, label, c in [
    ("Sens", "Sensitivity", teal),
    ("Spec", "Specificity", navy),
    ("PPV", "Precision", orange),
]:
    a.plot(g.Cut, 100 * g[k], "o-", label=label, color=c)
a.set(
    title="A   2023 threshold trade-offs",
    xlabel="Illustrative cut point",
    ylabel="Weighted percentage",
    xticks=g.Cut,
    ylim=(0, 105),
)
a.legend(fontsize=8, loc="lower center", ncol=3)
for i, (k, c) in enumerate([("FP1000", orange), ("FN1000", navy)]):
    b.bar(
        np.arange(4) + 0.18 * (2 * i - 1),
        g[k],
        0.36,
        color=c,
        label=["False positives", "Missed cases"][i],
    )
b.set(
    title="B   Errors per 1,000 respondents",
    xticks=range(4),
    xticklabels=g.Cut,
    xlabel="Illustrative cut point",
)
b.legend()
finish(9)
# %% 12 | Explainability and geographic limits
a, b = pair(3.8)
imp = importance.head(8).iloc[::-1]
a.barh(imp.Feature, imp.MeanAbs, color=teal)
a.set(title="A   Mean absolute TreeSHAP", xlabel="Contribution magnitude (log odds)")
for i, col in enumerate(imp.Feature):
    v = phi[:, features.index(col)]
    x = sample[col].fillna(med[col]).values
    ix = np.random.default_rng(i).choice(len(v), 800, replace=False)
    b.scatter(
        v[ix],
        i + np.random.default_rng(i).normal(0, 0.115, len(ix)),
        s=5,
        c=x[ix],
        cmap="coolwarm",
        alpha=0.38,
        linewidth=0,
    )
b.axvline(0, c="gray", ls=":")
b.set(
    title="B   Blue = low value, red = high",
    yticks=range(8),
    yticklabels=imp.Feature,
    xlabel="Signed contribution (log odds)",
)
finish(10)
a, b = pair()
g = subs[subs.Cohort == "Temporal"].head(4)
a.scatter(g.Group, g.AUC, s=60, color=teal)
a.axhline(met.AUC.iloc[-1], ls=":", color=navy)
a.set(title="A   XGBoost discrimination", ylabel="2023 AUC", ylim=(0.70, 0.85))
for j, (k, c) in enumerate([("Rate", navy), ("Mean", orange)]):
    b.bar(
        np.arange(4) + 0.18 * (2 * j - 1),
        100 * g[k],
        0.36,
        color=c,
        label=["Observed", "Mean score"][j],
    )
b.set(
    title="B   Group averages",
    xticks=range(4),
    xticklabels=g.Group,
    ylabel="Weighted percentage",
    ylim=(0, 19),
)
b.legend(ncol=2, fontsize=9)
finish(11)
a, b = pair()
vals = br[br.Ages == "45+"]
a.bar(
    ["Observed", "Age + sex", "Add BMI"],
    [5, *list(100 * vals.Mean)],
    color=[navy, orange, orange],
)
a.set(title="A   Brazil • 80 adults aged 45+", ylabel="Percentage", ylim=(0, 17))
for i, c in enumerate([navy, orange]):
    v = h.Best_T[hy == i].values
    b.scatter(np.random.default_rng(i).normal(i, 0.06, len(v)), v, alpha=0.66, color=c)
    b.hlines(np.median(v), i - 0.24, i + 0.24, color=teal, lw=3)
b.set(
    xticks=[0, 1],
    xticklabels=["0–1 fall (76)", "2+ falls (4)"],
    ylabel="Mini-BESTest total",
    title="B   Balance scores and medians",
    ylim=(-1, 29),
)
finish(12)


print("All tables and plots are in",out.resolve())
if (root/'src'/'build_dashboard.py').exists():
    import runpy
    runpy.run_path(str(root/'src'/'build_dashboard.py'),run_name='__main__')
    print("Dashboard:",out/'Dashboard-AR.html')
''')

# %% 03  Project/analysis/benchmark/code/benchmark.py
SOURCES['Project/analysis/benchmark/code/benchmark.py'] = ("8a490faf5366836c941bee53d0162af1dcf051dc493b37ac66492df835dd02d8", r'''"""Supplement to Falls.py. Run from the project folder with Python 3.12."""
from pathlib import Path
import os, json, time, threading, gc, hashlib, sys
from importlib.metadata import version
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[k]="3"
import numpy as np, pandas as pd, psutil
from sklearn import set_config
set_config(working_memory=128)
from sklearn.metrics import (roc_auc_score,average_precision_score,
    brier_score_loss,confusion_matrix,roc_curve,precision_recall_curve)
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.inspection import permutation_importance
from imblearn.under_sampling import RandomUnderSampler
from imblearn.over_sampling import RandomOverSampler, SMOTENC
from xgboost import XGBClassifier
import xgboost as xgb
from lightgbm import LGBMClassifier
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"]="none"
import matplotlib.pyplot as plt
MODE="full"
if MODE not in ("quick","compare","cv","balance","full"): raise ValueError(MODE)
QUICK=MODE=="quick"
root=Path(__file__).resolve().parent
source=root/"Falls.py"
started=time.perf_counter()
out=Path(os.environ["RESULT_ROOT"])/"benchmark"
out.mkdir(parents=True,exist_ok=True)
os.environ["FALLS_OUT"]=str(out/"audit")
# Reuse the project's checksum checks, field positions, recoding and exclusions.
prefix,marker,_=source.read_text(encoding="utf-8").partition("# %% 03 | Frozen specifications")
if not marker: raise RuntimeError("Expected the verified Falls.py with the section 03 marker")
ctx={"__file__":str(source),"__name__":"brfss_inputs"}
exec(compile(prefix,str(source),"exec"),ctx)
dev,tem,cols=[ctx[k] for k in ("dev","tem","features")]
assert len(cols)==17 and (len(dev),int(dev.Y.sum()),len(tem),int(tem.Y.sum()))==(260037,36102,288978,40709)
assert not set(cols)&{"Falls","Inj","Y","Weight"}
manifest={"xgboost":xgb.__version__,"mode":MODE,"input_script_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
 "features":cols,"python":sys.version,"seed":42,"packages":{p:version(p) for p in
 ["pandas","scikit-learn","numpy","imbalanced-learn","lightgbm","psutil"]}}
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
strata=ctx["raw"][2023].Stratum.to_numpy()
assert np.isfinite(strata).all()
_,iv,nstr=np.unique(strata,return_inverse=True,return_counts=True)
iv=iv.ravel()
del ctx
gc.collect()
def models(seed):
    return dict(LR=LogisticRegression(C=1,max_iter=1000,tol=1e-8),
        CART=DecisionTreeClassifier(max_depth=8,min_samples_leaf=75,random_state=seed),
        RF=RandomForestClassifier(n_estimators=120,max_depth=14,min_samples_leaf=15,n_jobs=3,random_state=seed),
        GNB=GaussianNB(),
        XGB=XGBClassifier(n_estimators=160,max_depth=4,learning_rate=.05,min_child_weight=20,
            subsample=.9,colsample_bytree=.9,random_state=seed,n_jobs=3,tree_method="hist"),
        LGBM=LGBMClassifier(n_estimators=160,num_leaves=16,learning_rate=.05,n_jobs=3,
            random_state=seed,verbosity=-1,deterministic=True,force_col_wise=True))
def divide(a,b):
    return a/b if b else np.nan
def assess(y,s,w,cut):
    tn,fp,fn,tp=confusion_matrix(y,s>=cut,labels=[0,1],sample_weight=w).ravel()
    se=divide(tp,tp+fn)
    sp=divide(tn,tn+fp)
    total=w.sum()
    chance=((tn+fp)*(tn+fn)+(tp+fn)*(tp+fp))/total**2
    return dict(kappa=divide((tp+tn)/total-chance,1-chance),
        F2=divide(5*tp,5*tp+4*fn+fp),GMean=np.sqrt(se*sp),
        NPV=divide(tn,tn+fn),FNR=1-se,FPR=1-sp,TN=tn,FP=fp,FN=fn,TP=tp,accuracy=(tp+tn)/sum(w),
        balanced=(se+sp)/2,recall=se,specificity=sp,precision=divide(tp,tp+fp),
        F1=divide(2*tp,2*tp+fp+fn),MCC=divide(tp*tn-fp*fn,np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))))
def fit_timed(m,X,y,w):
    proc=psutil.Process()
    rss=lambda:proc.memory_info().rss/2**20
    base=rss()
    peak=[base]
    stop=threading.Event()
    def sample():
        while not stop.wait(.05): peak[0]=max(peak[0],rss())
    thread=threading.Thread(target=sample,daemon=True)
    thread.start()
    t=time.perf_counter()
    try: m.fit(X,y,sample_weight=w)
    finally:
        elapsed=time.perf_counter()-t
        stop.set()
        thread.join()
    return dict(seconds=elapsed,baseline_MiB=base,peak_MiB=max(peak[0],rss()))
audit=[]
records=[]
def interval(influence):
    v=np.zeros(len(strata))
    v[tem.index]=influence
    a=np.bincount(iv,weights=v)
    b=np.bincount(iv,weights=v*v)
    var=np.sum(np.maximum(0,b-a*a/nstr)*nstr/np.maximum(1,nstr-1))+b[nstr==1].sum()
    return 1.96*np.sqrt(var)
def extra(z,s,q,fold,tag,info):
    loss=(s-z)**2
    pc=np.clip(s,1e-15,1-1e-15)
    info["logloss"]=np.average(-z*np.log(pc)-(1-z)*np.log1p(-pc),weights=q)
    ids=np.minimum((10*s).astype(int),9)
    info["ECE10"]=abs(np.bincount(ids,weights=q*(s-z),minlength=10)).sum()/q.sum()
    if fold: return
    v=np.unique(s,return_inverse=True)[1].ravel()
    pos=np.bincount(v,weights=q*z)
    neg=np.bincount(v,weights=q*(1-z))
    l=(neg.cumsum()-.5*neg)/neg.sum()
    r=(pos.sum()-pos.cumsum()+.5*pos)/pos.sum()
    auc=info["auc"]
    assert np.isclose(np.dot(l,pos)/pos.sum(),auc)
    for name,x in [("auc",q*(z*(l[v]-auc)/pos.sum()+(1-z)*(r[v]-auc)/neg.sum())),
                   ("brier",q*(loss-info["brier"])/q.sum())]:
        margin=interval(x)
        info[name+"_lo95"]=info[name]-margin
        info[name+"_hi95"]=info[name]+margin
    # Exploratory utility for recalled status only. Uncalibrated arms require caution.
    cuts=np.arange(1,51)/100
    net=[]
    for t0 in cuts:
        net.append(np.average((s>=t0)*(z-(1-z)*t0/(1-t0)),weights=q))
    prev=info["prevalence"]
    allflag=prev-(1-prev)*cuts/(1-cuts)
    pd.DataFrame({"cut":cuts,"model":net,"all":allflag,"none":0}).to_csv(out/(tag+"_utility.csv"),index=False)
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    ax.plot(cuts,net,label=tag)
    ax.plot(cuts,allflag,ls="--",label="Flag all")
    ax.axhline(0,color="grey",label="Flag none")
    ax.set(xlabel="Threshold",ylabel="Net benefit per respondent",title="Exploratory utility for reported history")
    ax.legend()
    fig.savefig(out/(tag+"_utility.pdf"))
    fig.savefig(out/(tag+"_utility.svg"))
    plt.close(fig)
def plot_balance():
    a=pd.DataFrame(audit)
    a.to_csv(out/"training_balance.csv",index=False)
    a=a[a.fold==0]
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,cols2,title in zip(axes,[["n0","n1"],["w0","w1"]],["Training rows","Share of total training weight"]):
        x,y=[a[k].to_numpy(float) for k in cols2]
        if cols2[0]=="w0":
            x,y=100*x/(x+y),100*y/(x+y)
        ax.barh(a.arm,x,color="#1C4661",label="0 or 1 fall")
        ax.barh(a.arm,y,left=x,color="#008777",label="2+ falls")
        ax.invert_yaxis()
        ax.set_title(title)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.12),ncol=2)
    fig.savefig(out/"balance.pdf")
    fig.savefig(out/"balance.svg")
    plt.close(fig)
checkpoints=out/"checkpoints"
checkpoints.mkdir(exist_ok=True)
def checkpoint(tag):
    path=checkpoints/(tag+".csv")
    tmp=path.with_suffix(".tmp")
    pd.DataFrame(records[-4:]).to_csv(tmp,index=False)
    tmp.replace(path)
def evaluate(tr,va,fold):
    seed=42 if fold==0 else 42+fold
    med=tr[cols].median()
    # Keep all categorical imputations on the original scale.
    cat=[1,3]+list(range(6,17))
    for j in cat:
        if med.iloc[j] not in tr[cols[j]].dropna().unique():
            med.iloc[j]=tr[cols[j]].mode().iloc[0]
    X=tr[cols].fillna(med).to_numpy(float)
    V=va[cols].fillna(med).to_numpy(float)
    y=tr.Y.to_numpy(int)
    z=va.Y.to_numpy(int)
    w=tr.Weight.to_numpy(float)/tr.Weight.mean()
    q=va.Weight.to_numpy(float)/va.Weight.mean()
    assert np.isfinite(X).all() and np.isfinite(V).all()
    for arm in (["survey"] if MODE in ("quick","compare","cv") else ["survey","raw","weighted","ROS","RUS","SMOTENC"]):
        t=time.perf_counter()
        scaler=StandardScaler().fit(X,sample_weight=w if arm=="survey" else None)
        A=scaler.transform(X)
        B=scaler.transform(V)
        b=y
        u=w if arm=="survey" else np.ones(len(y))
        if arm=="weighted": u=len(y)/(2*np.bincount(y)[y])
        if arm in ("ROS","RUS","SMOTENC"):
            sampler=RandomOverSampler(random_state=seed) if arm=="ROS" else SMOTENC(
                categorical_features=cat,k_neighbors=5,random_state=seed)
            if arm=="RUS": sampler=RandomUnderSampler(random_state=seed,replacement=False)
            A,b=sampler.fit_resample(A,y)
            u=np.ones(len(b))
            assert np.bincount(b)[0]==np.bincount(b)[1]
        prep=time.perf_counter()-t
        before=np.bincount(y)
        after=np.bincount(b)
        mass=np.bincount(b,weights=u)
        audit.append(dict(arm=arm,fold=fold,before0=before[0],before1=before[1],
            n0=after[0],n1=after[1],w0=mass[0],w1=mass[1]))
        pd.DataFrame(audit).to_csv(out/"training_balance.csv",index=False)
        for key,m in models(seed).items():
            if QUICK and key not in ("LR","XGB"): continue
            tag=f"{fold}_{arm}_{key}"
            path=checkpoints/(tag+".csv")
            if path.exists():
                old=pd.read_csv(path)
                assert len(old)==4 and old.cut.tolist()==[.1,.2,.3,.5]
                records.extend(old.to_dict("records"))
                print("Resumed",tag,flush=True)
                continue
            print("Fitting",fold,arm,key,flush=True)
            # Standardization is needed for LR and for mixed-type neighbor search.
            U,D=(A,B) if key=="LR" else (scaler.inverse_transform(A),V)
            timing=fit_timed(m,U,b,u)
            s=m.predict_proba(D)[:,1].astype(float)
            assert len(s)==len(z) and np.isfinite(s).all()
            tag=f"{fold}_{arm}_{key}"
            info=dict(fold=fold,arm=arm,model=key,n_train=len(b),events_train=int(b.sum()),
                n_eval=len(z),events_eval=int(z.sum()),shared_preparation_s=prep,**timing,
                auc=roc_auc_score(z,s,sample_weight=q),ap=average_precision_score(z,s,sample_weight=q),
                brier=brier_score_loss(z,s,sample_weight=q),mean=np.average(s,weights=q),
                prevalence=np.average(z,weights=q))
            extra(z,s,q,fold,tag,info)
            for cut in [.1,.2,.3,.5]:
                rates=assess(z,s,q,cut)
                counts=assess(z,s,np.ones(len(z)),cut)
                records.append(dict(**info,cut=cut,**rates,**{"raw_"+k:int(counts[k]) for k in ("TN","FP","FN","TP")}))
            pd.DataFrame(records).to_csv(out/"metrics.csv",index=False)
            if fold:
                checkpoint(tag)
                continue
            f,r,_=roc_curve(z,s,sample_weight=q)
            pr,re,_=precision_recall_curve(z,s,sample_weight=q)
            bins=np.array_split(np.argsort(s),10)
            cal=np.array([[np.average(s[i],weights=q[i]),np.average(z[i],weights=q[i])] for i in bins])
            pd.DataFrame(cal,columns=["score","observed"]).to_csv(out/(tag+"_cal.csv"),index=False)
            fig,ax=plt.subplots(1,4,figsize=(16,3.8),layout="constrained")
            for a,x,y1,title,xl,yl in [(ax[0],f,r,"ROC","False positive rate","Sensitivity"),
                    (ax[1],re,pr,"Precision and recall","Recall","Precision"),
                    (ax[2],*cal.T,"Calibration","Mean score","Observed rate")]:
                a.plot(x,y1,color="#006D68")
                a.set(title=title,xlabel=xl,ylabel=yl,xlim=(0,1),ylim=(0,1))
            ax[1].axhline(info["prevalence"],ls=":",color="grey")
            for j in [0,2]: ax[j].plot([0,1],[0,1],":",color="grey")
            cm=confusion_matrix(z,s>=.2,labels=[0,1])
            for (i,j),n in np.ndenumerate(cm):
                ax[3].add_patch(plt.Rectangle((j,i),1,1,color="#DAF1EC" if i==j else "#FBE5D6"))
                ax[3].text(j+.5,i+.5,f"{n:,}",ha="center",va="center")
            ax[3].set(xlim=(0,2),ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],
                xticklabels=["0","1"],yticklabels=["0","1"],xlabel="Assigned",ylabel="Reported",
                title="Raw counts at 0.20")
            fig.suptitle(f"BRFSS 2023   |   {arm}   |   {key}")
            fig.savefig(out/(tag+".pdf"))
            fig.savefig(out/(tag+".svg"))
            plt.close(fig)
            if arm=="survey" and MODE in ("cv","full"):
                idx=np.random.default_rng(352).choice(len(z),5000,replace=False)
                imp=permutation_importance(m,D[idx],z[idx],sample_weight=q[idx],scoring="roc_auc",
                    random_state=42,n_repeats=5,n_jobs=1)
                frame=pd.DataFrame(dict(feature=cols,auc_drop=imp.importances_mean,sd=imp.importances_std))
                if key=="XGB":
                    dm=xgb.DMatrix(D[idx])
                    booster=m.get_booster()
                    phi=booster.predict(dm,pred_contribs=True)
                    assert np.allclose(phi.sum(1),booster.predict(dm,output_margin=True),atol=1e-4)
                    frame["mean_abs_shap"]=np.average(abs(phi[:,:-1]),weights=q[idx],axis=0)
                frame.to_csv(out/(tag+"_importance.csv"),index=False)
            checkpoint(tag)
        del A,B
if MODE in ("cv","full"):
    splitter=StratifiedKFold(5,shuffle=True,random_state=42)
    for fold,(a,b) in enumerate(splitter.split(dev,dev.Y),1):
        assert not np.intersect1d(a,b).size
        evaluate(dev.iloc[a],dev.iloc[b],fold)
evaluate(dev,tem,0)
df=pd.DataFrame(records)
df.to_csv(out/"metrics.csv",index=False)
expected={"quick":2,"compare":6,"balance":36,"cv":36,"full":216}[MODE]
assert len(df)==expected*4 and not df.duplicated(["fold","arm","model","cut"]).any()
if MODE in ("cv","full"):
    cv=df[(df.fold>0)&(df.cut==.2)].groupby(["arm","model"])
    assert cv.size().eq(5).all()
    cv[["auc","ap","brier","F1","F2","MCC","kappa","GMean","logloss","ECE10"]].agg(["mean","std"]).to_csv(out/"cv_summary.csv")
summary=df[(df.fold==0)&(df.cut==.2)].sort_values("ap",ascending=False)
summary.to_csv(out/"temporal.csv",index=False)
print(summary[["arm","model","auc","ap","brier","F1","MCC","seconds"]].to_string(index=False))
if MODE in ("balance","full"): plot_balance()
elapsed=time.perf_counter()-started
(out/"COMPLETE.txt").write_text(f"{MODE}: {expected} fits, {elapsed:.1f} s including preparation. Fold 0 = 2023 evaluation.")
print("Finished",out)
''')

# %% 04  Project/analysis/calibration/run.py
SOURCES['Project/analysis/calibration/run.py'] = ("c015fc12e2901284da88db982c71816fe9d8facba7a82845e3e999ed53ea3369", r'''"""Rebuild in rerun/ without overwriting the supplied evidence."""
import os,subprocess,sys,hashlib,shutil,json
from pathlib import Path
base=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError("Run without -O")
dest=base/'rerun'
dest.mkdir(exist_ok=True)
steps=['fit.py','develop.py','evaluate.py','crosscheck.py','matched.py','verify.py','graphics.py']
files=[*steps,'report.py','common.py','requirements.txt',*['source/'+x.name for x in (base/'source').iterdir() if x.is_file()]]
identity={s:hashlib.sha256((base/s).read_bytes()).hexdigest() for s in files}
identity['python']=sys.version
from importlib.metadata import version
for mod in ['numpy','scipy','pandas','scikit-learn','imbalanced-learn','lightgbm','psutil']:
 identity[mod]=version(mod)
import xgboost
identity['xgb']=xgboost.__version__
mark=dest/'inputs.json'
if mark.exists() and json.loads(mark.read_text())!=identity:raise RuntimeError("Use a fresh copy after software or code changes.")
mark.write_text(json.dumps(identity,indent=2))
for s in files:
 (dest/s).parent.mkdir(exist_ok=True)
 shutil.copyfile(base/s,dest/s)
if 'FALLS_DATA' in os.environ:os.environ['FALLS_DATA']=str(Path(os.environ['FALLS_DATA']).resolve())
for s in steps:
 print('Starting',s,flush=True)
 subprocess.run([sys.executable,s],cwd=dest,check=True)
print('Complete. See',dest/'Phase1-Report.pdf')
''')

# %% 05  Project/analysis/features/run.py
SOURCES['Project/analysis/features/run.py'] = ("06c1e4e815cb7bd7eb9d819482392dddfb9e42b863cf026aa4d2ce510ab99d2e", r'''from pathlib import Path
import os,sys,subprocess,shutil
root=Path(__file__).resolve().parent
dest=root/'rerun'
dest.mkdir()
if 'FALLS_DATA' in os.environ:os.environ['FALLS_DATA']=str(Path(os.environ['FALLS_DATA']).resolve())
shutil.copytree(root/'source',dest/'source')
for f in root.glob('*.py'):shutil.copy2(f,dest/f.name)
(dest/'results').mkdir()
for name in ['prepare','describe','interaction','train','drop','analyze','sensitivity','explain','verify','report']:
 print(name,flush=True)
 subprocess.run([sys.executable,name+'.py'],cwd=dest,check=True)
''')

# %% 06  Project/audit/bias.py
SOURCES['Project/audit/bias.py'] = ("62866d49ffd55ac702f857e2e896c9d3e2156c59768b6c5186a0ffe9bb6f894d", r'''"""Audit the Phase 1 operating rule from its out-of-sample scores. No respondent output."""
from pathlib import Path
import numpy as np,pandas as pd,sys,zipfile,os,json
from scipy.special import expit,logit
from scipy.stats import norm
from sklearn.metrics import roc_auc_score
cal,feat,raw,dest=map(Path,sys.argv[1:5])
dest.mkdir(exist_ok=True,parents=True)
t=pd.read_pickle(feat/'private/2023.pkl')
d=np.load(cal/'private/benchmark/design.npz')
assert np.array_equal(d['idx'],t.index) and np.array_equal(d['z'],t.Y)
y=d['z'];w=d['q']/d['q'].mean()
n=d['nstr'];idx=d['iv'][d['idx']]
def se(x):
 a=np.bincount(idx,weights=x,minlength=len(n));b=np.bincount(idx,weights=x*x,minlength=len(n))
 return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def est(x,u):
 a=np.average(x,weights=u)
 return a,u*(x-a)/u.sum()
with zipfile.ZipFile(raw/'LLCP2023ASC.zip') as z,z.open(z.namelist()[0]) as f:
 race=np.fromiter((int(row[1470:1472]) for row in f),int)
assert np.bincount(race)[1:].tolist()==[321255,33461,12244,6930,43382,16051]
race=race[t.index]
imp=t.iloc[:,:17].isna().any(axis=1).to_numpy()
com=t[['Stroke','Arthritis','Depression','Diabetes']].sum(axis=1,skipna=False).to_numpy()
grp={'Recorded or imputed ethnicity':dict(zip(['White NH','Black NH','Asian NH','AI/AN NH','Hispanic','Other NH'],[race==i for i in range(1,7)])),'Clinical burden':{'0 conditions':com==0,'1 condition':com==1,'2+ conditions':com>=2,'Incomplete history':np.isnan(com)},'Feature availability':{'Complete':~imp,'Missing input':imp},'Mobility':{'No difficulty':t.Walking.values==0,'Difficulty':t.Walking.values==1,'Unreported':t.Walking.isna().values},'Recorded sex':{'Male':d['sex']==0,'Female':d['sex']==1}}
config=json.loads((cal/'results/platt_check.json').read_text())
cut=json.loads((cal/'results/policy.json').read_text())['threshold']
p0=np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy')
p=expit(config['intercept']+config['slope']*logit(np.clip(p0,1e-7,1-1e-7)))
assert ((p>=cut)&(y==1)).sum()==21656
rows=[];tests=[]
for method,prob,c in [('Uncalibrated',p0,.2),('Platt at fixed cutoff',p,.2),('Selected',p,cut)]:
 h=(prob>=c).astype(int)
 for typ,groups in grp.items():
  assert np.all(np.sum(list(groups.values()),axis=0)==1)
  ref={}
  for label,m in groups.items():
   u=w*m
   r=dict(method=method,dimension=typ,group=label,n=m.sum(),cases=y[m].sum(),share=u.sum()/w.sum(),missing=np.average(imp,weights=u),auc=roc_auc_score(y[m],prob[m],sample_weight=w[m]))
   for key,x,v in [('prevalence',y,u),('gap',prob-y,u),('sensitivity',h,y*u),('specificity',1-h,(1-y)*u),('precision',y,h*u),('flagged',h,u),('brier',(prob-y)**2,u)]:
    val,ic=est(x,v);s=se(ic)
    r.update({key:val,key+'_lo':val-1.96*s,key+'_hi':val+1.96*s})
    if label==next(iter(groups)):ref[key]=(val,ic)
    elif method=='Selected' and key in ('sensitivity','specificity','gap'):
     diff=val-ref[key][0];sd=se(ic-ref[key][1])
     tests.append(dict(group=label,reference=next(iter(groups)),metric=key,delta=diff,lo=diff-1.96*sd,hi=diff+1.96*sd,p=2*norm.sf(abs(diff)/sd)))
   rows.append(r)
x=pd.DataFrame(rows)
a=pd.DataFrame(tests).sort_values('p')
a['holm']=np.minimum(1,np.maximum.accumulate(a.p.values*np.arange(len(a),0,-1)))
x.to_csv(dest/'bias.csv',index=False);a.to_csv(dest/'bias_contrasts.csv',index=False)
print(x.query("method=='Selected'")[['group','n','cases','missing','prevalence','gap','sensitivity','specificity','precision']].round(4).to_string(index=False))
''')

# %% 07  Project/audit/explain.py
SOURCES['Project/audit/explain.py'] = ("75158e0e07bfd98be34cdfbec229e8e478bc78adf8528beaf3634f994614cc79", r'''"""Generate aggregate, signed local SHAP profiles for model errors."""
from pathlib import Path
import sys,os,json
cal,feat,dest=[Path(i).resolve() for i in sys.argv[1:4]]
sys.path.insert(0,str(feat))
from shared import *
X,V=impute(D,T)
m=model(42);m.load_model(feat/'private/XGB_Base.ubj')
s=m.predict_proba(V[base].to_numpy(float))[:,1]
assert np.allclose(s,np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy'))
co=json.loads((cal/'results/platt_check.json').read_text())
p=expit(co['intercept']+co['slope']*logit(np.clip(s.astype(float),1e-7,1-1e-7)))
t=json.loads((cal/'results/policy.json').read_text())['threshold']
ii=np.random.default_rng(502).choice(len(z),20000,replace=False)
dm=xgb.DMatrix(V[base].iloc[ii].to_numpy(float),nthread=2)
bo=m.get_booster()
phi=bo.predict(dm,pred_contribs=True).astype(float)
assert np.allclose(phi.sum(1),bo.predict(dm,output_margin=True),atol=1e-4)
phi*=co['slope'];phi[:,-1]+=co['intercept']
assert np.max(abs(expit(phi.sum(1))-p[ii]))<.0001
rows=[]
for k in range(4):
 mask=(2*z[ii]+(p[ii]>=t))==k
 vals=np.average(phi[mask],axis=0,weights=q[ii][mask])
 for col,val in zip(base+['Intercept'],vals):rows.append(dict(cell=['TN','FP','FN','TP'][k],n=mask.sum(),feature=col,mean_logit_contribution=val))
pd.DataFrame(rows).to_csv(dest/'signed_contributions.csv',index=False)
print('SHAP sum check passed')
''')

# %% 08  Extended/analysis/six.py
SOURCES['Extended/analysis/six.py'] = ("4eeeeba5cbc5b6295c2661d56aab3a78a4ad4842e5fc892284cbd61ce8212364", r'''"""Run from the project root after run.py full. Only aggregates are exported."""
from pathlib import Path
import sys,json
out=Path(__file__).resolve().parent/'results'
out.mkdir(exist_ok=True)
cal=Path('analysis/calibration/rerun').resolve()
feat=Path('analysis/features/rerun').resolve()
sys.path.insert(0,str(feat))
from shared import *
from sklearn.model_selection import train_test_split
ds=np.load(cal/'private/benchmark/design.npz')
assert np.array_equal(ds['y'],y) and np.array_equal(ds['z'],z)
def write(name,rows): pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
def fit(a,b):
 A,B=impute(D.iloc[a],b)
 M=model(42).fit(A[base].to_numpy(float),y[a],sample_weight=len(a)/(2*np.bincount(y[a])[y[a]]))
 return [M.predict_proba(i[base].to_numpy(float))[:,1] for i in [A,B]]
ids=ds['ids']
print(base,np.unique(ids),len(ids))
if 'learn' in sys.argv:
 rows=[]
 for i in np.unique(ids):
  tr=np.random.default_rng(42+int(i)).permutation(np.flatnonzero(ids!=i))
  v=np.flatnonzero(ids==i)
  for f in [.1,.25,.5,.75,1]:
   a=tr[:int(f*len(tr))]
   r,s=fit(a,D.iloc[v])
   rows.append(dict(fold=i,fraction=f,n=len(a),train=roc_auc_score(y[a],r,sample_weight=w[a]),held=roc_auc_score(y[v],s,sample_weight=w[v])))
   print(rows[-1])
 write('learning',rows)
if 'sets' in sys.argv:
 a,b=train_test_split(np.arange(len(y)),test_size=.30,random_state=941)
 c,h=np.array_split(b,2)
 _,s=fit(a,pd.concat([D.iloc[c],D.iloc[h],T]))
 u,v,t=np.split(s,[len(c),len(b)])
 nc=np.where(y[c],1-u,u)
 def qt(x):return np.sort(x)[int(np.ceil(.9*(len(x)+1)))-1]
 rows=[]
 for method,(l,r) in [('pooled',(qt(nc),)*2),('conditional',tuple(qt(nc[y[c]==k]) for k in (0,1)))]:
  for year,p,g in [(2020,v,y[h]),(2023,t,z)]:
   neg=p<=l;pos=1-p<=r;hit=np.where(g,pos,neg)
   rows.append(dict(method=method,year=year,train=len(a),cal=len(c),n=len(g),q0=l,q1=r,coverage=hit.mean(),negative=hit[g==0].mean(),positive=hit[g==1].mean(),both=(neg&pos).mean(),single=(neg^pos).mean(),empty=(~neg&~pos).mean(),size=(neg.astype(int)+pos).mean()))
 write('sets',rows)
if 'explain' in sys.argv or 'scores' in sys.argv:
 X,V=impute(D,T)
 m=model(42);m.load_model(feat/'private/XGB_Base.ubj')
 s=m.predict_proba(V[base].to_numpy(float))[:,1]
 assert np.allclose(s,np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy'))
 co=json.loads((cal/'results/platt_check.json').read_text())
 p=expit(co['intercept']+co['slope']*logit(np.clip(s.astype(float),1e-7,1-1e-7)))
 t=json.loads((cal/'results/policy.json').read_text())['threshold']
if 'explain' in sys.argv:
 ii=np.random.default_rng(593).choice(len(z),5000,replace=False)
 dm=xgb.DMatrix(V[base].iloc[ii].to_numpy(float),nthread=3)
 bo=m.get_booster()
 phi=bo.predict(dm,pred_contribs=True).astype(float)
 H=bo.predict(dm,pred_interactions=True).astype(float)
 assert np.allclose(phi.sum(1),bo.predict(dm,output_margin=True),atol=1e-4)
 assert np.allclose(H.sum(2),phi,atol=1e-5) and np.allclose(H,H.transpose(0,2,1),atol=1e-5)
 H*=co['slope'];phi*=co['slope']
 pairs=[];dep=[]
 for j,k in enumerate(base):
  for l in range(j):
   pairs.append(dict(first=base[l],second=k,strength=np.average(abs(H[:,l,j]+H[:,j,l]),weights=q[ii])))
  x=V[k].to_numpy()[ii]
  cut={'Age':[54,64,74],'BMI':[24.999,29.999,34.999],'Mental':[0,6,13],'Physical':[0,6,13]}.get(k)
  bins=np.digitize(x,cut,right=True) if cut else x
  for b in np.unique(bins):
   a=bins==b
   dep.append(dict(feature=k,group=b,n=a.sum(),value=np.average(phi[a,j],weights=q[ii][a]),lo=np.percentile(phi[a,j],10),hi=np.percentile(phi[a,j],90)))
 write('pairs',sorted(pairs,key=lambda r:-r['strength']))
 write('dependence',dep)
if 'scores' in sys.argv:
 risk=[]; reg=[]
 for path in [None]+sorted((cal/'private/benchmark/checkpoints').glob('0_*.npy')):
  name=path.stem[2:] if path else 'Selected'
  prob=np.load(path).astype(float) if path else p
  cut=.20 if path else t
  x=logit(np.clip(prob,1e-6,1-1e-6))
  A=np.stack([np.ones(len(z)),x],axis=1)
  def solve(offset):
   B=A[:,:1] if offset else A
   beta=np.zeros(B.shape[1])
   for _ in range(60):
    mu=expit(B@beta+(x if offset else 0))
    step=np.linalg.solve((B.T*(q*mu*(1-mu)))@B,B.T@(q*(z-mu)))
    beta+=step
    if max(abs(step))<1e-8:return beta
   raise ArithmeticError(name)
  a,b=solve(False)
  reg.append(dict(model=name,intercept=a,slope=b,offset=solve(True)[0]))
  d=prob>=cut
  order=np.argsort(-abs(prob-cut),kind='stable')
  def cum(x):return np.cumsum((q*x)[order])
  mass=cum(1);err=cum(d!=z);pos=cum(z);tp=cum(z*d);dist=abs(prob-cut)[order]
  for f in np.arange(5,101)/100:
   i=np.searchsorted(mass,mass[-1]*f)
   i=np.searchsorted(-dist,-dist[i],side='right')-1
   risk.append(dict(model=name,target=f,coverage=mass[i]/mass[-1],error=err[i]/mass[i],cases=pos[i]/pos[-1],detected=tp[i]/pos[-1],distance=dist[i]))
 write('risk',risk);write('calibration',reg)
''')

# %% 09  Windows-Check/Windows-Replication.py
SOURCES['Windows-Check/Windows-Replication.py'] = ("dbd36e86d6b9ad73e65addc6df3c5fb257f575365b94b41657febb3ebeb9211c", r'''"""Independent repeatability experiment. Run from Project using the existing venv.
The original cross-platform test remains a separate endpoint. Never writes a
baseline.ok marker or edits the source, reference tables or previous run.
"""
import hashlib, json, os, sys, subprocess, shutil, zipfile, datetime, traceback
from pathlib import Path
from importlib.metadata import version
import pandas as pd

def sha(data):
    return hashlib.sha256(data).hexdigest()

def match(base, candidate, report):
    tables=sorted(base.glob("*.csv"))
    assert len(tables)==17
    rows=[]
    for ref in tables:
        left=pd.read_csv(ref)
        right=pd.read_csv(candidate/ref.name)
        try:
            pd.testing.assert_frame_equal(left,right,check_exact=False,rtol=1e-5,atol=1e-7)
            status="PASS"
        except AssertionError:
            status="FAIL"
        rows.append((ref.name,status))
    pd.DataFrame(rows,columns=['file','status']).to_csv(report,index=False)
    for k in range(1,13):
        for ext in ['svg','pdf','png']:
            assert (candidate/f'F{k:02}.{ext}').stat().st_size>1000
    return [k for k,v in rows if v!='PASS']

def node_inputs(code, out):
    def read(name):
        return json.loads(pd.read_csv(out/'baseline'/(name+'.csv')).to_json(orient='records',double_precision=15))
    th=read('thresholds')
    assert len(th)==8
    for name,key,obj in [('age','const [groups,thresholds]=',[read('groups'),th]),('cost','const input=',th)]:
        lines=(code/'src'/(name+'.js')).read_text(encoding='utf8').splitlines()
        idx,=[i for i,x in enumerate(lines) if x.startswith(key)]
        json.loads(lines[idx][len(key):].rstrip(';'))
        lines[idx]=key+json.dumps(obj,allow_nan=False)+';'
        js=out/(name+'.js')
        js.write_text('\n'.join(lines)+'\n',encoding='utf8')
        (out/(name+'.json')).write_bytes(subprocess.check_output(['node',str(js)],cwd=out))

def main():
    if not __debug__ or sys.version_info[:2]!=(3,12) or sys.prefix==sys.base_prefix:
        raise RuntimeError('Use normal Python 3.12 in the project virtual environment.')
    project=Path.cwd()
    code=project/'analysis/benchmark/code'
    data=project.parent/'Original-Data'
    archive=code/'Falls-PARTIAL.zip'
    if sha(archive.read_bytes())!='79b45ae3702e9b1bf6cc548156068447e123eba978a50ec650c038d9e1d6388a':
        raise RuntimeError('Expected the original December 14 Windows attempt. No files changed.')
    out=project.parent/('Replication-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    out.mkdir()
    print('Output:',out,flush=True)
    log=out/'run.log'
    status={'cross_platform':'NOT TESTED','within_windows':'NOT TESTED','benchmark':'NOT STARTED'}
    def note(msg):
        print(msg,flush=True)
        with log.open('a',encoding='utf8') as f: print(msg,file=f)
    def run(script):
        note('Starting '+script)
        with subprocess.Popen([sys.executable,'-u',script],cwd=code,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace') as proc:
            for line in proc.stdout: note(line.rstrip())
            if proc.wait(): raise RuntimeError(script+' failed')
    try:
        with zipfile.ZipFile(archive) as z:
            first=out/'first'
            first.mkdir()
            for line in z.read('SHA256SUMS.txt').decode().splitlines():
                h,name=line.split('  ',1)
                assert sha(z.read(name))==h
                if name.startswith('baseline/') and name.endswith('.csv'):
                    (first/Path(name).name).write_bytes(z.read(name))
            for k,h in json.loads(z.read('INPUTS.json')).items():
                f=(data if k.endswith(('.xlsx','.zip')) else code)/k.replace(chr(92),'/')
                assert sha(f.read_bytes())==h,k
            cfg=json.loads(z.read('environment.json'))
            assert cfg['python']==sys.version and cfg['os']=='Windows'
            for p,v in {**cfg['packages'],'xgboost':cfg['xgboost']}.items():
                assert version(p)==v,p
            (out/'environment.json').write_bytes(z.read('environment.json'))
        (out/'node-version.txt').write_bytes(subprocess.check_output(['node','--version']))
        os.environ.update(FALLS_WORKERS='1',FALLS_DATA=str(data),FALLS_OUT=str(out/'baseline'),
          RESULT_ROOT=str(out),PYTHONUTF8='1',PYTHONUNBUFFERED='1',MPLBACKEND='Agg',
          OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONNOUSERSITE='1')
        run('Falls.py')
        bad=match(code/'reference/tables',out/'baseline',out/'Linux-comparison.csv')
        status['cross_platform']=('FAIL '+str(bad)) if bad else 'PASS'
        note('Linux comparison: '+status['cross_platform'])
        repeat=match(first,out/'baseline',out/'Windows-repeat.csv')
        status['within_windows']=('FAIL '+str(repeat)) if repeat else 'PASS'
        note('Windows repeat: '+status['within_windows'])
        if repeat: raise RuntimeError('Windows repeat mismatch. Stop for review.')
        if set(bad)!={'calibration.csv','metrics.csv','intervals.csv','sensitivity.csv','thresholds.csv','shap.csv'}:
            raise RuntimeError('Unexpected cross-platform pattern. Stop for review.')
        node_inputs(code,out)
        status['benchmark']='STARTED'
        note('Independent Windows benchmark only. Cross-platform comparison still FAILED.')
        run('benchmark.py')
        run('verify.py')
        status['benchmark']='PASS within Windows only'
    except BaseException:
        note(traceback.format_exc())
        raise
    finally:
        status['ended']=datetime.datetime.now().astimezone().isoformat()
        (out/'status.json').write_text(json.dumps(status,indent=2),encoding='utf8')
        with zipfile.ZipFile(out/'Review.zip','w',zipfile.ZIP_DEFLATED) as z:
            for pat in ['status.json','run.log','environment.json','node-version.txt','*-comparison.csv','Windows-repeat.csv','baseline/*.csv','benchmark/*.csv','benchmark/COMPLETE.txt','SUMMARY.md','age.json','cost.json']:
                for f in out.glob(pat): z.write(f,f.relative_to(out).as_posix())
        note('Review archive: '+str(out/'Review.zip'))
if __name__=='__main__': main()
''')

# %% 10  Windows-Next/Windows-Calibration.py
SOURCES['Windows-Next/Windows-Calibration.py'] = ("a40bf2f7db641bbab597c0e7debd380e4627ef076b7f3dcf1960ed5a040ec3b3", r'''"""V4 separate within-Windows calibration. Launch from Project, using its venv."""
import sys,os,shutil,datetime,zipfile,subprocess,json,hashlib,traceback
from pathlib import Path
from importlib.metadata import version
def digest(b):
    return hashlib.sha256(b).hexdigest()
def setup(project,rep):
    src=project/'analysis/calibration'
    with zipfile.ZipFile(rep/'Review.zip') as z:
        metrics=z.read('benchmark/metrics.csv')
        assert digest(metrics)=='8025077cfbfec63b90c60801810cf4775469a2a9bbe66828ee6595f0a20efd8f'
        assert json.loads(z.read('status.json'))['benchmark']=='PASS within Windows only'
        cfg=json.loads(z.read('environment.json'))
    assert metrics==(rep/'benchmark/metrics.csv').read_bytes()
    for k,v in json.loads((project.parent/'Original-Data/sources.json').read_text()).items():
        assert digest((project.parent/'Original-Data'/k).read_bytes())==v['sha256'],k
    for line in (src/'SHA256SUMS.txt').read_text().splitlines():
        h,k=line.split(None,1)
        if k.endswith('.py') or k.startswith('source/'):
            assert digest((src/k).read_bytes())==h,k
    dest=rep/'Project/analysis/calibration/rerun'
    dest.mkdir(parents=True,exist_ok=False)
    for k in ['fit','develop','evaluate','crosscheck','matched','verify','common']:
        shutil.copyfile(src/(k+'.py'),dest/(k+'.py'))
    (dest/'source').mkdir()
    for f in (src/'source').iterdir():
        if f.is_file() and f.name!='reference.csv':shutil.copyfile(f,dest/'source'/f.name)
    (dest/'source/reference.csv').write_bytes(metrics)
    (dest/'reference-origin.json').write_text(json.dumps(dict(comparator='Windows benchmark only',windows=digest(metrics),linux=digest((src/'source/reference.csv').read_bytes()),environment=cfg),indent=2))
    return dest
def main():
    if not __debug__ or sys.prefix==sys.base_prefix or sys.version_info[:2]!=(3,12):
        raise RuntimeError('Use the project Python 3.12 venv without optimization')
    project=Path.cwd()
    rep=project.parent/'Replication-20261214-082607'
    cfg=json.loads((rep/'environment.json').read_text())
    assert sys.version==cfg['python'] and os.name=='nt'
    for k,v in {**cfg['packages'],'xgboost':cfg['xgboost']}.items():
        assert version(k)==v,k
    dest=setup(project,rep)
    os.environ.update(FALLS_WORKERS='1',PYTHONUTF8='1',PYTHONNOUSERSITE='1',PYTHONUNBUFFERED='1',FALLS_DATA=str(project.parent/'Original-Data'),MPLBACKEND='Agg')
    log=dest/'steps.log'
    def note(s):
        with log.open('a',encoding='utf8') as f:print(s,file=f)
        print(s,flush=True)
    status={'within_windows':'NOT VERIFIED','linux_match':'Not assessed by this script'}
    try:
        for stage in ['fit','develop','evaluate','crosscheck','matched','verify']:
            status['stage']=stage
            note(str(datetime.datetime.now())+' Starting '+stage+'.py')
            with subprocess.Popen([sys.executable,'-u',stage+'.py'],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace') as p:
                for line in p.stdout:note(line.rstrip())
                if p.wait():raise RuntimeError(stage+' failed')
            if stage=='develop':
                policy=json.loads((dest/'results/policy.json').read_text())
                status['selection']=policy
                if policy['calibration']!='platt':
                    raise RuntimeError('Development selected another method. Review before running Platt-specific checks.')
        status['within_windows']='PASS'
        note('Windows calibration checks passed. Linux equivalence is separate.')
    except BaseException:
        note(traceback.format_exc())
        raise
    finally:
        (dest/'status.json').write_text(json.dumps(status,indent=2))
        archive=rep/'Calibration-Review.zip'
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for pat in ['steps.log','reference-origin.json','status.json','results/*.csv','results/policy.json']:
                for f in dest.glob(pat):z.write(f,f.relative_to(dest).as_posix())
        print('Review:',archive)
if __name__=='__main__':main()
''')

# %% 11  Windows-Features/Windows-Features.py
SOURCES['Windows-Features/Windows-Features.py'] = ("68b521d7fe19d19153371a9ced90cde2a3ef908f7cca173abcb39816bfef0882", r'''"""Launch from the original Project directory. Uses a new independent output tree."""
from pathlib import Path
import os,sys,json,hashlib,zipfile,shutil,subprocess,traceback,datetime
from importlib.metadata import version
def digest(x):return hashlib.sha256(x).hexdigest()
def stage(project,rep):
    src=project/'analysis/features'
    cal=rep/'Project/analysis/calibration/rerun'
    archive=rep/'Calibration-Review.zip'
    assert digest(archive.read_bytes())=='58508d965c25d95f2dcd791a03138e7112384352ef161bfba8b0abb9054f62ca'
    with zipfile.ZipFile(archive) as z:
        cfg=json.loads(z.read('reference-origin.json'))['environment']
        assert json.loads(z.read('status.json'))['within_windows']=='PASS'
        for f in ['policy.json','temporal.csv','thresholds.csv','development.csv']:
            assert z.read('results/'+f)==(cal/'results'/f).read_bytes(),f
    for line in (src/'SHA256SUMS.txt').read_text().splitlines():
        h,k=line.split(None,1)
        if k.endswith('.py') or k.startswith('source/'):
            assert digest((src/k).read_bytes())==h,k
    policy=json.loads((cal/'results/policy.json').read_text())
    assert policy['tag']=='raw_XGB' and policy['calibration']=='platt'
    dest=rep/'Project/analysis/features/rerun'
    if dest.exists():raise FileExistsError('Keep prior work. Do not run twice.')
    return src,cal,dest,cfg,policy
def prepare(src,cal,dest,policy):
    dest.mkdir(parents=True)
    (dest/'results').mkdir()
    (dest/'source').mkdir()
    for f in src.glob('*.py'):shutil.copyfile(f,dest/f.name)
    for f in (src/'source').iterdir():
        if not f.is_file():continue
        source=cal/'results'/f.name if f.name in ('temporal.csv','thresholds.csv') else f
        shutil.copyfile(source,dest/'source'/f.name)
    record=dict(arm='class-weighted feature comparison',selection_windows=policy,
        comparator='Windows calibration, weighted LR and weighted XGB with Platt',
        temporal_sha256=digest((dest/'source/temporal.csv').read_bytes()))
    (dest/'design.json').write_text(json.dumps(record,indent=2))
def main():
    if not __debug__ or sys.prefix==sys.base_prefix:raise RuntimeError('Use the project venv without -O')
    project=Path.cwd()
    rep=project.parent/'Replication-20261214-082607'
    src,cal,dest,cfg,policy=stage(project,rep)
    assert sys.version==cfg['python'] and os.name=='nt'
    for name,v in {**cfg['packages'],'xgboost':cfg['xgboost']}.items():assert version(name)==v,name
    data=project.parent/'Original-Data'
    for name,info in json.loads((data/'sources.json').read_text()).items():assert digest((data/name).read_bytes())==info['sha256'],name
    assert len(list((cal/'private/benchmark/checkpoints').glob('*.npy')))==216
    os.environ.update(PYTHONUTF8='1',FALLS_DATA=str(data),FALLS_WORKERS='1',PYTHONNOUSERSITE='1',PYTHONUNBUFFERED='1',MPLBACKEND='Agg')
    prepare(src,cal,dest,policy)
    status={'features':'NOT VERIFIED'}
    def note(msg):
        print(msg,flush=True)
        with (dest/'steps.log').open('a',encoding='utf8') as f:print(msg,file=f)
    try:
        for step in ['solver','prepare','describe','interaction','train','drop','analyze','sensitivity','explain','verify']:
            status['stage']=step
            note(str(datetime.datetime.now())+' Starting '+step)
            args=[str(Path(__file__).resolve().parent/'audit/solver.py'),str(cal)] if step=='solver' else [step+'.py']
            with subprocess.Popen([sys.executable,'-u',*args],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace') as p:
                for line in p.stdout:note(line.rstrip())
                if p.wait():raise RuntimeError(step+' failed')
        status['features']='PASS'
        note('Windows feature checks passed.')
    except BaseException:
        note(traceback.format_exc())
        raise
    finally:
        (dest/'status.json').write_text(json.dumps(status,indent=2))
        output=rep/'Features-Review.zip'
        with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as z:
            for pat in ['steps.log','status.json','design.json','results/*.csv']:
                for f in dest.glob(pat):z.write(f,f.relative_to(dest).as_posix())
        print('Review:',output)
if __name__=='__main__':main()
''')

# %% 12  Windows-Recheck/Resume-Features.py
SOURCES['Windows-Recheck/Resume-Features.py'] = ("965cd5c5ba6fafd9ba2a8ea80d8e4cd51373c322c4a017658731a60e0c51c3bf", r'''"""Controlled re-fit; no changes to the original Windows or Linux evidence."""
import sys,os,json,hashlib,zipfile,shutil,subprocess,datetime,csv,traceback
from pathlib import Path
from importlib.metadata import version
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect_inputs(project,rep):
    old=rep/'Project/analysis/features/rerun'
    cal=rep/'Project/analysis/calibration/rerun'
    original=project/'analysis/features'
    archive=rep/'Features-Review.zip'
    assert hashfile(archive)=='c313cce12e9eed88cb5fd680fb3100a030d8421805c8ac4a752284e112c515b1','First feature archive changed'
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            if n.startswith('results/'):assert z.read(n)==(old/n).read_bytes(),n
    assert hashfile(rep/'Calibration-Review.zip')=='58508d965c25d95f2dcd791a03138e7112384352ef161bfba8b0abb9054f62ca'
    with zipfile.ZipFile(rep/'Calibration-Review.zip') as z:
        for k in ('thresholds.csv','temporal.csv'):
            assert (old/'source'/k).read_bytes()==z.read('results/'+k)==(cal/'results'/k).read_bytes()
        cfg=json.loads(z.read('reference-origin.json'))['environment']
    for line in (original/'SHA256SUMS.txt').read_text().splitlines():
        h,k=line.split(None,1)
        if k.endswith('.py'):assert hashfile(old/k)==h,k
    for name in ['2020.pkl','2023.pkl','strata.npz','folds.npy']:
        assert (old/'private'/name).is_file(),name
    return old,cal/'private/benchmark',cfg

def main():
    if not __debug__ or sys.prefix==sys.base_prefix:raise RuntimeError('Use Python 3.12 venv without -O')
    project=Path.cwd()
    rep=project.parent/'Replication-20261214-082607'
    old,cal,cfg=inspect_inputs(project,rep)
    assert sys.version==cfg['python'] and os.name=='nt'
    for k,v in {**cfg['packages'],'xgboost':cfg['xgboost']}.items():assert version(k)==v,k
    dest=old.parent/'aligned'
    archive=rep/'Features-Recheck.zip'
    if dest.exists() or archive.exists():raise FileExistsError('Previous recheck found. Keep the existing files.')
    if shutil.disk_usage(rep).free<600*1024**2:raise RuntimeError('Free at least 600 MiB first')
    dest.mkdir()
    status={'checks':'PENDING','original':'FAILED at analyze','tolerance':'abs(delta) < 1e-7'}
    os.environ.update(PYTHONUTF8='1',PYTHONUNBUFFERED='1',PYTHONNOUSERSITE='1',MPLBACKEND='Agg')
    def note(msg):
        print(msg,flush=True)
        with (dest/'run.log').open('a',encoding='utf8') as f:print(msg,file=f)
    def run(stage,*args):
        status['stage']=stage
        note(str(datetime.datetime.now())+' Starting '+stage)
        with subprocess.Popen([sys.executable,'-u',*map(str,args)],cwd=dest,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace') as p:
            for line in p.stdout:note(line.rstrip())
            if p.wait():raise RuntimeError(stage+' failed')
    try:
        (dest/'private').mkdir()
        (dest/'results').mkdir()
        shutil.copytree(old/'source',dest/'source')
        for f in old.glob('*.py'):shutil.copyfile(f,dest/f.name)
        shared=dest/'shared.py'
        code=shared.read_text(encoding='utf8')
        key="os.environ[k]='1'"
        assert code.count(key)==1
        shared.write_text(code.replace(key,"os.environ[k]='3'"),encoding='utf8')
        for f in ['2020.pkl','2023.pkl','strata.npz','folds.npy']:
            shutil.copyfile(old/'private'/f,dest/'private'/f)
        for f in ['profiles','additive_interactions','joint_prevalence','missing','standardized']:
            shutil.copyfile(old/'results'/(f+'.csv'),dest/'results'/(f+'.csv'))
        shutil.copyfile(old/'results/models.csv',dest/'initial-models.csv')
        for fold in range(6):
            for group in ['Base','Derived','Extended','Combined']:
                f=f'{fold}_LR_{group}.npy'
                shutil.copyfile(old/'private'/f,dest/'private'/f)
        for mode in ('1','3'):
            run('baseline control '+mode,Path(__file__).resolve().with_name('probe.py'),old,cal,dest,mode)
        def read(i):
            with (dest/f'threads-{i}.csv').open() as f:return list(csv.DictReader(f))
        one,three=read(1),read(3)
        assert len(one)==len(three)==6
        status['one_reproduces_original']=all(float(r['refit_vs_feature_max'])==0 for r in one)
        status['three_reproduces_calibration']=all(int(r['refit_vs_calibration_changed'])==0 for r in three)
        note(str(status))
        if not status['three_reproduces_calibration']:
            raise RuntimeError('Prediction disagreement remains. Stop before downstream analyses.')
        for stage in ['train','drop','analyze','sensitivity','explain','verify']:
            run(stage,stage+'.py')
        status['checks']='PASS'
        note('Feature recheck passed.')
    except BaseException:
        status['checks']='FAILED'
        note(traceback.format_exc())
        raise
    finally:
        (dest/'status.json').write_text(json.dumps(status,indent=2))
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for pattern in ['run.log','status.json','threads-*.csv','initial-models.csv','results/*.csv']:
                for f in dest.glob(pattern):z.write(f,f.relative_to(dest).as_posix())
        print('Review:',archive)
if __name__=='__main__':main()
''')

# %% 13  Windows-Six/Run-Six.py
SOURCES['Windows-Six/Run-Six.py'] = ("59d19d379237d1f55f91fef32245f26c11952c8f16d8ae251e8398cd17064385", r'''"""Run from the Windows Project folder with its venv."""
import os,sys,json,hashlib,zipfile,subprocess,shutil,csv,traceback
from pathlib import Path
from importlib.metadata import version
from datetime import datetime
def preflight(rep):
    cal=rep/'Project/analysis/calibration/rerun'
    feat=rep/'Project/analysis/features/aligned'
    for name,digest,folder,files in [
        ('Calibration-Review.zip','58508d965c25d95f2dcd791a03138e7112384352ef161bfba8b0abb9054f62ca',cal,['development.csv','policy.json','thresholds.csv','temporal.csv','reliability.csv']),
        ('Features-Recheck.zip','0c88020d2e0d89c3f430b6076934a325eca35234d4e4806593bf5a9d5ed43a25',feat,['models.csv','comparisons.csv'])]:
        path=rep/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
        with zipfile.ZipFile(path) as z:
            for f in files:
                assert z.read('results/'+f)==(folder/'results'/f).read_bytes(),f
    d=cal/'results/development.csv'
    policy=json.loads((cal/'results/policy.json').read_text())
    assert policy['sha256']==hashlib.sha256(d.read_bytes()).hexdigest()
    with d.open(newline='') as f: rows=list(csv.DictReader(f))
    best=min(rows,key=lambda r:float(r['brier']))
    assert len(rows)==108 and policy['tag']==best['tag']=='raw_XGB'
    assert policy['calibration']==best['calibration']=='platt'
    assert policy['policy']=='f1_opt' and policy['threshold']==float(best['f1_opt'])
    return policy
def main():
    if not __debug__:raise RuntimeError('Disable Python optimization.')
    src=Path(__file__).resolve().parent
    rep=Path.cwd().parent/'Replication-20261214-082607'
    if not (rep/'Project').is_dir():raise RuntimeError('Start from the original Project folder.')
    out=rep/'Six'
    archive=rep/'Six-Review.zip'
    if archive.exists() or out.exists():raise FileExistsError('Six output already exists. Preserving it.')
    out.mkdir()
    status=dict(checks='INCOMPLETE',stage='preflight',secondary='Class-weighted XGB for learning and prediction sets only')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='3',OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',MPLBACKEND='Agg',PYTHONUTF8='1',PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',PYTHONOPTIMIZE='0')
    try:
        status['selected']=preflight(rep)
        status['versions']={k:version(k) for k in ['numpy','scipy','pandas','xgboost','scikit-learn','matplotlib']}
        for f in src.glob('*.py'):shutil.copyfile(f,out/f.name)
        with (out/'run.log').open('w',encoding='utf8') as log:
            for cmd in ['solver.py','six.py explain scores','six.py learn sets','sensitivity_checks.py','evaluate.py','plots.py','check_six.py']:
                status['stage']=cmd
                script,*args=cmd.split()
                print(datetime.now(),'Starting',cmd,flush=True)
                print(datetime.now(),'Starting',cmd,file=log)
                with subprocess.Popen([sys.executable,'-u',str(out/script),*args],cwd=rep/'Project',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace') as p:
                    for line in p.stdout:
                        print(line,end='',flush=True)
                        print(line,end='',file=log,flush=True)
                    if p.wait():raise RuntimeError(cmd+' failed')
        status['checks']='PASS'
    except Exception:
        (out/'error.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        (out/'status.json').write_text(json.dumps(status,indent=2))
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for pat in ['status.json','run.log','error.txt','results/*.csv','results/platt_check.json','diagnostics/*.csv']:
                for file in out.glob(pat):z.write(file,file.relative_to(out))
        print('Review:',archive)
    print('All six analysis checks passed.')
if __name__=='__main__':main()
''')

# %% 14  Windows-Audit/Run-Audit.py
SOURCES['Windows-Audit/Run-Audit.py'] = ("6df884b70fb05e25df61838be9cfd002a7ba977b751ac5fa23ca5614431427a1", r'''"""Run from the Windows Project folder with its venv."""
import os,sys,json,hashlib,zipfile,subprocess,shutil,csv,traceback
from pathlib import Path
from importlib.metadata import version,PackageNotFoundError
def package_version(k):
    try:return version(k)
    except PackageNotFoundError:return 'metadata unavailable'
from datetime import datetime
def preflight(rep,out):
    cal=rep/'Project/analysis/calibration/rerun'
    feat=rep/'Project/analysis/features/aligned'
    for name,digest,folder,files in [
        ('Calibration-Review.zip','58508d965c25d95f2dcd791a03138e7112384352ef161bfba8b0abb9054f62ca',cal,['development.csv','policy.json','thresholds.csv','temporal.csv','reliability.csv']),
        ('Features-Recheck.zip','0c88020d2e0d89c3f430b6076934a325eca35234d4e4806593bf5a9d5ed43a25',feat,['models.csv','comparisons.csv','profiles.csv','pca.csv','loadings.csv'])]:
        path=rep/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
        with zipfile.ZipFile(path) as z:
            for f in files:
                assert z.read('results/'+f)==(folder/'results'/f).read_bytes(),f
    d=cal/'results/development.csv'
    policy=json.loads((cal/'results/policy.json').read_text())
    assert policy['sha256']==hashlib.sha256(d.read_bytes()).hexdigest()
    with d.open(newline='') as f: rows=list(csv.DictReader(f))
    best=min(rows,key=lambda r:float(r['brier']))
    assert len(rows)==108 and policy['tag']==best['tag']=='raw_XGB'
    assert policy['calibration']==best['calibration']=='platt'
    assert policy['policy']=='f1_opt' and policy['threshold']==float(best['f1_opt'])
    for name,digest in [('Review.zip','d70dbb2e44911cef803c13f52c4aea6c304cab62e35451bbcfb567431489d974'),('Six-Review.zip','2ee8d164d3b5ff703704934443714e9f7446a30ac85a11019187486db0d365df')]:
        assert hashlib.sha256((rep/name).read_bytes()).hexdigest()==digest,name
    with zipfile.ZipFile(rep/'Review.zip') as z:
        for name in ['baseline/missing.csv','benchmark/training_balance.csv']:
            (out/name).parent.mkdir(exist_ok=True)
            (out/name).write_bytes(z.read(name))
    with zipfile.ZipFile(rep/'Six-Review.zip') as z:
        record=json.loads(z.read('status.json'))
        assert record['checks']=='PASS' and record['selected']==policy
        data=z.read('results/platt_check.json')
        cfg=json.loads(data)
        assert cfg['model']==policy['tag'] and abs(cfg['cut']-policy['threshold'])<1e-12 and cfg['max_difference']<1e-6
        (out/'platt_check.json').write_bytes(data)
    raw=rep.parent/'Original-Data/LLCP2023ASC.zip'
    assert hashlib.sha256(raw.read_bytes()).hexdigest()=='2de39782455d2c365cbfcb5e69a7935685fb1399b08ff1c2d99068a0358bfa46',raw
    return policy
def main():
    if not __debug__:raise RuntimeError('Disable Python optimization.')
    src=Path(__file__).resolve().parent
    rep=Path.cwd().parent/'Replication-20261214-082607'
    if not (rep/'Project').is_dir():raise RuntimeError('Start from the original Project folder.')
    run='Final-Audit'
    idx=1
    while (rep/run).exists() or (rep/(run+'-Review.zip')).exists():
        idx+=1
        run='Final-Audit-'+str(idx)
    out=rep/run
    cal=rep/'Project/analysis/calibration/rerun'
    feat=rep/'Project/analysis/features/aligned'
    raw=rep.parent/'Original-Data'
    print('Checking Windows inputs...',flush=True)
    archive=rep/(run+'-Review.zip')
    if archive.exists() or out.exists():raise FileExistsError('Six output already exists. Preserving it.')
    out.mkdir()
    status=dict(checks='INCOMPLETE',stage='preflight',scope='Windows subgroup and SHAP audit')
    env=dict(os.environ,OPENBLAS_NUM_THREADS='3',OMP_NUM_THREADS='3',MKL_NUM_THREADS='3',MPLBACKEND='Agg',PYTHONUTF8='1',PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',PYTHONOPTIMIZE='0')
    try:
        status['selected']=preflight(rep,out)
        status['versions']={k:package_version(k) for k in ['numpy','scipy','pandas','xgboost','scikit-learn','matplotlib']}
        for f in src.glob('*.py'):shutil.copyfile(f,out/f.name)
        with (out/'run.log').open('w',encoding='utf8') as log:
            for cmd in ['bias.py','explain.py','plots.py','verify.py']:
                status['stage']=cmd
                script=cmd
                args=[str(cal),str(feat)]+([str(raw)] if cmd=='bias.py' else [])+[str(out)]
                print(datetime.now(),'Starting',cmd,flush=True)
                print(datetime.now(),'Starting',cmd,file=log)
                with subprocess.Popen([sys.executable,'-u',str(out/script),*args],cwd=rep/'Project',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace') as p:
                    for line in p.stdout:
                        print(line,end='',flush=True)
                        print(line,end='',file=log,flush=True)
                    if p.wait():raise RuntimeError(cmd+' failed')
        status['checks']='PASS'
    except Exception:
        (out/'error.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        (out/'status.json').write_text(json.dumps(status,indent=2))
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for pat in ['status.json','run.log','error.txt','*.csv','platt_check.json','figures/*.png','figures/*.svg','figures/*.pdf']:
                for file in out.glob(pat):z.write(file,file.relative_to(out))
        print('Review:',archive)
    print('Final Windows audit checks passed.')
if __name__=='__main__':main()
''')

# %% 15  Extended/analysis/evaluate.py
SOURCES['Extended/analysis/evaluate.py'] = ("d1e05a7211431f08b5ad0e7b282ea0c8a8b2eeedcfa0e66964403e46dcf09f39", r'''"""Run from the project directory after python run.py full. Aggregate exports only."""
from pathlib import Path
import json,itertools
import numpy as np,pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy.special import logit,expit
from scipy.ndimage import gaussian_filter1d
from sklearn.metrics import roc_curve,precision_recall_curve,roc_auc_score,average_precision_score
from matplotlib.ticker import PercentFormatter
o=Path('rerun/extended');o.mkdir(parents=True,exist_ok=True)
r=Path('analysis/calibration/rerun');b=r/'private/benchmark';r=r/'results'
a=np.load(b/'design.npz');y=a['z'].astype(int);w=a['q'].astype(float)
assert len(y)==288978 and y.sum()==40709 and w.min()>0
test=pd.read_csv(r/'temporal.csv').set_index(['tag','calibration'])
models=['LR','CART','RF','GNB','XGB','LGBM'];names=['Logistic regression','Decision tree','Random forest','Naive Bayes','XGBoost','LightGBM']
arms=['survey','raw','weighted','ROS','RUS','SMOTENC']
saved=pd.read_csv(r/'thresholds.csv').set_index(['tag','calibration','policy'])
sel=json.load(open(r/'policy.json'));cal=json.load(open(r/'platt_check.json'))
assert sel['tag']=='weighted_XGB' and sel['policy']=='f1_opt' and sel['calibration']=='platt'
xp=np.arange(1,101)/100;bins=np.linspace(0,1,41)
summ=[];gain=[];hist=[];scores={};bad={};counts={};smooth={}
for arm,m in list(itertools.product(arms,models))+[('selected','XGB')]:
 k=arm+'_'+m;special=arm=='selected';tag=sel['tag'] if special else k;method='platt' if special else 'original'
 p=np.load(b/'checkpoints'/('0_'+tag+'.npy')).astype(float)
 if special:p=expit(cal['intercept']+cal['slope']*logit(p))
 assert np.isfinite(p).all() and p.min()>=0 and p.max()<=1
 ref=saved.loc[tag,method,'f1_opt' if special else 'fixed'];t=sel['threshold'] if special else .2
 pred=p>=t;err=pred!=y;cells=np.bincount(2*y+pred,minlength=4);tn,fp,fn,tp=cells
 assert np.array_equal(cells,ref[['raw_tn','raw_fp','raw_fn','raw_tp']].values.astype(int)),k
 z=test.loc[tag,method]
 auc=roc_auc_score(y,p,sample_weight=w);ap=average_precision_score(y,p,sample_weight=w);loss=np.average((p-y)**2,weights=w)
 assert np.max(np.abs(np.array([auc,ap,loss])-z[['auc','ap','brier']].values))<1e-6
 conf=np.where(pred,p,1-p)[err]
 q=np.argsort(-p,kind='stable');last=np.r_[p[q][:-1]!=p[q][1:],True]
 cx=np.r_[0,np.cumsum(w[q])[last]];cy=np.r_[0,np.cumsum((w*y)[q])[last]]
 g=np.interp(xp,cx/cx[-1],cy/cy[-1])
 for share,u in zip(xp,g):gain.append([k,share,u,u/share,u/share*np.average(y,weights=w)])
 h=np.histogram(conf,bins)[0];assert h.sum()==err.sum()
 for l,u,vv in zip(bins[:-1],bins[1:],h):hist.append([k,l,u,vv])
 if arm in ['survey','selected']:
  scores[k]=p;bad[k]=err;counts[k]=cells.reshape(2,2)
 smooth[k]=gaussian_filter1d(np.histogram(conf,np.linspace(0,1,501))[0].astype(float),7.5)*12.5
 summ.append([k,t,tn,fp,fn,tp,fp+fn,np.median(conf),np.median(p[err&pred]) if fp else np.nan,np.median(1-p[err&~pred]) if fn else np.nan,(conf>=.5).sum(),auc,ap,loss,ref.recall,ref.specificity,ref.precision,ref.f1,g[9],g[19],g[19]/.2])
df=pd.DataFrame(summ,columns='configuration threshold TN FP FN TP errors median_wrong median_FP median_FN errors_ge_half auc ap brier recall specificity precision f1 capture10 capture20 lift20'.split()).set_index('configuration');df.to_csv(o/'metrics.csv')
gain=pd.DataFrame(gain,columns=['configuration','fraction','capture','lift','precision']);gain.to_csv(o/'gain.csv',index=False)
hist=pd.DataFrame(hist,columns=['configuration','left','right','errors']);hist.to_csv(o/'histograms.csv',index=False)
keys=list(scores);base=keys[:6]
freq=sum(bad[k] for k in base)
pd.DataFrame([[i,int(sum((freq==i)&(y==0))),int(sum((freq==i)&(y==1)))] for i in range(7)],columns=['wrong_models','noncases','cases']).to_csv(o/'overlap.csv',index=False)
print(df.loc[keys].round(5).to_string(),flush=True)
mpl.rcParams.update({'font.family':'Liberation Serif','font.size':13.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#698196','text.color':'#142E44','axes.labelcolor':'#142E44','xtick.color':'#28465A','ytick.color':'#28465A','xtick.major.size':0,'ytick.major.size':0,'svg.fonttype':'none','pdf.fonttype':42,'axes.titleweight':'bold','axes.titlepad':7})
green='#007747';navy='#11354C';red='#BB182F';blue='#1B5790'
def save(k):
 for ext in ['pdf','svg','png']:plt.savefig(o/(k+'.'+ext),dpi=175,facecolor='white')
 plt.close()
def grid(a):a.grid(axis='y',lw=.55,color='#DCE5EA');a.set_axisbelow(True)
def matrix(a,k,title):
 arr=counts[k];a.pcolormesh([0,1,2],[0,1,2],arr,cmap='Blues',vmin=0,vmax=249000,edgecolors='white',lw=1)
 a.set(ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],xticklabels=['Negative','Positive'],yticklabels=['0 or 1','2+'])
 for j,l in itertools.product(range(2),repeat=2):
  a.text(l+.5,j+.5,[['TN','FP'],['FN','TP']][j][l]+'\n'+format(arr[j,l],','),ha='center',va='center',fontsize=15,weight='bold',color='white' if arr[j,l]>138000 else navy)
 a.set_title(title,color=green if 'XGBoost' in title else navy)
def error(a,k,title):
 h=hist[hist.configuration==k];a.bar(bins[:-1],h.errors,width=.025,align='edge',color='#FF8A89',edgecolor='#932935',linewidth=.5)
 a.plot((np.arange(500)+.5)/500,smooth[k],lw=1.7,color=red);a.axvline(.5,ls='--',color=navy,lw=1.3)
 a.set(xlim=(0,1),xticks=np.linspace(0,1,5));a.set_title(title,color=green if 'XGBoost' in title else navy);grid(a)
for arm in arms:
 f,axes=plt.subplots(2,3,figsize=(10.8,6.35),layout='constrained')
 for a,k,title in zip(axes.flat,[arm+'_'+m for m in models],names):
  if k not in counts:counts[k]=df.loc[k,['TN','FP','FN','TP']].to_numpy(dtype=int).reshape(2,2)
  matrix(a,k,title)
 f.supxlabel('Model decision',fontsize=15);f.supylabel('Reported falls',fontsize=15);save('matrix-'+arm)

 f,axes=plt.subplots(2,3,figsize=(11,6.65),layout='constrained')
 for a,k,title in zip(axes.flat,[arm+'_'+m for m in models],names):error(a,k,title)
 f.supxlabel('Score assigned to the incorrect class',fontsize=15);f.supylabel('Error count',fontsize=15);save('errors-'+arm)
f,(a,c)=plt.subplots(1,2,figsize=(10.7,4.25),gridspec_kw={'width_ratios':[.88,1.22]},layout='constrained')
matrix(a,keys[-1],'Calibrated XGBoost');a.set(xlabel='Model decision',ylabel='Reported falls')
error(c,keys[-1],'Incorrect decisions');c.set(xlabel='Probability assigned to the wrong class',ylabel='Error count');save('chosen')
colors=['#1B4F93','#9D5923','#684A9E','#BD406E',green,'#DB8510']
for mode in ['ranking','capacity']:
 f,ax=plt.subplots(1,2,figsize=(10.6,4.6),layout='constrained')
 for j in [0,1,2,3,5,4]:
  k=base[j];p=scores[k];q=gain.query('configuration==@k')
  if mode=='ranking':
   xx,zz,_=roc_curve(y,p,sample_weight=w);pr,rc,_=precision_recall_curve(y,p,sample_weight=w)
   data=[(xx,zz),(rc[::-1],pr[::-1])]
  else:data=[(xp,q.capture.values),(xp,q.lift.values)]
  for a,(x,z) in zip(ax,data):
   ix=np.unique(np.linspace(0,len(x)-1,1500).astype(int));a.plot(x[ix],z[ix],lw=2.75 if j==4 else 1.5,color=colors[j],label=names[j])
 if mode=='capacity':
  for a,vv in zip(ax,['capture','lift']):a.plot(xp,gain.query("configuration=='selected_XGB'")[vv],color=navy,ls='--',lw=1.7,label='Selected rule')
 ax[0].plot([0,1],[0,1],ls=':',color='#798C9D');ax[1].axhline(np.average(y,weights=w) if mode=='ranking' else 1,ls=':',color='#798C9D')
 for j,a in enumerate(ax):
  a.set(xlim=(0,1),xlabel=(['False positive rate','Recall'][j] if mode=='ranking' else 'Share reviewed'),ylabel=(['Sensitivity','Precision'] if mode=='ranking' else ['Cases captured','Lift over random review'])[j]);grid(a)
  if j==0 or mode=='ranking':a.set_ylim(0,1.01)
  else:a.set_ylim(bottom=0)
 ax[0].legend(loc='lower right',fontsize=10.7,frameon=False);save(mode)
f,ax=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
for a,field,title,fmt in zip(ax,['auc','brier'],['AUROC','Brier loss'],['.4f','.4f']):
 mat=df[field].values[:36].reshape(6,6)
 a.pcolormesh(np.arange(7),np.arange(7),mat,cmap='Blues' if field=='auc' else 'Blues_r',edgecolors='white')
 a.set(xticks=np.arange(6)+.5,xticklabels=['LR','CART','RF','GNB','XGB','LGBM'],yticks=np.arange(6)+.5,yticklabels=['Survey','Raw','Weighted','ROS','RUS','SMOTENC'] if a==ax[0] else [],ylim=(6,0));a.tick_params(labelsize=11);a.set_title(title)
 for j,l in itertools.product(range(6),repeat=2):
  v0=(mat[j,l]-mat.min())/np.ptp(mat);dark=v0>.61 if field=='auc' else v0<.39
  a.text(l+.5,j+.5,format(mat[j,l],fmt),ha='center',va='center',fontsize=10.8,color='white' if dark else navy)
save('sweep')
f,(a,c)=plt.subplots(1,2,figsize=(11,4.85),layout='constrained')
rel=pd.read_csv(r/'reliability.csv')
for j,k in enumerate(keys):
 tag=k if j<6 else sel['tag'];method='original' if j<6 else 'platt'
 z=test.loc[tag,method];col=colors[j] if j<6 else navy
 a.errorbar(z.auc,6-j,xerr=[[z.auc-z.auc_lo],[z.auc_hi-z.auc]],lw=2.5,capsize=5,color=col,fmt='o',markersize=6)
 rr=rel.query("tag==@tag and calibration==@method and n>0")
 c.plot(rr.predicted,rr.observed,'o--' if j==6 else 'o-',ms=3.5,lw=1.9,color=col)
a.set_yticks(range(7),(names+['Selected model'])[::-1]);a.set_xticks([.76,.77,.78,.79]);a.set(xlabel='AUROC',ylim=(-.6,6.6));a.grid(axis='x',lw=.6,color='#DCE5EA')
for label,col in zip(a.get_yticklabels(),(colors+[navy])[::-1]):label.set_color(col)
c.plot([0,1],[0,1],ls=':',lw=1.3,color='#374958');c.set(xlim=(0,1),ylim=(0,1),xlabel='Mean score',ylabel='Observed proportion');grid(c)
a.set_title('Pointwise 95% intervals');c.set_title('Calibration by score bin')
save('uncertainty')
f,a=plt.subplots(figsize=(10.8,3.8),layout='constrained')
for jj,(v0,color,label) in enumerate([(0,blue,'False alerts'),(1,red,'Missed cases')]):
 xx=np.arange(1,7);nn=np.array([sum((freq==i)&(y==v0)) for i in xx]);bars=a.bar(xx+(jj-.5)*.38,nn,width=.37,label=label,color=color);a.bar_label(bars,labels=[f'{v:,}' for v in nn],padding=3,fontsize=12)
a.set(xticks=xx,xlabel='Number of classifiers making the same error',ylabel='Respondents',ylim=(0,28500));a.legend(frameon=False,ncol=2,loc='upper left');grid(a);save('common')
''')

# %% 16  Extended/analysis/plots.py
SOURCES['Extended/analysis/plots.py'] = ("3d390a7ecc321f180a3f19d900abbd72dc481ada66fb33d9082ba155451782e6", r'''from pathlib import Path
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
out=root/'figures';out.mkdir(exist_ok=True)
def read(n):return pd.read_csv(root/'results'/(n+'.csv'))
G='#007447';B='#19538a';O='#b94827';N='#132e48'
plt.rcParams.update({'font.family':'Liberation Serif','font.size':15,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#a3b2c0','text.color':N,'axes.labelcolor':N,'xtick.color':N,'ytick.color':N,'axes.titleweight':'bold','legend.frameon':False})
def fig(n=1):
 f,a=plt.subplots(1,n,figsize=(10.7,4.75),layout='constrained')
 for i in f.axes:i.set_axisbelow(True);i.grid(axis='y',color='#dae3eb')
 return a
def save(n):
 for ext in ['pdf','svg','png']:plt.savefig(out/(n+'.'+ext),dpi=160)
 plt.close()
a,b=fig(2)
r=read('risk').query("model=='Selected'")
for ax,y,label,col in [(a,'error','Error among retained decisions (%)',O),(b,'cases','Recurrent cases retained (%)',G),(b,'detected','All cases detected (%)',B)]:
 ax.plot(100*r.coverage,100*r[y],lw=3,label=label,color=col)
 ax.set_xlabel('Survey weight retained (%)')
 ax.set_xticks([5,20,40,60,80,100]);ax.axvline(80,ls=':',color=N)
a.set_title('Error among retained decisions (%)');b.legend(loc='upper left',fontsize=13)
b.set_title('Share of all recurrent cases (%)')
save('retention')
a,b=fig(2)
m=read('calibration').set_index('model').loc[['survey_GNB','survey_CART','survey_RF','survey_LR','survey_LGBM','survey_XGB','Selected']]
for ax,col,t in [(a,'intercept',0),(b,'slope',1)]:
 ax.axvline(t,ls=':',color=O)
 for j,v in enumerate(m[col]):
  c=G if j==6 else B
  ax.plot(v,j,'o',color=c,ms=9);ax.annotate(f'{v:.3f}',(v,j),xytext=(10,0),textcoords='offset points',va='center',color=c)
 ax.set_yticks(range(7),['Gaussian NB','Tree','Forest','Logistic','LightGBM','XGBoost','Selected'] if ax==a else ['']*7)
 ax.set_xlim((-1.85,.58) if ax==a else (0,1.38));ax.set_ylim(-.6,6.6)
 ax.set_title(col.capitalize()+f'  (ideal {t})')
save('coefficients')
d=read('dependence')
for ax,k,title,labels in zip(fig(3),['Age','Physical','Mental'],['Age (years)','Poor physical health (days)','Poor mental health (days)'],[['45–54','55–64','65–74','75+']]+[['0','1–6','7–13','14–30']]*2):
 s=d[d.feature==k];ax.axhline(0,color=N,ls=':');ax.plot(labels,s.value,'o-',color=G,lw=2.5,ms=9);ax.vlines(np.arange(4),s.lo,s.hi,lw=2,color=B)
 ax.set_title(title,fontsize=15);ax.tick_params(axis='x',labelsize=13);ax.margins(x=.16)
 if k=='Age':ax.set_ylabel('Contribution to log odds')
save('depend')
a=fig();s=read('pairs')[:7].iloc[::-1]
lab={'Physical':'Poor physical health days','Walking':'Walking difficulty','Female':'Female sex','Cognition':'Cognitive difficulty'}
a.barh([lab.get(x,x)+' × '+lab.get(y,y) for x,y in zip(s['first'],s.second)],s.strength,color=[B]*5+[G,G],height=.57)
for i,v in enumerate(s.strength):a.text(v+.001,i,f'{v:.4f}',va='center')
a.set_xlim(0,.057);a.set_xlabel('Mean absolute pair contribution (log odds)');a.grid(False)
save('interact')
a,b=fig(2)
s=read('sets')
for j,row in s.iterrows():
 c=G if j%2 else B
 a.scatter(row.coverage*100,3-j,color=c,s=90)
 a.text(row.coverage*100+.05,3-j,f'{row.coverage:.2%}',va='center',color=c)
 b.barh(3-j,row.single*100,color=c,height=.5)
 b.barh(3-j,row.both*100,left=row.single*100,color='#d9e4ed',height=.5)
 b.text(row.single*50,3-j,f'{row.single:.1%}',ha='center',va='center',color='white')
 b.text((1+row.single)*50,3-j,f'{row.both:.1%}',ha='center',va='center')
a.set_yticks([3,2,1,0],['Pooled 2020','Pooled 2023','By class 2020','By class 2023'])
a.axvline(90,color=O,ls=':');a.set_xlim(88.8,90.55);a.set_title('True label included (%)')
b.set_title('One label vs. both labels (%)');b.set_yticks([])
for ax in [a,b]:ax.set_ylim(-.5,3.5)
save('conformal')
a=fig();s=read('learning').groupby('fraction')
for k,c,name in [('train',B,'Training'),('held',G,'Held out')]:
 a.errorbar(s.n.mean()/1000,s[k].mean(),yerr=s[k].std(),fmt='o-',lw=2.5,color=c,label=name,capsize=6)
a.set_xlabel('Training responses per fold (thousands)');a.set_ylabel('Survey-weighted AUROC');a.legend();a.set_xticks([21,52,104,156,208])
save('samplecurve')
print(s.mean())
''')

# %% 17  Extended/analysis/verify_results.py
SOURCES['Extended/analysis/verify_results.py'] = ("53fbf89b91757615e09be0c00602e599245460358c69dc7713020f484cc2dbc4", r'''"""Check archived aggregates or rerun results with the project environment."""
from pathlib import Path
import numpy as np
import pandas as pd
folder=Path(__file__).resolve().parent/'results'
def read(name):
    return pd.read_csv(folder/(name+'.csv'))
risk=read('risk')
assert risk.model.nunique()==37 and len(risk)==3552
for _,g in risk.groupby('model'):
    assert np.all(np.diff(g.coverage)>=0) and np.all(g.coverage+1e-10>=g.target)
    assert np.all(g.detected<=g.cases+1e-10)
selected=risk.query("model=='Selected'").set_index('target')
np.testing.assert_allclose(selected.loc[[.8,1],'error'],[.137689,.184434],atol=.00001)
cal=read('calibration').set_index('model')
assert len(cal)==37
np.testing.assert_allclose(cal.loc['Selected'],[.022511,1.055738,-.062467],atol=.00001)
assert len(read('pairs'))==136
assert (read('dependence').groupby('feature').n.sum()==5000).all()
sets=read('sets')
np.testing.assert_allclose(sets.single+sets.both+sets['empty'],1)
np.testing.assert_allclose(sets.single+2*sets.both,sets['size'])
np.testing.assert_allclose(sets.query("year==2023 and method=='pooled'").coverage,[.892919],atol=.00001)
learn=read('learning')
assert len(learn)==25 and learn.groupby('fraction').fold.nunique().min()==5
np.testing.assert_allclose(learn.groupby('fraction').held.mean(),[.770005,.773240,.774579,.775093,.775529],atol=.00001)
print('Aggregate checks passed for all six analyses.')
''')

# %% 18  Project/analysis/benchmark/check.py
SOURCES['Project/analysis/benchmark/check.py'] = ("2928ea5932bd929eb37d24ccc48a7e215f0958a50953497ef0f77dcda8c36b8e", r'''from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
import os,sys,subprocess
os.chdir(Path(__file__).resolve().parent)
if not __debug__: raise RuntimeError('Remove -O')
r=Path('results')
for l in (r/'SHA256SUMS.txt').read_text().splitlines():
 h,n=l.split(maxsplit=1)
 assert hashlib.sha256((r/n).read_bytes()).hexdigest()==h
for n,h in json.loads((r/'INPUTS.json').read_text()).items():
 f=Path('code')/n
 if not f.exists(): f=Path('code/data/raw')/n
 if not f.exists():
  assert json.loads(Path('code/data/sources.json').read_text())[n]['sha256']==h
  print('Manifest only',n)
  continue
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h,n
print('Hashes OK')
b=r/'benchmark'
d=pd.read_csv(b/'metrics.csv')
keys=['fold','arm','model','cut']
def match(x,y):
 pd.testing.assert_frame_equal(x.set_index(keys).sort_index().sort_index(axis=1),y.set_index(keys).sort_index().sort_index(axis=1),check_dtype=False,atol=1e-9,rtol=1e-10)
match(d,pd.concat([pd.read_csv(p) for p in (b/'checkpoints').glob('*.csv')]))
assert len(d)==864 and not d.duplicated(keys).any() and d.groupby(keys[:-1]).size().eq(4).all()
assert (d.raw_TP+d.raw_FN==d.events_eval).all() and (d.raw_TN+d.raw_FP+d.events_eval==d.n_eval).all()
a,c,e,f=d.TN,d.FP,d.FN,d.TP
n=a+c+e+f
rec=f/(f+e);sp=a/(a+c)
for k,v in dict(accuracy=(a+f)/n,recall=rec,specificity=sp,precision=f/(f+c),F1=2*f/(2*f+c+e),F2=5*f/(5*f+4*e+c),MCC=(f*a-c*e)/np.sqrt((f+c)*(f+e)*(a+c)*(a+e)),NPV=a/(a+e),balanced=(rec+sp)/2,GMean=np.sqrt(rec*sp),FNR=1-rec,FPR=1-sp,kappa=2*(a*f-c*e)/((a+c)*(c+f)+(a+e)*(e+f)),prevalence=(e+f)/n,n_eval=n).items():
 np.testing.assert_allclose(d[k],v,atol=1e-9,equal_nan=True,err_msg=k)
t=d.query('fold==0 and cut==0.2')
match(t,pd.read_csv(b/'temporal.csv'))
v=pd.read_csv(b/'cv_summary.csv',header=[0,1],index_col=[0,1])
g=d.query('fold>0 and cut==0.2').groupby(['arm','model'])
pd.testing.assert_frame_equal(v,g[list(v.columns.get_level_values(0).unique())].agg(['mean','std']),atol=1e-9)
bad=d.MCC.isna()
assert (bad==d.NPV.isna()).all() and (bad==(d.raw_TN+d.raw_FN==0)).all()
print('all checks passed',bad.sum(),d[bad].groupby(['fold','cut']).size())
print(t[t.MCC.isna()][['arm','model']])
for k in ['auc','ap','brier','F1','MCC','ECE10']:
 print(k, t.loc[(t[k].idxmin() if k in ['brier','ECE10'] else t[k].idxmax()),['arm','model',k]].tolist())
print(v['ap','mean'].nlargest(4))
print(t[t.model=='XGB'][['arm','auc','ap','brier','recall','precision','specificity','F1','MCC']].round(4).to_string(index=False))
subprocess.run([sys.executable,'code/tests/compare.py'],env=dict(os.environ,FALLS_OUT=str(r.resolve()/'baseline')),check=True)
assert len(list((b/'checkpoints').glob('*.csv')))==216
assert len((r/'SHA256SUMS.txt').read_text().splitlines())==522
assert len(t)==36 and len(v)==36 and bad.sum()==125
assert set(d.cut)=={.1,.2,.3,.5}
assert json.loads((r/'STATUS.json').read_text())['status']=='COMPLETE'
print('PASS | archived results and code checked. No models trained.')
''')

# %% 19  Project/analysis/benchmark/code/data/download_data.py
SOURCES['Project/analysis/benchmark/code/data/download_data.py'] = ("4cafbb90c39fbb81eee3e68f55596bd7ca65defb3e78d2f5a8719498ffa26502", r'''"""Verify or assemble the three inputs. Fall back to official URLs when absent."""

from pathlib import Path
import hashlib, json, urllib.request
import os, shutil, tempfile

# Run from any directory as a script, or from the project root / notebooks in Jupyter.
here = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
root = next(
    (x for x in [here, *here.parents] if (x / "data" / "raw").is_dir()), Path.cwd()
)
data_dir = Path(os.environ.get("FALLS_DATA", root / "data" / "raw"))
out = Path(os.environ.get("FALLS_OUT", root / "outputs"))
out.mkdir(exist_ok=True, parents=True)


def digest(path):
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def fetch(f, url, h):
    p = data_dir / f
    if p.exists():
        if digest(p) != h:
            raise ValueError("Source changed. Check codebook and hash for " + str(p))
        return p
    parts = sorted(data_dir.glob(f + ".part*"))
    target = data_dir if os.access(data_dir, os.W_OK) else out / "cache"
    target.mkdir(exist_ok=True, parents=True)
    p = target / f
    if p.exists() and digest(p) == h:
        return p
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp) / f
        if parts:
            with stage.open("wb") as dest:
                for part in parts:
                    with part.open("rb") as src:
                        shutil.copyfileobj(src, dest)
        else:
            urllib.request.urlretrieve(url, stage)
        if digest(stage) != h:
            raise ValueError("Incomplete parts or unexpected upstream version for " + f)
        stage.replace(p)
    return p


if __name__ == "__main__":
    for name, rec in json.loads((root / "data/sources.json").read_text()).items():
        f = fetch(name, rec["url"], rec["sha256"])
        print("Verified", f.name, f.stat().st_size)
''')

# %% 20  Project/analysis/benchmark/code/run_all.py
SOURCES['Project/analysis/benchmark/code/run_all.py'] = ("f50dd61e50c868bb414d2ea0f5d24cd055d65379eed3085fb637b19d8ff834f5", r'''"""Run the complete analysis and produce one evidence archive. Python 3.12."""
from pathlib import Path
import csv,datetime,hashlib,json,os,platform,shutil,subprocess,sys,traceback,venv,zipfile
root=Path(__file__).resolve().parent
os.chdir(root)
base=root/'RESULTS'
base.mkdir(exist_ok=True)
log=base/'execution.log'
b=base/'benchmark'
ref=base/'baseline'
def digest(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def write(f,x):
    f.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def run(*args,output=None):
    with log.open('ab') as stream:
        print('Starting',args[-1],flush=True)
        stream.write(('\nStage '+str(args[-1])+'\n').encode());stream.flush()
        if output:
            with output.open('wb') as f:subprocess.run(args,stdout=f,stderr=stream,check=True)
        else:
            with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as p:
                for line in p.stdout:
                    stream.write(line);stream.flush()
                    if line.startswith((b'Fitting',b'Resumed',b'Finished',b'All 17',b'ERROR',b'Reading BRFSS')): print(line.decode(errors='replace').strip(),flush=True)
                if p.wait():raise RuntimeError(f"Stage failed: {args[-1]}. Check execution.log")
def pack(status,reason=''):
    checks=list((b/'checkpoints').glob('*.csv'))
    write(base/'STATUS.json',dict(status=status,completed_checkpoints=len(checks),expected=216,reason=reason,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    archive=root/('Falls-RESULTS.zip' if status=='COMPLETE' else 'Falls-PARTIAL.zip')
    files=sorted(f for f in base.rglob('*') if f.is_file() and f!=base/'SHA256SUMS.txt' and f.suffix!='.tmp')
    hashes=base/'SHA256SUMS.txt'
    hashes.write_text(''.join(digest(f)+'  '+f.relative_to(base).as_posix()+'\n' for f in files))
    with zipfile.ZipFile(archive.with_suffix('.tmp'),'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for f in files+[hashes]:z.write(f,f.relative_to(base))
    with zipfile.ZipFile(archive.with_suffix('.tmp')) as z:
        if z.testzip():raise ValueError('Archive integrity failure')
    archive.with_suffix('.tmp').replace(archive)
    print(status,archive,flush=True)
def main():
    if sys.version_info[:2] not in ((3,11),(3,12),(3,13)) or not __debug__:raise RuntimeError('Use standard Python 3.12 without -O')
    os.environ.update(FALLS_DATA=str(root/'data/raw'),FALLS_OUT=str(ref),RESULT_ROOT=str(base),PYTHONUTF8='1',PYTHONUNBUFFERED='1',MPLBACKEND='Agg',OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    files={}
    for name,meta in json.loads(Path('data/sources.json').read_text()).items():
        f=Path('data/raw')/name
        if f.stat().st_size!=meta['bytes'] or digest(f)!=meta['sha256']: raise ValueError(f'Input mismatch {name}')
        files[name]=meta['sha256']
    for f in sorted([*Path('.').glob('*.py'),*Path('src').glob('*.*'),Path('requirements.txt'),Path('tests/compare.py')]):
        files[str(f)]=digest(f)
    signature=base/'INPUTS.json'
    if signature.exists() and json.loads(signature.read_text())!=files:raise ValueError('Use a fresh extraction. Inputs changed.')
    write(signature,files)
    if '--current-env' in sys.argv: py=Path(sys.executable)
    else:
        env=root/'.venv'
        py=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        if not py.exists():venv.create(str(env),with_pip=True)
        run(py,'-m','pip','install','--disable-pip-version-check','--quiet','-r','requirements.txt')
    os.environ['PATH']=str(py.parent)+os.pathsep+os.environ.get('PATH','')
    node=shutil.which('node')
    if not node and '--current-env' not in sys.argv:
        run(py,'-m','pip','install','--quiet','nodejs-wheel==22.20.0')
        node=shutil.which('node')
    snapshot=subprocess.check_output([py,'-c','import sys,platform,psutil,json,importlib.metadata as im; print(json.dumps(dict(python=sys.version,os=platform.system(),arch=platform.machine(),cpus=psutil.cpu_count(),ram_bytes=psutil.virtual_memory().total,packages={p:im.version(p) for p in ["pandas","numpy","scipy","scikit-learn","imbalanced-learn","lightgbm","psutil","matplotlib","openpyxl","joblib","threadpoolctl","sklearn-compat"]},xgboost=__import__("xgboost").__version__)))'])
    cfg=json.loads(snapshot)
    config=base/'environment.json'
    if config.exists():
        prior=json.loads(config.read_text())
        if any(prior[k]!=cfg[k] for k in ['python','packages','xgboost','arch','os']):raise RuntimeError('Start a fresh directory after changing software')
    write(config,cfg)
    if not (base/'baseline.ok').exists():
        run(py,'-u','Falls.py')
    run(py,'tests/compare.py')
    (base/'baseline.ok').write_text('17 tables matched saved reference and 36 chart files present.')
    if node:
        for name in ['age','cost']:
            run(node,'src/'+name+'.js',output=base/(name+'.json'))
        (base/'node-version.txt').write_bytes(subprocess.check_output([node,'--version']))
    run(py,'-u','benchmark.py')
    if not node:raise RuntimeError('Missing Node.js for two supplementary audits. Install Node and resume.')
    run(py,'verify.py')
    pack('COMPLETE')
if __name__=='__main__':
    try:
        if '--pack-partial' in sys.argv: pack('PARTIAL','Manual recovery after interruption')
        else:main()
    except BaseException as e:
        with log.open('a',encoding='utf8') as f:traceback.print_exc(file=f)
        pack('PARTIAL',str(e))
        raise
''')

# %% 21  Project/analysis/benchmark/code/src/age.js
SOURCES['Project/analysis/benchmark/code/src/age.js'] = ("7a5f979a7ae754776d1228e4f755ce0f3d021438c0594b525a09057e2d836e55", r'''// Run with Node.js. The two arrays hold dashboard exports.
const [groups,thresholds]=[[{"Year":2020,"Group":"All","N":260037,"Events":36102,"Raw":0.138834089,"Weighted":0.1242499124},{"Year":2020,"Group":"Female","N":145963,"Events":20605,"Raw":0.1411659119,"Weighted":0.1308209201},{"Year":2020,"Group":"Male","N":114074,"Events":15497,"Raw":0.1358504129,"Weighted":0.1167844907},{"Year":2020,"Group":"45-54","N":56459,"Events":6667,"Raw":0.1180856905,"Weighted":0.106842351},{"Year":2020,"Group":"55-64","N":72499,"Events":10283,"Raw":0.1418364391,"Weighted":0.1233846588},{"Year":2020,"Group":"65-74","N":76625,"Events":10386,"Raw":0.13554323,"Weighted":0.1258028736},{"Year":2020,"Group":"75+","N":54454,"Events":8766,"Raw":0.1609799096,"Weighted":0.1537377682},{"Year":2023,"Group":"All","N":288978,"Events":40709,"Raw":0.1408723155,"Weighted":0.128893667},{"Year":2023,"Group":"Female","N":158592,"Events":22803,"Raw":0.1437840496,"Weighted":0.134554357},{"Year":2023,"Group":"Male","N":130386,"Events":17906,"Raw":0.137330695,"Weighted":0.1224917009},{"Year":2023,"Group":"45-54","N":57857,"Events":6682,"Raw":0.1154916432,"Weighted":0.1057704196},{"Year":2023,"Group":"55-64","N":73725,"Events":10760,"Raw":0.1459477789,"Weighted":0.1343553531},{"Year":2023,"Group":"65-74","N":87316,"Events":12290,"Raw":0.1407531266,"Weighted":0.1327213266},{"Year":2023,"Group":"75+","N":70080,"Events":10977,"Raw":0.156635274,"Weighted":0.149995691}],[{"Cohort":"Internal","Cut":0.1,"Count":18798,"Flag":0.3536567383,"Sens":0.7107768495,"Spec":0.6978843728,"PPV":0.2534788244,"FP1000":264.0122440474,"FN1000":36.4773600656},{"Cohort":"Internal","Cut":0.2,"Count":9163,"Flag":0.1750777944,"Sens":0.5068467386,"Spec":0.8728045272,"PPV":0.3651202642,"FP1000":111.153343864,"FN1000":62.197403802},{"Cohort":"Internal","Cut":0.3,"Count":4946,"Flag":0.0976984963,"Sens":0.3628961937,"Spec":0.9405759765,"PPV":0.46847334,"FP1000":51.9293554364,"FN1000":80.3527134639},{"Cohort":"Internal","Cut":0.5,"Count":1560,"Flag":0.0340012811,"Sens":0.1655919397,"Spec":0.984990449,"PPV":0.6142345762,"FP1000":13.1165186197,"FN1000":105.2370918526},{"Cohort":"Temporal","Cut":0.1,"Count":118212,"Flag":0.3953743107,"Sens":0.7592088519,"Spec":0.658460642,"PPV":0.2475052382,"FP1000":297.5170977538,"FN1000":31.03645407},{"Cohort":"Temporal","Cut":0.2,"Count":59947,"Flag":0.2043996292,"Sens":0.5691711496,"Spec":0.8495739641,"PPV":0.3589172687,"FP1000":131.0370725557,"FN1000":55.5311103805},{"Cohort":"Temporal","Cut":0.3,"Count":31741,"Flag":0.1127897497,"Sens":0.3964675434,"Spec":0.9291847713,"PPV":0.4530744652,"FP1000":61.6875941674,"FN1000":77.7915114926},{"Cohort":"Temporal","Cut":0.5,"Count":10023,"Flag":0.0384931446,"Sens":0.1740240558,"Spec":0.9815607518,"PPV":0.582716714,"FP1000":16.0625458492,"FN1000":106.4630683148}]];
const sum=a=>a.reduce((x,y)=>x+y,0),I=[0,1,2,3],K=[0,1];
function counts(year){
 const g=groups.filter(r=>r.Year==year), all=g.find(r=>r.Group==='All');
 const d=['45-54','55-64','65-74','75+'].map(k=>g.find(r=>r.Group==k)).map(r=>[r.N-r.Events,r.Events]);
 if(sum(d.flat())!==all.N||sum(d.map(r=>r[1]))!==all.Events)throw Error('totals');
 return d;
}
let seed=42;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function draw(w){let p=rand()*sum(w);for(let i=0;i<w.length;i++){p-=w[i];if(p<0)return i}return w.length-1}
const empty=()=>I.map(()=>[0,0]),total=d=>K.map(k=>sum(d.map(a=>a[k])));
function fit(d,method){
 const [n,p]=total(d),w=method==='Weight'?n/p:1;
 let a=d.map(r=>r.slice());
 if(method==='ROS')for(let j=0;j<n-p;j++)a[draw(d.map(r=>r[1]))][1]++;
 if(method==='RUS'){
 const remain=d.map(r=>r[0]);for(let row of a)row[0]=0;
 for(let j=0;j<p;j++){let i=draw(remain);remain[i]--;a[i][0]++}
 }
 if(n+p===260037)observed[method]=a;
 function weighted(x){return x.map(([u,v])=>[u,v*w])}
 const t=weighted(a),m=total(t),rate=r=>r[1]/sum(r);
 let b=0,c=0;
 for(let q=0;q<20;q++){
 let u=0,v=0,h=0,g=0,l=0;
 for(let i of I){let f=1/(1+Math.exp(-b-c*i)),r=t[i][1]-sum(t[i])*f,z=sum(t[i])*f*(1-f);
 u+=r;v+=r*i;h+=z;g+=z*i;l+=z*i*i}
 b+=(l*u-g*v)/(h*l-g*g);c+=(h*v-g*u)/(h*l-g*g)
 }
 function tree(x){
 let scores=[];
 function split(lo,hi){let parent=total(x.slice(lo,hi)),best=Infinity,cut=0;
 for(let j=lo+1;j<hi;j++){
 let loss=sum([x.slice(lo,j),x.slice(j,hi)].map(s=>{let [a,b]=total(s);return a*b/(a+b)}));
 if(loss<best&&loss<parent[0]*parent[1]/sum(parent)){best=loss;cut=j}}
 if(cut){split(lo,cut);split(cut,hi)}else for(let i=lo;i<hi;i++)scores[i]=rate(parent)}
 split(0,4);return scores
 }
 let forest=I.map(()=>0),flat=a.flat(),nobs=sum(flat),cum=flat.map((_,i)=>sum(flat.slice(0,i+1)));
 for(let j=0;j<64;j++){
 let sample=empty();
 for(let k=0;k<nobs;k++){let u=rand()*nobs,i=0;while(u>=cum[i])i++;sample[i>>1][i%2]++}
 let s=tree(weighted(sample));for(let i of I)forest[i]+=s[i]/64
 }
 let gauss=I.map(i=>rate(K.map(k=>{
 let mu=sum(I.map(j=>t[j][k]*j))/m[k],v=sum(I.map(j=>t[j][k]*(j-mu)**2))/m[k];
 return m[k]*Math.exp(-((i-mu)**2)/(2*v))/Math.sqrt(v)})));
 return {Logistic:I.map(i=>1/(1+Math.exp(-b-c*i))),CART:tree(t),Forest:forest,GNB:gauss}
}
function metric(tn,fp,fn,tp){
 let n=tn+fp+fn+tp,rec=tp/(tp+fn),spec=tn/(tn+fp),den=Math.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn));
 const expected=((tn+fp)*(tn+fn)+(tp+fn)*(tp+fp))/(n*n);
 return {tn,fp,fn,tp,kappa:((tn+tp)/n-expected)/(1-expected),gmean:Math.sqrt(rec*spec),fnr:1-rec,fpr:1-spec,npv:tn+fn?tn/(tn+fn):null,f2:5*tp/(5*tp+4*fn+fp),acc:(tn+tp)/n,bal:(rec+spec)/2,rec,spec,ppv:tp+fp?tp/(tp+fp):null,f1:2*tp/(2*tp+fp+fn),mcc:den?(tp*tn-fp*fn)/den:null}
}
function score(s,d){
 let [n,p]=total(d),brier=sum(I.map(i=>d[i][0]*s[i]**2+d[i][1]*(1-s[i])**2))/(n+p);
 let auc=0,ap=0;
 for(let i of I){
 let below=sum(I.map(j=>d[j][0]*(s[j]<s[i]?1:s[j]===s[i]?.5:0)));
 let above=total(d.filter((r,j)=>s[j]>=s[i]));
 auc+=below*d[i][1]/(n*p);ap+=d[i][1]*above[1]/sum(above)/p}
 let [tn,fn]=total(d.filter((r,i)=>s[i]<.5));
 let logloss=-sum(I.map(i=>d[i][1]*Math.log(s[i])+d[i][0]*Math.log1p(-s[i])))/(n+p);
 let ece=sum(Array.from({length:10},(_,j)=>Math.abs(sum(I.map(i=>Math.min(9,Math.floor(10*s[i]))===j?d[i][1]-s[i]*sum(d[i]):0)))))/(n+p);
 return {logloss,ece,...metric(tn,n-tn,fn,p-fn),auc,ap,brier,mean:sum(I.map(i=>s[i]*sum(d[i])))/(n+p)}
}
const train=counts(2020),test=counts(2023),folds=Array.from({length:5},empty);
for(let k of K){let w=train.map(r=>r[k]),n=sum(w);for(let j=0;j<n;j++){let i=draw(w);w[i]--;folds[(j+k)%5][i][k]++}}
let rows=[],observed={};
for(let method of ['Raw','Weight','ROS','RUS']){
 const cv=folds.map(f=>fit(train.map((r,i)=>r.map((n,k)=>n-f[i][k])),method));
 for(let [model,s] of Object.entries(fit(train,method))){
 let tests=cv.map((a,i)=>score(a[model],folds[i]));
 rows.push({model,method,cvAUC:sum(tests.map(x=>x.auc))/5,s,...score(s,test),folds:tests})}}
let xgb=thresholds.map(r=>{let tp=r.Flag*1000-r.FP1000,tn=(1-r.Flag)*1000-r.FN1000;
 let q=metric(tn,r.FP1000,r.FN1000,tp);
 if(Math.abs(q.rec-r.Sens)>1e-7||Math.abs(q.spec-r.Spec)>1e-7||Math.abs(q.ppv-r.PPV)>1e-7)throw Error('mismatch');
 return {net1000:tp-r.FP1000*r.Cut/(1-r.Cut),all1000:(tp+r.FN1000)-(1000-tp-r.FN1000)*r.Cut/(1-r.Cut),cohort:r.Cohort,cut:r.Cut,...q}});
console.log(JSON.stringify({train,test,rows,xgb,observed},null,2));

''')

# %% 22  Project/analysis/benchmark/code/src/build_dashboard.py
SOURCES['Project/analysis/benchmark/code/src/build_dashboard.py'] = ("49fb9f3809774c9468b5071616389f9c44337a05790b3c25f78a36e3da2ab0a3", r'''import os
from pathlib import Path
root = Path(__file__).resolve().parents[1]
out = Path(os.environ.get('FALLS_OUT',root/'outputs')).resolve()
out.mkdir(exist_ok=True, parents=True)
from pathlib import Path
import base64,json
import pandas as pd
o=out
h="""<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>تكرار السقوط | تحليل بيانات الرعاية الصحية</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f0f5f5;font:17px/1.8 Tahoma,Arial;color:#153652}main{max-width:1080px;margin:auto;padding:16px}header{background:#10354b;color:white;padding:30px 5%;border-radius:18px;border-bottom:6px solid #14aa96}h1{font-size:clamp(25px,4vw,39px);margin:.3em 0}h2{font-size:22px;margin:0 0 10px;color:#006c63}p{margin:.6em 0}section,article{margin:16px 0;padding:22px;background:white;border-radius:16px;break-inside:avoid}button,select{background:#edf4f4;border:1px solid #a5c9c6;border-radius:8px;padding:9px 14px;font:inherit;color:#144054;cursor:pointer;margin:4px}button.on{background:#056d64;color:white}a{color:#00675f}img{width:100%;height:auto;display:block;margin:16px auto}summary{cursor:pointer;font-weight:bold;color:#006c63}.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:15px 0}.row div{background:#eef5f6;border-radius:10px;padding:13px}.row strong{display:block;color:#046e66;font:700 26px/1.6 Arial;direction:ltr;text-align:right}small{color:#4c6375}.bar{height:14px;background:#e3eeee;border-radius:10px;overflow:hidden}.bar i{display:block;height:100%;background:#077d71}.warning{border-right:4px solid #bf572b;padding:6px 14px;background:#fff4e9}nav{margin:14px 0}nav a{margin:7px;display:inline-block}h3{font-size:18px}bdi{font-family:Arial} @media print{button,nav{display:none} section{break-inside:auto}}</style>
<main><header>تحليل بيانات الرعاية الصحية &nbsp; / &nbsp; دراسة استكشافية
<p lang="en" dir="ltr">Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data</p><h1>من أبلغ عن سقوط متكرر خلال السنة الماضية؟</h1>
<p><b>الفئة المستهدفة</b> بالغون بعمر 45 سنة فأكثر يعيشون في المجتمع، بمن فيهم متوسّطو العمر وكبار السن.</p>
<p><b>السقوط</b> هو حدث غير مقصود يفقد فيه الشخص توازنه أثناء المشي أو الوقوف أو الانتقال من وضعية إلى أخرى، فيستقر على الأرض أو على سطح أدنى منه، سواء نتجت عن ذلك إصابة أم لا. ويُستثنى من ذلك التغيير المتعمد في الوضعية.</p>
<p>سقوطان فأكثر خلال 12 شهرًا = سقوط متكرر. من تعثّر واستعاد توازنه دون الاستقرار على مستوى أدنى لا يُحسب ضمن السقوط.</p></header>
<nav><a href="#rates">الفئات</a><a href="#signals">الأخطاء</a><a href="#plots">الرسوم</a><a href="#tech">التقنيات</a></nav>
<section id="rates"><h2>استكشف العينة الأمريكية</h2>
<label>السنة <select id="year"><option>2023</option><option>2020</option></select></label>
<label>المجموعة <select id="group"><option value="All">الجميع</option><option value="Female">النساء</option><option value="Male">الرجال</option><option>45-54</option><option>55-64</option><option>65-74</option><option value="75+">75 فأكثر</option></select></label>
<div class="row" id="cards" aria-live="polite"></div>
<small>العدد من سجلات العينة الفعلية. تأخذ النسبة الموزونة في الحسبان اختلاف أوزان المشاركين في المسح. تخص الخيارات هذا القسم فقط.</small>
<h3>مقارنة العمر والصحة العامة في السنة المختارة</h3>
<label>الصحة المبلّغ عنها <select id="health"><option value="1">ممتازة</option><option value="2">جيدة جدًا</option><option value="3">جيدة</option><option value="4">مقبولة</option><option value="5" selected>سيئة</option></select></label><div id="healthbars"></div><small>النسب موزونة لكل فئة عمرية على حدة. الحد الأعلى للمقياس 50%. لا يطبّق مرشح المجموعة أعلاه على هذه المقارنة.</small></section>
<section id="signals"><h2>ماذا يحدث عند تغيير عتبة التصنيف؟</h2><p>تجربة على نتائج XGBoost في 2023. رفع العتبة يجعل تصنيف الشخص ضمن مجموعة السقوط المتكرر أصعب. النتائج لكل ألف شخص بعد تطبيق أوزان المسح.</p>
<div id="buttons"></div><div id="errors" aria-live="polite"></div>
<p class="warning">الحالة الفائتة هنا شخص أبلغ عن سقوط متكرر ولم تصنّفه الخوارزمية كذلك. هذه أمثلة تعليمية لفهم المفاضلة بين الأخطاء، ولا تصلح لاختيار عتبة علاجية.</p></section>
<section id="plots"><h2>معرض التحليل • 12 شكلًا و24 لوحة</h2><label>المرحلة <select id="stage"><option value="0">جميع المراحل</option><option value="1">البيانات الخام والمعالجة</option><option value="2">التحليل الاستكشافي</option><option value="3">التقييم والتفسير</option><option value="4">المقارنة البرازيلية</option></select></label></section>"""
titles=[
('قبل التنظيف وبعد تحديد العينة','الرمز 88 يعني عدم وقوع سقوط، والرمزان 77 و99 لإجابات غير صالحة للتحليل. استُبعدت الإجابات غير المعروفة والمرفوضة والفارغة، ثم طُبّق شرط العمر. العمود الأخير يبيّن عدد الحالات داخل العينة.'),
('القيم المفقودة','كان مؤشر كتلة الجسم الأكثر فقدًا. استخدمنا وسيط كل متغير في بيانات التدريب. ملء الخلايا لا يزيل عدم اليقين في القيمة الأصلية.'),
('تكرار السقوط والإصابة','بين من توافرت لهم إجابة صالحة عن الإصابة في 2023، بلغت نسبة إصابة واحدة على الأقل 47.04% مع التكرار مقابل 35.13% مع سقطة واحدة. قد ترتفع النسبة لأن فرص التعرض للإصابة أكثر.'),
('العمر والجنس','المشاركون في عامي المسح عينتان مقطعيتان. لا تعني الخطوط أننا تابعنا الأشخاص أنفسهم وهم يتقدمون في العمر.'),
('العمر والصحة العامة','داخل عمر 45–54 في 2023، تراوحت النسبة بين 4.4% عند من وصفوا صحتهم بالممتازة و41.4% عند من وصفوها بالسيئة. لم نثبت اتجاه السبب.'),
('القيود الوظيفية','يمثل الطرف البرتقالي وجود المشكلة. في 2023 أبلغ 32.8% ممن لديهم صعوبة في المشي عن سقوط متكرر مقابل 7.6% من دون هذه الصعوبة.'),
('تمييز الحالات ودقة التصنيف','يتفوق النموذجان ذوا المدخلات الـ17 على النموذجين المبسطين. AUC تقيس ترتيب درجات الحالات مقارنة بغيرها، ولا تعبّر عن نسبة الإجابات الصحيحة.'),
('المعايرة','يقارن كل موضع متوسط الدرجات بالنسبة المرصودة ضمن عُشر من العينة. وقوع النقطة أسفل القطر يعني أن متوسط تقدير النموذج أعلى من النسبة المرصودة.'),
('مفاضلة العتبات','انظر إلى القسم التفاعلي أعلاه. ترتفع النوعية عند رفع العتبة، لكن عدد الحالات الفائتة يرتفع معها.'),
('ما الذي أثّر في درجات النموذج؟','كانت صعوبة المشي الأبرز في تحليل TreeSHAP، ثم أيام اعتلال الصحة البدنية. في اللوحة اليمنى يرمز الأحمر إلى قيمة أعلى للمدخل ويعبّر المحور الأفقي عن مقدار مساهمته في الدرجة. لا تعني الأهمية السببية.'),
('فروق الأداء بين المجموعات','قيمة AUC أقل عند عمر 65 فأكثر مقارنة بأعمار 45–64. هذه المقارنة لا تحسم العدالة أو صلاحية الاستخدام السريري.'),
('البرازيل • حدود التحقق الخارجي','من بين 80 مشاركًا بعمر 45 سنة فأكثر أبلغ أربعة فقط عن تكرار السقوط. اختُبر نموذجا العمر والجنس وإضافة مؤشر الكتلة فقط. درجة التوازن تحليل وصفي مستقل.')]
for i,(title,caption) in enumerate(titles,1):
 stage=1 if i<=2 else 2 if i<=6 else 3 if i<=11 else 4
 h+=f'<article data-step="{stage}"><h2>{i}　{title}</h2><p>{caption}</p><img loading="lazy" src="data:image/png;base64,'+base64.b64encode((o/f'F{i:02}.png').read_bytes()).decode()+'" alt="'+title+'"></article>'
h+="""
<section id="tech"><h2>أين تدخل التقنيات الطبية الحديثة؟</h2>
<p>لم يجمع المسح إشارات حسّاسات أو صورًا. هذه مسارات بحثية مستقلة، ولم تُستخدم لتدريب النماذج.</p>
<details open><summary>الحسّاسات القابلة للارتداء</summary>تسجّل التسارع والدوران وتسمح بقياس تذبذب خطوات المشي. في مراجعة عام 2026 شملت 20 دراسة بلغت الحساسية المجمّعة 55% والنوعية 89%. اختلاف مخرجات الدراسات يمنع مقارنة هذه الأرقام مباشرة بأداء نموذجنا. <a href="https://pubmed.ncbi.nlm.nih.gov/41889634/">المرجع</a></details>
<details><summary>كاميرات العمق وتحليل الحركة</summary>يمكن أتمتة توقيت النهوض من الكرسي والمشي والعودة. دراسة تجريبية في 2026 قارنت القياسات الآلية بقياسات اختصاصيين، وتبقى الحاجة إلى تحقق مستقبلي. <a href="https://pubmed.ncbi.nlm.nih.gov/42050345/">المرجع</a></details>
<details><summary>الواقع الافتراضي والتأهيل</summary>بحثت تجربة عشوائية في التوازن والخوف من السقوط. تحسّن الثقة بالتوازن لا يثبت وحده انخفاض عدد السقطات. <a href="https://pubmed.ncbi.nlm.nih.gov/42223906/">المرجع</a></details>
</section><p>المصادر　<a href="https://www.cdc.gov/brfss/annual_data/annual_2020.html">BRFSS 2020</a>　<a href="https://www.cdc.gov/brfss/annual_data/annual_2023.html">BRFSS 2023</a>　<a href="https://physionet.org/content/hbedb/1.0.0/">HBEDB</a></p><small>لوحة تعليمية للفريق. جميع المؤشرات تخص تاريخ السقوط المبلّغ عنه خلال السنة السابقة.</small></main><script>"""
for n in ['groups','thresholds','heat']:h+='const '+n+'='+pd.read_csv(o/(n+'.csv')).to_json(orient='records')+';\n'
h+="""
const el=id=>document.getElementById(id), pc=n=>(n*100).toFixed(2)+'%',card=(title,val)=>'<div>'+title+'<strong>'+val+'</strong></div>';
function update(){
let g=groups.find(x=>x.Year==el('year').value&&x.Group==el('group').value);
el('cards').innerHTML=card('عدد المشاركين',g.N.toLocaleString('en-US'))+card('حالات التكرار',g.Events.toLocaleString('en-US'))+card('النسبة الخام',pc(g.Raw))+card('النسبة الموزونة',pc(g.Weighted));
el('healthbars').innerHTML=heat.filter(x=>x.Year==el('year').value&&x.Health==el('health').value).map(x=>'<bdi>'+['45–54','55–64','65–74','75+'][x.AgeBand]+'</bdi>　<bdi>'+pc(x.Rate)+'</bdi>　<small>حجم الفئة '+x.N.toLocaleString('en-US')+'</small><div class="bar"><i style="width:'+200*x.Rate+'%"></i></div>').join('')}
for(let k of ['year','group','health'])el(k).onchange=update;update();
function cut(v){
let t=thresholds.find(x=>x.Cohort==='Temporal'&&x.Cut==v);
el('errors').innerHTML='<div class="row">'+card('الحساسية',pc(t.Sens))+card('النوعية',pc(t.Spec))+card('القيمة التنبؤية الإيجابية',pc(t.PPV))+'</div><div class="row">'+card('إجمالي المصنّفين إيجابيًا',Math.round(t.Flag*1000))+card('إنذارات خاطئة',Math.round(t.FP1000))+card('حالات فائتة',Math.round(t.FN1000))+'</div>';
document.querySelectorAll('button').forEach(b=>b.className=b.value==v?'on':'')}
for(let n of [.1,.2,.3,.5]){let b=document.createElement('button');b.value=n;b.textContent=n.toFixed(2);b.onclick=()=>cut(n);el('buttons').append(b)}cut(.2);
el('stage').onchange=function(){document.querySelectorAll('article').forEach(a=>a.hidden=this.value!='0'&&a.dataset.step!=this.value)}
</script></html>"""
(out/'Dashboard-AR.html').write_text(h)
''')

# %% 23  Project/analysis/benchmark/code/src/cost.js
SOURCES['Project/analysis/benchmark/code/src/cost.js'] = ("d2ac3afd256fb511b8087d57e3d9f96e63d375a65754936190ceb2a17e5a247b", r'''const input=[{"Cohort":"Internal","Cut":0.1,"Count":18798,"Flag":0.3536567383,"Sens":0.7107768495,"Spec":0.6978843728,"PPV":0.2534788244,"FP1000":264.0122440474,"FN1000":36.4773600656},{"Cohort":"Internal","Cut":0.2,"Count":9163,"Flag":0.1750777944,"Sens":0.5068467386,"Spec":0.8728045272,"PPV":0.3651202642,"FP1000":111.153343864,"FN1000":62.197403802},{"Cohort":"Internal","Cut":0.3,"Count":4946,"Flag":0.0976984963,"Sens":0.3628961937,"Spec":0.9405759765,"PPV":0.46847334,"FP1000":51.9293554364,"FN1000":80.3527134639},{"Cohort":"Internal","Cut":0.5,"Count":1560,"Flag":0.0340012811,"Sens":0.1655919397,"Spec":0.984990449,"PPV":0.6142345762,"FP1000":13.1165186197,"FN1000":105.2370918526},{"Cohort":"Temporal","Cut":0.1,"Count":118212,"Flag":0.3953743107,"Sens":0.7592088519,"Spec":0.658460642,"PPV":0.2475052382,"FP1000":297.5170977538,"FN1000":31.03645407},{"Cohort":"Temporal","Cut":0.2,"Count":59947,"Flag":0.2043996292,"Sens":0.5691711496,"Spec":0.8495739641,"PPV":0.3589172687,"FP1000":131.0370725557,"FN1000":55.5311103805},{"Cohort":"Temporal","Cut":0.3,"Count":31741,"Flag":0.1127897497,"Sens":0.3964675434,"Spec":0.9291847713,"PPV":0.4530744652,"FP1000":61.6875941674,"FN1000":77.7915114926},{"Cohort":"Temporal","Cut":0.5,"Count":10023,"Flag":0.0384931446,"Sens":0.1740240558,"Spec":0.9815607518,"PPV":0.582716714,"FP1000":16.0625458492,"FN1000":106.4630683148}];
const evaluate=(cohort,cost)=>[...input.filter(r=>r.Cohort===cohort).map(r=>({cut:r.Cut,fp:r.FP1000,fn:r.FN1000})),{cut:'none',fp:0,fn:cohort==='Temporal'?128.89366702073968:126.12185434778428},{cut:'all',fp:cohort==='Temporal'?871.1063329792603:873.8781456522157,fn:0}].map(a=>({...a,loss:a.fp+cost*a.fn}));
const results=[1,2,4,9].map(cost=>{
 const best=evaluate('Internal',cost).sort((a,b)=>a.loss-b.loss)[0];
 const test=evaluate('Temporal',cost);
 const fixed=test.find(r=>r.cut===best.cut);
 return {cost,cut:best.cut,internal:best.loss,temporal:fixed.loss,none:test[4].loss,all:test[5].loss,gain:Math.min(test[4].loss,test[5].loss)-fixed.loss};
});
console.log(JSON.stringify(results,null,2));

''')

# %% 24  Project/analysis/benchmark/code/tests/compare.py
SOURCES['Project/analysis/benchmark/code/tests/compare.py'] = ("28869bddb47c727d35f99afb5627abb8021404c1bf85e8cb4a5146a42bfa0a81", r'''"""Check a local rerun without modifying any reference results."""

import os
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = Path(os.environ.get("FALLS_OUT", root / "outputs"))
tables = sorted((root / "reference/tables").glob("*.csv"))
assert len(tables) == 17
for ref in tables:
    pd.testing.assert_frame_equal(
        pd.read_csv(ref),
        pd.read_csv(out / ref.name),
        check_exact=False,
        rtol=1e-5,
        atol=1e-7,
    )
for k in range(1, 13):
    for ext in ["svg", "pdf", "png"]:
        assert (out / f"F{k:02}.{ext}").stat().st_size > 1000
print("All 17 CSV comparisons and 36 figure presence checks passed.")
''')

# %% 25  Project/analysis/benchmark/code/verify.py
SOURCES['Project/analysis/benchmark/code/verify.py'] = ("d05bee88853479a0bd0c41e0332872e95b64cdc551946718e39c4b9d37c4e2e1", r'''"""Strict validation of full-scale results only. Exits nonzero on any incomplete grid."""
import itertools,json,os
from pathlib import Path
import pandas as pd,numpy as np
root=Path(os.environ["RESULT_ROOT"])
b=root/"benchmark"
def read(name):return pd.read_csv(b/name)
d=read("metrics.csv")
arms=['survey','raw','weighted','ROS','RUS','SMOTENC']
models=['LR','CART','RF','GNB','XGB','LGBM']
cuts=[.1,.2,.3,.5]
assert len(d)==864 and set(d[['fold','arm','model','cut']].itertuples(index=False,name=None))==set(itertools.product(range(6),arms,models,cuts))
assert len(list((b/'checkpoints').glob('*.csv')))==216
assert np.isfinite(d[['auc','ap','brier','logloss','ECE10','F1','F2','seconds','peak_MiB']]).all().all()
assert d[['auc','ap','brier','ECE10','F1','F2','recall','specificity']].apply(lambda x:x.between(0,1)).all().all()
assert (d.raw_TP+d.raw_FN==d.events_eval).all()
assert (d.raw_FP+d.raw_TN==d.n_eval-d.events_eval).all()
assert np.allclose(d.TP+d.TN+d.FP+d.FN,d.n_eval)
val=d[d.fold>0].groupby(['model','arm','cut'])
assert val.n_eval.sum().eq(260037).all() and val.events_eval.sum().eq(36102).all()
t=d[d.fold==0]
assert t.n_eval.eq(288978).all() and t.events_eval.eq(40709).all()
assert np.isfinite(t[['auc_lo95','auc_hi95','brier_lo95','brier_hi95']]).all().all()
assert len(read("temporal.csv"))==36 and len(read("cv_summary.csv",))>=36
a=read("training_balance.csv")
assert len(a)==36 and not a.duplicated(['fold','arm']).any()
for x in a.itertuples():
    g=d[(d.fold==x.fold)&(d.arm==x.arm)]
    assert g.n_train.eq(x.n0+x.n1).all() and g.events_train.eq(x.n1).all()
    if x.fold:
        assert (g.n_eval+x.before0+x.before1).eq(260037).all() and (g.events_eval+x.before1).eq(36102).all()
    else:assert (x.before0,x.before1)==(223935,36102)
    if x.arm in ['ROS','SMOTENC']:assert x.n0==x.n1==x.before0
    elif x.arm=='RUS':assert x.n0==x.n1==x.before1
    else:assert (x.n0,x.n1)==(x.before0,x.before1)
    if x.arm=='weighted':assert np.isclose(x.w0,x.w1)
for arm,m in itertools.product(arms,models):
    key='0_'+arm+'_'+m
    for suffix in ['.svg','.pdf','_utility.pdf','_utility.svg']:
        assert (b/(key+suffix)).stat().st_size>1000
    assert len(read(key+'_cal.csv'))==10 and len(read(key+'_utility.csv'))==50
    if arm=='survey':assert len(read(key+'_importance.csv'))==17
for f in ['COMPLETE.txt','balance.pdf','balance.svg','manifest.json']:
    assert (b/f).stat().st_size>0
assert 'mean_abs_shap' in read('0_survey_XGB_importance.csv')
old=pd.read_csv(root/'baseline/metrics.csv')
for m,v in [('LR','Full logistic'),('XGB','XGBoost')]:
    x=t[(t.model==m)&(t.arm=='survey')].iloc[0]
    y=old[(old.Model==v)&(old.Cohort=='Temporal')].iloc[0]
    np.testing.assert_allclose([x.auc,x.ap,x.brier],[y.AUC,y.AP,y.Brier],atol=1e-5)
age=json.loads((root/'age.json').read_text())
cost=json.loads((root/'cost.json').read_text())
assert len(age['rows'])==16 and len(cost)==4
assert all(len(x['folds'])==5 for x in age['rows'])
for yr,part in [(2020,'train'),(2023,'test')]:
    a1=pd.read_csv(root/'baseline/groups.csv')
    g=a1[(a1.Year==yr)&a1.Group.isin(['45-54','55-64','65-74','75+'])]
    assert age[part]==[[x.N-x.Events,x.Events] for x in g.itertuples()]
th=pd.read_csv(root/'baseline/thresholds.csv')
for row in age['xgb']:
    v=th[(th.Cohort==row['cohort'])&(th.Cut==row['cut'])].iloc[0]
    np.testing.assert_allclose([row['fp'],row['fn'],row['rec'],row['spec']],[v.FP1000,v.FN1000,v.Sens,v.Spec],atol=1e-6)
pd.json_normalize(age['rows']).drop(columns=['s','folds']).to_csv(root/'age.csv',index=False)
pd.DataFrame(cost).to_csv(root/'cost.csv',index=False)
pd.DataFrame(age['xgb']).to_csv(root/'threshold_audit.csv',index=False)
# Keep rankings descriptive. No test-set tuning.
g=t[t.cut==.2]
with (root/'SUMMARY.md').open('w',encoding='utf-8') as f:
    print('# Recurrent falls | Execution summary\n\n216 full-feature fits verified. Separate baseline and age-only analyses excluded from this count.\n',file=f)
    print('2023 temporal evaluation on 288,978 records, including 40,709 recurrent cases. Metrics below are survey weighted. Classification metrics use a fixed threshold of 0.20.\n',file=f)
    print('| Training | Model | AUROC | AP | Brier | Recall | Precision | F1 | MCC |\n|---|---|---|---|---|---|---|---|---|',file=f)
    for r in g.sort_values(['arm','model']).itertuples():
        print(f'| {r.arm} | {r.model} | {r.auc:.5f} | {r.ap:.5f} | {r.brier:.5f} | {r.recall:.5f} | {r.precision:.5f} | {r.F1:.5f} | {r.MCC:.5f} |',file=f)
    print('\nCompare balancing arms with raw. The survey arm separately uses survey weights. Resampling can distort probability estimates. No prospective benefit follows from the threshold analysis. Only the original reduced models were evaluated in Brazil (4/80).',file=f)
print('All full-run checks passed.')
''')

# %% 26  Project/analysis/benchmark/reproduce.py
SOURCES['Project/analysis/benchmark/reproduce.py'] = ("97a092e7a166df2507422cbf27950be838b35c7bdfbbdbf6a2419c076e26a886", r'''"""Run from an environment with the pinned dependencies."""
from pathlib import Path
import os,sys,subprocess,argparse
parser=argparse.ArgumentParser()
parser.add_argument('mode',choices=['quick','compare','cv','balance','full'])
mode=parser.parse_args().mode
base=Path(__file__).resolve().parent
root=base/'code'
os.chdir(root)
if not __debug__: raise RuntimeError('Remove -O')
os.environ.update(FALLS_DATA=str(root/'data/raw'),RESULT_ROOT=str(base/'runs'/mode),FALLS_OUT=str(root/'outputs'),MPLBACKEND='Agg')
subprocess.run([sys.executable,'data/download_data.py'],check=True)
if mode=='full':
    subprocess.run([sys.executable,'run_all.py','--current-env'],check=True)
else:
    p=root/'benchmark.py'
    s=p.read_text('utf8')
    assert s.count('MODE="full"')==1
    exec(compile(s.replace('MODE="full"',f'MODE="{mode}"'),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
''')

# %% 27  Project/analysis/calibration/common.py
SOURCES['Project/analysis/calibration/common.py'] = ("8884696ff70d4cac3fb29deb1f04543ea06b4d6032acdd5b2eaf4589d0fd031a", r'''import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
from scipy.special import logit,expit
from scipy.stats import norm
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,roc_auc_score
os.chdir(Path(__file__).resolve().parent)
root=Path('private/benchmark')
out=Path('results')
out.mkdir(exist_ok=True)
tags=[a+'_'+m for a in ['raw','survey','weighted','ROS','RUS','SMOTENC'] for m in ['XGB','LR','CART','RF','GNB','LGBM']]
methods=['original','platt','isotonic']
d=np.load(root/'design.npz')
def load(tag,i):return np.load(root/'checkpoints'/f'{i}_{tag}.npy')
def oof(tag):
    ids=d['ids']
    p=np.zeros(len(ids))
    for i in range(1,6):p[ids==i]=load(tag,i)
    return p
def calibrate(method,x,y,w):
    if method=='original':return lambda s:s
    if method=='isotonic':return IsotonicRegression(out_of_bounds='clip').fit(x,y,sample_weight=w).predict
    def l(v):return logit(np.clip(v,1e-7,1-1e-7))
    m=LogisticRegression(C=np.inf,tol=1e-10,max_iter=500).fit(l(x)[:,None],y,sample_weight=w/w.mean())
    return lambda s:expit(m.intercept_[0]+m.coef_[0,0]*l(s))
def stats(y,p,w):
    ws=w.sum()
    err=np.bincount(np.minimum((10*p).astype(int),9),weights=w*(p-y),minlength=10)
    pc=np.clip(p,1e-15,1-1e-15)
    return dict(auc=roc_auc_score(y,p,sample_weight=w),ap=average_precision_score(y,p,sample_weight=w),brier=np.average((y-p)**2,weights=w),ece10=abs(err).sum()/ws,mean_score=np.average(p,weights=w),logloss=-np.average(y*np.log(pc)+(1-y)*np.log1p(-pc),weights=w))
def div(a,b):return a/b if b else np.nan
def assess(y,p,w,t):
    h=p>=t
    raw=np.bincount(2*y+h,minlength=4)
    a,b,c,e=np.bincount(2*y+h,weights=w,minlength=4)
    return dict(cut=t,tn=a,fp=b,fn=c,tp=e,raw_tn=raw[0],raw_fp=raw[1],raw_fn=raw[2],raw_tp=raw[3],recall=e/(e+c),specificity=a/(a+b),precision=div(e,e+b),npv=div(a,a+c),f1=2*e/(2*e+b+c),f2=5*e/(5*e+4*c+b),mcc=div(a*e-b*c,np.sqrt((a+b)*(a+c)*(e+b)*(e+c))),alert=(e+b)/w.sum())
def save(name,rows):
    f=pd.DataFrame(rows)
    f.to_csv(out/(name+'.csv'),index=False)
    return f
''')

# %% 28  Project/analysis/calibration/crosscheck.py
SOURCES['Project/analysis/calibration/crosscheck.py'] = ("a0f1f3ae80d4e142985baaf7d3cbb2e502908ef9f6e2f96063d36c84f859a216", r'''"""Independent numerical check of the selected Platt mapping and cutoffs."""
from common import *
from scipy.optimize import root as solve
from sklearn.metrics import precision_recall_curve,roc_curve
lock=json.loads((out/'policy.json').read_text())
assert lock['calibration']=='platt'
tag=lock['tag']
x=oof(tag);y,w,ids=d['y'],d['w'],d['ids']
def mle(x,y,w):
    l=logit(np.clip(x,1e-7,1-1e-7))
    def score(beta):
        e=(expit(beta[0]+beta[1]*l)-y)*w
        return np.array([e.sum(),e@l])/w.sum()
    b=solve(score,[0,1])
    assert b.success and np.max(np.abs(score(b.x)))<1e-8
    return b.x
p=np.zeros(len(x))
for i in range(1,6):
    m=ids!=i
    p[~m]=calibrate('platt',x[m],y[m],w[m])(x[~m])
r=pd.read_csv(out/'development.csv').query('tag==@tag and calibration=="platt"').iloc[0]
prec,rec,t=precision_recall_curve(y,p,sample_weight=w)
f=2*prec[:-1]*rec[:-1]/np.maximum(1e-15,prec[:-1]+rec[:-1])
fp,tp,u=roc_curve(y,p,sample_weight=w,drop_intermediate=False)
np.testing.assert_allclose([f.max(),t[np.argmax(f)],u[np.argmax(tp-fp)],u[np.argmax(tp>=.8)]],[r.development_f1,r.f1_opt,r.youden,r.sens80],atol=1e-8)
a,b=mle(x,y,w)
s=load(tag,0)
alt=expit(a+b*logit(np.clip(s,1e-7,1-1e-7)))
orig=calibrate('platt',x,y,w)(s)
assert np.max(abs(alt-orig))<1e-6 and b>0
assert np.array_equal(alt>=r.f1_opt,orig>=r.f1_opt)
print('Independent checks passed')
print(a,b,np.max(abs(alt-orig)))
(out/'platt_check.json').write_text(json.dumps(dict(model=tag,intercept=a,slope=b,raw_equivalent_cut=expit((logit(r.f1_opt)-a)/b),max_difference=float(np.max(abs(alt-orig))),thresholds_verified=True),indent=2))
''')

# %% 29  Project/analysis/calibration/develop.py
SOURCES['Project/analysis/calibration/develop.py'] = ("e54f58df833ee51bfdc7a92b285b12579b23496da3c1459422fa3be6e17a8e5e", r'''"""Freeze all policies from development scores before opening temporal predictions."""
from common import *
def run():
    y,w,ids=d['y'],d['w'],d['ids']
    w=w/w.mean()
    rows=[]
    for tag in tags:
        v=oof(tag)
        for method in methods:
            p=np.zeros(len(y))
            for i in range(1,6):
                a=ids!=i
                p[~a]=calibrate(method,v[a],y[a],w[a])(v[~a])
            # All attainable nonempty cutoffs. Ties favor the larger threshold.
            j=np.argsort(-p,kind='stable')
            k=np.r_[np.diff(p[j])!=0,True]
            tp=np.cumsum((w*y)[j])[k]
            fp=np.cumsum((w*(1-y))[j])[k]
            t=p[j][k]
            se=tp/tp[-1]; sp=1-fp/fp[-1]
            f=2*tp/(tp+fp+tp[-1])
            ix=int(np.argmax(f))
            rows.append(dict(tag=tag,calibration=method,**stats(y,p,w),fixed=.2,f1_opt=t[ix],youden=t[np.argmax(se+sp)],sens80=t[np.argmax(se>=.8)],development_f1=f[ix]))
        print(tag,flush=True)
    x=save('development',rows)
    win=x.loc[x.brier.idxmin()]
    lock=dict(tag=win.tag,calibration=win.calibration,policy='f1_opt',threshold=win.f1_opt,sha256=hashlib.sha256((out/'development.csv').read_bytes()).hexdigest())
    (out/'policy.json').write_text(json.dumps(lock,indent=2))
    print(lock)
if __name__=='__main__':run()
''')

# %% 30  Project/analysis/calibration/evaluate.py
SOURCES['Project/analysis/calibration/evaluate.py'] = ("b88432a79ef42718e7ce89999b8bf7b03b593e0e9d750fe073ef9b974d753a82", r'''from common import *
lock=json.loads((out/'policy.json').read_text())
assert lock['sha256']==hashlib.sha256((out/'development.csv').read_bytes()).hexdigest()
dev=pd.read_csv(out/'development.csv',float_precision='round_trip')
y,w,z,q=d['y'],d['w'],d['z'],d['q']
q=q/q.mean()
n=d['nstr']
iv=d['iv'][d['idx']]
def se(x):
    a=np.bincount(iv,weights=x,minlength=len(n))
    b=np.bincount(iv,weights=x*x,minlength=len(n))
    return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def ratio(num,den):
    r=num.sum()/den.sum()
    return r,(num-den*r)/den.sum()
def auc(p,u):
    ids=np.unique(p,return_inverse=True)[1].ravel()
    a=np.bincount(ids,weights=u*z); b=np.bincount(ids,weights=u*(1-z))
    lo=(b.cumsum()-.5*b)/b.sum()
    hi=(a.sum()-a.cumsum()+.5*a)/a.sum()
    r=(a*lo).sum()/a.sum()
    return r,u*(z*(lo[ids]-r)/a.sum()+(1-z)*(hi[ids]-r)/b.sum())
def brier(p,u):return ratio(u*(p-z)**2,u)
def f1(p,t):
    h=(p>=t).astype(float)
    return ratio(2*q*z*h,q*(z+h))
def contrast(family,metric,name,ref,a,b):
    diff=a[0]-b[0]; s=se(a[1]-b[1])
    tests.append(dict(family=family,metric=metric,candidate=name,reference=ref,delta=diff,se=s,lo=diff-1.96*s,hi=diff+1.96*s,p=2*norm.sf(abs(diff)/s) if s else 1.))
def holm(g):
    p=g.p.to_numpy()
    i=np.argsort(p)
    return np.minimum(1,np.maximum.accumulate(p[i]*(len(p)-np.arange(len(p))))[np.argsort(i)])
tests=[]; scores=[]; policies=[]; curves=[]; checks=[]; subs=[]
ref=pd.read_csv('source/reference.csv').query('cut==0.2')
r0=load('raw_XGB',0)
ra=auc(r0,q); rb=brier(r0,q)
def audit_groups(key,p,t):
    age=d['age']; sex=d['sex']
    ages=dict(zip(['45-54','55-64','65-74','75+'],[np.digitize(age,[55,65,75])==i for i in range(4)]))
    sexes={'Male':sex==0,'Female':sex==1}
    both={k+' '+l:a&b for k,a in sexes.items() for l,b in ages.items()}
    for typ,groups in [('sex',sexes),('age',ages),('intersection',both)]:
        first=None
        for name,mask in groups.items():
            u=mask*q; h=(p>=t).astype(float)
            inf=dict(recall=ratio(u*h*z,u*z),specificity=ratio(u*(1-h)*(1-z),u*(1-z)),precision=ratio(u*h*z,u*h),alert=ratio(u*h,u),brier=brier(p,u),auc=auc(p,u))
            row=dict(rule=key,dimension=typ,group=name,n=mask.sum(),cases=z[mask].sum(),prevalence=np.average(z,weights=u),mean_score=np.average(p,weights=u),**assess(z[mask],p[mask],q[mask],t))
            for k,(v,x) in inf.items():
                e=1.96*se(x)
                row.update({k:v,k+'_lo':v-e,k+'_hi':v+e})
                if first is not None and key=='selected':
                    contrast('subgroups',k,name,first,inf[k],original[k])
            if first is None:first=name;original=inf
            subs.append(row)
for tag in tags:
    x=oof(tag); raw=load(tag,0)
    arm,mod=tag.split('_')
    fixed=ref[(ref.arm==arm)&(ref.model==mod)].set_index('fold')
    for fold in range(6):
        if fold:
            mask=d['ids']==fold
            a,b,c=y[mask],x[mask],w[mask]
        else:a,b,c=z,raw,q
        met=stats(a,b,c)
        count=assess(a,b,c,.2)
        checks.append(dict(tag=tag,fold=fold,**{k:met[k]-fixed.loc[fold,k] for k in ['auc','ap','brier']},**{k:count[k]-fixed.loc[fold,k.upper().replace('RAW','raw')] for k in ['raw_tn','raw_fp','raw_fn','raw_tp']}))
    baseline=brier(raw,q)
    if tag!='raw_XGB':
        contrast('discrimination','auc',tag,'raw_XGB',auc(raw,q),ra)
        contrast('original_loss','brier',tag,'raw_XGB',baseline,rb)
    for r in dev.loc[dev.tag==tag].itertuples():
        method=r.calibration
        key=dict(tag=tag,calibration=method)
        p=calibrate(method,x,y,w)(raw)
        assert np.isfinite(p).all() and p.min()>=0 and p.max()<=1
        metrics=stats(z,p,q)
        for k,(est,infl) in dict(auc=auc(p,q),brier=brier(p,q)).items():
            assert abs(metrics[k]-est)<1e-9
            margin=1.96*se(infl)
            metrics[k+'_lo']=est-margin;metrics[k+'_hi']=est+margin
        scores.append(dict(**key,**metrics))
        nm=tag+'/'+method
        if method!='original':contrast('calibration','brier',nm,tag+'/original',brier(p,q),baseline)
        contrast('cutoff','f1',nm+'/opt',nm+'/0.20',f1(p,r.f1_opt),f1(p,.2))
        for policy in ['fixed','f1_opt','youden','sens80']:
            t=getattr(r,policy)
            policies.append(dict(**key,policy=policy,**assess(z,p,q,t)))
        bins=np.minimum((p*10).astype(int),9)
        for i in np.unique(bins):
            m=bins==i
            curves.append(dict(**key,bin=i,n=m.sum(),share=q[m].sum()/q.sum(),observed=np.average(z[m],weights=q[m]),predicted=np.average(p[m],weights=q[m])))
        if tag==lock['tag'] and method==lock['calibration']:audit_groups('selected',p,r.f1_opt)
        if method=='original' and tag in ['raw_XGB','survey_LR','weighted_XGB']:audit_groups(tag,p,.2)
    print(tag,flush=True)
save('temporal',scores);save('thresholds',policies);save('reliability',curves)
save('reproduction_deltas',checks);save('subgroups',subs)
# Compare the locked development choice with fixed reference pipelines.
def pred(tag,method):return calibrate(method,oof(tag),y,w)(load(tag,0))
chosen=pred(lock['tag'],lock['calibration'])
def rule(p,t):
    h=(p>=t).astype(float)
    return {'auc':auc(p,q),'brier':brier(p,q),'f1':f1(p,t),'recall':ratio(q*z*h,q*z),'specificity':ratio(q*(1-z)*(1-h),q*(1-z)),'precision':ratio(q*z*h,q*h)}
sel=rule(chosen,lock['threshold'])
for tag in ['raw_XGB','survey_LR','survey_XGB']:
    orig=rule(load(tag,0),.2)
    for k in sel:contrast('policy',k,'selected',tag+'/0.20',sel[k],orig[k])
# Separate the effect of calibration from changing the cutoff.
for method in ['platt','isotonic']:
    for tag in tags:
        prior=load(tag,0)
        after=pred(tag,method)
        contrast('calibration_F1','f1',tag+'/'+method,tag+'/original',f1(after,.2),f1(prior,.2))

df=pd.DataFrame(tests)
for family,rows in df.groupby('family'):df.loc[rows.index,'p_holm']=holm(rows)
save('contrasts',df)
assert len(df)==35+35+72+108+66+18+72
''')

# %% 31  Project/analysis/calibration/fit.py
SOURCES['Project/analysis/calibration/fit.py'] = ('c9f8a4319716e6e54656cb10ea724b8ac6e3638d9bc1d3778e7e8e921e145785', (
    '"""Use the frozen benchmark\'s preprocessing, split and model definitions verbatim."""\n'
    'from pathlib import Path\n'
    'import os,sys,hashlib,json,multiprocessing as mp\n'
    'base=Path(__file__).resolve().parent\n'
    'os.chdir(base)\n'
    'os.environ.setdefault("FALLS_DATA",str(base/"private"/"data"))\n'
    'Path(os.environ["FALLS_DATA"]).mkdir(parents=True,exist_ok=True)\n'
    'os.environ["RESULT_ROOT"]=str(base/"private")\n'
    "code=Path('source/benchmark.py').read_text()\n"
    'body=code[:code.index(\'            path=checkpoints/(tag+".csv")\')]\n'
    "body+='''\n"
    '            dest=checkpoints/(tag+".npy")\n'
    '            if dest.exists():\n'
    '                assert len(np.load(dest))==len(z)\n'
    '                continue\n'
    '            U,D=(A,B) if key=="LR" else (scaler.inverse_transform(A),V)\n'
    '            m.fit(U,b,sample_weight=u)\n'
    '            if key=="LGBM":\n'
    '                D=pd.DataFrame(D,columns=m.feature_name_)\n'
    '            scores=m.predict_proba(D)[:,1].astype(float)\n'
    '            assert np.isfinite(scores).all() and len(scores)==len(z)\n'
    '            np.save(dest.with_suffix(".tmp.npy"),scores)\n'
    '            dest.with_suffix(".tmp.npy").replace(dest)\n'
    '            print("Completed",tag,flush=True)\n'
    '        del A,B\n'
    "'''\n"
    'if __name__=="__main__":\n'
    '    assert __debug__\n'
    '    ctx0=globals()\n'
    '    original=__file__\n'
    "    __file__=str(base/'source/benchmark.py')\n"
    "    exec(compile(body,__file__,'exec'),ctx0)\n"
    '    __file__=original\n'
    '    splits=list(StratifiedKFold(5,shuffle=True,random_state=42).split(dev,dev.Y))\n'
    '    ids=np.zeros(len(dev),int)\n'
    '    for i,(a,b) in enumerate(splits,1):\n'
    '        assert not np.intersect1d(a,b).size\n'
    '        ids[b]=i\n'
    '    assert ids.min()==1 and dev.Female.isin([0,1]).all() and tem.Female.isin([0,1]).all()\n'
    "    np.savez(out/'design.npz',ids=ids,y=dev.Y,w=dev.Weight,z=tem.Y,q=tem.Weight,age=tem.Age,sex=tem.Female,iv=iv,nstr=nstr,idx=tem.index)\n"
    '    def job(i):\n'
    '        if i:\n'
    '            a,b=splits[i-1]\n'
    '            evaluate(dev.iloc[a],dev.iloc[b],i)\n'
    '        else: evaluate(dev,tem,0)\n'
    '    workers=int(os.getenv("FALLS_WORKERS","1"))\n'
    '    if workers>1:\n'
    '        with mp.get_context("fork").Pool(workers) as pool:pool.map(job,[0,1,2,3,4,5])\n'
    '    else:\n'
    '        for i in range(6): job(i)\n'
    "    assert len(list(checkpoints.glob('*.npy')))==216\n"
))

# %% 32  Project/analysis/calibration/graphics.py
SOURCES['Project/analysis/calibration/graphics.py'] = ("da940eb411fe88d12731d999697cc3e32877ae38c73851e7964b60484523df3a", r'''import report as r
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
def export(f,name):
    f.savefig('figures/'+name+'.svg',bbox_inches='tight')
    f.savefig('figures/'+name+'.pdf',bbox_inches='tight')
    plt.close(f)
f,ax=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for a,k,text in zip(ax,['original','platt'],['Before calibration','After Platt calibration']):
    y=r.a.query("tag=='weighted_XGB' and calibration==@k and policy=='fixed'").iloc[0]
    values=[y.recall,y.specificity,y.precision,y.f1]
    a.barh(range(4),values,height=.56,color=[r.teal,r.navy,r.gold,r.grey])
    for i,n in enumerate(values):a.text(n+.02,i,r.pct(n),va='center')
    a.set_yticks(range(4),['Sensitivity','Specificity','Precision','F1']);a.set_xlim(0,1.17);a.set_xticks([]);a.invert_yaxis();a.set_title(text,color=r.navy);r.axstyle(a)
f.suptitle('Class-weighted XGBoost   /   BRFSS 2023   /   fixed threshold 0.20',color=r.navy,weight='bold',fontsize=14)
export(f,'calibration-impact')
f,ax=plt.subplots(1,3,figsize=(12,4.6),layout='constrained')
for a,k,c in zip(ax,['recall','specificity','precision'],[r.teal,r.navy,r.gold]):
    r.interval(a,r.rr,k,r.rr.group if k=='recall' else ['']*8,c)
    a.set_title(k.title(),color=r.navy)
f.suptitle('One development-selected cutoff across eight groups   /   2023 estimates and 95% intervals',fontsize=13,weight='bold',color=r.navy)
export(f,'intersectional-performance')
''')

# %% 33  Project/analysis/calibration/matched.py
SOURCES['Project/analysis/calibration/matched.py'] = ("0d008bfb4dac372ae6a04c9869d131aeebf5ddb875d6e8b72115b1b4da407afc", r'''"""Secondary sensitivity analysis with the calibration method held constant."""
from common import *
z,q=d['z'],d['q']
q=q/q.mean()
iv=d['iv'][d['idx']]; n=d['nstr']
D=pd.read_csv(out/'development.csv',float_precision='round_trip')
def se(x):
    a=np.bincount(iv,weights=x,minlength=len(n))
    b=np.bincount(iv,weights=x*x,minlength=len(n))
    return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def ratio(a,b):
    v=a.sum()/b.sum()
    return v,(a-b*v)/b.sum()
def scores(tag):
    p=calibrate('platt',oof(tag),d['y'],d['w'])(load(tag,0))
    cut=D[(D.tag==tag)&(D.calibration=='platt')].iloc[0].f1_opt
    h=p>=cut
    return dict(brier=ratio(q*(p-z)**2,q),f1=ratio(q*2*z*h,q*(z+h)),recall=ratio(q*z*h,q*z))
selected=scores('weighted_XGB')
rows=[]
for tag in ['raw_XGB','survey_LR']:
    for k,(v,x) in scores(tag).items():
        val,vec=selected[k]
        df=val-v
        sd=se(vec-x)
        rows.append(dict(candidate='weighted_XGB/platt',reference=tag+'/platt',metric=k,estimate=val,comparator=v,delta=df,lo=df-1.96*sd,hi=df+1.96*sd,p=2*norm.sf(abs(df)/sd)))
f=pd.DataFrame(rows).sort_values('p')
f['p_holm']=np.minimum(1,np.maximum.accumulate(f.p.to_numpy()*np.arange(6,0,-1)))
f.to_csv(out/'matched_platt.csv',index=False)
print(f.round(7).to_string(index=False))
''')

# %% 34  Project/analysis/calibration/report.py
SOURCES['Project/analysis/calibration/report.py'] = ("f1d02cdfdd1f648317d485ccbaa346022371373f9d034388994c9f53edc8efac", r'''from pathlib import Path
import os,pandas as pd,numpy as np,json,textwrap
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
os.chdir(Path(__file__).resolve().parent)
Path('figures').mkdir(exist_ok=True)
navy='#12304B';teal='#00776E';gold='#B55322';ink='#213D51';grey='#516C7D';light='#EDF4F6'
def get(s):return pd.read_csv('results/'+s+'.csv')
d,t,a,g,c,b,h=[get(x) for x in ('development','temporal','thresholds','subgroups','contrasts','reproduction_deltas','reliability')]
lock=json.loads(Path('results/policy.json').read_text())
tag=lock['tag'];method=lock['calibration'];name='Class-weighted XGBoost / Platt' if tag=='weighted_XGB' and method=='platt' else tag+' / '+method
def sel(x):return x[(x.tag==tag)&(x.calibration==method)]
v=sel(t).iloc[0]
pol=sel(a).set_index('policy')
opt=pol.loc['f1_opt']
def f4(v):return f'{v:.4f}'
def pct(v):return f'{v:.1%}'
def prob(v):return '<.001' if v<.001 else f'{v:.3f}'
def txt(x,y,s,size=10,col=ink,b=False,align='left'):
 fig.text(x,y,s,fontsize=size,color=col,weight='bold' if b else 'normal',va='top',ha=align)
def para(y,s,width=95,size=10):
 txt(.07,y,textwrap.fill(s,width),size)
def rect(x,y,w,h,col):fig.add_artist(Rectangle((x,y),w,h,fc=col,ec='none',transform=fig.transFigure,zorder=-2))
def page(i,label,title):
 global fig,slug
 slug=label.lower().replace(' ','-')
 fig=plt.figure(figsize=(8.27,11.69))
 rect(0,.972,1,.028,navy)
 txt(.07,.946,'BRFSS    /    RECURRENT FALLS      +      PHASE 01',9,teal,True)
 txt(.93,.946,label.upper(),9,grey,True,'right')
 txt(.069,.903,title,20,navy,True)
 rect(.07,.065,.86,.001,'#C4D7DC')
 txt(.07,.048,'HEALTHCARE DATA ANALYTICS     /     2020 DEVELOPMENT     •     2023 EVALUATION',7.2,grey,True)
 txt(.93,.048,f'{i:02}   /   08',8,teal,True,'right')
def end():
 pdf.savefig(fig)
 fig.savefig('figures/'+slug+'.svg')
 plt.close(fig)
def table(y,headers,rows,widths,step=.035,size=9):
 for i,row in enumerate([headers]+rows):
  yy=y-step*i
  rect(.07,yy-step,.86,step,navy if i==0 else light if i%2 else '#FAFCFD')
  x=.07
  for j,(s,wid) in enumerate(zip(row,widths)):
   txt(x+.009 if j==0 else x+wid-.009,yy-step*.28,str(s),size,'white' if not i else ink,not i or not j,'left' if j==0 else 'right')
   x+=wid
def head(y,s):txt(.07,y,s,12,teal,True)
def axstyle(ax):
 ax.tick_params(length=0,labelsize=8,labelcolor=grey,pad=5)
 for sp in ax.spines.values():sp.set_color('#C7D5D9')
 ax.grid(axis='x',color=light);ax.set_axisbelow(True)
def interval(ax,rows,metric,labels,col):
 y=np.arange(len(rows))
 ax.errorbar(rows[metric],y,xerr=rows[metric]-rows[metric+'_lo'],fmt='o',capsize=3,color=col,ms=5)
 ax.set_yticks(y,labels);ax.invert_yaxis();axstyle(ax);ax.xaxis.set_major_formatter(mpl.ticker.PercentFormatter(1,decimals=0))
pdf=PdfPages('Phase1-Report.pdf')
page(1,'Overview','Identifying recurrent falls in adults aged 45+')
para(.847,'Can recalibration recover useful probabilities after class balancing? We reran six classifiers under six training strategies. We used the 2020 survey to select the calibration method and cutoff, then assessed the frozen rule on the 2023 survey.')
for j,(n,s) in enumerate([('260,037','2020 development'),('288,978','2023 evaluation'),('40,709','2023 recurrent cases')]):
 x=.07+.292*j;rect(x,.668,.276,.09,light);txt(x+.013,.744,n,17,navy,True);txt(x+.013,.705,s,9,teal,True)
head(.632,'Development-selected rule')
txt(.07,.594,f'{name}     •     positive at score ≥ {opt.cut:.6f}',13,navy,True)
para(.553,'Selection minimized survey-weighted out-of-fold Brier loss across 108 score variants. The cutoff maximized out-of-fold F1 for that variant. The 2023 outcomes did not set either choice.')
table(.483,['2023 performance','AUROC','AP','Brier','F1','MCC'],[['Selected rule',f4(v.auc),f4(v.ap),f4(v.brier),f4(opt.f1),f4(opt.mcc)]],[.24,.13,.12,.13,.12,.12])
head(.374,'What this means per 1,000 responses')
para(.337,f'At the 2023 weighted prevalence, the selected rule flags {1000*opt.alert:.0f} of 1,000 responses. About {1000*opt.tp/288978:.0f} are true positives and {1000*opt.fp/288978:.0f} are false positives. It misses about {1000*opt.fn/288978:.0f} recurrent cases. These rounded values describe survey responses, not future events.')
head(.229,'Scope of the evidence')
para(.192,'A positive label means at least two self-reported falls in the prior 12 months. The two survey waves are cross-sectional. Earlier work had already inspected 2023 summary results. Treat these extensions as exploratory. They do not establish future fall risk or clinical utility.')
end()
page(2,'Calibration','What changed after calibration?')
para(.847,'Brier loss measures squared probability error. Smaller values are better. Each row below uses XGBoost with a different training strategy and the same weighted 2023 evaluation sample.')
piv=t.pivot(index='tag',columns='calibration',values='brier')
arms=['raw','survey','weighted','ROS','RUS','SMOTENC']
table(.779,['XGBoost training','Original','Platt','Isotonic'],[[u]+[f4(piv.loc[u+'_XGB',k]) for k in ['original','platt','isotonic']] for u in arms],[.28,.19,.19,.20],.031)
head(.525,'Reliability curves   /   class-weighted XGBoost')
ax=fig.add_axes([.14,.225,.46,.24]);axstyle(ax)
ax.plot([0,1],[0,1],ls='--',color=grey,lw=1,label='Ideal')
for k,col in zip(['original','platt','isotonic'],[gold,teal,navy]):
 r=h[(h.tag=='weighted_XGB')&(h.calibration==k)]
 ax.plot(r.predicted,r.observed,'o-',lw=1.6,ms=4,label=k.title(),color=col)
ax.legend(loc='upper left',bbox_to_anchor=(1.06,1),frameon=False)
ax.set(xlim=(0,1),ylim=(0,1),xlabel='Mean score',ylabel='Observed share')
txt(.64,.336,'Each point represents\na nonempty score bin.\nSparse tails can vary\nsubstantially.',9,grey)
x=c.query('family=="calibration"')
para(.153,f'Across 72 paired comparisons with original scores, {sum((x.delta<0)&(x.p_holm<.05))} showed lower Brier loss and {sum((x.delta>0)&(x.p_holm<.05))} showed higher loss after Holm correction. A better probability estimate need not improve ranking.')
end()
page(3,'Thresholds','Which cutoff should trigger a flag?')
para(.847,'These four rules use the same development-selected score. Only the cutoff changes. Sensitivity and specificity are survey weighted. The targets refer to 2020 development results.')
labels=['Fixed 0.20','Maximum F1','Youden index','Sensitivity ≥ 80%']
table(.775,['Rule','Cutoff','Recall','Specificity','Precision','F1','Flagged'],[[l,f'{r.cut:.5f}',pct(r.recall),pct(r.specificity),pct(r.precision),f4(r.f1),pct(r.alert)] for l,r in zip(labels,pol.itertuples())],[.205,.11,.10,.13,.115,.09,.11],.04,8.4)
head(.536,'How many responses were classified correctly?')
para(.501,'Unweighted counts for the selected F1 cutoff. Rows show reported history. Columns show the model classification. Population-weighted percentages above use the BRFSS survey weights.')
table(.428,['Reported history','Flag negative','Flag positive','Total'],[['Zero or one fall',f'{int(opt.raw_tn):,}',f'{int(opt.raw_fp):,}','248,269'],['Two or more',f'{int(opt.raw_fn):,}',f'{int(opt.raw_tp):,}','40,709']],[.26,.21,.21,.18],.045)
head(.25,'Sensitivity is only part of the decision')
r=pol.loc['sens80']
para(.21,f'The sensitivity-targeted threshold yielded {pct(r.recall)} sensitivity and {pct(r.precision)} precision in 2023, flagging {pct(r.alert)} of responses. F1 weights precision and recall equally and ignores true negatives. A true service decision would require an explicit cost or capacity target.')
end()
page(4,'Paired comparisons','Did performance differences persist?')
para(.85,'Each contrast compares scores for the same 2023 respondents. Differences are candidate minus reference. The intervals are pointwise 95% estimates. The last column adjusts p-values within each comparison family using Holm’s method.')
head(.77,'Original AUROC relative to unweighted XGBoost')
u=c[c.family=='discrimination'].sort_values('delta',ascending=False)
z1=u[u.candidate.isin(['survey_LR','survey_XGB','weighted_XGB','ROS_LGBM','SMOTENC_XGB','raw_LGBM'])]
def ctable(y,x,field):
 table(y,['Comparison','Difference','95% interval','Holm p'],[[getattr(r,field),f'{r.delta:+.5f}',f'[{r.lo:+.5f}, {r.hi:+.5f}]',prob(r.p_holm)] for r in x.itertuples()],[.25,.156,.314,.14],.034,8.6)
ctable(.73,z1,'candidate')
head(.45,'Selected rule relative to unweighted XGBoost at 0.20')
z2=c[(c.family=='policy')&(c.reference=='raw_XGB/0.20')]
ctable(.406,z2,'metric')
para(.139,'Higher values favor the candidate except for Brier loss. The two tables use families of 35 and 18 tests, respectively. The optimized cutoff versus 0.20 after Platt scaling changed F1 by +0.000085 (Holm p = 1.00).',96,9.4)
end()
page(5,'Subgroups','How does performance vary by group?')
para(.847,'All groups use the same frozen rule. The denominators below are observed counts. Prevalence and performance rates use survey weights. Age and sex were also model inputs.')
gg=g[g.rule=='selected']
rr=gg[gg.dimension!='intersection']
table(.77,['Group','N','Cases','Prevalence','Recall','Specificity','Precision'],[[r.group,f'{r.n:,}',f'{r.cases:,}',pct(r.prevalence),pct(r.recall),pct(r.specificity),pct(r.precision)] for r in rr.itertuples()],[.13,.117,.105,.14,.108,.14,.12],.036,8.5)
head(.484,'Error trade-offs by reported sex and age')
for j,(k,col) in enumerate([('recall',teal),('specificity',navy)]):
 ax=fig.add_axes([.16+.438*j,.222,.312,.19])
 interval(ax,rr,k,list(rr.group),col)
 ax.set_title('Sensitivity' if j==0 else 'Specificity',color=ink,fontsize=10)
para(.159,'Intervals use stratified linearization. Performance differences can reflect case mix, reporting patterns and measurement. They cannot establish discrimination or prove fairness. Review intersections before considering use in a new population.',99,9.3)
end()
page(6,'Intersections','Who is most likely to be missed?')
rr=gg[gg.dimension=='intersection']
lo=rr.loc[rr.recall.idxmin()];hi=rr.loc[rr.recall.idxmax()]
para(.846,f'The lowest observed sensitivity was {pct(lo.recall)} for {lo.group}. The highest was {pct(hi.recall)} for {hi.group}. Their {100*(hi.recall-lo.recall):.1f} percentage point range is descriptive. It was identified after viewing the eight groups.')
table(.759,['Group','Cases','Recall','Specificity','Precision','Brier'],[[r.group,f'{r.cases:,}',pct(r.recall),pct(r.specificity),pct(r.precision),f4(r.brier)] for r in rr.itertuples()],[.22,.115,.13,.145,.13,.12],.032,8.7)
ax=fig.add_axes([.244,.2,.632,.212]);interval(ax,rr,'recall',list(rr.group),teal)
ax.set_title('Sensitivity with pointwise 95% intervals',color=ink,fontsize=10)
para(.138,'The subgroup family includes six metrics across 11 contrasts. Reference groups are male, age 45–54 and male age 45–54. See contrasts.csv for all adjusted comparisons.',99,9.2)
end()
page(7,'Interpretation','Calibration explains most of the change')
head(.838,'Keep the training method and threshold fixed')
orig=a.query("tag=='weighted_XGB' and policy=='fixed'").set_index('calibration')
table(.787,['At 0.20','Sensitivity','Specificity','Precision','F1','Flagged'],[[k.title(),pct(r.recall),pct(r.specificity),pct(r.precision),f4(r.f1),pct(r.alert)] for k,r in orig.iterrows()],[.18,.152,.15,.134,.104,.14],.039)
para(.604,'Platt scaling reduced the fraction flagged from 96.3% to 20.1%. It also increased missed cases. The calibrated threshold of 0.199205 corresponds to about 0.637 on the original score scale. Applying 0.199205 to the original scores would reverse much of this gain.')
head(.494,'Hold the calibration method constant')
matched=get('matched_platt')
ctable(.45,matched[matched.reference=='raw_XGB/platt'].sort_values('metric'),'metric')
para(.286,'Class-weighted XGBoost minus unweighted XGBoost, both with Platt scaling and their own development-selected F1 cutoffs. These differences use a separate exploratory family of six tests. Brier and F1 showed no clear advantage for class weighting. Sensitivity improved by 0.76 percentage points.')
head(.176,'Reporting recommendation')
para(.141,'Keep the development-selected rule as the primary analysis. Report unweighted XGBoost with the same calibration as a simpler comparator. Do not claim class weighting solved imbalance.',99,9.1)
end()
page(8,'Methods','How to interpret and reproduce the analysis')
for yy,title,body in [
(.84,'01    Cohort and training','The BRFSS 2020 and 2023 public-use releases contributed 260,037 and 288,978 eligible responses. The 2020 cohort contained 36,102 recurrent cases. Seventeen inputs were retained. Five stratified folds produced out-of-fold scores. Preprocessing and resampling used training rows only. Each of the 36 configurations was also refitted on all 2020 data.'),
(.687,'02    Calibration and selection','Platt scaling fits an unpenalized logistic model to clipped log odds. Isotonic regression fits a nondecreasing function. Both use survey weights. Each calibration fold excludes its own labels when fitting the mapping. Base learners across folds share training observations. Development statistics guide selection and are not nested estimates of generalization.'),
(.535,'03    Frozen policies','All final calibrators use pooled 2020 out-of-fold scores. The three learned cutoffs maximize F1, maximize sensitivity plus specificity minus one, or take the highest cutoff reaching 80% recall. Ties favor the higher cutoff. A fourth rule fixes the threshold at 0.20. All use inclusive comparisons. ECE10 uses ten equal-width bins. AP denotes average precision.'),
(.383,'04    Uncertainty and limitations','Paired influence contributions are centered within BRFSS strata. Respondents approximate sampling units. Out-of-domain observations contribute zero and singletons use a conservative proxy. Intervals condition on fitted rules and omit training and selection variability. Multiplicity is controlled within families. All claims remain exploratory.'),
(.231,'05    Reproducibility','The companion archive contains code, source identifiers, the locked policy and aggregate results. Run python verify.py to check the tables and python run.py to retrain. Individual scores stay local. This analysis uses the US survey waves only. The small Brazilian sample does not validate the full models.')]:
 head(yy,title);para(yy-.035,body,99,9.4)
end()
pdf.close()
''')

# %% 35  Project/analysis/calibration/source/Falls.py
SOURCES['Project/analysis/calibration/source/Falls.py'] = ("e31257231c41e61a53d555b5b091a0871559bda70dd41f53576070ea602ea554", r'''# Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data
# %% 01 | Sources and version checks
from pathlib import Path
import hashlib, zipfile, json, urllib.request
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    roc_curve,
    precision_recall_curve,
)
from sklearn.model_selection import train_test_split
from scipy.special import expit
from scipy.stats import binomtest
import xgboost as xgb

import os, shutil, tempfile
print("Starting the fall history analysis. Large survey files can take a few minutes.",flush=True)

# Run from any directory as a script, or from the project root / notebooks in Jupyter.
here = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
root = next((x for x in [here, *here.parents] if (x/'data'/'raw').is_dir()), here)
data_dir = Path(os.environ.get('FALLS_DATA', root/'data'/'raw'))
out = Path(os.environ.get('FALLS_OUT',root/'outputs'))
out.mkdir(exist_ok=True, parents=True)

def digest(path):
    with path.open('rb') as fh:
        return hashlib.file_digest(fh, 'sha256').hexdigest()

def fetch(f, url, h):
    p = data_dir/f
    if p.exists():
        if digest(p) != h:
            raise ValueError('Source changed. Check codebook and hash for '+str(p))
        return p
    parts = sorted(data_dir.glob(f+'.part*'))
    target = data_dir if os.access(data_dir,os.W_OK) else out/'cache'
    target.mkdir(exist_ok=True,parents=True)
    p = target/f
    if p.exists() and digest(p)==h:
        return p
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        stage=Path(tmp)/f
        if parts:
            with stage.open('wb') as dest:
                for part in parts:
                    with part.open('rb') as src:
                        shutil.copyfileobj(src,dest)
        else:
            urllib.request.urlretrieve(url,stage)
        if digest(stage)!=h:
            raise ValueError('Incomplete parts or unexpected upstream version for '+f)
        stage.replace(p)
    return p


def save(name, rows, cols=None):
    a = pd.DataFrame(rows, columns=cols.split() if cols else None)
    a.to_csv(out / (name + ".csv"), index=False)
    print(a.round(5).head(16).to_string(index=False))
    return a


hashes = {
    2020: "da383cf09366baba214f56cc3172f972c5afe0432d440e8a419d3f90b053214f",
    2023: "2de39782455d2c365cbfcb5e69a7935685fb1399b08ff1c2d99068a0358bfa46",
}
fields = "State Stratum Weight Age Sex BMI Falls Injury General Physical Mental Exercise Stroke Depression Arthritis Diabetes Hearing Vision Cognition Walking Dressing Errands".split()
codes = " _STATE _STSTR _LLCPWT _AGE80 SEXVAR _BMI5 FALL12MN FALLINJ4/5 GENHLTH PHYSHLTH MENTHLTH EXERANY2 CVDSTRK3 ADDEPEV3 HAVARTH4 DIABETE4 DEAF BLIND DECIDE DIFFWALK DIFFDRES DIFFALON".split()
pos = {
    2020: [
        1,
        1410,
        1751,
        1983,
        91,
        1997,
        226,
        228,
        101,
        102,
        104,
        112,
        117,
        124,
        123,
        126,
        196,
        197,
        198,
        199,
        200,
        201,
    ],
    2023: [
        1,
        1410,
        1749,
        2068,
        88,
        2082,
        221,
        223,
        101,
        102,
        104,
        113,
        140,
        146,
        148,
        149,
        215,
        216,
        217,
        218,
        219,
        220,
    ],
}
width = [2, 6, 10, 2, 1, 4, 2, 2, 1, 2, 2] + [1] * 11
save(
    "dictionary",
    list(zip(fields, codes, pos[2020], pos[2023], width)),
    "Name Field Start2020 Start2023 Width",
)


def read(y):
    name = f"LLCP{y}ASC.zip"
    path = fetch(
        name, f"https://www.cdc.gov/brfss/annual_data/{y}/files/" + name, hashes[y]
    )
    sl = [slice(i - 1, i - 1 + j) for i, j in zip(pos[y], width)]
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        vals = np.fromiter(
            (float(r[s].strip() or b"nan") for r in f for s in sl), float
        )
    a = pd.DataFrame(vals.reshape(-1, len(fields)), columns=fields)
    assert len(a) == {2020: 401958, 2023: 433323}[y]
    assert (
        a.Sex.isin([1, 2]).all()
        and a.Age.between(18, 80).all()
        and a.Weight.gt(0).all()
    )
    return a


print("Reading BRFSS 2020 and 2023 ...",flush=True)
raw = {yr: read(yr) for yr in hashes}
# %% 02 | Recode the outcome and inspect the cohort
flows = []
miss = []
distrib = []
inj = []
stats = []
cells = []
profiles = []
features = [
    "Age",
    "Female",
    "BMI",
    "General",
    "Physical",
    "Mental",
    "Inactive",
    "Stroke",
    "Depression",
    "Arthritis",
    "Diabetes",
    "Hearing",
    "Vision",
    "Cognition",
    "Walking",
    "Dressing",
    "Errands",
]


def clean(a, yr):
    r = a.Falls
    assert (r.between(1, 76) | r.isin([77, 88, 99]) | r.isna()).all()
    valid = r.between(1, 76) | (r == 88)
    assert valid.sum() == {2020: 260678, 2023: 289487}[yr]
    keep = valid & (a.Age >= 45)
    d = a.loc[keep].copy()
    d["Falls"] = d.Falls.replace(88, 0)
    d["Y"] = (d.Falls >= 2).astype(int)
    d["Female"] = d.Sex - 1
    d["BMI"] = d.BMI / 100
    d["General"] = d.General.where(d.General.between(1, 5))
    for c in ["Physical", "Mental"]:
        d[c] = d[c].replace(88, 0).where(d[c].between(1, 30) | d[c].eq(88))
    d["Inactive"] = d.Exercise.map({1: 0, 2: 1})
    d["Diabetes"] = d.Diabetes.map({1: 1, 2: 0, 3: 0, 4: 0})
    for c in features[7:]:
        if c != "Diabetes":
            d[c] = d[c].map({1: 1, 2: 0})
    d["Inj"] = d.Injury.replace(88, 0).where(d.Injury.between(1, 76) | d.Injury.eq(88))
    bad = (d.Inj > d.Falls) & (d.Falls > 0)
    d.loc[bad, "Inj"] = np.nan
    flows.append(
        [
            yr,
            len(a),
            r.isna().sum(),
            sum(r == 77),
            sum(r == 99),
            sum(valid & ~keep),
            len(d),
            sum(d.Y),
            sum(bad),
        ]
    )
    for c in features:
        miss.append([yr, c, d[c].isna().sum(), d[c].isna().mean()])
    for n in range(6):
        g = d.Falls.clip(upper=5) == n
        distrib.append([yr, n, g.sum(), np.average(g, weights=d.Weight)])
    for k in [1, 2]:
        g = d.loc[(d.Falls.clip(upper=2) == k) & d.Inj.notna()]
        inj.append(
            [yr, k, len(g), sum(g.Inj > 0), np.average(g.Inj > 0, weights=g.Weight)]
        )
    for label, mask in [
        ("All", d.Age >= 45),
        ("Female", d.Female == 1),
        ("Male", d.Female == 0),
        ("45-54", d.Age < 55),
        ("55-64", d.Age.between(55, 64)),
        ("65-74", d.Age.between(65, 74)),
        ("75+", d.Age >= 75),
    ]:
        g = d[mask]
        stats.append(
            [
                yr,
                label,
                len(g),
                g.Y.sum(),
                g.Y.mean(),
                np.average(g.Y, weights=g.Weight),
            ]
        )
    for k in range(4):
        for j in range(1, 6):
            g = d[(np.digitize(d.Age, [55, 65, 75]) == k) & (d.General == j)]
            cells.append([yr, k, j, len(g), np.average(g.Y, weights=g.Weight)])
    for col in features[6:]:
        for level in [0, 1]:
            g = d[d[col] == level]
            profiles.append([yr, col, level, len(g), np.average(g.Y, weights=g.Weight)])
    return d


dev, tem = [clean(raw[y], y) for y in hashes]
flow = save(
    "flow",
    flows,
    "Year Total Blank Unknown Refused Under45 Eligible Events InjuryConflicts",
)
missing = save("missing", miss, "Year Feature Count Fraction")
freq = save("counts", distrib, "Year Falls N Share")
injury = save("injury", inj, "Year Group Known Injured Proportion")
summary = save("groups", stats, "Year Group N Events Raw Weighted")
heat = save("heat", cells, "Year AgeBand Health N Rate")
profile = save("profiles", profiles, "Year Feature Level N Rate")


# %% 03 | Frozen specifications and internal holdout
def weights(d):
    return d.Weight.to_numpy() / d.Weight.mean()


def fit(d):
    med = d[features].median()
    X = d[features].fillna(med).values
    y = d.Y.values
    w = weights(d)
    sc = StandardScaler().fit(X, sample_weight=w)
    Z = sc.transform(X)
    models = [
        LogisticRegression(C=1.0, max_iter=1000, tol=1e-8).fit(
            Z[:, :k], y, sample_weight=w
        )
        for k in [2, 3, len(features)]
    ]
    tree = xgb.XGBClassifier(
        n_estimators=160,
        max_depth=4,
        learning_rate=0.05,
        min_child_weight=20,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=42,
        n_jobs=3,
        tree_method="hist",
        objective="binary:logistic",
    )
    tree.fit(X, y, sample_weight=w)
    return med, sc, models, tree


def predict(pack, d):
    med, sc, models, tree = pack
    X = d[features].fillna(med).values
    Z = sc.transform(X)
    return [
        lr.predict_proba(Z[:, :k])[:, 1] for lr, k in zip(models, [2, 3, len(features)])
    ] + [tree.predict_proba(X)[:, 1].astype(float)]


train, test = train_test_split(dev, test_size=0.2, stratify=dev.Y, random_state=42)
assert not set(train.index) & set(test.index)
print("Train / test / cases", len(train), len(test), train.Y.sum(), test.Y.sum())
inside = predict(fit(train), test)
# %% 04 | Full refit, out-of-year scores and diagnostics
pack = fit(dev)
future = predict(pack, tem)
med, sc, models, tree = pack
pd.DataFrame(
    {"feature": features, "median": med.values, "mean": sc.mean_, "scale": sc.scale_}
).to_csv(out / "transform.csv", index=False)
names = ["Age + sex", "Shared BMI", "Full logistic", "XGBoost"]
params = {}
for name, m in zip(names, models):
    k = m.coef_.size
    beta = m.coef_[0] / sc.scale_[:k]
    params[name] = dict(
        zip(
            ["intercept"] + features[:k],
            [m.intercept_[0] - sc.mean_[:k] @ beta] + list(beta),
        )
    )
(out / "coefficients.json").write_text(json.dumps(params, indent=2))
tree.save_model(out / "model.json")
metrics = []
cal = []
sub = []
thresholds = []


def calc(y, p, w):
    return [
        np.average(y, weights=w),
        np.average(p, weights=w),
        roc_auc_score(y, p, sample_weight=w),
        average_precision_score(y, p, sample_weight=w),
        np.average((y - p) ** 2, weights=w),
    ]


for cohort, d, pr in [("Internal", test, inside), ("Temporal", tem, future)]:
    y = d.Y.values
    w = weights(d)
    for name, p in zip(names, pr):
        metrics.append([cohort, name, len(y), sum(y), *calc(y, p, w)])
        for k, ind in enumerate(np.array_split(np.argsort(p), 10)):
            cal.append(
                [
                    cohort,
                    name,
                    k + 1,
                    len(ind),
                    np.average(p[ind], weights=w[ind]),
                    np.average(y[ind], weights=w[ind]),
                ]
            )
    for cut in [0.1, 0.2, 0.3, 0.5]:
        a = pr[-1] >= cut
        tn, fp, fn, tp = [
            w[(y == i) & (a == j)].sum() for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]
        ]
        thresholds.append(
            [
                cohort,
                cut,
                a.sum(),
                np.average(a, weights=w),
                tp / (tp + fn),
                tn / (tn + fp),
                tp / (tp + fp),
                1000 * fp / w.sum(),
                1000 * fn / w.sum(),
            ]
        )
    for label, ix in [
        ("Female", d.Female == 1),
        ("Male", d.Female == 0),
        ("45-64", d.Age < 65),
        ("65+", d.Age >= 65),
        ("Complete", d[features].notna().all(axis=1)),
        ("Shared areas", d.State.isin(set(dev.State) & set(tem.State))),
    ]:
        sub.append(
            [cohort, label, ix.sum(), y[ix].sum(), *calc(y[ix], pr[-1][ix], w[ix])]
        )
    sub.append(
        [cohort, "Unweighted", len(y), sum(y), *calc(y, pr[-1], np.ones(len(y)))]
    )
met = save("metrics", metrics, "Cohort Model N Events Rate Mean AUC AP Brier")
calib = save("calibration", cal, "Cohort Model Bin N Score Observed")
subs = save("sensitivity", sub, "Cohort Group N Events Rate Mean AUC AP Brier")
thr = save(
    "thresholds", thresholds, "Cohort Cut Count Flag Sens Spec PPV FP1000 FN1000"
)


# %% 05 | Design-based uncertainty in the 2023 sample
# Each state + sequence is a respondent PSU. Retain zeros outside domain.
def auc_if(t, p, w):
    v = np.unique(p, return_inverse=True)[1]
    yes = np.bincount(v, weights=t * w)
    no = np.bincount(v, weights=(1 - t) * w)
    l = (no.cumsum() - 0.5 * no) / no.sum()
    r = (yes.sum() - yes.cumsum() + 0.5 * yes) / yes.sum()
    a = np.dot(yes, l) / yes.sum()
    assert np.isclose(a, roc_auc_score(t, p, sample_weight=w))
    return a, w * (t * (l[v] - a) / yes.sum() + (1 - t) * (r[v] - a) / no.sum())


def design(c):
    yr = 2023
    a = raw[yr]
    v = np.zeros(len(a))
    v[tem.index] = c
    _, iv, n = np.unique(a.Stratum, return_inverse=True, return_counts=True)
    z = np.bincount(iv, weights=v)
    q = np.bincount(iv, weights=v * v)
    return np.sqrt(np.sum((q - z**2 / n) * n / np.maximum(n - 1, 1)) + q[n == 1].sum())


t = tem.Y.values
w = weights(tem)
ci = []


def add(k, a, z):
    se = design(z)
    ci.append([k, a, se, a - 1.96 * se, a + 1.96 * se])


A = []
for name, p in zip(names, future):
    A.append(auc_if(t, p, w))
    add(name, *A[-1])
add("AUC tree minus logistic", A[-1][0] - A[-2][0], A[-1][1] - A[-2][1])
for lab, v in [
    ("Recurrence", t),
    ("Brier tree minus logistic", (t - future[-1]) ** 2 - (t - future[-2]) ** 2),
    ("Tree score minus observed", future[-1] - t),
]:
    a = np.average(v, weights=w)
    add(lab, a, w * (v - a) / w.sum())
unc = save("intervals", ci, "Metric Estimate SE Lower Upper")
# %% 06 | Reduced-model evaluation in Brazil and secondary balance analysis
hb = fetch(
    "BDSinfo.xlsx",
    "https://physionet.org/files/hbedb/1.0.0/BDSinfo.xlsx",
    "50054c31c9a1ff349bf1ec17fc48f9703d89c135f4a12b5d4ff39d1222b2152c",
)
h = pd.read_excel(hb)
assert (
    h.groupby("Subject")[["Age", "Gender", "BMI", "Best_T", "Falls12m"]]
    .nunique(dropna=False)
    .max()
    .max()
    == 1
)
h = h.drop_duplicates("Subject")
h = h[h.Age >= 45].copy()
assert h[["Age", "Gender", "BMI", "Best_T", "Falls12m"]].notna().all().all()
H = np.column_stack([np.minimum(80, np.floor(h.Age)), h.Gender == "F", h.BMI])
hy = (h.Falls12m >= 2).to_numpy(int)
brazil = []
for j in [0, 1]:
    k = j + 2
    p = models[j].predict_proba(((H - sc.mean_[:3]) / sc.scale_[:3])[:, :k])[:, 1]
    for l, mask in [("45+", h.Age >= 45), ("45-79", h.Age < 80)]:
        brazil.append(
            [
                names[j],
                l,
                sum(mask),
                hy[mask].sum(),
                *calc(hy[mask], p[mask], np.ones(sum(mask))),
            ]
        )
br = save("brazil", brazil, "Model Ages N Events Rate Mean AUC AP Brier")
hbrows = []
for i in [0, 1]:
    g = h.Best_T[hy == i]
    hbrows.append([i, len(g), *g.quantile([0.25, 0.5, 0.75])])
hbsummary = save("balance", hbrows, "Recurrent N Q1 Median Q3")
print(binomtest(int(hy.sum()), len(hy)).proportion_ci())
# %% 07 | Exact TreeSHAP on fixed sample from the later survey
sample = tem.sample(n=5000, random_state=352)
matrix = xgb.DMatrix(sample[features].fillna(med).values)
booster = tree.get_booster()
phi = booster.predict(matrix, pred_contribs=True)
diff = np.abs(phi.sum(1) - booster.predict(matrix, output_margin=True)).max()
assert diff < 1e-4
print("Largest SHAP residual", diff)
importance = save(
    "shap",
    [
        [c, np.average(abs(phi[:, j]), weights=sample.Weight)]
        for j, c in enumerate(features)
    ],
    "Feature MeanAbs",
).sort_values("MeanAbs", ascending=False)
print(importance.head(8))
# %% 08 | Plot inputs and exports
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

navy, teal, orange, blue = "#163654", "#00746B", "#B64920", "#497DB0"
cm = LinearSegmentedColormap.from_list(
    "pool", ["#f0f7fa", "#9ed8ce", "#167b79", "#133854"]
)
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#b0c4cc",
        "text.color": navy,
        "axes.labelcolor": navy,
        "axes.titleweight": "bold",
        "svg.fonttype": "none",
        "legend.frameon": False,
    }
)


def pair(height=3.35):
    return plt.subplots(1, 2, figsize=(10, height), layout="constrained")[1]


def finish(n):
    for ext in ["svg", "png", "pdf"]:
        plt.savefig(out / f"F{n:02}.{ext}", dpi=220, bbox_inches="tight")
    plt.close()


def compare(ax, labels, arr, title, unit):
    for j, c in enumerate([navy, teal]):
        ax.bar(
            np.arange(len(labels)) + (2 * j - 1) * 0.185,
            arr[j],
            0.37,
            color=c,
            label=["2020", "2023"][j],
        )
    ax.set(xticks=np.arange(len(labels)), xticklabels=labels, title=title, ylabel=unit)
    ax.legend()


# %% 09 | Raw response codes, exclusions and missingness
a, b = pair()
compare(
    a,
    ["None", "1–76", "Blank", "77 / 99"],
    [
        [
            sum(x.Falls == 88) / 1000,
            sum(x.Falls.between(1, 76)) / 1000,
            x.Falls.isna().sum() / 1000,
            x.Falls.isin([77, 99]).sum() / 1000,
        ]
        for x in raw.values()
    ],
    "A   Raw fall responses",
    "Records (thousands)",
)
compare(
    b,
    ["Raw", "Valid count", "Age 45+", "Recurrent"],
    [
        [
            v.Total / 1000,
            (v.Eligible + v.Under45) / 1000,
            v.Eligible / 1000,
            v.Events / 1000,
        ]
        for v in flow.itertuples()
    ],
    "B   Sequential restrictions",
    "Records (thousands)",
)
b.legend(loc="upper right", fontsize=8)
a.legend(loc="upper right", fontsize=8)
finish(1)
a, b = pair()
order = missing.groupby("Feature").Fraction.mean().nlargest(7).index[::-1]
for i, c in enumerate([navy, teal]):
    g = missing[missing.Year == [2020, 2023][i]].set_index("Feature").loc[order]
    a.barh(
        np.arange(7) + 0.17 * (2 * i - 1),
        100 * g.Fraction,
        0.34,
        color=c,
        label=str([2020, 2023][i]),
    )
a.set(
    yticks=range(7),
    yticklabels=order,
    title="A   Missing before imputation",
    xlabel="Eligible respondents (%)",
)
a.legend(loc="lower right")
for i, (d, col) in enumerate([(dev, navy), (tem, teal)]):
    vals = [
        d[features].isna().any(axis=1).mean(),
        d[features].fillna(med).isna().any(axis=1).mean(),
    ]
    assert vals[1] == 0
    b.plot([0, 1], np.array(vals) * 100, "o-", color=col, label=str([2020, 2023][i]))
    b.text(0.03, vals[0] * 100 + 0.65 + 1.25*i, f"{[2020,2023][i]}   {vals[0]*100:.2f}%", color=col)
b.set(
    xticks=[0, 1],
    xticklabels=["Before", "After"],
    ylabel="Rows with missing inputs (%)",
    title="B   Training medians applied",
    ylim=(-0.6, 17),
)
b.legend()
finish(2)
# %% 10 | Weighted recurrence, injury and functional profiles
a, b = pair()
compare(
    a,
    ["0", "1", "2", "3", "4", "5+"],
    freq.Share.values.reshape(2, 6) * 100,
    "A   Number of falls",
    "Weighted share (%)",
)
compare(
    b,
    ["One fall", "Recurrent"],
    injury.Proportion.values.reshape(2, 2) * 100,
    "B   At least one qualifying injury",
    "Weighted share of known responses (%)",
)
b.set_ylim(0, 65)
b.legend(ncol=2)
finish(3)
a, b = pair()
for yr, c in [(2020, navy), (2023, teal)]:
    g = summary[summary.Year == yr]
    a.plot(
        g.Group.values[-4:], 100 * g.Weighted.values[-4:], "o-", label=str(yr), color=c
    )
    b.plot(
        ["Female", "Male", "All"],
        100 * g.Weighted.values[[1, 2, 0]],
        "o",
        label=str(yr),
        color=c,
        ms=9,
    )
for ax, ti in zip([a, b], ["A   Age group", "B   Recorded sex"]):
    ax.set(ylim=(9, 17), ylabel="Weighted recurrence (%)", title=ti)
    ax.legend(ncol=2)
finish(4)
a, b = pair(3)
for ax, yr in zip([a, b], [2020, 2023]):
    z = heat[heat.Year == yr].Rate.values.reshape(4, 5) * 100
    ax.pcolormesh(np.arange(6)-0.5,np.arange(5)-0.5,z,cmap=cm,vmin=0,vmax=45)
    ax.invert_yaxis()
    ax.set(
        xticks=range(5),
        xticklabels=["Excellent", "Very good", "Good", "Fair", "Poor"],
        yticks=range(4),
        yticklabels=["45–54", "55–64", "65–74", "75+"],
        title=f"{yr}   Recurrence by self-rated health",
    )
    ax.tick_params(labelsize=9)
    for (i, j), v in np.ndenumerate(z):
        ax.text(
            j,
            i,
            f"{v:.1f}%",
            ha="center",
            va="center",
            color="white" if v > 22 else navy,
        )
finish(5)
a, b = pair(4)
for ax, yr in zip([a, b], [2020, 2023]):
    z = (
        profile[profile.Year == yr].pivot(
            index="Feature", columns="Level", values="Rate"
        )
        * 100
    )
    ax.hlines(z.index, z[0], z[1], color="#9fbac4")
    for j, c in enumerate([navy, orange]):
        ax.scatter(z[j], z.index, c=c, label=["Absent", "Present"][j])
    ax.set(
        xlim=(0, 50),
        title=f"{yr}   Functional and health indicators",
        xlabel="Weighted recurrence (%)",
    )
    ax.legend(ncol=2, fontsize=8, loc="lower right", bbox_to_anchor=(1, -0.31))
finish(6)
# %% 11 | Ranking, calibration and operational trade-offs
a, b = pair(3.75)
for i, (p, c) in enumerate(zip(future, [blue, orange, navy, teal])):
    f, r, _ = roc_curve(t, p, sample_weight=w)
    prec, rec, _ = precision_recall_curve(t, p, sample_weight=w)
    for ax, u, v in [(a, f, r), (b, rec, prec)]:
        ax.plot(u, v, label=names[i], color=c, lw=1.6, ls=[":", "--", "-.", "-"][i])
a.plot([0, 1], [0, 1], ":", color="grey")
b.axhline(np.average(t, weights=w), ls=":", color="grey")
a.set(title="A   2023 ROC", xlabel="False positive rate", ylabel="Sensitivity")
a.legend(loc="lower right", fontsize=8)
b.set(title="B   2023 precision and recall", xlabel="Recall", ylabel="Precision")
b.legend(fontsize=8)
finish(7)
a, b = pair()
for ax, l in [(a, "Internal"), (b, "Temporal")]:
    ax.plot([0, 0.55], [0, 0.55], ":", color="grey")
    for name, c, m in zip(names[2:], [navy, teal], ["s", "o"]):
        g = calib[(calib.Cohort == l) & (calib.Model == name)]
        ax.plot(g.Score, g.Observed, marker=m, lw=1.3, ms=5, color=c, label=name)
    ax.set(
        title=l + "   |   Calibration",
        xlabel="Mean score",
        ylabel="Observed proportion",
    )
    ax.legend()
finish(8)
a, b = pair()
g = thr.tail(4)
for k, label, c in [
    ("Sens", "Sensitivity", teal),
    ("Spec", "Specificity", navy),
    ("PPV", "Precision", orange),
]:
    a.plot(g.Cut, 100 * g[k], "o-", label=label, color=c)
a.set(
    title="A   2023 threshold trade-offs",
    xlabel="Illustrative cut point",
    ylabel="Weighted percentage",
    xticks=g.Cut,
    ylim=(0, 105),
)
a.legend(fontsize=8, loc="lower center", ncol=3)
for i, (k, c) in enumerate([("FP1000", orange), ("FN1000", navy)]):
    b.bar(
        np.arange(4) + 0.18 * (2 * i - 1),
        g[k],
        0.36,
        color=c,
        label=["False positives", "Missed cases"][i],
    )
b.set(
    title="B   Errors per 1,000 respondents",
    xticks=range(4),
    xticklabels=g.Cut,
    xlabel="Illustrative cut point",
)
b.legend()
finish(9)
# %% 12 | Explainability and geographic limits
a, b = pair(3.8)
imp = importance.head(8).iloc[::-1]
a.barh(imp.Feature, imp.MeanAbs, color=teal)
a.set(title="A   Mean absolute TreeSHAP", xlabel="Contribution magnitude (log odds)")
for i, col in enumerate(imp.Feature):
    v = phi[:, features.index(col)]
    x = sample[col].fillna(med[col]).values
    ix = np.random.default_rng(i).choice(len(v), 800, replace=False)
    b.scatter(
        v[ix],
        i + np.random.default_rng(i).normal(0, 0.115, len(ix)),
        s=5,
        c=x[ix],
        cmap="coolwarm",
        alpha=0.38,
        linewidth=0,
    )
b.axvline(0, c="gray", ls=":")
b.set(
    title="B   Blue = low value, red = high",
    yticks=range(8),
    yticklabels=imp.Feature,
    xlabel="Signed contribution (log odds)",
)
finish(10)
a, b = pair()
g = subs[subs.Cohort == "Temporal"].head(4)
a.scatter(g.Group, g.AUC, s=60, color=teal)
a.axhline(met.AUC.iloc[-1], ls=":", color=navy)
a.set(title="A   XGBoost discrimination", ylabel="2023 AUC", ylim=(0.70, 0.85))
for j, (k, c) in enumerate([("Rate", navy), ("Mean", orange)]):
    b.bar(
        np.arange(4) + 0.18 * (2 * j - 1),
        100 * g[k],
        0.36,
        color=c,
        label=["Observed", "Mean score"][j],
    )
b.set(
    title="B   Group averages",
    xticks=range(4),
    xticklabels=g.Group,
    ylabel="Weighted percentage",
    ylim=(0, 19),
)
b.legend(ncol=2, fontsize=9)
finish(11)
a, b = pair()
vals = br[br.Ages == "45+"]
a.bar(
    ["Observed", "Age + sex", "Add BMI"],
    [5, *list(100 * vals.Mean)],
    color=[navy, orange, orange],
)
a.set(title="A   Brazil • 80 adults aged 45+", ylabel="Percentage", ylim=(0, 17))
for i, c in enumerate([navy, orange]):
    v = h.Best_T[hy == i].values
    b.scatter(np.random.default_rng(i).normal(i, 0.06, len(v)), v, alpha=0.66, color=c)
    b.hlines(np.median(v), i - 0.24, i + 0.24, color=teal, lw=3)
b.set(
    xticks=[0, 1],
    xticklabels=["0–1 fall (76)", "2+ falls (4)"],
    ylabel="Mini-BESTest total",
    title="B   Balance scores and medians",
    ylim=(-1, 29),
)
finish(12)


print("All tables and plots are in",out.resolve())
if (root/'src'/'build_dashboard.py').exists():
    import runpy
    runpy.run_path(str(root/'src'/'build_dashboard.py'),run_name='__main__')
    print("Dashboard:",out/'Dashboard-AR.html')
''')

# %% 36  Project/analysis/calibration/source/benchmark.py
SOURCES['Project/analysis/calibration/source/benchmark.py'] = ("8a490faf5366836c941bee53d0162af1dcf051dc493b37ac66492df835dd02d8", r'''"""Supplement to Falls.py. Run from the project folder with Python 3.12."""
from pathlib import Path
import os, json, time, threading, gc, hashlib, sys
from importlib.metadata import version
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[k]="3"
import numpy as np, pandas as pd, psutil
from sklearn import set_config
set_config(working_memory=128)
from sklearn.metrics import (roc_auc_score,average_precision_score,
    brier_score_loss,confusion_matrix,roc_curve,precision_recall_curve)
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.inspection import permutation_importance
from imblearn.under_sampling import RandomUnderSampler
from imblearn.over_sampling import RandomOverSampler, SMOTENC
from xgboost import XGBClassifier
import xgboost as xgb
from lightgbm import LGBMClassifier
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"]="none"
import matplotlib.pyplot as plt
MODE="full"
if MODE not in ("quick","compare","cv","balance","full"): raise ValueError(MODE)
QUICK=MODE=="quick"
root=Path(__file__).resolve().parent
source=root/"Falls.py"
started=time.perf_counter()
out=Path(os.environ["RESULT_ROOT"])/"benchmark"
out.mkdir(parents=True,exist_ok=True)
os.environ["FALLS_OUT"]=str(out/"audit")
# Reuse the project's checksum checks, field positions, recoding and exclusions.
prefix,marker,_=source.read_text(encoding="utf-8").partition("# %% 03 | Frozen specifications")
if not marker: raise RuntimeError("Expected the verified Falls.py with the section 03 marker")
ctx={"__file__":str(source),"__name__":"brfss_inputs"}
exec(compile(prefix,str(source),"exec"),ctx)
dev,tem,cols=[ctx[k] for k in ("dev","tem","features")]
assert len(cols)==17 and (len(dev),int(dev.Y.sum()),len(tem),int(tem.Y.sum()))==(260037,36102,288978,40709)
assert not set(cols)&{"Falls","Inj","Y","Weight"}
manifest={"xgboost":xgb.__version__,"mode":MODE,"input_script_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
 "features":cols,"python":sys.version,"seed":42,"packages":{p:version(p) for p in
 ["pandas","scikit-learn","numpy","imbalanced-learn","lightgbm","psutil"]}}
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
strata=ctx["raw"][2023].Stratum.to_numpy()
assert np.isfinite(strata).all()
_,iv,nstr=np.unique(strata,return_inverse=True,return_counts=True)
iv=iv.ravel()
del ctx
gc.collect()
def models(seed):
    return dict(LR=LogisticRegression(C=1,max_iter=1000,tol=1e-8),
        CART=DecisionTreeClassifier(max_depth=8,min_samples_leaf=75,random_state=seed),
        RF=RandomForestClassifier(n_estimators=120,max_depth=14,min_samples_leaf=15,n_jobs=3,random_state=seed),
        GNB=GaussianNB(),
        XGB=XGBClassifier(n_estimators=160,max_depth=4,learning_rate=.05,min_child_weight=20,
            subsample=.9,colsample_bytree=.9,random_state=seed,n_jobs=3,tree_method="hist"),
        LGBM=LGBMClassifier(n_estimators=160,num_leaves=16,learning_rate=.05,n_jobs=3,
            random_state=seed,verbosity=-1,deterministic=True,force_col_wise=True))
def divide(a,b):
    return a/b if b else np.nan
def assess(y,s,w,cut):
    tn,fp,fn,tp=confusion_matrix(y,s>=cut,labels=[0,1],sample_weight=w).ravel()
    se=divide(tp,tp+fn)
    sp=divide(tn,tn+fp)
    total=w.sum()
    chance=((tn+fp)*(tn+fn)+(tp+fn)*(tp+fp))/total**2
    return dict(kappa=divide((tp+tn)/total-chance,1-chance),
        F2=divide(5*tp,5*tp+4*fn+fp),GMean=np.sqrt(se*sp),
        NPV=divide(tn,tn+fn),FNR=1-se,FPR=1-sp,TN=tn,FP=fp,FN=fn,TP=tp,accuracy=(tp+tn)/sum(w),
        balanced=(se+sp)/2,recall=se,specificity=sp,precision=divide(tp,tp+fp),
        F1=divide(2*tp,2*tp+fp+fn),MCC=divide(tp*tn-fp*fn,np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))))
def fit_timed(m,X,y,w):
    proc=psutil.Process()
    rss=lambda:proc.memory_info().rss/2**20
    base=rss()
    peak=[base]
    stop=threading.Event()
    def sample():
        while not stop.wait(.05): peak[0]=max(peak[0],rss())
    thread=threading.Thread(target=sample,daemon=True)
    thread.start()
    t=time.perf_counter()
    try: m.fit(X,y,sample_weight=w)
    finally:
        elapsed=time.perf_counter()-t
        stop.set()
        thread.join()
    return dict(seconds=elapsed,baseline_MiB=base,peak_MiB=max(peak[0],rss()))
audit=[]
records=[]
def interval(influence):
    v=np.zeros(len(strata))
    v[tem.index]=influence
    a=np.bincount(iv,weights=v)
    b=np.bincount(iv,weights=v*v)
    var=np.sum(np.maximum(0,b-a*a/nstr)*nstr/np.maximum(1,nstr-1))+b[nstr==1].sum()
    return 1.96*np.sqrt(var)
def extra(z,s,q,fold,tag,info):
    loss=(s-z)**2
    pc=np.clip(s,1e-15,1-1e-15)
    info["logloss"]=np.average(-z*np.log(pc)-(1-z)*np.log1p(-pc),weights=q)
    ids=np.minimum((10*s).astype(int),9)
    info["ECE10"]=abs(np.bincount(ids,weights=q*(s-z),minlength=10)).sum()/q.sum()
    if fold: return
    v=np.unique(s,return_inverse=True)[1].ravel()
    pos=np.bincount(v,weights=q*z)
    neg=np.bincount(v,weights=q*(1-z))
    l=(neg.cumsum()-.5*neg)/neg.sum()
    r=(pos.sum()-pos.cumsum()+.5*pos)/pos.sum()
    auc=info["auc"]
    assert np.isclose(np.dot(l,pos)/pos.sum(),auc)
    for name,x in [("auc",q*(z*(l[v]-auc)/pos.sum()+(1-z)*(r[v]-auc)/neg.sum())),
                   ("brier",q*(loss-info["brier"])/q.sum())]:
        margin=interval(x)
        info[name+"_lo95"]=info[name]-margin
        info[name+"_hi95"]=info[name]+margin
    # Exploratory utility for recalled status only. Uncalibrated arms require caution.
    cuts=np.arange(1,51)/100
    net=[]
    for t0 in cuts:
        net.append(np.average((s>=t0)*(z-(1-z)*t0/(1-t0)),weights=q))
    prev=info["prevalence"]
    allflag=prev-(1-prev)*cuts/(1-cuts)
    pd.DataFrame({"cut":cuts,"model":net,"all":allflag,"none":0}).to_csv(out/(tag+"_utility.csv"),index=False)
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    ax.plot(cuts,net,label=tag)
    ax.plot(cuts,allflag,ls="--",label="Flag all")
    ax.axhline(0,color="grey",label="Flag none")
    ax.set(xlabel="Threshold",ylabel="Net benefit per respondent",title="Exploratory utility for reported history")
    ax.legend()
    fig.savefig(out/(tag+"_utility.pdf"))
    fig.savefig(out/(tag+"_utility.svg"))
    plt.close(fig)
def plot_balance():
    a=pd.DataFrame(audit)
    a.to_csv(out/"training_balance.csv",index=False)
    a=a[a.fold==0]
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,cols2,title in zip(axes,[["n0","n1"],["w0","w1"]],["Training rows","Share of total training weight"]):
        x,y=[a[k].to_numpy(float) for k in cols2]
        if cols2[0]=="w0":
            x,y=100*x/(x+y),100*y/(x+y)
        ax.barh(a.arm,x,color="#1C4661",label="0 or 1 fall")
        ax.barh(a.arm,y,left=x,color="#008777",label="2+ falls")
        ax.invert_yaxis()
        ax.set_title(title)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.12),ncol=2)
    fig.savefig(out/"balance.pdf")
    fig.savefig(out/"balance.svg")
    plt.close(fig)
checkpoints=out/"checkpoints"
checkpoints.mkdir(exist_ok=True)
def checkpoint(tag):
    path=checkpoints/(tag+".csv")
    tmp=path.with_suffix(".tmp")
    pd.DataFrame(records[-4:]).to_csv(tmp,index=False)
    tmp.replace(path)
def evaluate(tr,va,fold):
    seed=42 if fold==0 else 42+fold
    med=tr[cols].median()
    # Keep all categorical imputations on the original scale.
    cat=[1,3]+list(range(6,17))
    for j in cat:
        if med.iloc[j] not in tr[cols[j]].dropna().unique():
            med.iloc[j]=tr[cols[j]].mode().iloc[0]
    X=tr[cols].fillna(med).to_numpy(float)
    V=va[cols].fillna(med).to_numpy(float)
    y=tr.Y.to_numpy(int)
    z=va.Y.to_numpy(int)
    w=tr.Weight.to_numpy(float)/tr.Weight.mean()
    q=va.Weight.to_numpy(float)/va.Weight.mean()
    assert np.isfinite(X).all() and np.isfinite(V).all()
    for arm in (["survey"] if MODE in ("quick","compare","cv") else ["survey","raw","weighted","ROS","RUS","SMOTENC"]):
        t=time.perf_counter()
        scaler=StandardScaler().fit(X,sample_weight=w if arm=="survey" else None)
        A=scaler.transform(X)
        B=scaler.transform(V)
        b=y
        u=w if arm=="survey" else np.ones(len(y))
        if arm=="weighted": u=len(y)/(2*np.bincount(y)[y])
        if arm in ("ROS","RUS","SMOTENC"):
            sampler=RandomOverSampler(random_state=seed) if arm=="ROS" else SMOTENC(
                categorical_features=cat,k_neighbors=5,random_state=seed)
            if arm=="RUS": sampler=RandomUnderSampler(random_state=seed,replacement=False)
            A,b=sampler.fit_resample(A,y)
            u=np.ones(len(b))
            assert np.bincount(b)[0]==np.bincount(b)[1]
        prep=time.perf_counter()-t
        before=np.bincount(y)
        after=np.bincount(b)
        mass=np.bincount(b,weights=u)
        audit.append(dict(arm=arm,fold=fold,before0=before[0],before1=before[1],
            n0=after[0],n1=after[1],w0=mass[0],w1=mass[1]))
        pd.DataFrame(audit).to_csv(out/"training_balance.csv",index=False)
        for key,m in models(seed).items():
            if QUICK and key not in ("LR","XGB"): continue
            tag=f"{fold}_{arm}_{key}"
            path=checkpoints/(tag+".csv")
            if path.exists():
                old=pd.read_csv(path)
                assert len(old)==4 and old.cut.tolist()==[.1,.2,.3,.5]
                records.extend(old.to_dict("records"))
                print("Resumed",tag,flush=True)
                continue
            print("Fitting",fold,arm,key,flush=True)
            # Standardization is needed for LR and for mixed-type neighbor search.
            U,D=(A,B) if key=="LR" else (scaler.inverse_transform(A),V)
            timing=fit_timed(m,U,b,u)
            s=m.predict_proba(D)[:,1].astype(float)
            assert len(s)==len(z) and np.isfinite(s).all()
            tag=f"{fold}_{arm}_{key}"
            info=dict(fold=fold,arm=arm,model=key,n_train=len(b),events_train=int(b.sum()),
                n_eval=len(z),events_eval=int(z.sum()),shared_preparation_s=prep,**timing,
                auc=roc_auc_score(z,s,sample_weight=q),ap=average_precision_score(z,s,sample_weight=q),
                brier=brier_score_loss(z,s,sample_weight=q),mean=np.average(s,weights=q),
                prevalence=np.average(z,weights=q))
            extra(z,s,q,fold,tag,info)
            for cut in [.1,.2,.3,.5]:
                rates=assess(z,s,q,cut)
                counts=assess(z,s,np.ones(len(z)),cut)
                records.append(dict(**info,cut=cut,**rates,**{"raw_"+k:int(counts[k]) for k in ("TN","FP","FN","TP")}))
            pd.DataFrame(records).to_csv(out/"metrics.csv",index=False)
            if fold:
                checkpoint(tag)
                continue
            f,r,_=roc_curve(z,s,sample_weight=q)
            pr,re,_=precision_recall_curve(z,s,sample_weight=q)
            bins=np.array_split(np.argsort(s),10)
            cal=np.array([[np.average(s[i],weights=q[i]),np.average(z[i],weights=q[i])] for i in bins])
            pd.DataFrame(cal,columns=["score","observed"]).to_csv(out/(tag+"_cal.csv"),index=False)
            fig,ax=plt.subplots(1,4,figsize=(16,3.8),layout="constrained")
            for a,x,y1,title,xl,yl in [(ax[0],f,r,"ROC","False positive rate","Sensitivity"),
                    (ax[1],re,pr,"Precision and recall","Recall","Precision"),
                    (ax[2],*cal.T,"Calibration","Mean score","Observed rate")]:
                a.plot(x,y1,color="#006D68")
                a.set(title=title,xlabel=xl,ylabel=yl,xlim=(0,1),ylim=(0,1))
            ax[1].axhline(info["prevalence"],ls=":",color="grey")
            for j in [0,2]: ax[j].plot([0,1],[0,1],":",color="grey")
            cm=confusion_matrix(z,s>=.2,labels=[0,1])
            for (i,j),n in np.ndenumerate(cm):
                ax[3].add_patch(plt.Rectangle((j,i),1,1,color="#DAF1EC" if i==j else "#FBE5D6"))
                ax[3].text(j+.5,i+.5,f"{n:,}",ha="center",va="center")
            ax[3].set(xlim=(0,2),ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],
                xticklabels=["0","1"],yticklabels=["0","1"],xlabel="Assigned",ylabel="Reported",
                title="Raw counts at 0.20")
            fig.suptitle(f"BRFSS 2023   |   {arm}   |   {key}")
            fig.savefig(out/(tag+".pdf"))
            fig.savefig(out/(tag+".svg"))
            plt.close(fig)
            if arm=="survey" and MODE in ("cv","full"):
                idx=np.random.default_rng(352).choice(len(z),5000,replace=False)
                imp=permutation_importance(m,D[idx],z[idx],sample_weight=q[idx],scoring="roc_auc",
                    random_state=42,n_repeats=5,n_jobs=1)
                frame=pd.DataFrame(dict(feature=cols,auc_drop=imp.importances_mean,sd=imp.importances_std))
                if key=="XGB":
                    dm=xgb.DMatrix(D[idx])
                    booster=m.get_booster()
                    phi=booster.predict(dm,pred_contribs=True)
                    assert np.allclose(phi.sum(1),booster.predict(dm,output_margin=True),atol=1e-4)
                    frame["mean_abs_shap"]=np.average(abs(phi[:,:-1]),weights=q[idx],axis=0)
                frame.to_csv(out/(tag+"_importance.csv"),index=False)
            checkpoint(tag)
        del A,B
if MODE in ("cv","full"):
    splitter=StratifiedKFold(5,shuffle=True,random_state=42)
    for fold,(a,b) in enumerate(splitter.split(dev,dev.Y),1):
        assert not np.intersect1d(a,b).size
        evaluate(dev.iloc[a],dev.iloc[b],fold)
evaluate(dev,tem,0)
df=pd.DataFrame(records)
df.to_csv(out/"metrics.csv",index=False)
expected={"quick":2,"compare":6,"balance":36,"cv":36,"full":216}[MODE]
assert len(df)==expected*4 and not df.duplicated(["fold","arm","model","cut"]).any()
if MODE in ("cv","full"):
    cv=df[(df.fold>0)&(df.cut==.2)].groupby(["arm","model"])
    assert cv.size().eq(5).all()
    cv[["auc","ap","brier","F1","F2","MCC","kappa","GMean","logloss","ECE10"]].agg(["mean","std"]).to_csv(out/"cv_summary.csv")
summary=df[(df.fold==0)&(df.cut==.2)].sort_values("ap",ascending=False)
summary.to_csv(out/"temporal.csv",index=False)
print(summary[["arm","model","auc","ap","brier","F1","MCC","seconds"]].to_string(index=False))
if MODE in ("balance","full"): plot_balance()
elapsed=time.perf_counter()-started
(out/"COMPLETE.txt").write_text(f"{MODE}: {expected} fits, {elapsed:.1f} s including preparation. Fold 0 = 2023 evaluation.")
print("Finished",out)
''')

# %% 37  Project/analysis/calibration/verify.py
SOURCES['Project/analysis/calibration/verify.py'] = ("14c32bfa52584545e24e9eddfbfeac428e9fb28e4fd8f769c090b4b9d4bdb24d", r'''from pathlib import Path
import json,hashlib,os
import pandas as pd,numpy as np
os.chdir(Path(__file__).resolve().parent)
assert __debug__
def get(f,n):
 x=pd.read_csv('results/'+f+'.csv',float_precision='round_trip')
 assert len(x)==n and x.drop_duplicates().shape==x.shape
 return x
d=get('development',108)
t=get('temporal',108)
a=get('thresholds',432)
g=get('subgroups',56)
c=get('contrasts',406)
b=get('reproduction_deltas',216)
l=json.loads(Path('results/policy.json').read_text())
assert hashlib.sha256(Path('results/development.csv').read_bytes()).hexdigest()==l['sha256']
best=d.loc[d.brier.idxmin()]
assert (l['tag'],l['calibration'],l['threshold'])==(best.tag,best.calibration,best.f1_opt)
assert d.groupby('tag').size().eq(3).all() and d.tag.nunique()==36
for r in d.itertuples():
 x=a[(a.tag==r.tag)&(a.calibration==r.calibration)]
 assert len(x)==4
 for u in x.itertuples():assert getattr(r,u.policy)==u.cut
for x in (a,g):
 tn,fp,fn,tp=[x[i] for i in ['tn','fp','fn','tp']]
 for key,test in [('recall',tp/(tp+fn)),('specificity',tn/(tn+fp)),('f1',2*tp/(2*tp+fp+fn)),('precision',tp/(tp+fp)),('alert',(tp+fp)/(tn+fp+fn+tp))]:
  np.testing.assert_allclose(x[key],test,atol=1e-10,equal_nan=True)
assert (a.raw_tp+a.raw_fn==40709).all() and (a.raw_tn+a.raw_fp==248269).all()
for _,v in g.groupby(['rule','dimension']):
 assert v.n.sum()==288978 and v.cases.sum()==40709
assert b.groupby('tag').size().eq(6).all()
assert t.auc.between(.0,1.).all() and t.brier.between(0,1).all()
assert c.p_holm.between(0,1).all() and (c.p_holm>=c.p-1e-14).all()
from scipy.stats import norm
np.testing.assert_allclose(2*norm.sf(abs(c.delta[c.se>0]/c.se[c.se>0])),c.p[c.se>0],atol=1e-10)
for _,v in c.groupby('family'):
 v=v.sort_values('p')
 assert (np.diff(v.p_holm)>=-1e-12).all()
x=pd.read_csv('results/reliability.csv')
y=x.groupby(['tag','calibration'])
assert y.n.sum().eq(288978).all()
np.testing.assert_allclose(y.share.sum(),1)
np.testing.assert_allclose(t.set_index(['tag','calibration']).sort_index().ece10,(abs(x.observed-x.predicted)*x.share).groupby([x.tag,x.calibration]).sum(),atol=1e-10)
print('PASS | 216 fit comparisons, 108 development and 108 temporal score sets, 432 decisions, 56 subgroup rows, 406 contrasts')
print('Max absolute differences vs archived fits')
print(b.drop(columns=['tag','fold']).abs().max())
m=get('matched_platt',6)
assert m.p_holm.between(0,1).all()
np.testing.assert_allclose(m.estimate-m.comparator,m.delta,atol=1e-12)
assert b[['raw_tp','raw_tn','raw_fp','raw_fn']].abs().max().max()==0
assert b[['auc','ap','brier']].abs().max().max()<1e-8
print('PASS | 6 secondary matched contrasts and archived performance tolerances')
''')

# %% 38  Project/analysis/features/analyze.py
SOURCES['Project/analysis/features/analyze.py'] = ("9d08cc62b2cc0184faf8390c21d9476d0c8bb1c3306c34fd081933635e835bc6", r'''from infer import *
ids=np.load('private/folds.npy')
def platt(x,y,w,p):
 l=lambda x:logit(np.clip(x,1e-7,1-1e-7))[:,None]
 m=LogisticRegression(C=np.inf,tol=1e-10,max_iter=500).fit(l(x),y,sample_weight=w/w.mean())
 return m.predict_proba(l(p))[:,1]
def perf(y,p,w,t):
 h=p>=t
 tn,fp,fn,tp=np.bincount(2*y+h,weights=w)
 return dict(auc=roc_auc_score(y,p,sample_weight=w),ap=average_precision_score(y,p,sample_weight=w),brier=np.average((y-p)**2,weights=w),f1=2*tp/(2*tp+fp+fn),recall=tp/(tp+fn),specificity=tn/(tn+fp),precision=tp/(tp+fp))
def decision(p):
 i=np.argsort(-p);k=np.r_[np.diff(p[i])!=0,True]
 f=2*(w*y)[i].cumsum()[k]/(w[i].cumsum()[k]+w@y)
 return p[i][k][f.argmax()]
scores=[];tests=[]
for alg in ['XGB','LR']:
 for group in ['Base','Derived','Extended','Combined','PCA90']:
  tag=alg+'_'+group
  x=np.empty(len(y));dev=np.empty(len(y))
  for i in range(1,6):x[ids==i]=np.load(f'private/{i}_{tag}.npy')
  for i in range(1,6):
   m=ids!=i
   dev[~m]=platt(x[m],y[m],w[m],x[~m])
  t=decision(dev)
  p=platt(x,y,w,np.load(f'private/0_{tag}.npy'))
  row=dict(tag=tag,cut=t,**{'cv_'+k:v for k,v in perf(y,dev,w,t).items()},**perf(z,p,q,t))
  scores.append(row)
  h=(p>=t).astype(float)
  r=dict(auc=auc(p),brier=ratio(q*(p-z)**2,q),f1=ratio(2*q*z*h,q*(z+h)))
  assert abs(row['auc']-r['auc'][0])<1e-8
  if group=='Base':ref=r
  else:
   for key in r:tests.append(compare(tag+' - Base / '+key,r[key],ref[key]))
  if group=='Extended':ext=r
  if group in ['Combined','PCA90']:
   for key in r:tests.append(compare(tag+' - Extended / '+key,r[key],ext[key]))
  print(tag,flush=True)
save('models',scores);adjusted('comparisons',tests)
scores=pd.DataFrame(scores)
for alg in ['XGB','LR']:
 old=pd.read_csv('source/temporal.csv').query('tag=="weighted_'+alg+'" and calibration=="platt"').iloc[0]
 row=scores.query('tag=="'+alg+'_Base"').iloc[0]
 for k in ['auc','brier','ap']:assert abs(row[k]-old[k])<1e-7
ref=auc(np.load('private/0_XGB_Combined.npy'))
rows=[]
for name in pd.read_csv('results/dropped_inputs.csv').group:
 rows.append(compare(name,ref,auc(np.load('private/drop_'+name+'.npy'))))
adjusted('ablation',rows)
''')

# %% 39  Project/analysis/features/describe.py
SOURCES['Project/analysis/features/describe.py'] = ("fcc9122553a8ed855c948e1a87c0be6bf9424784e440fbc469810ad565d5d25b", r'''from infer import *
rows=[];diffs=[]
for year,x in [(2020,D),(2023,T)]:
 r=enrich(x)
 band=np.digitize(x.Age,[55,65,75])
 sex=x.Female.to_numpy()
 cell=(band*2+sex).astype(int)
 wt=x.Weight.to_numpy();out=x.Y.to_numpy()
 std=np.bincount(cell,weights=wt)/wt.sum()
 def summarize(group,label,mask):
  mask=np.asarray(mask,dtype=bool)
  v=np.average(out[mask],weights=wt[mask]);ci=np.nan
  if year==2023:
   _,infl=ratio(wt*mask*out,wt*mask)
   ci=1.96*se(infl)
  rows.append(dict(year=year,group=group,level=label,n=mask.sum(),cases=out[mask].sum(),prevalence=v,lo=v-ci,hi=v+ci))
 for i in [0,1,2,3]:
  for j in [0,1,2,3]:summarize('burdens',f'{i}_{j}',(r.Conditions8.clip(upper=3)==i)&(r.Limitations.clip(upper=3)==j))
  for j in [0,1]:summarize('age_sex',f'{i}_{j}',(band==i)&(sex==j))
 for i in [0,1]:
  for j in [0,1]:
   summarize('walking_depression',f'{i}_{j}',(x.Walking==i)&(x.Depression==j))
   summarize('walking_cognition',f'{i}_{j}',(x.Walking==i)&(x.Cognition==j))
 traits={k:x[k] for k in func+ch+added[:-1]+['Inactive']}
 traits.update(dict(DualDistress=r.DualDistress,LowEducation=x.Education.le(3).where(x.Education.notna()),MultipleLimitations=r.Limitations.ge(2).where(r.Limitations.notna()),MultipleConditions=r.Conditions8.ge(2).where(r.Conditions8.notna())))
 for key,data in traits.items():
  values=[]
  for side in [0,1]:
   mask=data.eq(side).fillna(False).to_numpy(bool)
   summarize(key,side,mask)
   ww=wt*mask
   total=np.bincount(cell,weights=ww)
   avg=np.bincount(cell,weights=ww*out)/total
   val=std@avg
   infl=std[cell]*ww*(out-avg[cell])/total[cell]
   values.append((val,infl))
  delta=values[1][0]-values[0][0]
  margin=1.96*se(values[1][1]-values[0][1]) if year==2023 else np.nan
  diffs.append(dict(year=year,feature=key,absent=values[0][0],present=values[1][0],diff=delta,lo=delta-margin,hi=delta+margin))
save('profiles',rows);save('standardized',diffs)
''')

# %% 40  Project/analysis/features/drop.py
SOURCES['Project/analysis/features/drop.py'] = ("9b857a3eada2326af332dff1b4945ce9c3bdfa258844f938ad7468c6de57b593", r'''from shared import *
A,B=impute(D,T)
train=sets(A)['Combined'];test=sets(B)['Combined']
groups={'Limitations':['Limitations','JointBurden'],'Conditions8':['Conditions8','JointBurden'],'Conditions4':['Conditions4','Conditions8','JointBurden'],'JointBurden':['JointBurden'],'WalkInteractions':['Walk_Age','Walk_Female','Walk_Cognition','Walk_Depression'],'DualDistress':['DualDistress'],'Kidney':['Kidney','Conditions8','JointBurden'],'COPD':['COPD','Conditions8','JointBurden'],'Asthma':['Asthma','Conditions8','JointBurden'],'Cardiac':['HeartAttack','Coronary','Conditions8','JointBurden'],'Education':['Education'],'Partnered':['Partnered'],'Walking':['Walking','Walk_Age','Walk_Female','Walk_Cognition','Walk_Depression','Limitations','JointBurden'],'Depression':['Depression','Conditions4','Conditions8','JointBurden','Walk_Depression']}
for name,cols in groups.items():
 U=train.drop(columns=cols).to_numpy(float)
 V=test.drop(columns=cols).to_numpy(float)
 sc=StandardScaler().fit(U)
 m=model(42)
 m.fit(sc.inverse_transform(sc.transform(U)),y,sample_weight=len(y)/(2*np.bincount(y)[y]))
 np.save('private/drop_'+name+'.npy',m.predict_proba(V)[:,1])
 print(name,flush=True)
save('dropped_inputs',[dict(group=k,removed=' '.join(v)) for k,v in groups.items()])
''')

# %% 41  Project/analysis/features/explain.py
SOURCES['Project/analysis/features/explain.py'] = ("6812ea5922192ee3c8c4140aa68b0bce2cd8dec7bb3a38d10c440f77e46b860e", r'''from infer import *
A,B=impute(D,T)
rng=np.random.default_rng(502)
i=rng.choice(len(T),20000,replace=False)
rows=[]
for key in ['Base','Extended','Combined']:
 m=model(42);m.load_model('private/XGB_'+key+'.ubj');m.set_params(n_jobs=3)
 df=sets(B.iloc[i])[key]
 X=df.to_numpy(float)
 basep=m.predict_proba(X)[:,1]
 assert np.allclose(basep,np.load('private/0_XGB_'+key+'.npy')[i])
 dm=xgb.DMatrix(X,nthread=3)
 phi=m.get_booster().predict(dm,pred_contribs=True)
 assert np.allclose(phi.sum(axis=1),m.get_booster().predict(dm,output_margin=True),atol=1e-4)
 shap=np.average(abs(phi[:,:-1]),axis=0,weights=q[i])
 def score(x):return roc_auc_score(z[i],x,sample_weight=q[i])
 baseauc=score(basep)
 perms=[np.random.default_rng(727+j).permutation(len(i)) for j in range(5)]
 for j,col in enumerate(df):
  delta=[]
  for ix in perms:
   xp=X.copy();xp[:,j]=X[ix,j]
   delta.append(baseauc-score(m.predict_proba(xp)[:,1]))
  rows.append(dict(model=key,feature=col,shap=shap[j],auc_drop=np.mean(delta),sd=np.std(delta,ddof=1)))
 print(key,flush=True)
save('importance',rows)
''')

# %% 42  Project/analysis/features/infer.py
SOURCES['Project/analysis/features/infer.py'] = ("5626d07132f66433999251c68e2cc9193feae6636acd2d5451e89eb6126e82ff", r'''from shared import *
design=np.load('private/strata.npz')
iv,n=design['iv'],design['n']
def se(x):
 a=np.bincount(iv,weights=x,minlength=len(n));b=np.bincount(iv,weights=x*x,minlength=len(n))
 return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def ratio(a,b):
 v=a.sum()/b.sum()
 return v,(a-b*v)/b.sum()
def auc(s):
 ids=np.unique(s,return_inverse=True)[1].ravel()
 a=np.bincount(ids,weights=q*z);b=np.bincount(ids,weights=q*(1-z))
 L=(b.cumsum()-.5*b)/b.sum();H=(a.sum()-a.cumsum()+.5*a)/a.sum()
 v=(a*L).sum()/a.sum()
 return v,q*(z*(L[ids]-v)/a.sum()+(1-z)*(H[ids]-v)/b.sum())
def compare(name,first,second):
 diff=first[0]-second[0];sd=se(first[1]-second[1])
 return dict(contrast=name,delta=diff,lo=diff-1.96*sd,hi=diff+1.96*sd,p=2*norm.sf(abs(diff)/sd) if sd else 1)
def adjusted(name,rows):
 x=pd.DataFrame(rows).sort_values('p')
 x['holm']=np.minimum(1,np.maximum.accumulate(x.p.to_numpy()*np.arange(len(x),0,-1)))
 save(name,x)
''')

# %% 43  Project/analysis/features/interaction.py
SOURCES['Project/analysis/features/interaction.py'] = ("8b65fc4f46546c958ffedc748eb1cfe7a00bbac0a827e949d81cd561df231e31", r'''from infer import *
profiles=[];tests=[]
for year,d in [(2020,D),(2023,T)]:
 cell=(np.digitize(d.Age,[55,65,75])*2+d.Female).to_numpy(int)
 wt=d.Weight.to_numpy();out=d.Y.to_numpy()
 std=np.bincount(cell,weights=wt)/wt.sum()
 for col in ['Depression','Cognition','COPD','Kidney','Arthritis','Diabetes']:
  val=0;inf=np.zeros(len(out))
  r=dict(year=year,feature=col)
  for i in [0,1]:
   for j in [0,1]:
    m=((d.Walking==i)&(d[col]==j)).to_numpy()
    u=wt*m;total=np.bincount(cell,weights=u)
    avg=np.bincount(cell,weights=u*out)/total
    rate=std@avg
    sign=1 if i==j else -1
    val+=sign*rate;inf+=sign*std[cell]*u*(out-avg[cell])/total[cell]
    r[f'walking{i}_feature{j}']=rate
  profiles.append(dict(**r,additive_gap=val))
  if year==2023:tests.append(compare(col,(val,inf),(0,0)))
save('joint_prevalence',profiles);adjusted('additive_interactions',tests)
''')

# %% 44  Project/analysis/features/prepare.py
SOURCES['Project/analysis/features/prepare.py'] = ("97c5ba3c74314b74afbfbdbd364aa4e3298712a1597adf8cacc631cebf80ab12", r'''from pathlib import Path
import os,zipfile,numpy as np,pandas as pd
os.chdir(Path(__file__).resolve().parent)
Path('private').mkdir(exist_ok=True)
os.environ['FALLS_OUT']=str(Path('private/audit').resolve())
os.environ.setdefault('FALLS_DATA',str(Path('private/data').resolve()))
Path(os.environ['FALLS_DATA']).mkdir(parents=True,exist_ok=True)
file=Path('source/Falls.py').resolve()
ctx=dict(__file__=str(file),__name__='cohort')
exec(file.read_text().split('# %% 03 | Frozen specifications')[0],ctx)
data=[]
for year,key in [(2020,'dev'),(2023,'tem')]:
 d=ctx[key]
 a=d[ctx['features']+['Weight','Y']].copy()
 pos=[115,116,118,122,125,167,168] if year==2020 else [138,139,141,145,147,186,187]
 names=['HeartAttack','Coronary','Asthma','COPD','Kidney','Marital','Education']
 with zipfile.ZipFile(Path(os.environ['FALLS_DATA'])/f'LLCP{year}ASC.zip') as z,z.open(z.namelist()[0]) as f:
  x=np.fromiter((float(row[j-1:j].strip() or b'nan') for row in f for j in pos),float).reshape(-1,7)
 assert len(x)==len(ctx['raw'][year])
 for j,k in enumerate(names):
  val=pd.Series(x[:,j],index=ctx['raw'][year].index)
  if j<5:
   assert (val.isin([1,2,7,9])|val.isna()).all()
   a[k]=val.map({1:1,2:0})
  elif j==5:
   a['Partnered']=val.map({1:1,6:1,2:0,3:0,4:0,5:0})
  else:a[k]=val.where(val.between(1,6))
 assert a.Y.sum()==(36102 if year==2020 else 40709)
 a.to_pickle(f'private/{year}.pkl')
 for col in a:
  data.append(dict(year=year,feature=col,n=len(a),missing=int(a[col].isna().sum())))
 if year==2023:
  _,iv,n=np.unique(ctx['raw'][year].Stratum.to_numpy(),return_inverse=True,return_counts=True)
  np.savez('private/strata.npz',iv=iv.ravel()[a.index],n=n)
pd.DataFrame(data).to_csv('results/missing.csv',index=False)
''')

# %% 45  Project/analysis/features/report.py
SOURCES['Project/analysis/features/report.py'] = ("14b7dc8b3f63cf0ac13bae078c470f43d27c0f5ca628814dc292f93744f08d46", r'''from pathlib import Path
import os,pandas as pd,numpy as np,json,textwrap
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
os.chdir(Path(__file__).resolve().parent)
Path('figures').mkdir(exist_ok=True)
navy='#12304B';teal='#00776E';gold='#B55322';ink='#213D51';grey='#516C7D';light='#EDF4F6'
def get(s):return pd.read_csv('results/'+s+'.csv')
def f4(v):return f'{v:.4f}'
def pct(v):return f'{v:.1%}'
def prob(v):return '<.001' if v<.001 else f'{v:.3f}'
def txt(x,y,s,size=10,col=ink,b=False,align='left'):
 fig.text(x,y,s,fontsize=size,color=col,weight='bold' if b else 'normal',va='top',ha=align)
def para(y,s,width=95,size=10):
 txt(.07,y,textwrap.fill(s,width),size)
def rect(x,y,w,h,col):fig.add_artist(Rectangle((x,y),w,h,fc=col,ec='none',transform=fig.transFigure,zorder=-2))
def page(i,label,title):
 global fig,slug
 slug=label.lower().replace(' ','-')
 fig=plt.figure(figsize=(8.27,11.69))
 rect(0,.972,1,.028,navy)
 txt(.07,.946,'BRFSS    /    RECURRENT FALLS      +      FEATURE STUDY',9,teal,True)
 txt(.93,.946,label.upper(),9,grey,True,'right')
 txt(.069,.903,title,20,navy,True)
 rect(.07,.065,.86,.001,'#C4D7DC')
 txt(.07,.048,'HEALTHCARE DATA ANALYTICS     /     2020 DEVELOPMENT     •     2023 EVALUATION',7.2,grey,True)
 txt(.93,.048,f'{i:02}   /   06',8,teal,True,'right')
def end():
 pdf.savefig(fig)
 fig.savefig("figures/"+slug+".pdf")
 fig.savefig('figures/'+slug+'.svg')
 plt.close(fig)
def table(y,headers,rows,widths,step=.035,size=9):
 for i,row in enumerate([headers]+rows):
  yy=y-step*i
  rect(.07,yy-step,.86,step,navy if i==0 else light if i%2 else '#FAFCFD')
  x=.07
  for j,(s,wid) in enumerate(zip(row,widths)):
   txt(x+.009 if j==0 else x+wid-.009,yy-step*.28,str(s),size,'white' if not i else ink,not i or not j,'left' if j==0 else 'right')
   x+=wid
def head(y,s):txt(.07,y,s,12,teal,True)
def axstyle(ax):
 ax.tick_params(length=0,labelsize=8,labelcolor=grey,pad=5)
 for sp in ax.spines.values():sp.set_color('#C7D5D9')
 ax.grid(axis='x',color=light);ax.set_axisbelow(True)
from matplotlib.colors import LinearSegmentedColormap
cmap=LinearSegmentedColormap.from_list('sea',['#f4f8f6','#acdfd2','#277d84','#103550'])
def heat(ax,a,xs,ys,cap=.55):
 ax.imshow(a,aspect='auto',cmap=cmap,vmin=0,vmax=cap)
 for (i,j),v in np.ndenumerate(a):ax.text(j,i,pct(v),ha='center',va='center',color='white' if v>.55*cap else navy,fontsize=10,weight='bold')
 ax.set_xticks(range(len(xs)),xs);ax.set_yticks(range(len(ys)),ys);ax.tick_params(length=0,pad=6,labelsize=8)
 for sp in ax.spines.values():sp.set_visible(False)
prof=get('profiles');joint=get('joint_prevalence');inter=get('additive_interactions')
pdf=PdfPages('Falls-Features.pdf')
page(1,'Joint patterns','When walking difficulty and depression overlap')
para(.847,'Among adults aged 45 years and older, the co-occurrence of serious walking difficulty and a history of diagnosed depression identified a group with much higher reported recurrence in two survey years. Each cell shows the age- and sex-standardized prevalence of two or more falls in the past year.',97)
for i,yr in enumerate([2020,2023]):
 ax=fig.add_axes([.145+.456*i,.554,.312,.15])
 a=joint.query("year==@yr and feature=='Depression'").iloc[0,2:6].astype(float).to_numpy().reshape(2,2)
 heat(ax,a,['No depression','Depression'],['No difficulty','Difficulty'])
 ax.set_title(str(yr)+'   /   Walking difficulty',fontsize=10,pad=10,color=navy,weight='bold')
head(.485,'How much higher than an additive pattern?')
para(.448,'In 2023, the reference prevalence was 6.2%. Adding the separate excesses for walking difficulty and depression gives 37.3%. The observed joint prevalence was 48.6%, a difference of 11.2 percentage points. The corresponding gap in 2020 was 9.3 points.')
table(.352,['Walking paired with','2023 gap','95% interval','Holm p'],[[r.contrast,f'{100*r.delta:+.1f} pp',f'{r.lo*100:.1f} to {r.hi*100:.1f} pp',prob(r.holm)] for r in inter.itertuples()],[.295,.165,.25,.15],.029,8.4)
para(.122,'Six exploratory contrasts. The depression item asks about a diagnosis, not medication use. Cross-sectional differences cannot establish the timing or causes of falls.',102,9)
end()
page(2,'Heatmaps','How common was recurrent falling?')
para(.845,'The first heatmap counts eight reported condition domains and six activity or sensory difficulties. It uses complete responses to the component questions. Each cell is survey weighted, without age or sex standardization.')
def matrix(group,shape):
 x=prof.query('year==2023 and group==@group').sort_values('level')
 return x.prevalence.to_numpy().reshape(shape)
ax=fig.add_axes([.177,.519,.70,.224])
heat(ax,matrix('burdens',(4,4)),['None','One','Two','Three or more'],['None','One','Two','Three or more'])
ax.set_ylabel('Condition domains',fontsize=9);ax.set_xlabel('Reported difficulties',fontsize=9)
head(.44,'Age and recorded sex   /   2023')
ax=fig.add_axes([.164,.24,.38,.145]);heat(ax,matrix('age_sex',(4,2)),['Male','Female'],['45–54','55–64','65–74','75+'],.18)
txt(.596,.385,'Different color scales',10,teal,True)
txt(.596,.346,'The upper panel spans 0–55%.\nThe lower panel spans 0–18%.\nCompare the printed percentages\nacross panels. Age alone misses\nthe wide variation seen above.',9.3)
para(.159,'In the upper panel, the bottom-right cell includes 9,373 respondents and the top-left cell includes 78,837. Their weighted prevalence estimates are 53.2% and 4.0%. The cells combine different populations. They are descriptive comparisons.',99,9.3)
end()
page(3,'Principal components','What does PCA capture?')
pca=get('pca').query('fold==0')
n=int(pca.keep.sum())
para(.85,f'Weighted principal component analysis used the 24 measured inputs after imputation and standardization in the 2020 training data. PC1 explains {pct(pca.variance.iloc[0])} of the variance. Keeping {n} of 24 components retains {pct(pca.cumulative.iloc[n-1])}. No fall labels enter the decomposition.')
ax=fig.add_axes([.14,.57,.76,.19]);axstyle(ax)
ax.plot(pca.component,100*pca.cumulative,'o-',color=teal,ms=4)
ax.axhline(90,color=gold,ls='--');ax.axvline(n,color=grey,ls=':')
ax.set(ylim=(0,105),xlim=(1,24),ylabel='Cumulative variance (%)',xlabel='Number of components',xticks=[1,5,10,15,20,24])
head(.49,'Loadings   /   leading components')
mat=pd.read_csv('results/loadings.csv',index_col=0)
ax=fig.add_axes([.19,.125,.31,.315])
im=ax.imshow(mat.iloc[:,:5],aspect='auto',cmap='RdBu_r',vmin=-.8,vmax=.8)
ax.set_xticks(range(5),mat.columns[:5]);ax.set_yticks(range(len(mat)),mat.index);ax.tick_params(labelsize=6.8,length=0)
fig.colorbar(im,cax=fig.add_axes([.53,.125,.012,.315])).ax.tick_params(labelsize=7)
txt(.615,.43,'Reading the map',10,teal,True)
txt(.615,.39,'Red indicates positive loadings.\nBlue indicates negative loadings.\nThe sign of an entire component\ncan be reversed without changing\nits information.',9)
txt(.615,.285,'PC1 mainly reflects health and\nfunction. General health, walking\ndifficulty and days of poor physical\nhealth have the largest absolute\nloadings.',9)
txt(.615,.179,'A large loading describes shared\nvariation. It does not establish\nimportance for recurrent falls.',9,navy,True)
end()
page(4,'Feature importance','Which features did XGBoost use?')
para(.846,'The two rankings answer different questions. TreeSHAP measures the average size of each contribution to the model score. Permutation measures the loss of ranking accuracy when one input is shuffled. Both use the same 20,000 randomly sampled 2023 responses with survey weights.')
imp=get('importance').query("model=='Combined'")
for i,(key,title) in enumerate([('shap','Mean absolute SHAP'),('auc_drop','AUROC loss on shuffling')]):
 ax=fig.add_axes([.197+.443*i,.50,.27,.23]);axstyle(ax)
 x=imp.nlargest(9,key).iloc[::-1]
 ax.barh(np.arange(9),x[key],color=[teal if c in ['Limitations','JointBurden','Conditions4','Conditions8'] else navy for c in x.feature],height=.64)
 ax.set_yticks(range(9),x.feature,fontsize=7.8);ax.set_title(title,fontsize=9,pad=10,fontweight='bold',color=navy)
head(.444,'What happens when we retrain without the feature?')
para(.41,'The product of condition and difficulty counts ranked first by SHAP. Removing only that product yielded no clear loss after multiplicity correction. A feature can shape a fitted model even when other inputs can replace it.')
ab=get('ablation').set_index('contrast')
table(.321,['Removed group','AUROC decrease','95% interval','Holm p'],[[s,f'{r.delta:.5f}',f'{r.lo:.5f} to {r.hi:.5f}',prob(r.holm)] for s,r in ab.loc[['Walking','Depression','Limitations','Asthma','JointBurden']].iterrows()],[.225,.193,.293,.149],.03,8)
para(.122,'Group removal also excludes features built from that input. The Limitations row removes the difficulty count and its product. These 14 refits were evaluated on the full 2023 wave.',103,8.8)
end()
page(5,'Model comparisons','Do the extra features improve identification?')
para(.843,'The reference includes 17 original inputs. Extended adds seven measured variables. Derived adds seven constructed variables to the reference. Combined uses all 24 measured inputs and nine constructed variables. PCA90 compresses the 24 measured inputs.')
m=get('models')
table(.756,['Model','AUROC','AP','Brier','F1','Recall','Precision'],[[r.tag]+[f4(getattr(r,k)) for k in ['auc','ap','brier','f1','recall','precision']] for r in m.itertuples()],[.197,.113,.10,.115,.1,.112,.123],.031,8.1)
head(.375,'Small gains in ranking and probability accuracy')
para(.336,'Compared with Base, Combined XGBoost increased AUROC by 0.00157 (95% CI 0.00068 to 0.00246, Holm p = 0.0146). Brier loss fell by 0.00026 (adjusted p = 0.0066). The F1 gain of 0.0050 did not survive correction (p = 0.0985). Sensitivity fell from 56.7% to 54.2% at the respective development cutoffs.')
head(.224,'Keep PCA for exploration')
para(.185,'PCA90 reduced XGBoost AUROC by 0.00504 relative to Extended (adjusted p < 0.001). High variance retention did not guarantee strong identification. Keep the original model as a reproducible reference and the expanded analysis as an exploratory extension.')
end()
page(6,'Feature design','A candidate feature worth reporting')
head(.85,'Count of functional and sensory difficulties   /   0 to 6')
para(.807,'Count positive responses for hearing, vision, cognition, walking or climbing stairs, dressing or bathing, and doing errands alone. Give each domain one point. This summary is an exploratory input. It has no validated clinical cutoff.')
table(.712,['Single addition','AUROC change','Holm p'],[[r.contrast,f'{r.delta:+.6f}',prob(r.holm)] for r in get('single_additions').itertuples()],[.414,.26,.186],.035)
para(.501,'The difficulty count added a small amount of information beyond 24 measured inputs. The evidence was weaker when adding it to the 17 original inputs. The depression and walking combination was informative descriptively, but the explicit interaction added little to the base tree model.')
head(.39,'Study boundaries')
para(.35,'Development used 260,037 responses in 2020. Five-fold training produced out-of-fold scores for Platt calibration and F1 cutoffs. The later wave had 288,978 responses. This feature study followed prior inspection of both waves, so all findings require replication on fresh data.')
para(.254,'Age and sex standardization uses eight strata with common within-year survey weights. It does not remove all confounding. Temporal comparisons use paired, stratified linearization with respondents as approximate sampling units. See METHODS.md for the design and four families of Holm corrections.')
para(.157,'The outcome is past-year recurrence, not a future fall. No common direct measure of psychiatric medication use was identified in the two release codebooks. Do not infer exposure from depression or poor mental health days.',100,9.2)
end()
pdf.close()
fig,ax=plt.subplots(figsize=(10,9))
mat=pd.read_csv('results/correlations.csv',index_col=0)
im=ax.imshow(mat,cmap='RdBu_r',vmin=-1,vmax=1)
ax.set_xticks(range(24),mat.columns,rotation=60,ha='right',fontsize=8)
ax.set_yticks(range(24),mat.index,fontsize=8)
ax.set_title('BRFSS 2020    /    Weighted input correlations',color=navy,fontsize=15,pad=20)
fig.colorbar(im,ax=ax,shrink=.8,label='Weighted Pearson correlation')
for e in ['pdf','svg']:fig.savefig('figures/correlations.'+e,bbox_inches='tight')
''')

# %% 46  Project/analysis/features/sensitivity.py
SOURCES['Project/analysis/features/sensitivity.py'] = ("0bd115dade776248e18011829d04ea023b114280f18cde8db366366ae2bc4de3", r'''from infer import *
A,B=impute(D,T)
X=sets(A)['Combined'];V=sets(B)['Combined']
rows=[]
for name,orig,cols in [('Count alone','Base',base+['Limitations']),('Count with measured additions','Extended',fields+['Limitations']),('Product without other summaries','Extended',fields+['JointBurden']),('Walking-depression only','Base',base+['Walk_Depression'])]:
 U=X[cols].to_numpy(float)
 sc=StandardScaler().fit(U)
 m=model(42)
 m.fit(sc.inverse_transform(sc.transform(U)),y,sample_weight=len(y)/(2*np.bincount(y)[y]))
 p=m.predict_proba(V[cols].to_numpy(float))[:,1]
 rows.append(compare(name,auc(p),auc(np.load('private/0_XGB_'+orig+'.npy'))))
 print(name,flush=True)
adjusted('single_additions',rows)
''')

# %% 47  Project/analysis/features/shared.py
SOURCES['Project/analysis/features/shared.py'] = ("4c9c7411ccf33765349631b0a73384a5fc78270a85832cc7e84acc5d6e602f40", r'''import os
for k in ['MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
import numpy as np,pandas as pd,xgboost as xgb
from scipy.special import expit,logit
from scipy.stats import norm
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score
D,T=[pd.read_pickle(f'private/{i}.pkl') for i in [2020,2023]]
base=list(D.columns[:17]); added=list(D.columns[19:]); fields=base+added
func=['Hearing','Vision','Cognition','Walking','Dressing','Errands']
ch=['Stroke','Arthritis','Diabetes','Depression']
def enrich(x,full=True):
 r=pd.DataFrame(index=x.index)
 r['Limitations']=x[func].sum(axis=1,skipna=False)
 r['Conditions4']=x[ch].sum(axis=1,skipna=False)
 for c in ['Cognition','Depression','Female']:
  r['Walk_'+c]=x.Walking*x[c]
 r['Walk_Age']=x.Walking*(x.Age-45)/10
 r['DualDistress']=(x.Physical>=14).astype(float)*(x.Mental>=14)
 r.loc[x.Physical.isna()|x.Mental.isna(),'DualDistress']=np.nan
 if full:
  r['Conditions8']=r.Conditions4+x[['Asthma','COPD','Kidney']].sum(axis=1,skipna=False)+x[['HeartAttack','Coronary']].max(axis=1,skipna=False)
  r['JointBurden']=r.Conditions8*r.Limitations
 return r
def impute(tr,te):
 med=tr[fields].median()
 for c in fields:
  if c not in ['Age','BMI','Physical','Mental'] and med[c] not in tr[c].dropna().unique():med[c]=tr[c].mode()[0]
 return tr[fields].fillna(med),te[fields].fillna(med)
def sets(x):
 return dict(Base=x[base],Derived=pd.concat([x[base],enrich(x,False)],axis=1),Extended=x[fields],Combined=pd.concat([x[fields],enrich(x)],axis=1))
def save(n,x):pd.DataFrame(x).to_csv('results/'+n+'.csv',index=False)
def model(seed):
 return xgb.XGBClassifier(n_estimators=160,max_depth=4,learning_rate=.05,min_child_weight=20,subsample=.9,colsample_bytree=.9,random_state=seed,n_jobs=3,tree_method='hist')
y=D.Y.to_numpy(int); z=T.Y.to_numpy(int)
w=D.Weight.to_numpy()/D.Weight.mean();q=T.Weight.to_numpy()/T.Weight.mean()
''')

# %% 48  Project/analysis/features/source/Falls.py
SOURCES['Project/analysis/features/source/Falls.py'] = ("e31257231c41e61a53d555b5b091a0871559bda70dd41f53576070ea602ea554", r'''# Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data
# %% 01 | Sources and version checks
from pathlib import Path
import hashlib, zipfile, json, urllib.request
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    roc_curve,
    precision_recall_curve,
)
from sklearn.model_selection import train_test_split
from scipy.special import expit
from scipy.stats import binomtest
import xgboost as xgb

import os, shutil, tempfile
print("Starting the fall history analysis. Large survey files can take a few minutes.",flush=True)

# Run from any directory as a script, or from the project root / notebooks in Jupyter.
here = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
root = next((x for x in [here, *here.parents] if (x/'data'/'raw').is_dir()), here)
data_dir = Path(os.environ.get('FALLS_DATA', root/'data'/'raw'))
out = Path(os.environ.get('FALLS_OUT',root/'outputs'))
out.mkdir(exist_ok=True, parents=True)

def digest(path):
    with path.open('rb') as fh:
        return hashlib.file_digest(fh, 'sha256').hexdigest()

def fetch(f, url, h):
    p = data_dir/f
    if p.exists():
        if digest(p) != h:
            raise ValueError('Source changed. Check codebook and hash for '+str(p))
        return p
    parts = sorted(data_dir.glob(f+'.part*'))
    target = data_dir if os.access(data_dir,os.W_OK) else out/'cache'
    target.mkdir(exist_ok=True,parents=True)
    p = target/f
    if p.exists() and digest(p)==h:
        return p
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        stage=Path(tmp)/f
        if parts:
            with stage.open('wb') as dest:
                for part in parts:
                    with part.open('rb') as src:
                        shutil.copyfileobj(src,dest)
        else:
            urllib.request.urlretrieve(url,stage)
        if digest(stage)!=h:
            raise ValueError('Incomplete parts or unexpected upstream version for '+f)
        stage.replace(p)
    return p


def save(name, rows, cols=None):
    a = pd.DataFrame(rows, columns=cols.split() if cols else None)
    a.to_csv(out / (name + ".csv"), index=False)
    print(a.round(5).head(16).to_string(index=False))
    return a


hashes = {
    2020: "da383cf09366baba214f56cc3172f972c5afe0432d440e8a419d3f90b053214f",
    2023: "2de39782455d2c365cbfcb5e69a7935685fb1399b08ff1c2d99068a0358bfa46",
}
fields = "State Stratum Weight Age Sex BMI Falls Injury General Physical Mental Exercise Stroke Depression Arthritis Diabetes Hearing Vision Cognition Walking Dressing Errands".split()
codes = " _STATE _STSTR _LLCPWT _AGE80 SEXVAR _BMI5 FALL12MN FALLINJ4/5 GENHLTH PHYSHLTH MENTHLTH EXERANY2 CVDSTRK3 ADDEPEV3 HAVARTH4 DIABETE4 DEAF BLIND DECIDE DIFFWALK DIFFDRES DIFFALON".split()
pos = {
    2020: [
        1,
        1410,
        1751,
        1983,
        91,
        1997,
        226,
        228,
        101,
        102,
        104,
        112,
        117,
        124,
        123,
        126,
        196,
        197,
        198,
        199,
        200,
        201,
    ],
    2023: [
        1,
        1410,
        1749,
        2068,
        88,
        2082,
        221,
        223,
        101,
        102,
        104,
        113,
        140,
        146,
        148,
        149,
        215,
        216,
        217,
        218,
        219,
        220,
    ],
}
width = [2, 6, 10, 2, 1, 4, 2, 2, 1, 2, 2] + [1] * 11
save(
    "dictionary",
    list(zip(fields, codes, pos[2020], pos[2023], width)),
    "Name Field Start2020 Start2023 Width",
)


def read(y):
    name = f"LLCP{y}ASC.zip"
    path = fetch(
        name, f"https://www.cdc.gov/brfss/annual_data/{y}/files/" + name, hashes[y]
    )
    sl = [slice(i - 1, i - 1 + j) for i, j in zip(pos[y], width)]
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        vals = np.fromiter(
            (float(r[s].strip() or b"nan") for r in f for s in sl), float
        )
    a = pd.DataFrame(vals.reshape(-1, len(fields)), columns=fields)
    assert len(a) == {2020: 401958, 2023: 433323}[y]
    assert (
        a.Sex.isin([1, 2]).all()
        and a.Age.between(18, 80).all()
        and a.Weight.gt(0).all()
    )
    return a


print("Reading BRFSS 2020 and 2023 ...",flush=True)
raw = {yr: read(yr) for yr in hashes}
# %% 02 | Recode the outcome and inspect the cohort
flows = []
miss = []
distrib = []
inj = []
stats = []
cells = []
profiles = []
features = [
    "Age",
    "Female",
    "BMI",
    "General",
    "Physical",
    "Mental",
    "Inactive",
    "Stroke",
    "Depression",
    "Arthritis",
    "Diabetes",
    "Hearing",
    "Vision",
    "Cognition",
    "Walking",
    "Dressing",
    "Errands",
]


def clean(a, yr):
    r = a.Falls
    assert (r.between(1, 76) | r.isin([77, 88, 99]) | r.isna()).all()
    valid = r.between(1, 76) | (r == 88)
    assert valid.sum() == {2020: 260678, 2023: 289487}[yr]
    keep = valid & (a.Age >= 45)
    d = a.loc[keep].copy()
    d["Falls"] = d.Falls.replace(88, 0)
    d["Y"] = (d.Falls >= 2).astype(int)
    d["Female"] = d.Sex - 1
    d["BMI"] = d.BMI / 100
    d["General"] = d.General.where(d.General.between(1, 5))
    for c in ["Physical", "Mental"]:
        d[c] = d[c].replace(88, 0).where(d[c].between(1, 30) | d[c].eq(88))
    d["Inactive"] = d.Exercise.map({1: 0, 2: 1})
    d["Diabetes"] = d.Diabetes.map({1: 1, 2: 0, 3: 0, 4: 0})
    for c in features[7:]:
        if c != "Diabetes":
            d[c] = d[c].map({1: 1, 2: 0})
    d["Inj"] = d.Injury.replace(88, 0).where(d.Injury.between(1, 76) | d.Injury.eq(88))
    bad = (d.Inj > d.Falls) & (d.Falls > 0)
    d.loc[bad, "Inj"] = np.nan
    flows.append(
        [
            yr,
            len(a),
            r.isna().sum(),
            sum(r == 77),
            sum(r == 99),
            sum(valid & ~keep),
            len(d),
            sum(d.Y),
            sum(bad),
        ]
    )
    for c in features:
        miss.append([yr, c, d[c].isna().sum(), d[c].isna().mean()])
    for n in range(6):
        g = d.Falls.clip(upper=5) == n
        distrib.append([yr, n, g.sum(), np.average(g, weights=d.Weight)])
    for k in [1, 2]:
        g = d.loc[(d.Falls.clip(upper=2) == k) & d.Inj.notna()]
        inj.append(
            [yr, k, len(g), sum(g.Inj > 0), np.average(g.Inj > 0, weights=g.Weight)]
        )
    for label, mask in [
        ("All", d.Age >= 45),
        ("Female", d.Female == 1),
        ("Male", d.Female == 0),
        ("45-54", d.Age < 55),
        ("55-64", d.Age.between(55, 64)),
        ("65-74", d.Age.between(65, 74)),
        ("75+", d.Age >= 75),
    ]:
        g = d[mask]
        stats.append(
            [
                yr,
                label,
                len(g),
                g.Y.sum(),
                g.Y.mean(),
                np.average(g.Y, weights=g.Weight),
            ]
        )
    for k in range(4):
        for j in range(1, 6):
            g = d[(np.digitize(d.Age, [55, 65, 75]) == k) & (d.General == j)]
            cells.append([yr, k, j, len(g), np.average(g.Y, weights=g.Weight)])
    for col in features[6:]:
        for level in [0, 1]:
            g = d[d[col] == level]
            profiles.append([yr, col, level, len(g), np.average(g.Y, weights=g.Weight)])
    return d


dev, tem = [clean(raw[y], y) for y in hashes]
flow = save(
    "flow",
    flows,
    "Year Total Blank Unknown Refused Under45 Eligible Events InjuryConflicts",
)
missing = save("missing", miss, "Year Feature Count Fraction")
freq = save("counts", distrib, "Year Falls N Share")
injury = save("injury", inj, "Year Group Known Injured Proportion")
summary = save("groups", stats, "Year Group N Events Raw Weighted")
heat = save("heat", cells, "Year AgeBand Health N Rate")
profile = save("profiles", profiles, "Year Feature Level N Rate")


# %% 03 | Frozen specifications and internal holdout
def weights(d):
    return d.Weight.to_numpy() / d.Weight.mean()


def fit(d):
    med = d[features].median()
    X = d[features].fillna(med).values
    y = d.Y.values
    w = weights(d)
    sc = StandardScaler().fit(X, sample_weight=w)
    Z = sc.transform(X)
    models = [
        LogisticRegression(C=1.0, max_iter=1000, tol=1e-8).fit(
            Z[:, :k], y, sample_weight=w
        )
        for k in [2, 3, len(features)]
    ]
    tree = xgb.XGBClassifier(
        n_estimators=160,
        max_depth=4,
        learning_rate=0.05,
        min_child_weight=20,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=42,
        n_jobs=3,
        tree_method="hist",
        objective="binary:logistic",
    )
    tree.fit(X, y, sample_weight=w)
    return med, sc, models, tree


def predict(pack, d):
    med, sc, models, tree = pack
    X = d[features].fillna(med).values
    Z = sc.transform(X)
    return [
        lr.predict_proba(Z[:, :k])[:, 1] for lr, k in zip(models, [2, 3, len(features)])
    ] + [tree.predict_proba(X)[:, 1].astype(float)]


train, test = train_test_split(dev, test_size=0.2, stratify=dev.Y, random_state=42)
assert not set(train.index) & set(test.index)
print("Train / test / cases", len(train), len(test), train.Y.sum(), test.Y.sum())
inside = predict(fit(train), test)
# %% 04 | Full refit, out-of-year scores and diagnostics
pack = fit(dev)
future = predict(pack, tem)
med, sc, models, tree = pack
pd.DataFrame(
    {"feature": features, "median": med.values, "mean": sc.mean_, "scale": sc.scale_}
).to_csv(out / "transform.csv", index=False)
names = ["Age + sex", "Shared BMI", "Full logistic", "XGBoost"]
params = {}
for name, m in zip(names, models):
    k = m.coef_.size
    beta = m.coef_[0] / sc.scale_[:k]
    params[name] = dict(
        zip(
            ["intercept"] + features[:k],
            [m.intercept_[0] - sc.mean_[:k] @ beta] + list(beta),
        )
    )
(out / "coefficients.json").write_text(json.dumps(params, indent=2))
tree.save_model(out / "model.json")
metrics = []
cal = []
sub = []
thresholds = []


def calc(y, p, w):
    return [
        np.average(y, weights=w),
        np.average(p, weights=w),
        roc_auc_score(y, p, sample_weight=w),
        average_precision_score(y, p, sample_weight=w),
        np.average((y - p) ** 2, weights=w),
    ]


for cohort, d, pr in [("Internal", test, inside), ("Temporal", tem, future)]:
    y = d.Y.values
    w = weights(d)
    for name, p in zip(names, pr):
        metrics.append([cohort, name, len(y), sum(y), *calc(y, p, w)])
        for k, ind in enumerate(np.array_split(np.argsort(p), 10)):
            cal.append(
                [
                    cohort,
                    name,
                    k + 1,
                    len(ind),
                    np.average(p[ind], weights=w[ind]),
                    np.average(y[ind], weights=w[ind]),
                ]
            )
    for cut in [0.1, 0.2, 0.3, 0.5]:
        a = pr[-1] >= cut
        tn, fp, fn, tp = [
            w[(y == i) & (a == j)].sum() for i, j in [(0, 0), (0, 1), (1, 0), (1, 1)]
        ]
        thresholds.append(
            [
                cohort,
                cut,
                a.sum(),
                np.average(a, weights=w),
                tp / (tp + fn),
                tn / (tn + fp),
                tp / (tp + fp),
                1000 * fp / w.sum(),
                1000 * fn / w.sum(),
            ]
        )
    for label, ix in [
        ("Female", d.Female == 1),
        ("Male", d.Female == 0),
        ("45-64", d.Age < 65),
        ("65+", d.Age >= 65),
        ("Complete", d[features].notna().all(axis=1)),
        ("Shared areas", d.State.isin(set(dev.State) & set(tem.State))),
    ]:
        sub.append(
            [cohort, label, ix.sum(), y[ix].sum(), *calc(y[ix], pr[-1][ix], w[ix])]
        )
    sub.append(
        [cohort, "Unweighted", len(y), sum(y), *calc(y, pr[-1], np.ones(len(y)))]
    )
met = save("metrics", metrics, "Cohort Model N Events Rate Mean AUC AP Brier")
calib = save("calibration", cal, "Cohort Model Bin N Score Observed")
subs = save("sensitivity", sub, "Cohort Group N Events Rate Mean AUC AP Brier")
thr = save(
    "thresholds", thresholds, "Cohort Cut Count Flag Sens Spec PPV FP1000 FN1000"
)


# %% 05 | Design-based uncertainty in the 2023 sample
# Each state + sequence is a respondent PSU. Retain zeros outside domain.
def auc_if(t, p, w):
    v = np.unique(p, return_inverse=True)[1]
    yes = np.bincount(v, weights=t * w)
    no = np.bincount(v, weights=(1 - t) * w)
    l = (no.cumsum() - 0.5 * no) / no.sum()
    r = (yes.sum() - yes.cumsum() + 0.5 * yes) / yes.sum()
    a = np.dot(yes, l) / yes.sum()
    assert np.isclose(a, roc_auc_score(t, p, sample_weight=w))
    return a, w * (t * (l[v] - a) / yes.sum() + (1 - t) * (r[v] - a) / no.sum())


def design(c):
    yr = 2023
    a = raw[yr]
    v = np.zeros(len(a))
    v[tem.index] = c
    _, iv, n = np.unique(a.Stratum, return_inverse=True, return_counts=True)
    z = np.bincount(iv, weights=v)
    q = np.bincount(iv, weights=v * v)
    return np.sqrt(np.sum((q - z**2 / n) * n / np.maximum(n - 1, 1)) + q[n == 1].sum())


t = tem.Y.values
w = weights(tem)
ci = []


def add(k, a, z):
    se = design(z)
    ci.append([k, a, se, a - 1.96 * se, a + 1.96 * se])


A = []
for name, p in zip(names, future):
    A.append(auc_if(t, p, w))
    add(name, *A[-1])
add("AUC tree minus logistic", A[-1][0] - A[-2][0], A[-1][1] - A[-2][1])
for lab, v in [
    ("Recurrence", t),
    ("Brier tree minus logistic", (t - future[-1]) ** 2 - (t - future[-2]) ** 2),
    ("Tree score minus observed", future[-1] - t),
]:
    a = np.average(v, weights=w)
    add(lab, a, w * (v - a) / w.sum())
unc = save("intervals", ci, "Metric Estimate SE Lower Upper")
# %% 06 | Reduced-model evaluation in Brazil and secondary balance analysis
hb = fetch(
    "BDSinfo.xlsx",
    "https://physionet.org/files/hbedb/1.0.0/BDSinfo.xlsx",
    "50054c31c9a1ff349bf1ec17fc48f9703d89c135f4a12b5d4ff39d1222b2152c",
)
h = pd.read_excel(hb)
assert (
    h.groupby("Subject")[["Age", "Gender", "BMI", "Best_T", "Falls12m"]]
    .nunique(dropna=False)
    .max()
    .max()
    == 1
)
h = h.drop_duplicates("Subject")
h = h[h.Age >= 45].copy()
assert h[["Age", "Gender", "BMI", "Best_T", "Falls12m"]].notna().all().all()
H = np.column_stack([np.minimum(80, np.floor(h.Age)), h.Gender == "F", h.BMI])
hy = (h.Falls12m >= 2).to_numpy(int)
brazil = []
for j in [0, 1]:
    k = j + 2
    p = models[j].predict_proba(((H - sc.mean_[:3]) / sc.scale_[:3])[:, :k])[:, 1]
    for l, mask in [("45+", h.Age >= 45), ("45-79", h.Age < 80)]:
        brazil.append(
            [
                names[j],
                l,
                sum(mask),
                hy[mask].sum(),
                *calc(hy[mask], p[mask], np.ones(sum(mask))),
            ]
        )
br = save("brazil", brazil, "Model Ages N Events Rate Mean AUC AP Brier")
hbrows = []
for i in [0, 1]:
    g = h.Best_T[hy == i]
    hbrows.append([i, len(g), *g.quantile([0.25, 0.5, 0.75])])
hbsummary = save("balance", hbrows, "Recurrent N Q1 Median Q3")
print(binomtest(int(hy.sum()), len(hy)).proportion_ci())
# %% 07 | Exact TreeSHAP on fixed sample from the later survey
sample = tem.sample(n=5000, random_state=352)
matrix = xgb.DMatrix(sample[features].fillna(med).values)
booster = tree.get_booster()
phi = booster.predict(matrix, pred_contribs=True)
diff = np.abs(phi.sum(1) - booster.predict(matrix, output_margin=True)).max()
assert diff < 1e-4
print("Largest SHAP residual", diff)
importance = save(
    "shap",
    [
        [c, np.average(abs(phi[:, j]), weights=sample.Weight)]
        for j, c in enumerate(features)
    ],
    "Feature MeanAbs",
).sort_values("MeanAbs", ascending=False)
print(importance.head(8))
# %% 08 | Plot inputs and exports
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

navy, teal, orange, blue = "#163654", "#00746B", "#B64920", "#497DB0"
cm = LinearSegmentedColormap.from_list(
    "pool", ["#f0f7fa", "#9ed8ce", "#167b79", "#133854"]
)
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#b0c4cc",
        "text.color": navy,
        "axes.labelcolor": navy,
        "axes.titleweight": "bold",
        "svg.fonttype": "none",
        "legend.frameon": False,
    }
)


def pair(height=3.35):
    return plt.subplots(1, 2, figsize=(10, height), layout="constrained")[1]


def finish(n):
    for ext in ["svg", "png", "pdf"]:
        plt.savefig(out / f"F{n:02}.{ext}", dpi=220, bbox_inches="tight")
    plt.close()


def compare(ax, labels, arr, title, unit):
    for j, c in enumerate([navy, teal]):
        ax.bar(
            np.arange(len(labels)) + (2 * j - 1) * 0.185,
            arr[j],
            0.37,
            color=c,
            label=["2020", "2023"][j],
        )
    ax.set(xticks=np.arange(len(labels)), xticklabels=labels, title=title, ylabel=unit)
    ax.legend()


# %% 09 | Raw response codes, exclusions and missingness
a, b = pair()
compare(
    a,
    ["None", "1–76", "Blank", "77 / 99"],
    [
        [
            sum(x.Falls == 88) / 1000,
            sum(x.Falls.between(1, 76)) / 1000,
            x.Falls.isna().sum() / 1000,
            x.Falls.isin([77, 99]).sum() / 1000,
        ]
        for x in raw.values()
    ],
    "A   Raw fall responses",
    "Records (thousands)",
)
compare(
    b,
    ["Raw", "Valid count", "Age 45+", "Recurrent"],
    [
        [
            v.Total / 1000,
            (v.Eligible + v.Under45) / 1000,
            v.Eligible / 1000,
            v.Events / 1000,
        ]
        for v in flow.itertuples()
    ],
    "B   Sequential restrictions",
    "Records (thousands)",
)
b.legend(loc="upper right", fontsize=8)
a.legend(loc="upper right", fontsize=8)
finish(1)
a, b = pair()
order = missing.groupby("Feature").Fraction.mean().nlargest(7).index[::-1]
for i, c in enumerate([navy, teal]):
    g = missing[missing.Year == [2020, 2023][i]].set_index("Feature").loc[order]
    a.barh(
        np.arange(7) + 0.17 * (2 * i - 1),
        100 * g.Fraction,
        0.34,
        color=c,
        label=str([2020, 2023][i]),
    )
a.set(
    yticks=range(7),
    yticklabels=order,
    title="A   Missing before imputation",
    xlabel="Eligible respondents (%)",
)
a.legend(loc="lower right")
for i, (d, col) in enumerate([(dev, navy), (tem, teal)]):
    vals = [
        d[features].isna().any(axis=1).mean(),
        d[features].fillna(med).isna().any(axis=1).mean(),
    ]
    assert vals[1] == 0
    b.plot([0, 1], np.array(vals) * 100, "o-", color=col, label=str([2020, 2023][i]))
    b.text(0.03, vals[0] * 100 + 0.65 + 1.25*i, f"{[2020,2023][i]}   {vals[0]*100:.2f}%", color=col)
b.set(
    xticks=[0, 1],
    xticklabels=["Before", "After"],
    ylabel="Rows with missing inputs (%)",
    title="B   Training medians applied",
    ylim=(-0.6, 17),
)
b.legend()
finish(2)
# %% 10 | Weighted recurrence, injury and functional profiles
a, b = pair()
compare(
    a,
    ["0", "1", "2", "3", "4", "5+"],
    freq.Share.values.reshape(2, 6) * 100,
    "A   Number of falls",
    "Weighted share (%)",
)
compare(
    b,
    ["One fall", "Recurrent"],
    injury.Proportion.values.reshape(2, 2) * 100,
    "B   At least one qualifying injury",
    "Weighted share of known responses (%)",
)
b.set_ylim(0, 65)
b.legend(ncol=2)
finish(3)
a, b = pair()
for yr, c in [(2020, navy), (2023, teal)]:
    g = summary[summary.Year == yr]
    a.plot(
        g.Group.values[-4:], 100 * g.Weighted.values[-4:], "o-", label=str(yr), color=c
    )
    b.plot(
        ["Female", "Male", "All"],
        100 * g.Weighted.values[[1, 2, 0]],
        "o",
        label=str(yr),
        color=c,
        ms=9,
    )
for ax, ti in zip([a, b], ["A   Age group", "B   Recorded sex"]):
    ax.set(ylim=(9, 17), ylabel="Weighted recurrence (%)", title=ti)
    ax.legend(ncol=2)
finish(4)
a, b = pair(3)
for ax, yr in zip([a, b], [2020, 2023]):
    z = heat[heat.Year == yr].Rate.values.reshape(4, 5) * 100
    ax.pcolormesh(np.arange(6)-0.5,np.arange(5)-0.5,z,cmap=cm,vmin=0,vmax=45)
    ax.invert_yaxis()
    ax.set(
        xticks=range(5),
        xticklabels=["Excellent", "Very good", "Good", "Fair", "Poor"],
        yticks=range(4),
        yticklabels=["45–54", "55–64", "65–74", "75+"],
        title=f"{yr}   Recurrence by self-rated health",
    )
    ax.tick_params(labelsize=9)
    for (i, j), v in np.ndenumerate(z):
        ax.text(
            j,
            i,
            f"{v:.1f}%",
            ha="center",
            va="center",
            color="white" if v > 22 else navy,
        )
finish(5)
a, b = pair(4)
for ax, yr in zip([a, b], [2020, 2023]):
    z = (
        profile[profile.Year == yr].pivot(
            index="Feature", columns="Level", values="Rate"
        )
        * 100
    )
    ax.hlines(z.index, z[0], z[1], color="#9fbac4")
    for j, c in enumerate([navy, orange]):
        ax.scatter(z[j], z.index, c=c, label=["Absent", "Present"][j])
    ax.set(
        xlim=(0, 50),
        title=f"{yr}   Functional and health indicators",
        xlabel="Weighted recurrence (%)",
    )
    ax.legend(ncol=2, fontsize=8, loc="lower right", bbox_to_anchor=(1, -0.31))
finish(6)
# %% 11 | Ranking, calibration and operational trade-offs
a, b = pair(3.75)
for i, (p, c) in enumerate(zip(future, [blue, orange, navy, teal])):
    f, r, _ = roc_curve(t, p, sample_weight=w)
    prec, rec, _ = precision_recall_curve(t, p, sample_weight=w)
    for ax, u, v in [(a, f, r), (b, rec, prec)]:
        ax.plot(u, v, label=names[i], color=c, lw=1.6, ls=[":", "--", "-.", "-"][i])
a.plot([0, 1], [0, 1], ":", color="grey")
b.axhline(np.average(t, weights=w), ls=":", color="grey")
a.set(title="A   2023 ROC", xlabel="False positive rate", ylabel="Sensitivity")
a.legend(loc="lower right", fontsize=8)
b.set(title="B   2023 precision and recall", xlabel="Recall", ylabel="Precision")
b.legend(fontsize=8)
finish(7)
a, b = pair()
for ax, l in [(a, "Internal"), (b, "Temporal")]:
    ax.plot([0, 0.55], [0, 0.55], ":", color="grey")
    for name, c, m in zip(names[2:], [navy, teal], ["s", "o"]):
        g = calib[(calib.Cohort == l) & (calib.Model == name)]
        ax.plot(g.Score, g.Observed, marker=m, lw=1.3, ms=5, color=c, label=name)
    ax.set(
        title=l + "   |   Calibration",
        xlabel="Mean score",
        ylabel="Observed proportion",
    )
    ax.legend()
finish(8)
a, b = pair()
g = thr.tail(4)
for k, label, c in [
    ("Sens", "Sensitivity", teal),
    ("Spec", "Specificity", navy),
    ("PPV", "Precision", orange),
]:
    a.plot(g.Cut, 100 * g[k], "o-", label=label, color=c)
a.set(
    title="A   2023 threshold trade-offs",
    xlabel="Illustrative cut point",
    ylabel="Weighted percentage",
    xticks=g.Cut,
    ylim=(0, 105),
)
a.legend(fontsize=8, loc="lower center", ncol=3)
for i, (k, c) in enumerate([("FP1000", orange), ("FN1000", navy)]):
    b.bar(
        np.arange(4) + 0.18 * (2 * i - 1),
        g[k],
        0.36,
        color=c,
        label=["False positives", "Missed cases"][i],
    )
b.set(
    title="B   Errors per 1,000 respondents",
    xticks=range(4),
    xticklabels=g.Cut,
    xlabel="Illustrative cut point",
)
b.legend()
finish(9)
# %% 12 | Explainability and geographic limits
a, b = pair(3.8)
imp = importance.head(8).iloc[::-1]
a.barh(imp.Feature, imp.MeanAbs, color=teal)
a.set(title="A   Mean absolute TreeSHAP", xlabel="Contribution magnitude (log odds)")
for i, col in enumerate(imp.Feature):
    v = phi[:, features.index(col)]
    x = sample[col].fillna(med[col]).values
    ix = np.random.default_rng(i).choice(len(v), 800, replace=False)
    b.scatter(
        v[ix],
        i + np.random.default_rng(i).normal(0, 0.115, len(ix)),
        s=5,
        c=x[ix],
        cmap="coolwarm",
        alpha=0.38,
        linewidth=0,
    )
b.axvline(0, c="gray", ls=":")
b.set(
    title="B   Blue = low value, red = high",
    yticks=range(8),
    yticklabels=imp.Feature,
    xlabel="Signed contribution (log odds)",
)
finish(10)
a, b = pair()
g = subs[subs.Cohort == "Temporal"].head(4)
a.scatter(g.Group, g.AUC, s=60, color=teal)
a.axhline(met.AUC.iloc[-1], ls=":", color=navy)
a.set(title="A   XGBoost discrimination", ylabel="2023 AUC", ylim=(0.70, 0.85))
for j, (k, c) in enumerate([("Rate", navy), ("Mean", orange)]):
    b.bar(
        np.arange(4) + 0.18 * (2 * j - 1),
        100 * g[k],
        0.36,
        color=c,
        label=["Observed", "Mean score"][j],
    )
b.set(
    title="B   Group averages",
    xticks=range(4),
    xticklabels=g.Group,
    ylabel="Weighted percentage",
    ylim=(0, 19),
)
b.legend(ncol=2, fontsize=9)
finish(11)
a, b = pair()
vals = br[br.Ages == "45+"]
a.bar(
    ["Observed", "Age + sex", "Add BMI"],
    [5, *list(100 * vals.Mean)],
    color=[navy, orange, orange],
)
a.set(title="A   Brazil • 80 adults aged 45+", ylabel="Percentage", ylim=(0, 17))
for i, c in enumerate([navy, orange]):
    v = h.Best_T[hy == i].values
    b.scatter(np.random.default_rng(i).normal(i, 0.06, len(v)), v, alpha=0.66, color=c)
    b.hlines(np.median(v), i - 0.24, i + 0.24, color=teal, lw=3)
b.set(
    xticks=[0, 1],
    xticklabels=["0–1 fall (76)", "2+ falls (4)"],
    ylabel="Mini-BESTest total",
    title="B   Balance scores and medians",
    ylim=(-1, 29),
)
finish(12)


print("All tables and plots are in",out.resolve())
if (root/'src'/'build_dashboard.py').exists():
    import runpy
    runpy.run_path(str(root/'src'/'build_dashboard.py'),run_name='__main__')
    print("Dashboard:",out/'Dashboard-AR.html')
''')

# %% 49  Project/analysis/features/source/benchmark.py
SOURCES['Project/analysis/features/source/benchmark.py'] = ("8a490faf5366836c941bee53d0162af1dcf051dc493b37ac66492df835dd02d8", r'''"""Supplement to Falls.py. Run from the project folder with Python 3.12."""
from pathlib import Path
import os, json, time, threading, gc, hashlib, sys
from importlib.metadata import version
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[k]="3"
import numpy as np, pandas as pd, psutil
from sklearn import set_config
set_config(working_memory=128)
from sklearn.metrics import (roc_auc_score,average_precision_score,
    brier_score_loss,confusion_matrix,roc_curve,precision_recall_curve)
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.inspection import permutation_importance
from imblearn.under_sampling import RandomUnderSampler
from imblearn.over_sampling import RandomOverSampler, SMOTENC
from xgboost import XGBClassifier
import xgboost as xgb
from lightgbm import LGBMClassifier
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"]="none"
import matplotlib.pyplot as plt
MODE="full"
if MODE not in ("quick","compare","cv","balance","full"): raise ValueError(MODE)
QUICK=MODE=="quick"
root=Path(__file__).resolve().parent
source=root/"Falls.py"
started=time.perf_counter()
out=Path(os.environ["RESULT_ROOT"])/"benchmark"
out.mkdir(parents=True,exist_ok=True)
os.environ["FALLS_OUT"]=str(out/"audit")
# Reuse the project's checksum checks, field positions, recoding and exclusions.
prefix,marker,_=source.read_text(encoding="utf-8").partition("# %% 03 | Frozen specifications")
if not marker: raise RuntimeError("Expected the verified Falls.py with the section 03 marker")
ctx={"__file__":str(source),"__name__":"brfss_inputs"}
exec(compile(prefix,str(source),"exec"),ctx)
dev,tem,cols=[ctx[k] for k in ("dev","tem","features")]
assert len(cols)==17 and (len(dev),int(dev.Y.sum()),len(tem),int(tem.Y.sum()))==(260037,36102,288978,40709)
assert not set(cols)&{"Falls","Inj","Y","Weight"}
manifest={"xgboost":xgb.__version__,"mode":MODE,"input_script_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
 "features":cols,"python":sys.version,"seed":42,"packages":{p:version(p) for p in
 ["pandas","scikit-learn","numpy","imbalanced-learn","lightgbm","psutil"]}}
(out/"manifest.json").write_text(json.dumps(manifest,indent=2))
strata=ctx["raw"][2023].Stratum.to_numpy()
assert np.isfinite(strata).all()
_,iv,nstr=np.unique(strata,return_inverse=True,return_counts=True)
iv=iv.ravel()
del ctx
gc.collect()
def models(seed):
    return dict(LR=LogisticRegression(C=1,max_iter=1000,tol=1e-8),
        CART=DecisionTreeClassifier(max_depth=8,min_samples_leaf=75,random_state=seed),
        RF=RandomForestClassifier(n_estimators=120,max_depth=14,min_samples_leaf=15,n_jobs=3,random_state=seed),
        GNB=GaussianNB(),
        XGB=XGBClassifier(n_estimators=160,max_depth=4,learning_rate=.05,min_child_weight=20,
            subsample=.9,colsample_bytree=.9,random_state=seed,n_jobs=3,tree_method="hist"),
        LGBM=LGBMClassifier(n_estimators=160,num_leaves=16,learning_rate=.05,n_jobs=3,
            random_state=seed,verbosity=-1,deterministic=True,force_col_wise=True))
def divide(a,b):
    return a/b if b else np.nan
def assess(y,s,w,cut):
    tn,fp,fn,tp=confusion_matrix(y,s>=cut,labels=[0,1],sample_weight=w).ravel()
    se=divide(tp,tp+fn)
    sp=divide(tn,tn+fp)
    total=w.sum()
    chance=((tn+fp)*(tn+fn)+(tp+fn)*(tp+fp))/total**2
    return dict(kappa=divide((tp+tn)/total-chance,1-chance),
        F2=divide(5*tp,5*tp+4*fn+fp),GMean=np.sqrt(se*sp),
        NPV=divide(tn,tn+fn),FNR=1-se,FPR=1-sp,TN=tn,FP=fp,FN=fn,TP=tp,accuracy=(tp+tn)/sum(w),
        balanced=(se+sp)/2,recall=se,specificity=sp,precision=divide(tp,tp+fp),
        F1=divide(2*tp,2*tp+fp+fn),MCC=divide(tp*tn-fp*fn,np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))))
def fit_timed(m,X,y,w):
    proc=psutil.Process()
    rss=lambda:proc.memory_info().rss/2**20
    base=rss()
    peak=[base]
    stop=threading.Event()
    def sample():
        while not stop.wait(.05): peak[0]=max(peak[0],rss())
    thread=threading.Thread(target=sample,daemon=True)
    thread.start()
    t=time.perf_counter()
    try: m.fit(X,y,sample_weight=w)
    finally:
        elapsed=time.perf_counter()-t
        stop.set()
        thread.join()
    return dict(seconds=elapsed,baseline_MiB=base,peak_MiB=max(peak[0],rss()))
audit=[]
records=[]
def interval(influence):
    v=np.zeros(len(strata))
    v[tem.index]=influence
    a=np.bincount(iv,weights=v)
    b=np.bincount(iv,weights=v*v)
    var=np.sum(np.maximum(0,b-a*a/nstr)*nstr/np.maximum(1,nstr-1))+b[nstr==1].sum()
    return 1.96*np.sqrt(var)
def extra(z,s,q,fold,tag,info):
    loss=(s-z)**2
    pc=np.clip(s,1e-15,1-1e-15)
    info["logloss"]=np.average(-z*np.log(pc)-(1-z)*np.log1p(-pc),weights=q)
    ids=np.minimum((10*s).astype(int),9)
    info["ECE10"]=abs(np.bincount(ids,weights=q*(s-z),minlength=10)).sum()/q.sum()
    if fold: return
    v=np.unique(s,return_inverse=True)[1].ravel()
    pos=np.bincount(v,weights=q*z)
    neg=np.bincount(v,weights=q*(1-z))
    l=(neg.cumsum()-.5*neg)/neg.sum()
    r=(pos.sum()-pos.cumsum()+.5*pos)/pos.sum()
    auc=info["auc"]
    assert np.isclose(np.dot(l,pos)/pos.sum(),auc)
    for name,x in [("auc",q*(z*(l[v]-auc)/pos.sum()+(1-z)*(r[v]-auc)/neg.sum())),
                   ("brier",q*(loss-info["brier"])/q.sum())]:
        margin=interval(x)
        info[name+"_lo95"]=info[name]-margin
        info[name+"_hi95"]=info[name]+margin
    # Exploratory utility for recalled status only. Uncalibrated arms require caution.
    cuts=np.arange(1,51)/100
    net=[]
    for t0 in cuts:
        net.append(np.average((s>=t0)*(z-(1-z)*t0/(1-t0)),weights=q))
    prev=info["prevalence"]
    allflag=prev-(1-prev)*cuts/(1-cuts)
    pd.DataFrame({"cut":cuts,"model":net,"all":allflag,"none":0}).to_csv(out/(tag+"_utility.csv"),index=False)
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    ax.plot(cuts,net,label=tag)
    ax.plot(cuts,allflag,ls="--",label="Flag all")
    ax.axhline(0,color="grey",label="Flag none")
    ax.set(xlabel="Threshold",ylabel="Net benefit per respondent",title="Exploratory utility for reported history")
    ax.legend()
    fig.savefig(out/(tag+"_utility.pdf"))
    fig.savefig(out/(tag+"_utility.svg"))
    plt.close(fig)
def plot_balance():
    a=pd.DataFrame(audit)
    a.to_csv(out/"training_balance.csv",index=False)
    a=a[a.fold==0]
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,cols2,title in zip(axes,[["n0","n1"],["w0","w1"]],["Training rows","Share of total training weight"]):
        x,y=[a[k].to_numpy(float) for k in cols2]
        if cols2[0]=="w0":
            x,y=100*x/(x+y),100*y/(x+y)
        ax.barh(a.arm,x,color="#1C4661",label="0 or 1 fall")
        ax.barh(a.arm,y,left=x,color="#008777",label="2+ falls")
        ax.invert_yaxis()
        ax.set_title(title)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.12),ncol=2)
    fig.savefig(out/"balance.pdf")
    fig.savefig(out/"balance.svg")
    plt.close(fig)
checkpoints=out/"checkpoints"
checkpoints.mkdir(exist_ok=True)
def checkpoint(tag):
    path=checkpoints/(tag+".csv")
    tmp=path.with_suffix(".tmp")
    pd.DataFrame(records[-4:]).to_csv(tmp,index=False)
    tmp.replace(path)
def evaluate(tr,va,fold):
    seed=42 if fold==0 else 42+fold
    med=tr[cols].median()
    # Keep all categorical imputations on the original scale.
    cat=[1,3]+list(range(6,17))
    for j in cat:
        if med.iloc[j] not in tr[cols[j]].dropna().unique():
            med.iloc[j]=tr[cols[j]].mode().iloc[0]
    X=tr[cols].fillna(med).to_numpy(float)
    V=va[cols].fillna(med).to_numpy(float)
    y=tr.Y.to_numpy(int)
    z=va.Y.to_numpy(int)
    w=tr.Weight.to_numpy(float)/tr.Weight.mean()
    q=va.Weight.to_numpy(float)/va.Weight.mean()
    assert np.isfinite(X).all() and np.isfinite(V).all()
    for arm in (["survey"] if MODE in ("quick","compare","cv") else ["survey","raw","weighted","ROS","RUS","SMOTENC"]):
        t=time.perf_counter()
        scaler=StandardScaler().fit(X,sample_weight=w if arm=="survey" else None)
        A=scaler.transform(X)
        B=scaler.transform(V)
        b=y
        u=w if arm=="survey" else np.ones(len(y))
        if arm=="weighted": u=len(y)/(2*np.bincount(y)[y])
        if arm in ("ROS","RUS","SMOTENC"):
            sampler=RandomOverSampler(random_state=seed) if arm=="ROS" else SMOTENC(
                categorical_features=cat,k_neighbors=5,random_state=seed)
            if arm=="RUS": sampler=RandomUnderSampler(random_state=seed,replacement=False)
            A,b=sampler.fit_resample(A,y)
            u=np.ones(len(b))
            assert np.bincount(b)[0]==np.bincount(b)[1]
        prep=time.perf_counter()-t
        before=np.bincount(y)
        after=np.bincount(b)
        mass=np.bincount(b,weights=u)
        audit.append(dict(arm=arm,fold=fold,before0=before[0],before1=before[1],
            n0=after[0],n1=after[1],w0=mass[0],w1=mass[1]))
        pd.DataFrame(audit).to_csv(out/"training_balance.csv",index=False)
        for key,m in models(seed).items():
            if QUICK and key not in ("LR","XGB"): continue
            tag=f"{fold}_{arm}_{key}"
            path=checkpoints/(tag+".csv")
            if path.exists():
                old=pd.read_csv(path)
                assert len(old)==4 and old.cut.tolist()==[.1,.2,.3,.5]
                records.extend(old.to_dict("records"))
                print("Resumed",tag,flush=True)
                continue
            print("Fitting",fold,arm,key,flush=True)
            # Standardization is needed for LR and for mixed-type neighbor search.
            U,D=(A,B) if key=="LR" else (scaler.inverse_transform(A),V)
            timing=fit_timed(m,U,b,u)
            s=m.predict_proba(D)[:,1].astype(float)
            assert len(s)==len(z) and np.isfinite(s).all()
            tag=f"{fold}_{arm}_{key}"
            info=dict(fold=fold,arm=arm,model=key,n_train=len(b),events_train=int(b.sum()),
                n_eval=len(z),events_eval=int(z.sum()),shared_preparation_s=prep,**timing,
                auc=roc_auc_score(z,s,sample_weight=q),ap=average_precision_score(z,s,sample_weight=q),
                brier=brier_score_loss(z,s,sample_weight=q),mean=np.average(s,weights=q),
                prevalence=np.average(z,weights=q))
            extra(z,s,q,fold,tag,info)
            for cut in [.1,.2,.3,.5]:
                rates=assess(z,s,q,cut)
                counts=assess(z,s,np.ones(len(z)),cut)
                records.append(dict(**info,cut=cut,**rates,**{"raw_"+k:int(counts[k]) for k in ("TN","FP","FN","TP")}))
            pd.DataFrame(records).to_csv(out/"metrics.csv",index=False)
            if fold:
                checkpoint(tag)
                continue
            f,r,_=roc_curve(z,s,sample_weight=q)
            pr,re,_=precision_recall_curve(z,s,sample_weight=q)
            bins=np.array_split(np.argsort(s),10)
            cal=np.array([[np.average(s[i],weights=q[i]),np.average(z[i],weights=q[i])] for i in bins])
            pd.DataFrame(cal,columns=["score","observed"]).to_csv(out/(tag+"_cal.csv"),index=False)
            fig,ax=plt.subplots(1,4,figsize=(16,3.8),layout="constrained")
            for a,x,y1,title,xl,yl in [(ax[0],f,r,"ROC","False positive rate","Sensitivity"),
                    (ax[1],re,pr,"Precision and recall","Recall","Precision"),
                    (ax[2],*cal.T,"Calibration","Mean score","Observed rate")]:
                a.plot(x,y1,color="#006D68")
                a.set(title=title,xlabel=xl,ylabel=yl,xlim=(0,1),ylim=(0,1))
            ax[1].axhline(info["prevalence"],ls=":",color="grey")
            for j in [0,2]: ax[j].plot([0,1],[0,1],":",color="grey")
            cm=confusion_matrix(z,s>=.2,labels=[0,1])
            for (i,j),n in np.ndenumerate(cm):
                ax[3].add_patch(plt.Rectangle((j,i),1,1,color="#DAF1EC" if i==j else "#FBE5D6"))
                ax[3].text(j+.5,i+.5,f"{n:,}",ha="center",va="center")
            ax[3].set(xlim=(0,2),ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],
                xticklabels=["0","1"],yticklabels=["0","1"],xlabel="Assigned",ylabel="Reported",
                title="Raw counts at 0.20")
            fig.suptitle(f"BRFSS 2023   |   {arm}   |   {key}")
            fig.savefig(out/(tag+".pdf"))
            fig.savefig(out/(tag+".svg"))
            plt.close(fig)
            if arm=="survey" and MODE in ("cv","full"):
                idx=np.random.default_rng(352).choice(len(z),5000,replace=False)
                imp=permutation_importance(m,D[idx],z[idx],sample_weight=q[idx],scoring="roc_auc",
                    random_state=42,n_repeats=5,n_jobs=1)
                frame=pd.DataFrame(dict(feature=cols,auc_drop=imp.importances_mean,sd=imp.importances_std))
                if key=="XGB":
                    dm=xgb.DMatrix(D[idx])
                    booster=m.get_booster()
                    phi=booster.predict(dm,pred_contribs=True)
                    assert np.allclose(phi.sum(1),booster.predict(dm,output_margin=True),atol=1e-4)
                    frame["mean_abs_shap"]=np.average(abs(phi[:,:-1]),weights=q[idx],axis=0)
                frame.to_csv(out/(tag+"_importance.csv"),index=False)
            checkpoint(tag)
        del A,B
if MODE in ("cv","full"):
    splitter=StratifiedKFold(5,shuffle=True,random_state=42)
    for fold,(a,b) in enumerate(splitter.split(dev,dev.Y),1):
        assert not np.intersect1d(a,b).size
        evaluate(dev.iloc[a],dev.iloc[b],fold)
evaluate(dev,tem,0)
df=pd.DataFrame(records)
df.to_csv(out/"metrics.csv",index=False)
expected={"quick":2,"compare":6,"balance":36,"cv":36,"full":216}[MODE]
assert len(df)==expected*4 and not df.duplicated(["fold","arm","model","cut"]).any()
if MODE in ("cv","full"):
    cv=df[(df.fold>0)&(df.cut==.2)].groupby(["arm","model"])
    assert cv.size().eq(5).all()
    cv[["auc","ap","brier","F1","F2","MCC","kappa","GMean","logloss","ECE10"]].agg(["mean","std"]).to_csv(out/"cv_summary.csv")
summary=df[(df.fold==0)&(df.cut==.2)].sort_values("ap",ascending=False)
summary.to_csv(out/"temporal.csv",index=False)
print(summary[["arm","model","auc","ap","brier","F1","MCC","seconds"]].to_string(index=False))
if MODE in ("balance","full"): plot_balance()
elapsed=time.perf_counter()-started
(out/"COMPLETE.txt").write_text(f"{MODE}: {expected} fits, {elapsed:.1f} s including preparation. Fold 0 = 2023 evaluation.")
print("Finished",out)
''')

# %% 50  Project/analysis/features/train.py
SOURCES['Project/analysis/features/train.py'] = ("77918bdf2b4409cd49506b7027367ba12926a5a6aef77bae17756c1e0b6aaa9b", r'''from shared import *
pca=[]
ids=np.zeros(len(y),int)
for fold,(a,b) in enumerate(list(StratifiedKFold(n_splits=5,shuffle=True,random_state=42).split(D,y))+[(np.arange(len(y)),None)],1):
 k=fold%6
 if k:ids[b]=k
 tr=D.iloc[a];te=T if not k else D.iloc[b]
 X,V=impute(tr,te)
 A=sets(X);B=sets(V)
 sc=StandardScaler().fit(X,sample_weight=w[a])
 sx=sc.transform(X);sv=sc.transform(V)
 cor=sx.T@(sx*w[a,None])/w[a].sum()
 eigen,R=np.linalg.eigh(cor)
 eigen=eigen[::-1];R=R[:,::-1]
 R*=np.sign(R[np.argmax(abs(R),axis=0),range(R.shape[1])])
 var=eigen/eigen.sum()
 n=int((var.cumsum()<.9).sum()+1)
 for i,v in enumerate(var):
  pca.append(dict(fold=k,component=i+1,variance=v,cumulative=var[:i+1].sum(),keep=i<n))
 if not k:
  for name,values in [('correlations',cor),('coefficients',R),('loadings',R*np.sqrt(eigen))]:
   pd.DataFrame(values,index=fields,columns=fields if name=='correlations' else ['PC'+str(i+1) for i in range(len(var))]).to_csv('results/'+name+'.csv')
  assert np.allclose(R@np.diag(eigen)@R.T,cor)
 A['PCA90']=pd.DataFrame(sx@R[:,:n]);B['PCA90']=pd.DataFrame(sv@R[:,:n])
 u=len(a)/(2*np.bincount(y[a])[y[a]])
 for group in A:
  xa=A[group].to_numpy(float); xb=B[group].to_numpy(float)
  scale=StandardScaler().fit(xa)
  for alg in ['XGB','LR']:
   tag=alg+'_'+group
   path=Path(f'private/{k}_{tag}.npy')
   if path.exists():continue
   if alg=='XGB':m=model(42+k);U=scale.inverse_transform(scale.transform(xa));V=xb
   else:m=LogisticRegression(max_iter=1000,tol=1e-8);U=scale.transform(xa);V=scale.transform(xb)
   m.fit(U,y[a],sample_weight=u)
   p=m.predict_proba(V)[:,1].astype(float)
   if k==0 and alg=='XGB':m.save_model('private/'+tag+'.ubj')
   np.save(path,p)
   print(k,tag,len(p),flush=True)
save('pca',pca)
np.save('private/folds.npy',ids)
''')

# %% 51  Project/analysis/features/verify.py
SOURCES['Project/analysis/features/verify.py'] = ("288d969b0038ce11fee99068acdfca69d1ac33882b51afd1698528b96de261ed", r'''from pathlib import Path
import pandas as pd,numpy as np,os
os.chdir(Path(__file__).resolve().parent)
assert __debug__
def get(name):return pd.read_csv('results/'+name+'.csv')
p=get('pca')
for k,v in p.groupby('fold'):
 assert np.isclose(v.variance.sum(),1) and len(v)==24
 assert v.loc[v.keep,'variance'].sum()>=.9 and v.loc[v.keep,'cumulative'].iloc[-2]<.9
r=get('coefficients').iloc[:,1:].to_numpy()
np.testing.assert_allclose(r.T@r,np.eye(24),atol=1e-10)
np.testing.assert_allclose(r@np.diag(p[p.fold==0].variance*24)@r.T,get('correlations').iloc[:,1:],atol=1e-9)
for key,n in [('comparisons',36),('ablation',14),('single_additions',4),('additive_interactions',6)]:
 a=get(key).sort_values('p')
 assert len(a)==n
 np.testing.assert_allclose(a.holm,np.minimum(1,np.maximum.accumulate(a.p.to_numpy()*np.arange(n,0,-1))),atol=1e-12)
j=get('joint_prevalence')
np.testing.assert_allclose(j.iloc[:,5]-j.iloc[:,4]-j.iloc[:,3]+j.iloc[:,2],j.additive_gap)
assert len(get('importance'))==17+24+33
for year,n in [(2020,260037),(2023,288978)]:
 x=get('profiles').query("group=='age_sex' and year==@year")
 assert x.n.sum()==n
 assert x.cases.sum()==(36102 if year==2020 else 40709)
m=get('models')
assert len(m)==10
for alg in ['LR','XGB']:
 old=pd.read_csv('source/temporal.csv').query('tag=="weighted_'+alg+'" and calibration=="platt"').iloc[0]
 row=m.query('tag=="'+alg+'_Base"').iloc[0]
 for k in ['auc','ap','brier']:assert abs(row[k]-old[k])<1e-7
print('PASS | cohorts, 10 model summaries, both references, PCA, joint rates, 60 adjusted contrasts and 74 importance rows')
''')

# %% 52  Project/audit/plots.py
SOURCES['Project/audit/plots.py'] = ("a5503418d11ada0b38a1ed1e31804467809dcabdacb2323fb8fbd07ef4649a20", r'''from pathlib import Path
import numpy as np, pandas as pd,matplotlib.pyplot as plt,matplotlib as mpl,os,sys,json
from sklearn.metrics import roc_curve,precision_recall_curve
from scipy.special import expit,logit
from matplotlib.colors import LinearSegmentedColormap
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titleweight':'bold','axes.titlepad':10,'axes.titlecolor':'#153849','xtick.color':'#244356','ytick.color':'#244356'})
G='#117A69';B='#193E59';O='#BC591B';L='#ABC9D9'
root=Path('rerun/figures');root.mkdir(parents=True,exist_ok=True)
def frame(n=2,h=3.3,**kw):return plt.subplots(1,n,figsize=(10,h),layout='constrained',**kw)
def save(name):
 for ext in ['svg','pdf','png']:plt.savefig(root/(name+'.'+ext),dpi=200,bbox_inches='tight',pad_inches=.09)
 plt.close()
def bars(ax,names,x,title,col=G,percent=True):
 yy=np.arange(len(names))
 v=ax.barh(yy,x,color=col,height=.57)
 ax.bar_label(v,labels=[f'{t:.1%}' if percent else f'{t:,.0f}' for t in x],padding=4,fontsize=9)
 ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xticks([]);ax.tick_params(length=0);ax.set_xlim(0,max(x)*1.34);ax.set_title(title)
def read(s):return pd.read_csv(s)
def get(s):return read('analysis/calibration/rerun/results/'+s+'.csv')
def feature(s):return read('analysis/features/rerun/results/'+s+'.csv')
def orig(s):return read('analysis/benchmark/code/RESULTS/baseline/'+s+'.csv')
f,a=frame(h=2.75)
bars(a[0],['All 2020','Eligible 2020','All 2023','Eligible 2023'],[401958,260037,433323,288978],'Survey responses before and after selection',[L,G,L,G],False)
r=orig('missing').query('Year==2023').nlargest(5,'Fraction')
bars(a[1],r.Feature,r.Fraction,'Missing inputs before imputation, 2023',B)
save('cohort')
f,a=frame(h=2.8)
b=read('analysis/benchmark/code/RESULTS/benchmark/training_balance.csv').query('fold==0')
for ax,cols,title in zip(a,[['n0','n1'],['w0','w1']],['Training records','Relative training weight']):
 y=np.arange(6);v=b[cols[1]]/(b[cols[0]]+b[cols[1]])
 ax.barh(y,np.ones(6),color='#dee9ee',height=.72);ax.barh(y,v,color=G,height=.72)
 for j,z in enumerate(v):ax.text(z+.02,j,f'{z:.1%}',va='center',fontsize=9,color=B)
 ax.set_yticks(y,['Survey','Unweighted','Class weights','ROS','RUS','SMOTENC']);ax.invert_yaxis();ax.set_xticks([]);ax.tick_params(length=0);ax.set_title(title)
save('balance')
f,a=frame(3,3.25)
d=np.load('analysis/calibration/rerun/private/benchmark/design.npz')
z=d['z'];w=d['q']
s=np.load('analysis/calibration/rerun/private/benchmark/checkpoints/0_weighted_XGB.npy')
c=json.load(open('analysis/calibration/rerun/results/platt_check.json'));p=expit(c['intercept']+c['slope']*logit(s))
x,y,_=roc_curve(z,p,sample_weight=w)
u,v,_=precision_recall_curve(z,p,sample_weight=w)
for ax,title,xlab,ylab in zip(a,['ROC','Precision and recall','Calibration'],['False-positive rate','Recall','Mean score'],['Sensitivity','Precision','Observed share']):
 ax.set(xlim=(0,1),ylim=(0,1),xlabel=xlab,ylabel=ylab,title=title);ax.grid(color='#e9eff2');ax.tick_params(length=0)
a[0].plot([0,1],[0,1],'--',color=L);a[0].plot(x[::25],y[::25],color=G,lw=2)
a[1].axhline(np.average(z,weights=w),ls='--',color=L);a[1].plot(v[::30],u[::30],color=B,lw=2)
a[2].plot([0,1],[0,1],'--',color=L)
for k,col in [('original',O),('platt',G)]:
 t=get('reliability').query('tag=="weighted_XGB" and calibration==@k')
 a[2].plot(t.predicted,t.observed,'o-',ms=4,color=col,label=k.title())
a[2].legend(frameon=False,fontsize=8,loc='upper left')
save('performance')
f,a=frame(3,2.9)
t=get('thresholds').query('tag=="weighted_XGB" and (calibration=="platt" or (calibration=="original" and policy=="fixed"))')
for ax,k,label in zip(a,['recall','specificity','precision'],['Sensitivity','Specificity','Precision']):
 bars(ax,['Before','Platt','F1','Youden','80% target'],t[k],label,[O,G,G,B,B])
save('cutoffs')
f,a=frame(h=3.35)
def heat(ax,x,labels,yl,title,cap):
 matrix=x.sort_values('level').prevalence.to_numpy().reshape(len(yl),len(labels))
 ax.invert_yaxis();ax.pcolormesh(np.arange(matrix.shape[1]+1)-.5,np.arange(matrix.shape[0]+1)-.5,matrix,cmap=LinearSegmentedColormap.from_list('heat',['#edf7f4','#7fcac1','#105b65','#193348']),vmin=0,vmax=cap)
 for (i,j),val in np.ndenumerate(matrix):ax.text(j,i,f'{val:.1%}',ha='center',va='center',color='white' if val>.5*cap else B,weight='bold')
 ax.set_xticks(range(len(labels)),labels);ax.set_yticks(range(len(yl)),yl);ax.tick_params(length=0,pad=5);ax.set_title(title)
r=feature('profiles').query('year==2023')
heat(a[0],r.query('group=="burdens"'),['0','1','2','3+'],['0','1','2','3+'],'Conditions by difficulty count',.55)
a[0].set_xlabel('Difficulties');a[0].set_ylabel('Conditions')
heat(a[1],r.query('group=="age_sex"'),['Male','Female'],['45–54','55–64','65–74','75+'],'Age by recorded sex',.18)
save('heat')
f,a=frame(h=3.1)
x=feature('pca').query('fold==0')
a[0].plot(x.component,x.cumulative*100,'o-',color=G,ms=4);a[0].axhline(90,color=O,ls='--');a[0].axvline(20,color=B,ls=':');a[0].set(title='Variance retained',xlabel='Number of components',ylabel='Cumulative variance (%)',ylim=(0,105))
m=read('analysis/features/rerun/results/loadings.csv').set_index('Unnamed: 0')
m=m.loc[m.PC1.abs().nlargest(6).index].iloc[:,:5]
a[1].invert_yaxis();im=a[1].pcolormesh(np.arange(6)-.5,np.arange(7)-.5,m,cmap='RdBu_r',vmin=-.8,vmax=.8)
a[1].set_xticks(range(5),m.columns);a[1].set_yticks(range(6),m.index);a[1].set_title('Loadings of six leading PC1 inputs');f.colorbar(im,ax=a[1]).solids.set_rasterized(False)
save('pca')
f,a=frame(h=3.1)
r=feature('importance').query("model=='Base'").nlargest(7,'shap')
a[0].barh(r.feature,r.shap,color=G);a[0].invert_yaxis();a[0].set(title='Mean absolute SHAP',xlabel='Original log-odds scale')
ss=read('rerun/signed_contributions.csv').pivot(index='feature',columns='cell',values='mean_logit_contribution').loc[r.feature]
for k,col,y,label in [('FN',O,-.16,'Missed case'),('TP',G,.16,'Detected case')]:
 a[1].barh(np.arange(7)+y,ss[k],color=col,height=.32,label=label)
a[1].set_yticks(range(7),r.feature);a[1].invert_yaxis();a[1].axvline(0,color=B,lw=.7);a[1].set(title='Signed contributions among cases',xlabel='Calibrated log-odds scale')
a[1].legend(fontsize=8,loc='lower right',frameon=False)
save('explain')
f,a=frame(h=3.7)
s=read('rerun/bias.csv').query("method=='Selected'").iloc[[6,7,8,10,11,12,13,15,16]]
for ax,k,col in zip(a,['sensitivity','specificity'],[G,B]):
 ax.errorbar(s[k],range(len(s)),xerr=s[k]-s[k+'_lo'],fmt='o',capsize=3,color=col);ax.set_yticks(range(len(s)),s.group);ax.invert_yaxis();ax.grid(axis='x',color='#dfe9ed');ax.set_xlim(0,1);ax.set_title(k.title());ax.xaxis.set_major_formatter(mpl.ticker.PercentFormatter(1,0))
save('bias')
''')

# %% 53  Project/docs/evidence/Run-Local.py
SOURCES['Project/docs/evidence/Run-Local.py'] = ("2bb14329facac38a70c3266b67794060071be8e99350bc470e727dcb8b4f5056", r'''"""Run with Python 3.12 and Node.js installed. Place beside Falls-Complete.zip.
Works from a fresh directory each time. No account or credential needed.
"""
import hashlib, os, shutil, subprocess, sys, tempfile, zipfile, venv
from pathlib import Path
def main():
    if sys.version_info[:2]!=(3,12):
        raise SystemExit('Please run this launcher with Python 3.12.')
    if not shutil.which("node"):
        raise SystemExit("Install Node.js and open a fresh terminal.")
    archive=Path(__file__).resolve().with_name('Falls-Complete.zip')
    with archive.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!='425d66ddc27631e998c4c70eb191ca19e9167b5ad3d1f75f6479fe0644eaba07':
            raise SystemExit('Expected the original Falls-Complete.zip. Check file version.')
    dest=Path(tempfile.mkdtemp(dir=archive.parent,prefix='test-'))
    print('Working in',dest,flush=True)
    with zipfile.ZipFile(archive) as z:z.extractall(dest)
    venv.create(dest/'env',with_pip=True)
    py=dest/'env'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    env=os.environ.copy()
    for k in ['PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE','FALLS_DATA','FALLS_OUT','RESULT_ROOT']:env.pop(k,None)
    env.update(PYTHONNOUSERSITE='1',PYTHONUTF8='1',PYTHONUNBUFFERED='1',
               FALLS_WORKERS='2' if sys.platform.startswith('linux') else '1',
               PATH=str(py.parent)+os.pathsep+env['PATH'])
    with (dest/'run.log').open('wb') as log:
        for args in [['-m','pip','install','-r','requirements.txt'],['-m','pip','check'],['verify.py'],['run.py','full'],['tests/compare_run.py'],['verify.py']]:
            print('Running',*args,flush=True)
            p=subprocess.Popen([str(py),*args],cwd=dest/'Recurrent-Falls',env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            for line in p.stdout:
                log.write(line);log.flush()
                print(line.decode('utf8','replace').rstrip(),flush=True)
            if p.wait():raise SystemExit('Stopped. Check '+str(dest/'run.log'))
    print('PASS. See',dest/'Recurrent-Falls/rerun/comparison.csv')
if __name__=='__main__':main()
''')

# %% 54  Project/docs/evidence/check_extra.py
SOURCES['Project/docs/evidence/check_extra.py'] = ("a3d0aa6e686785dcfd74eb38fb1b887e6dcbecf09778358f07a18d273cf2a8f6", r'''"""Run from the Recurrent-Falls folder after the full command."""
from pathlib import Path
import pandas as pd
r=Path('analysis')
checks=[]
for phase in ('features','calibration'):
    for f in sorted((r/phase/'results').glob('*.csv')):
        a,b=[pd.read_csv(path) for path in (f,r/phase/'rerun/results'/f.name)]
        pd.testing.assert_frame_equal(a,b,check_dtype=False,atol=1e-8,rtol=1e-10)
        checks.append([phase,f.name,len(a),len(a.columns),a.equals(b)])
for f in sorted(Path('figures').glob('*.png')):
    assert (Path('rerun')/f).read_bytes()==f.read_bytes(),f
    print(f.name,'PNG identical')
assert len(list(Path('rerun/figures').glob('*')))==24
t=pd.DataFrame(checks,columns=['phase','file','rows','columns','exact_dataframe_match'])
t.to_csv('rerun/additional.csv',index=False)
print(t.to_string(index=False))
''')

# %% 55  Project/docs/reconstruct.py
SOURCES['Project/docs/reconstruct.py'] = ("86f51014b82e2e3c4616ad26a1cc02280207af3f8cb297464394d5212bfe9281", r'''from pathlib import Path
import numpy as np,pandas as pd,json,hashlib
from scipy.special import expit,logit
from sklearn.metrics import *
r=Path('analysis/calibration/rerun')
d=np.load(r/'private/benchmark/design.npz')
y=d['z'];w=d['q']
raw=np.load(r/'private/benchmark/checkpoints/0_weighted_XGB.npy').astype(float)
c=json.loads((r/'results/platt_check.json').read_text())
m=json.loads((r/'results/policy.json').read_text())
v=r/'results/development.csv'
assert hashlib.sha256(v.read_bytes()).hexdigest()==m['sha256']
t=pd.read_csv(v);win=t.loc[t.brier.idxmin()]
assert win.tag==m['tag'] and win.calibration==m['calibration'] and np.isclose(win.f1_opt,m['threshold'])
p=expit(c['intercept']+c['slope']*logit(np.clip(raw,1e-7,1-1e-7)))
h=p>=m['threshold']
print('Raw confusion counts',confusion_matrix(y,h).tolist())
assert confusion_matrix(y,h).tolist()==[[211379,36890],[19053,21656]]
print('weighted results')
for f in [roc_auc_score,average_precision_score,brier_score_loss,recall_score,precision_score,f1_score,matthews_corrcoef]:
 print(f.__name__, f(y,p if f in [roc_auc_score,average_precision_score,brier_score_loss] else h,sample_weight=w))
print('specificity',recall_score(y,h,sample_weight=w,pos_label=0))
print('unweighted sensitivity',recall_score(y,h))
''')

# %% 56  Project/overleaf/print_figures.py
SOURCES['Project/overleaf/print_figures.py'] = ("bb534a90873ca8b04f8e2eb0599620fec6d01ff26aa42668405123499c34fcdb", r'''from pathlib import Path
import numpy as np, pandas as pd,matplotlib.pyplot as plt,matplotlib as mpl,os,sys,json
from sklearn.metrics import roc_curve,precision_recall_curve
from scipy.special import expit,logit
from matplotlib.colors import LinearSegmentedColormap
mpl.rcParams.update({'font.family':'Liberation Serif','font.size':12,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titlesize':13,'axes.titleweight':'bold','axes.titlepad':10,'axes.titlecolor':'#153849','xtick.color':'#244356','ytick.color':'#244356'})
G='#1B6649';B='#1F4052';O='#BC591B';L='#ABC9D9'
root=Path('rerun/print-figures');root.mkdir(parents=True,exist_ok=True)
def frame(n=2,h=3.3,**kw):return plt.subplots(1,n,figsize=(10,h),layout='constrained',**kw)
def save(name):
 for ext in ['svg','pdf','png']:plt.savefig(root/(name+'.'+ext),dpi=200,bbox_inches='tight',pad_inches=.09)
 plt.close()
def bars(ax,names,x,title,col=G,percent=True):
 yy=np.arange(len(names))
 v=ax.barh(yy,x,color=col,height=.57)
 ax.bar_label(v,labels=[f'{t:.1%}' if percent else f'{t:,.0f}' for t in x],padding=4,fontsize=11.5)
 ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xticks([]);ax.tick_params(length=0);ax.set_xlim(0,max(x)*1.34);ax.set_title(title)
def read(s):return pd.read_csv(s)
def get(s):return read('analysis/calibration/rerun/results/'+s+'.csv')
def feature(s):return read('analysis/features/rerun/results/'+s+'.csv')
def orig(s):return read('analysis/benchmark/code/RESULTS/baseline/'+s+'.csv')
f,a=frame(h=2.75)
bars(a[0],['All 2020','Eligible 2020','All 2023','Eligible 2023'],[401958,260037,433323,288978],'Survey responses before and after selection',[L,G,L,G],False)
r=orig('missing').query('Year==2023').nlargest(5,'Fraction')
bars(a[1],r.Feature,r.Fraction,'Missing inputs before imputation, 2023',B)
save('cohort')
f,a=frame(h=2.8)
b=read('analysis/benchmark/code/RESULTS/benchmark/training_balance.csv').query('fold==0')
for ax,cols,title in zip(a,[['n0','n1'],['w0','w1']],['Training records','Relative training weight']):
 y=np.arange(6);v=b[cols[1]]/(b[cols[0]]+b[cols[1]])
 ax.barh(y,np.ones(6),color='#dee9ee',height=.72);ax.barh(y,v,color=G,height=.72)
 for j,z in enumerate(v):ax.text(z+.02,j,f'{z:.1%}',va='center',fontsize=11.5,color=B)
 ax.set_yticks(y,['Survey','Unweighted','Class weights','ROS','RUS','SMOTENC']);ax.invert_yaxis();ax.set_xticks([]);ax.tick_params(length=0);ax.set_title(title)
save('balance')
f,a=frame(3,3.25)
d=np.load('analysis/calibration/rerun/private/benchmark/design.npz')
z=d['z'];w=d['q']
s=np.load('analysis/calibration/rerun/private/benchmark/checkpoints/0_weighted_XGB.npy')
c=json.load(open('analysis/calibration/rerun/results/platt_check.json'));p=expit(c['intercept']+c['slope']*logit(s))
x,y,_=roc_curve(z,p,sample_weight=w)
u,v,_=precision_recall_curve(z,p,sample_weight=w)
for ax,title,xlab,ylab in zip(a,['ROC curve','Precision and recall','Calibration'],['False-positive rate','Recall','Mean score'],['Sensitivity','Precision','Observed share']):
 ax.set(xlim=(0,1),ylim=(0,1),xlabel=xlab,ylabel=ylab,title=title);ax.grid(color='#e9eff2');ax.tick_params(length=0)
a[0].plot([0,1],[0,1],'--',color=L);a[0].plot(x[::25],y[::25],color=G,lw=2)
a[1].axhline(np.average(z,weights=w),ls='--',color=L);a[1].plot(v[::30],u[::30],color=B,lw=2)
a[2].plot([0,1],[0,1],'--',color=L)
for k,col in [('original',O),('platt',G)]:
 t=get('reliability').query('tag=="weighted_XGB" and calibration==@k')
 a[2].plot(t.predicted,t.observed,'o-',ms=4,color=col,label=k.title())
a[2].legend(frameon=False,fontsize=10.5,loc='upper left')
save('performance')
f,a=frame(3,2.9)
t=get('thresholds').query('tag=="weighted_XGB" and (calibration=="platt" or (calibration=="original" and policy=="fixed"))')
for ax,k,label in zip(a,['recall','specificity','precision'],['Sensitivity','Specificity','Precision']):
 bars(ax,['Before','Platt','F1','Youden','80% target'],t[k],label,[O,G,G,B,B])
save('cutoffs')
f,a=frame(h=3.35)
def heat(ax,x,labels,yl,title,cap):
 matrix=x.sort_values('level').prevalence.to_numpy().reshape(len(yl),len(labels))
 ax.invert_yaxis();ax.pcolormesh(np.arange(matrix.shape[1]+1)-.5,np.arange(matrix.shape[0]+1)-.5,matrix,cmap=LinearSegmentedColormap.from_list('heat',['#edf7f4','#7fcac1','#105b65','#193348']),vmin=0,vmax=cap)
 for (i,j),val in np.ndenumerate(matrix):ax.text(j,i,f'{val:.1%}',ha='center',va='center',color='white' if val>.5*cap else B,weight='bold')
 ax.set_xticks(range(len(labels)),labels);ax.set_yticks(range(len(yl)),yl);ax.tick_params(length=0,pad=5);ax.set_title(title)
r=feature('profiles').query('year==2023')
heat(a[0],r.query('group=="burdens"'),['0','1','2','3+'],['0','1','2','3+'],'Conditions by difficulty count',.55)
a[0].set_xlabel('Difficulties');a[0].set_ylabel('Conditions')
heat(a[1],r.query('group=="age_sex"'),['Male','Female'],['45–54','55–64','65–74','75+'],'Age by recorded sex',.18)
save('heat')
f,a=frame(h=3.1)
x=feature('pca').query('fold==0')
a[0].plot(x.component,x.cumulative*100,'o-',color=G,ms=4);a[0].axhline(90,color=O,ls='--');a[0].axvline(20,color=B,ls=':');a[0].set(title='Variance retained',xlabel='Number of components',ylabel='Cumulative variance (%)',ylim=(0,105))
m=read('analysis/features/rerun/results/loadings.csv').set_index('Unnamed: 0')
m=m.loc[m.PC1.abs().nlargest(6).index].iloc[:,:5]
a[1].invert_yaxis();im=a[1].pcolormesh(np.arange(6)-.5,np.arange(7)-.5,m,cmap='RdBu_r',vmin=-.8,vmax=.8)
a[1].set_xticks(range(5),m.columns);a[1].set_yticks(range(6),m.index);a[1].set_title('Loadings of six leading inputs');f.colorbar(im,ax=a[1]).solids.set_rasterized(False)
save('pca')
f,a=frame(h=3.1)
r=feature('importance').query("model=='Base'").nlargest(7,'shap')
a[0].barh(r.feature,r.shap,color=G);a[0].invert_yaxis();a[0].set(title='Mean absolute SHAP',xlabel='Original log-odds scale')
ss=read('rerun/signed_contributions.csv').pivot(index='feature',columns='cell',values='mean_logit_contribution').loc[r.feature]
for k,col,y,label in [('FN',O,-.16,'Missed case'),('TP',G,.16,'Detected case')]:
 a[1].barh(np.arange(7)+y,ss[k],color=col,height=.32,label=label)
a[1].set_yticks(range(7),r.feature);a[1].invert_yaxis();a[1].axvline(0,color=B,lw=.7);a[1].set(title='Signed contributions among cases',xlabel='Calibrated log-odds scale')
a[1].legend(fontsize=10.5,loc='lower right',frameon=False)
save('explain')
f,a=frame(h=3.7)
s=read('rerun/bias.csv').query("method=='Selected'").iloc[[6,7,8,10,11,12,13,15,16]]
for ax,k,col in zip(a,['sensitivity','specificity'],[G,B]):
 ax.errorbar(s[k],range(len(s)),xerr=s[k]-s[k+'_lo'],fmt='o',capsize=3,color=col);ax.set_yticks(range(len(s)),s.group);ax.invert_yaxis();ax.grid(axis='x',color='#dfe9ed');ax.set_xlim(0,1);ax.set_title(k.title());ax.xaxis.set_major_formatter(mpl.ticker.PercentFormatter(1,0))
save('bias')
''')

# %% 57  Project/tests/check_audit.py
SOURCES['Project/tests/check_audit.py'] = ("bd4ba60b58421c6b997e9e0cc66b324f5a6be2f4304668b33a487b1238fc24ab", r'''from pathlib import Path
import pandas as pd,numpy as np
r=Path(__file__).resolve().parents[1]/"results"
b=pd.read_csv(r/"bias.csv")
c=pd.read_csv(r/"bias_contrasts.csv")
s=pd.read_csv(r/"signed_contributions.csv")
assert len(b)==51 and len(c)==36 and len(s)==72
assert not b.duplicated(['method','dimension','group']).any()
g=b.groupby(['method','dimension'])
assert g.ngroups==15 and g.n.sum().eq(288978).all() and g.cases.sum().eq(40709).all()
for k in ['gap','sensitivity','specificity','precision','brier']:
    assert ((b[k+'_lo']<=b[k]) & (b[k]<=b[k+'_hi'])).all()
t=b[b.method=='Selected'].set_index('group')
for row in c.itertuples():
    np.testing.assert_allclose(t.loc[row.group,row.metric]-t.loc[row.reference,row.metric],row.delta,atol=1e-10)
assert (c.holm>=c.p-1e-12).all() and c.holm.between(0,1).all()
assert s.groupby('cell').n.nunique().eq(1).all() and s.groupby('cell').n.first().sum()==20000
assert s.groupby('cell').feature.nunique().eq(18).all()
print("PASS | 51 profiles, 36 differences, 68 contributions and 4 intercepts")
''')

# %% 58  Project/tests/compare_run.py
SOURCES['Project/tests/compare_run.py'] = ("1b759d587f756dace7706037b447d576d05e79df5f7761eb3877fc3827e50a70", r'''from pathlib import Path
import numpy as np,pandas as pd
import os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
rows=[]
for key,a,b,files in [('benchmark','analysis/benchmark/results/benchmark','analysis/benchmark/code/RESULTS/benchmark',['metrics']),('calibration','analysis/calibration/results','analysis/calibration/rerun/results',['temporal','thresholds']),('features','analysis/features/results','analysis/features/rerun/results',['models']),('audit','results','rerun',['bias','bias_contrasts','signed_contributions'])]:
 for f in files:
    frames=[pd.read_csv(Path(d)/(f+'.csv')) for d in (a,b)]
    if f=='metrics':
        frames=[x.set_index(['fold','arm','model','cut']).sort_index() for x in frames]
    aa,bb=frames
    assert aa.index.equals(bb.index) and aa.columns.equals(bb.columns)
    for c in aa:
        if c in ['shared_preparation_s','seconds','baseline_MiB','peak_MiB']:continue
        if aa[c].dtype=='object':
            assert aa[c].equals(bb[c]),c
            continue
        err=(aa[c]-bb[c]).abs().max()
        rows.append((key,f,c,len(aa),err))
        np.testing.assert_allclose(aa[c],bb[c],atol=1e-8,rtol=1e-10,equal_nan=True,err_msg=c)
df=pd.DataFrame(rows,columns=['phase','table','field','rows','max_absolute_difference'])
print(df.groupby('phase').max_absolute_difference.max())
print(df[df.field.isin(['auc','ap','brier','raw_TP','raw_FN','raw_TN','raw_FP'])].head(7))
df.to_csv(root/'rerun/comparison.csv',index=False)
''')

# %% 59  Project/verify.py
SOURCES['Project/verify.py'] = ("2c0b39c5ace0acfa268505b4019930c7574597336a86544294a602b85e273015", r'''"""Check frozen evidence without fitting a model or downloading data."""
from pathlib import Path
import sys,subprocess,hashlib
root=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Run without -O')
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    h,name=line.split('  ',1)
    with (root/name).open('rb') as handle:
        if hashlib.file_digest(handle,'sha256').hexdigest()!=h: raise ValueError(name)
print("PASS | SHA-256 inventory",flush=True)
for script in ['analysis/benchmark/check.py','analysis/calibration/verify.py','analysis/features/verify.py','tests/check_audit.py']:
    p=root/script
    subprocess.run([sys.executable,p.name],cwd=p.parent,check=True)
''')

# %% 60  Windows-Audit/bias.py
SOURCES['Windows-Audit/bias.py'] = ("8786b381b26867fb7fc0d6c64eb23655815780fb7c955f5abc66c791ef50e8ea", r'''"""Audit the Phase 1 operating rule from its out-of-sample scores. No respondent output."""
from pathlib import Path
import numpy as np,pandas as pd,sys,zipfile,os,json
from scipy.special import expit,logit
from scipy.stats import norm
from sklearn.metrics import roc_auc_score
cal,feat,raw,dest=map(Path,sys.argv[1:5])
dest.mkdir(exist_ok=True,parents=True)
t=pd.read_pickle(feat/'private/2023.pkl')
d=np.load(cal/'private/benchmark/design.npz')
assert np.array_equal(d['idx'],t.index) and np.array_equal(d['z'],t.Y)
y=d['z'];w=d['q']/d['q'].mean()
n=d['nstr'];idx=d['iv'][d['idx']]
def se(x):
 a=np.bincount(idx,weights=x,minlength=len(n));b=np.bincount(idx,weights=x*x,minlength=len(n))
 return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def est(x,u):
 a=np.average(x,weights=u)
 return a,u*(x-a)/u.sum()
with zipfile.ZipFile(raw/'LLCP2023ASC.zip') as z,z.open(z.namelist()[0]) as f:
 race=np.fromiter((int(row[1470:1472]) for row in f),int)
assert np.bincount(race)[1:].tolist()==[321255,33461,12244,6930,43382,16051]
race=race[t.index]
imp=t.iloc[:,:17].isna().any(axis=1).to_numpy()
com=t[['Stroke','Arthritis','Depression','Diabetes']].sum(axis=1,skipna=False).to_numpy()
grp={'Recorded or imputed ethnicity':dict(zip(['White NH','Black NH','Asian NH','AI/AN NH','Hispanic','Other NH'],[race==i for i in range(1,7)])),'Clinical burden':{'0 conditions':com==0,'1 condition':com==1,'2+ conditions':com>=2,'Incomplete history':np.isnan(com)},'Feature availability':{'Complete':~imp,'Missing input':imp},'Mobility':{'No difficulty':t.Walking.values==0,'Difficulty':t.Walking.values==1,'Unreported':t.Walking.isna().values},'Recorded sex':{'Male':d['sex']==0,'Female':d['sex']==1}}
config=json.loads((dest/'platt_check.json').read_text())
cut=json.loads((cal/'results/policy.json').read_text())['threshold']
p0=np.load(cal/'private/benchmark/checkpoints/0_raw_XGB.npy')
p=expit(config['intercept']+config['slope']*logit(np.clip(p0,1e-7,1-1e-7)))
assert config['model']=='raw_XGB' and abs(config['cut']-cut)<1e-12
refs=pd.read_csv(cal/'results/thresholds.csv').query("tag=='raw_XGB'").set_index(['calibration','policy'])
np.testing.assert_array_equal(d['q'],t.Weight)
assert np.isfinite(p).all() and np.isfinite(w).all() and (w>0).all()

rows=[];tests=[]
for method,prob,c in [('Uncalibrated',p0,.2),('Platt at fixed cutoff',p,.2),('Selected',p,cut)]:
 h=(prob>=c).astype(int)
 refrow=refs.loc['original' if method=='Uncalibrated' else 'platt','f1_opt' if method=='Selected' else 'fixed']
 np.testing.assert_array_equal(np.bincount(2*y.astype(int)+h,minlength=4),refrow[['raw_tn','raw_fp','raw_fn','raw_tp']].to_numpy(float))
 for typ,groups in grp.items():
  assert np.all(np.sum(list(groups.values()),axis=0)==1)
  ref={}
  for label,m in groups.items():
   u=w*m
   cells=np.bincount((2*y.astype(int)+h)[m],minlength=4)
   r=dict(tn=cells[0],fp=cells[1],fn=cells[2],tp=cells[3],cut=c,method=method,dimension=typ,group=label,n=m.sum(),cases=y[m].sum(),share=u.sum()/w.sum(),missing=np.average(imp,weights=u),auc=roc_auc_score(y[m],prob[m],sample_weight=w[m]))
   for key,x,v in [('prevalence',y,u),('gap',prob-y,u),('sensitivity',h,y*u),('specificity',1-h,(1-y)*u),('precision',y,h*u),('flagged',h,u),('brier',(prob-y)**2,u)]:
    val,ic=est(x,v);s=se(ic)
    r.update({key:val,key+'_lo':val-1.96*s,key+'_hi':val+1.96*s})
    if label==next(iter(groups)):ref[key]=(val,ic)
    elif method=='Selected' and key in ('sensitivity','specificity','gap'):
     diff=val-ref[key][0];sd=se(ic-ref[key][1])
     tests.append(dict(dimension=typ,group=label,reference=next(iter(groups)),metric=key,delta=diff,lo=diff-1.96*sd,hi=diff+1.96*sd,p=2*norm.sf(abs(diff)/sd)))
   rows.append(r)
x=pd.DataFrame(rows)
a=pd.DataFrame(tests).sort_values('p')
a['holm']=np.minimum(1,np.maximum.accumulate(a.p.values*np.arange(len(a),0,-1)))
x.to_csv(dest/'bias.csv',index=False);a.to_csv(dest/'bias_contrasts.csv',index=False)
print(x.query("method=='Selected'")[['group','n','cases','missing','prevalence','gap','sensitivity','specificity','precision']].round(4).to_string(index=False))
''')

# %% 61  Windows-Audit/explain.py
SOURCES['Windows-Audit/explain.py'] = ("494147d2e216073d8345cb51ba03acbc75190e452c58aedf44aee8335ac1a4d4", r'''"""Generate aggregate, signed local SHAP profiles for model errors."""
from pathlib import Path
import sys,os,json
cal,feat,dest=[Path(i).resolve() for i in sys.argv[1:4]]
sys.path.insert(0,str(feat))
from shared import *
X,V=impute(D,T)
xa=X[base].to_numpy(float)
scaler=StandardScaler().fit(xa)
m=model(42).fit(scaler.inverse_transform(scaler.transform(xa)),y,sample_weight=np.ones(len(y)))
s=m.predict_proba(V[base].to_numpy(float))[:,1]
np.testing.assert_array_equal(s,np.load(cal/'private/benchmark/checkpoints/0_raw_XGB.npy'))
co=json.loads((dest/'platt_check.json').read_text())
p=expit(co['intercept']+co['slope']*logit(np.clip(s.astype(float),1e-7,1-1e-7)))
t=json.loads((cal/'results/policy.json').read_text())['threshold']
ii=np.random.default_rng(502).choice(len(z),20000,replace=False)
dm=xgb.DMatrix(V[base].iloc[ii].to_numpy(float),nthread=2)
bo=m.get_booster()
phi=bo.predict(dm,pred_contribs=True).astype(float)
assert np.allclose(phi.sum(1),bo.predict(dm,output_margin=True),atol=1e-4)
raw_mean=np.average(abs(phi[:,:-1]),axis=0,weights=q[ii])
pd.DataFrame(dict(feature=base,shap=raw_mean)).to_csv(dest/'selected_importance.csv',index=False)
phi*=co['slope'];phi[:,-1]+=co['intercept']
assert np.max(abs(expit(phi.sum(1))-p[ii]))<.0001
res=float(np.max(abs(expit(phi.sum(1))-p[ii])))
print('Exact checkpoint match for',len(s),'scores. Max probability residual',res)
rows=[]
for k in range(4):
 mask=(2*z[ii]+(p[ii]>=t))==k
 vals=np.average(phi[mask],axis=0,weights=q[ii][mask])
 for col,val in zip(base+['Intercept'],vals):rows.append(dict(mean_margin=np.average(logit(p[ii][mask]),weights=q[ii][mask]),cell=['TN','FP','FN','TP'][k],n=mask.sum(),feature=col,mean_logit_contribution=val))
pd.DataFrame(rows).to_csv(dest/'signed_contributions.csv',index=False)
print('SHAP sum check passed')
''')

# %% 62  Windows-Audit/plots.py
SOURCES['Windows-Audit/plots.py'] = ("08201b5e10e48cf1a5c1838d6f49d294fedf6ec2c1a4bc0f32b2ca7eaf483080", r'''from pathlib import Path
import numpy as np, pandas as pd,matplotlib.pyplot as plt,matplotlib as mpl,os,sys,json
from sklearn.metrics import roc_curve,precision_recall_curve
from scipy.special import expit,logit
from matplotlib.colors import LinearSegmentedColormap
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titleweight':'bold','axes.titlepad':10,'axes.titlecolor':'#153849','xtick.color':'#244356','ytick.color':'#244356'})
G='#117A69';B='#193E59';O='#BC591B';L='#ABC9D9'
cal,feat,dest=map(Path,sys.argv[1:4])
root=dest/'figures';root.mkdir(parents=True,exist_ok=True)
def frame(n=2,h=3.3,**kw):return plt.subplots(1,n,figsize=(10,h),layout='constrained',**kw)
def save(name):
 for ext in ['svg','pdf','png']:plt.savefig(root/(name+'.'+ext),dpi=200,bbox_inches='tight',pad_inches=.09)
 plt.close()
def bars(ax,names,x,title,col=G,percent=True):
 yy=np.arange(len(names))
 v=ax.barh(yy,x,color=col,height=.57)
 ax.bar_label(v,labels=[f'{t:.1%}' if percent else f'{t:,.0f}' for t in x],padding=4,fontsize=9)
 ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xticks([]);ax.tick_params(length=0);ax.set_xlim(0,max(x)*1.34);ax.set_title(title)
def read(s):return pd.read_csv(s)
def get(s):return read(cal/'results'/(s+'.csv'))
def feature(s):return read(feat/'results'/(s+'.csv'))
def orig(s):return read(dest/'baseline'/(s+'.csv'))
f,a=frame(h=2.75)
bars(a[0],['All 2020','Eligible 2020','All 2023','Eligible 2023'],[401958,260037,433323,288978],'Survey responses before and after selection',[L,G,L,G],False)
r=orig('missing').query('Year==2023').nlargest(5,'Fraction')
bars(a[1],r.Feature,r.Fraction,'Missing inputs before imputation, 2023',B)
save('cohort')
f,a=frame(h=2.8)
b=read(dest/'benchmark/training_balance.csv').query('fold==0')
b=b.set_index("arm").loc["survey raw weighted ROS RUS SMOTENC".split()]
for ax,cols,title in zip(a,[['n0','n1'],['w0','w1']],['Training records','Relative training weight']):
 y=np.arange(6);v=b[cols[1]]/(b[cols[0]]+b[cols[1]])
 ax.barh(y,np.ones(6),color='#dee9ee',height=.72);ax.barh(y,v,color=G,height=.72)
 for j,z in enumerate(v):ax.text(z+.02,j,f'{z:.1%}',va='center',fontsize=9,color=B)
 ax.set_yticks(y,['Survey','Unweighted','Class weights','ROS','RUS','SMOTENC']);ax.invert_yaxis();ax.set_xticks([]);ax.tick_params(length=0);ax.set_title(title)
save('balance')
f,a=frame(3,3.25)
d=np.load(cal/'private/benchmark/design.npz')
z=d['z'];w=d['q']
s=np.load(cal/'private/benchmark/checkpoints/0_raw_XGB.npy')
c=json.load(open(dest/'platt_check.json'));p=expit(c['intercept']+c['slope']*logit(np.clip(s,1e-7,1-1e-7)))
x,y,_=roc_curve(z,p,sample_weight=w)
u,v,_=precision_recall_curve(z,p,sample_weight=w)
for ax,title,xlab,ylab in zip(a,['ROC','Precision and recall','Calibration'],['False-positive rate','Recall','Mean score'],['Sensitivity','Precision','Observed share']):
 ax.set(xlim=(0,1),ylim=(0,1),xlabel=xlab,ylabel=ylab,title=title);ax.grid(color='#e9eff2');ax.tick_params(length=0)
a[0].plot([0,1],[0,1],'--',color=L);a[0].plot(x,y,color=G,lw=2)
a[1].axhline(np.average(z,weights=w),ls='--',color=L);a[1].plot(v,u,color=B,lw=2)
a[2].plot([0,1],[0,1],'--',color=L)
for k,col in [('original',O),('platt',G)]:
 t=get('reliability').query('tag=="raw_XGB" and calibration==@k')
 a[2].plot(t.loc[t.n>0,'predicted'],t.loc[t.n>0,'observed'],'o-',ms=4,color=col,label=k.title())
a[2].legend(frameon=False,fontsize=8,loc='upper left')
save('performance')
f,a=frame(3,2.9)
t=get('thresholds').query('tag=="raw_XGB" and (calibration=="platt" or (calibration=="original" and policy=="fixed"))')
assert list(t.policy)==['fixed','fixed','f1_opt','youden','sens80']
for ax,k,label in zip(a,['recall','specificity','precision'],['Sensitivity','Specificity','Precision']):
 bars(ax,['Raw 0.20','Platt 0.20','Platt F1','Platt Youden','Platt 80% target'],t[k],label,[O,G,G,B,B])
save('cutoffs')
f,a=frame(h=3.35)
def heat(ax,x,labels,yl,title,cap):
 matrix=x.sort_values('level').prevalence.to_numpy().reshape(len(yl),len(labels))
 ax.invert_yaxis();ax.pcolormesh(np.arange(matrix.shape[1]+1)-.5,np.arange(matrix.shape[0]+1)-.5,matrix,cmap=LinearSegmentedColormap.from_list('heat',['#edf7f4','#7fcac1','#105b65','#193348']),vmin=0,vmax=cap)
 for (i,j),val in np.ndenumerate(matrix):ax.text(j,i,f'{val:.1%}',ha='center',va='center',color='white' if val>.5*cap else B,weight='bold')
 ax.set_xticks(range(len(labels)),labels);ax.set_yticks(range(len(yl)),yl);ax.tick_params(length=0,pad=5);ax.set_title(title)
r=feature('profiles').query('year==2023')
heat(a[0],r.query('group=="burdens"'),['0','1','2','3+'],['0','1','2','3+'],'Eight conditions by difficulty count',.55)
a[0].set_xlabel('Difficulties');a[0].set_ylabel('Conditions')
heat(a[1],r.query('group=="age_sex"'),['Male','Female'],['45–54','55–64','65–74','75+'],'Age by recorded sex',.18)
save('heat')
f,a=frame(h=3.1)
x=feature('pca').query('fold==0')
a[0].plot(x.component,x.cumulative*100,'o-',color=G,ms=4);a[0].axhline(90,color=O,ls='--');a[0].axvline(20,color=B,ls=':');a[0].set(title='Variance retained',xlabel='Number of components',ylabel='Cumulative variance (%)',ylim=(0,105))
m=read(feat/'results/loadings.csv').set_index('Unnamed: 0')
m=m.loc[m.PC1.abs().nlargest(6).index].iloc[:,:5]
a[1].invert_yaxis();im=a[1].pcolormesh(np.arange(6)-.5,np.arange(7)-.5,m,cmap='RdBu_r',vmin=-.8,vmax=.8)
a[1].set_xticks(range(5),m.columns);a[1].set_yticks(range(6),m.index);a[1].set_title('Loadings of six leading PC1 inputs');f.colorbar(im,ax=a[1]).solids.set_rasterized(False)
save('pca')
f,a=frame(h=3.1)
r=read(dest/'selected_importance.csv').nlargest(7,'shap')
a[0].barh(r.feature,r.shap,color=G);a[0].invert_yaxis();a[0].set(title='Mean absolute SHAP',xlabel='Original log-odds scale')
ss=read(dest/'signed_contributions.csv').pivot(index='feature',columns='cell',values='mean_logit_contribution').loc[r.feature]
for k,col,y,label in [('FN',O,-.16,'Missed case'),('TP',G,.16,'Detected case')]:
 a[1].barh(np.arange(7)+y,ss[k],color=col,height=.32,label=label)
a[1].set_yticks(range(7),r.feature);a[1].invert_yaxis();a[1].axvline(0,color=B,lw=.7);a[1].set(title='Signed contributions among cases',xlabel='Calibrated log-odds scale')
a[1].legend(fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.22),ncol=2,frameon=False)
save('explain')
f,a=frame(h=6.5)
s=read(dest/'bias.csv').query("method=='Selected'")
for ax,k,col in zip(a,['sensitivity','specificity'],[G,B]):
 ax.errorbar(s[k],range(len(s)),xerr=s[k]-s[k+'_lo'],fmt='o',capsize=3,color=col);ax.set_yticks(range(len(s)),s.group);ax.invert_yaxis();ax.grid(axis='x',color='#dfe9ed');ax.set_xlim(0,1);ax.set_title(k.title());ax.xaxis.set_major_formatter(mpl.ticker.PercentFormatter(1,0))
save('bias')
''')

# %% 63  Windows-Audit/verify.py
SOURCES['Windows-Audit/verify.py'] = ("d8aa485331e7ee96764bd7311538aa8f11a7215f71177b553ce6e6eecce624ca", r'''import sys,json,zipfile
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import norm
cal,feat,out=map(Path,sys.argv[1:4])
def eq(x,y,t=1e-8): np.testing.assert_allclose(np.asarray(x,float),np.asarray(y,float),atol=t,rtol=0)
def read(n):
 a=pd.read_csv(out/(n+'.csv'))
 assert np.isfinite(a.select_dtypes('number')).all().all(),n
 return a
b=read('bias');c=read('bias_contrasts');s=read('signed_contributions');i=read('selected_importance')
assert (len(b),len(c),len(s),len(i))==(51,36,72,17)
assert not b.duplicated(['method','dimension','group']).any()
assert not c.duplicated(['dimension','group','metric']).any()
ref=pd.read_csv(cal/'results/thresholds.csv').query("tag=='raw_XGB'").set_index(['calibration','policy'])
assert b.groupby(['method','dimension']).ngroups==15
for (method,dim),r in b.groupby(['method','dimension']):
 f=ref.loc['original' if method=='Uncalibrated' else 'platt','f1_opt' if method=='Selected' else 'fixed']
 eq(r.cut,f.cut);eq(r.share.sum(),1)
 eq(r[['tn','fp','fn','tp']].sum(),f[['raw_tn','raw_fp','raw_fn','raw_tp']])
 eq(r.n,r.tn+r.fp+r.fn+r.tp);eq(r.cases,r.tp+r.fn)
 eq(r.n.sum(),288978);eq(r.cases.sum(),40709)
 eq(np.average(r.sensitivity,weights=r.share*r.prevalence),f.recall)
 eq(np.average(r.specificity,weights=r.share*(1-r.prevalence)),f.specificity)
 eq(np.average(r.precision,weights=r.share*r.flagged),f.precision)
 eq(np.average(r.flagged,weights=r.share),f.alert)
x=b.query("method=='Selected'").set_index(['dimension','group'])
for row in c.itertuples():
 v=x.loc[(row.dimension,row.group),row.metric]-x.loc[(row.dimension,row.reference),row.metric]
 eq(v,row.delta);eq(v,(row.lo+row.hi)/2)
 eq(row.p,2*norm.sf(abs(v)*3.92/(row.hi-row.lo)))
eq(c.holm,np.minimum(1,np.maximum.accumulate(c.p.to_numpy()*np.arange(36,0,-1))))
assert set(s.cell)=={'TN','FP','FN','TP'} and i.feature.nunique()==17 and (i.shap>=0).all()
assert s.groupby('cell').n.first().sum()==20000
for cell,r in s.groupby('cell'):
 assert set(r.feature)==set(i.feature)|{'Intercept'} and r.n.nunique()==1 and r.n.min()>0
 eq(r.mean_logit_contribution.sum(),r.mean_margin,1e-4)
for name in ['bias','balance','cohort','cutoffs','explain','heat','pca','performance']:
 for ext in ['png','svg','pdf']:
  assert (out/'figures'/(name+'.'+ext)).stat().st_size>1000
print('PASS | 51 subgroup rows, 36 Holm-adjusted contrasts, 68 SHAP contributions, 4 intercepts, 8 figures')
''')

# %% 64  Windows-Check/evidence/audit.py
SOURCES['Windows-Check/evidence/audit.py'] = ("d9448afa7ce555333f44db0f55e3530cb36226feaba7384b5e9b6db3f0fbcf88", r'''from pathlib import Path
import json,hashlib,zipfile,pandas as pd,numpy as np
c=Path('Project/analysis/benchmark/code')
w=Path('partial')
r=c/'reference/tables'
a=zipfile.ZipFile('../upload/Falls-PARTIAL.zip')
print('CRC',a.testzip(),len(a.namelist()))
for line in (w/'SHA256SUMS.txt').read_text().splitlines():
 h,k=line.split('  ',1)
 assert hashlib.sha256((w/k).read_bytes()).hexdigest()==h
assert len((w/'SHA256SUMS.txt').read_text().splitlines())==len(a.namelist())-1
for k,h in json.loads((w/'INPUTS.json').read_text()).items():
 p=c/k.replace('\\','/')
 if not p.exists():p=Path('Original-Data')/k
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h,k
print('hashes OK',len(json.loads((w/'INPUTS.json').read_text())))
assert all((w/'baseline'/f'F{i:02}.{ext}').stat().st_size>1000 for i in range(1,13) for ext in ['pdf','svg','png'])
rows=[]; summary=[]
for f in sorted(r.glob('*.csv')):
 l=pd.read_csv(f);b=pd.read_csv(w/'baseline'/f.name)
 try:pd.testing.assert_frame_equal(l,b,check_exact=False,rtol=1e-5,atol=1e-7);status='PASS'
 except AssertionError: status='FAIL'
 assert l.shape==b.shape and l.dtypes.equals(b.dtypes)
 n=len(rows)
 for k in l:
  if not pd.api.types.is_numeric_dtype(l[k]):assert l[k].equals(b[k]);continue
  for i in np.where(~np.isclose(l[k],b[k],rtol=1e-5,atol=1e-7,equal_nan=True))[0]:
   rows.append([f.name,i,k,l[k][i],b[k][i],b[k][i]-l[k][i],str(l.iloc[i,:min(3,len(l.columns))].to_dict())])
 summary.append([f.name,status,len(l),len(rows)-n])
df=pd.DataFrame(rows,columns=['table','index0','column','reference','Windows','delta','row context'])
df.to_csv('evidence/differences.csv',index=False)
s=pd.DataFrame(summary,columns=['table','strict_test','rows','different_cells'])
s.to_csv('evidence/summary.csv',index=False);print(s.to_string(index=False))
print(df.groupby(['table','column']).delta.agg(['size','min','max']))
for k in ['metrics','thresholds']:
 print(pd.read_csv(w/'baseline'/f'{k}.csv').tail(4))
for p in [c.parent/'results/baseline',w/'baseline']:
 model=json.loads((p/'model.json').read_text())['learner']['gradient_booster']['model']['trees']
 if p==w/'baseline':
  for k in ['split_indices','split_conditions','left_children']:
   print(k,next((i for i in range(len(model)) if model[i][k]!=old[i][k]),None))
 old=model
''')

# %% 65  Windows-Check/evidence/experiment.py
SOURCES['Windows-Check/evidence/experiment.py'] = ("90376eeb8e5536a6263501dbe064260226245bbff48e45016f4bc486c18c618d", r'''from pathlib import Path
here0=Path.cwd()
code=here0/'Project/analysis/benchmark/code'
src=code/'Falls.py'
exec(src.read_text().split('params = {}')[0])
win=xgb.XGBClassifier()
win.load_model(here0/'partial/baseline/model.json')
pred=win.predict_proba(tem[features].fillna(med).values)[:,1].astype(float)
w=weights(tem)
for p in [pred,future[-1]]:
 print('temporal',roc_auc_score(tem.Y,p,sample_weight=w),sum(p>=.2),np.average(p,weights=w))
print('win temporal from CSV',pd.read_csv(here0/'partial/baseline/metrics.csv').iloc[-1].to_list())
for tag,d,probs in [('Internal',test,inside),('Temporal',tem,future)]:
 for j,p in enumerate(probs[:3]):
  for order in ['quicksort','stable','heapsort']:
   ids=np.array_split(np.argsort(p,kind=order),10)
   v=np.array([np.average(p[i],weights=weights(d)[i]) for i in ids])
   print(tag,names[j],len(np.unique(p)),order,v[0],*[np.isclose(v,pd.read_csv(path+'/calibration.csv').query('Cohort==@tag and Model==@nm',local_dict={'nm':names[j]}).Score.values,atol=1e-7,rtol=1e-5).sum() for path in [str(code/'reference/tables'),'partial/baseline']])
''')

# %% 66  Windows-Features/audit/check.py
SOURCES['Windows-Features/audit/check.py'] = ("9c7fa5d61c5fed8c54dd332981bead277f11d1ab08a5099d797e9719b09bf78a", r'''import sys,hashlib,json,zipfile
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import norm
out=Path(__file__).parent
win,lin,bench=map(zipfile.ZipFile,sys.argv[1:4])
assert win.testzip()==None
ref='Project/analysis/calibration/'
h=lambda a:hashlib.sha256(a).hexdigest()
orig=json.loads(win.read('reference-origin.json'))
assert h(bench.read('benchmark/metrics.csv'))==orig['windows'] and h(lin.read(ref+'source/reference.csv'))==orig['linux']
def table(k,a=win):
 return pd.read_csv(a.open(('' if a==win else ref)+'results/'+k+'.csv'),float_precision='round_trip')
D=table('development');T=table('temporal');B=table('thresholds');G=table('subgroups');R=table('reliability');C=table('contrasts');M=table('matched_platt');V=table('reproduction_deltas')
assert list(map(len,[D,T,B,G,C,M,V]))==[108,108,432,56,406,6,216]
assert V[['auc','ap','brier']].abs().max().max()<1e-8 and V.filter(regex='raw_').abs().max().max()==0
K=['tag','calibration']
for a in [win,lin]:
 l=json.loads(a.read(('' if a==win else ref)+'results/policy.json'))
 assert l['sha256']==h(a.read(('' if a==win else ref)+'results/development.csv'))
 top=table('development',a).nsmallest(3,'brier')
 best=top.iloc[0]
 assert (l['tag'],l['calibration'],l['threshold'])==(best.tag,best.calibration,best.f1_opt)
 print('Windows' if a==win else 'Linux',top[K+['brier','f1_opt']].to_string(index=False))
for name,keys in [('development',K),('temporal',K),('thresholds',K+['policy'])]:
 f=table(name).set_index(keys).sort_index();g=table(name,lin).set_index(keys).sort_index()
 assert f.index.equals(g.index) and f.index.is_unique
 pd.concat([f,g,f-g],axis=1,keys=['Windows','Linux','W_minus_L']).to_csv(out/(name+'-pairs.csv'))
 print(name,(f-g).abs().max().round(6).to_dict())
def same(a,b):np.testing.assert_allclose(a,b,atol=1e-10,rtol=1e-10,equal_nan=True)
for u in B.itertuples():assert u.cut==D.set_index(K).loc[(u.tag,u.calibration),u.policy]
for df in [B,G]:
 tn,fp,fn,tp=[df[k] for k in ['tn','fp','fn','tp']]
 for k,x in dict(recall=tp/(tp+fn),specificity=tn/(tn+fp),precision=tp/(tp+fp),f1=2*tp/(2*tp+fp+fn),f2=5*tp/(5*tp+4*fn+fp),mcc=(tp*tn-fp*fn)/np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))).items():same(df[k],x)
 same(df.raw_tp+df.raw_fn,df.cases if df is G else 40709)
 same(df.raw_tn+df.raw_fp,df.n-df.cases if df is G else 248269)
same(R.groupby(K).n.sum(),288978)
same(R.groupby(K).share.sum(),1)
same(T.set_index(K).sort_index().ece10,(abs(R.observed-R.predicted)*R.share).groupby([R.tag,R.calibration]).sum())
for _,u in C.groupby('family'):
 x=u[u.se>0]; same(x.p,2*norm.sf(abs(x.delta/x.se)))
for u in [M]+[v for _,v in C.groupby('family')]:
 x=u.sort_values('p');same(x.p_holm,np.minimum(1,np.maximum.accumulate(x.p.values*np.arange(len(x),0,-1))))
same(M.estimate-M.comparator,M.delta)
for row in M.itertuples():
 for key,v in [(row.candidate,row.estimate),(row.reference,row.comparator)]:
  tag,method=key.split('/')
  frame=T if row.metric=='brier' else B.query("policy=='f1_opt'")
  same(frame.set_index(K).loc[(tag,method),row.metric],v)
print('All aggregate checks passed')
''')

# %% 67  Windows-Features/audit/solver.py
SOURCES['Windows-Features/audit/solver.py'] = ("2c62f992cb9667235c4a1a4c2a6abf3e38a5b93966ef5eece180f91579b68ce8", r'''import os,sys,warnings
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from scipy.special import logit,expit
from scipy.optimize import root
p=Path(sys.argv[1])
base=p/'private/benchmark'
d=np.load(base/'design.npz')
w=d['w']/d['w'].mean();y=d['y']
for tag in ['raw_XGB','weighted_XGB']:
 x=np.empty(len(y))
 for i in range(1,6): x[d['ids']==i]=np.load(base/'checkpoints'/f'{i}_{tag}.npy')
 t=pd.read_csv(p/'results/development.csv').query("tag==@tag and calibration=='platt'").iloc[0].f1_opt
 a=logit(np.clip(x,1e-7,1-1e-7))
 b=logit(np.clip(np.load(base/'checkpoints'/f'0_{tag}.npy'),1e-7,1-1e-7))
 with warnings.catch_warnings(record=True) as msgs:
  warnings.simplefilter('always')
  lr=LogisticRegression(C=np.inf,max_iter=500,tol=1e-10).fit(a[:,None],y,sample_weight=w)
 def eq(v):
  r=(expit(v[0]+v[1]*a)-y)*w
  return [r.mean(),(a*r).mean()]
 sol=root(eq,[0,1])
 assert sol.success and np.max(np.abs(eq(sol.x)))<1e-8
 pred=lr.predict_proba(b[:,None])[:,1]
 alt=expit(sol.x[0]+sol.x[1]*b)
 print(tag,len(msgs),len(b),np.max(abs(pred-alt)),np.sum((pred>=t)!=(alt>=t)))
''')

# %% 68  Windows-Next/proof/audit.py
SOURCES['Windows-Next/proof/audit.py'] = ("a9dab3e43d78a2d8617c41b1bc122f4c2b3e11f653e44d45a838667849b10cc5", r'''import sys,zipfile,itertools
from pathlib import Path
import pandas as pd,numpy as np
z,ref,first=map(zipfile.ZipFile,sys.argv[1:4])
assert z.testzip()==None
out=Path(__file__).parent
def read(a,n):return pd.read_csv(a.open(n))
p='Project/analysis/benchmark/'
a=read(z,'benchmark/metrics.csv')
b=read(ref,p+'results/benchmark/metrics.csv')
keys=['fold','arm','model','cut']
grid=set(itertools.product(range(6),'survey raw weighted ROS RUS SMOTENC'.split(),'LR GNB CART XGB RF LGBM'.split(),[.1,.2,.3,.5]))
for f in [a,b]:
 assert len(f)==864 and set(f[keys].itertuples(index=False,name=None))==grid
 f.sort_values(keys,inplace=True,ignore_index=True)
for name in ['n_eval','events_eval','n_train','events_train']:assert (a[name]==b[name]).all()
for n in [n for n in z.namelist() if n.startswith('baseline/') and n.endswith('.csv')]:
 pd.testing.assert_frame_equal(read(z,n),read(first,n),check_exact=False,atol=1e-7,rtol=1e-5)
print('tables',sum(n.startswith('baseline/') and n.endswith('.csv') for n in z.namelist()))
a0=a.query('fold==0 and cut==0.2')
pd.testing.assert_frame_equal(a0.reset_index(drop=True),read(z,'benchmark/temporal.csv').sort_values(keys,ignore_index=True))
f=a.query('fold>0 and cut==0.2').groupby(['arm','model'])
assert f.n_eval.sum().eq(260037).all() and f.events_eval.sum().eq(36102).all()
assert a0.n_eval.eq(288978).all() and a0.events_eval.eq(40709).all()
cv=pd.read_csv(z.open('benchmark/cv_summary.csv'),header=[0,1],index_col=[0,1])
pd.testing.assert_frame_equal(f[list(cv.columns.get_level_values(0).unique())].agg(['mean','std']).sort_index(),cv.sort_index())
assert (a.raw_TP+a.raw_FN==a.events_eval).all() and (a.raw_FP+a.raw_TN==a.n_eval-a.events_eval).all()
tn,fp,fn,tp=[a[k] for k in ['TN','FP','FN','TP']]
n=tn+fp+fn+tp
np.testing.assert_allclose(n,a.n_eval)
rec=tp/(tp+fn);spec=tn/(tn+fp);ch=((tn+fp)*(tn+fn)+(tp+fn)*(tp+fp))/n**2
for k,v in dict(recall=rec,specificity=spec,precision=tp/(tp+fp),F1=2*tp/(2*tp+fp+fn),F2=5*tp/(5*tp+4*fn+fp),accuracy=(tp+tn)/n,balanced=(rec+spec)/2,GMean=np.sqrt(rec*spec),NPV=tn/(tn+fn),FNR=1-rec,FPR=1-spec,kappa=((tp+tn)/n-ch)/(1-ch),MCC=(tp*tn-fp*fn)/np.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn))).items():
 np.testing.assert_allclose(a[k],v,atol=1e-10,rtol=1e-10,equal_nan=True)
assert a.MCC.isna().equals((a.raw_TN+a.raw_FN==0)|(a.raw_TP+a.raw_FP==0))
print('MCC counts',a.MCC.isna().sum(),a0.MCC.isna().sum(),(a.raw_TN+a.raw_FN==0).sum())
m=a[keys].copy()
for k in ['auc','ap','brier','F1','MCC','recall','precision','specificity','raw_TN','raw_FP','raw_FN','raw_TP']:
 m[k+'_Windows']=a[k];m[k+'_Linux']=b[k];m[k+'_delta']=a[k]-b[k]
m.to_csv(out/'comparison.csv',index=False)
a[a.MCC.isna()].to_csv(out/'undefined_MCC.csv',index=False)
print(m.query('cut==.2').groupby('model')[['auc_delta','ap_delta','brier_delta','raw_TP_delta']].agg(lambda x:x.abs().max()))
print(m.query('cut==.2 and fold==0').filter(regex='delta').abs().max())
for frame in [a0,b.query('fold==0 and cut==.2')]:
 for k in ['auc','ap','brier','F1','MCC']:
  print(k,frame.loc[frame[k].idxmin() if k=='brier' else frame[k].idxmax(),['arm','model',k]].tolist())
print(a0[a0.MCC.isna()][['arm','model','raw_TP','raw_FP']])
for f in a,b:print(f.query("cut==0.2 and fold>0").groupby(['arm','model']).ap.mean().nlargest(3))
''')

# %% 69  Windows-Next/proof/light.py
SOURCES['Windows-Next/proof/light.py'] = ("6e1483ce002018631fe537cfdc5a06d4381612d51d28cac572c1cb71df5ab879", r"""import os,sys,warnings
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
path=Path(sys.argv[1]).resolve()
saved=pd.read_csv(ZipFile(sys.argv[2]).open('benchmark/temporal.csv'))
os.environ.update(FALLS_DATA=str(Path(sys.argv[3]).resolve()),RESULT_ROOT=str(Path('light-test').resolve()))
__file__=str(path)
text=path.read_text()
exec(text.split('            path=checkpoints/(tag+".csv")')[0]+'''
            if key!="LGBM":continue
            U,D=scaler.inverse_transform(A),V
            m.fit(U,b,sample_weight=u)
            with warnings.catch_warnings(record=True) as msg:
                warnings.simplefilter('always')
                p=m.predict_proba(D)[:,1]
            with warnings.catch_warnings(record=True) as named:
                warnings.simplefilter('always')
                p2=m.predict_proba(pd.DataFrame(D,columns=m.feature_name_))[:,1]
            row=saved[(saved.arm==arm)&(saved.model==key)].iloc[0]
            print(arm,len(msg),len(named),np.max(abs(p-p2)),roc_auc_score(z,p,sample_weight=q)-row.auc,average_precision_score(z,p,sample_weight=q)-row.ap,flush=True)
evaluate(dev,tem,0)
''')
""")

# %% 70  Windows-Recheck/Review-First.py
SOURCES['Windows-Recheck/Review-First.py'] = ("488e07d0d2cee65cce0053b5b0bfb2807dafd08bf982eb107fe214114908a13f", r'''"""Run with the paths of Features-Review.zip and Calibration-Review.zip, in order."""
from zipfile import ZipFile
from pathlib import Path
import numpy as np,pandas as pd,sys,hashlib,json
from scipy.stats import norm
a,b=[ZipFile(f) for f in sys.argv[1:]]
assert a.testzip()==b.testzip()==None
assert hashlib.sha256(b.read('results/temporal.csv')).hexdigest()==json.loads(a.read('design.json'))['temporal_sha256']
def get(k):return pd.read_csv(a.open('results/'+k+'.csv'),float_precision='round_trip')
p=get('pca')
assert set(p.fold)==set(range(6))
for k,v in p.groupby('fold'):
 assert np.isclose(v.variance.sum(),1) and len(v)==24
 assert v.loc[v.keep,'variance'].sum()>=.9 and v.loc[v.keep,'cumulative'].iloc[-2]<.9
 print('PCA',k,v.keep.sum(),v.loc[v.keep,'variance'].sum())
r=get('coefficients').iloc[:,1:].to_numpy()
np.testing.assert_allclose(r.T@r,np.eye(24),atol=1e-10)
np.testing.assert_allclose(r@np.diag(p[p.fold==0].variance*24)@r.T,get('correlations').iloc[:,1:],atol=1e-9)
for key,n in [('comparisons',36),('additive_interactions',6)]:
 v=get(key).sort_values('p')
 assert len(v)==n
 np.testing.assert_allclose(v.holm,np.minimum(1,np.maximum.accumulate(v.p.to_numpy()*np.arange(n,0,-1))),atol=1e-12)
j=get('joint_prevalence')
np.testing.assert_allclose(j.iloc[:,5]-j.iloc[:,4]-j.iloc[:,3]+j.iloc[:,2],j.additive_gap)
for year,n in [(2020,260037),(2023,288978)]:
 x=get('profiles').query("group=='age_sex' and year==@year")
 assert x.n.sum()==n and x.cases.sum()==(36102 if year==2020 else 40709)
print('Cohorts, PCA, joint rates and Holm calculations passed. Model results remain provisional.')
m=get('models').set_index('tag')
t=pd.read_csv(b.open('results/temporal.csv'),float_precision='round_trip').query("calibration=='platt'").set_index('tag')
for alg in ['LR','XGB']:
 for k in ['auc','ap','brier']:
  delta=m.loc[alg+'_Base',k]-t.loc['weighted_'+alg,k]
  print(alg,k,delta,'PASS' if abs(delta)<1e-7 else 'FAIL')
''')

# %% 71  Windows-Recheck/probe.py
SOURCES['Windows-Recheck/probe.py'] = ("c46c43dc84ea70dcfa3b1674a608f3b46f5df5551df065578a0c36d598cd977c", r'''"""Compare feature and calibration branches on identical records. Aggregates only."""
import os,sys,json
from pathlib import Path
root,cal,out=map(lambda v:Path(v).resolve(),sys.argv[1:4])
mode=sys.argv[4]
for key in ['MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[key]=mode
os.chdir(root)
import numpy as np,pandas as pd,xgboost as xgb
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
import csv
f=root/'private'
D,T=[pd.read_pickle(f/f'{k}.pkl') for k in (2020,2023)]
cols=list(D.columns[:17])
assert cols==json.loads((cal/'manifest.json').read_text())['features']
design=np.load(cal/'design.npz')
for key,v in [('y',D.Y),('z',T.Y),('w',D.Weight),('q',T.Weight),('ids',np.load(f/'folds.npy')),('idx',T.index)]:
 np.testing.assert_array_equal(design[key],v)
y=D.Y.to_numpy(int)
splits=list(StratifiedKFold(n_splits=5,shuffle=True,random_state=42).split(D,y))
with (out/f'threads-{mode}.csv').open('w',newline='') as s:
 writer=csv.writer(s)
 writer.writerow(['fold','n','feature_vs_calibration_max','refit_vs_feature_max','refit_vs_calibration_max','refit_vs_calibration_changed'])
 for i in range(6):
    a,b=splits[i-1] if i else (np.arange(len(y)),None)
    if i:np.testing.assert_array_equal(b,np.flatnonzero(design['ids']==i))
    tr=D.iloc[a];te=T if not i else D.iloc[b]
    med=tr[cols].median()
    for j in [1,3]+list(range(6,17)):
        if med.iloc[j] not in tr[cols[j]].dropna().unique():med.iloc[j]=tr[cols[j]].mode()[0]
    X=tr[cols].fillna(med).to_numpy(float)
    V=te[cols].fillna(med).to_numpy(float)
    m=StandardScaler().fit(X)
    U=m.inverse_transform(m.transform(X))
    u=len(a)/(2*np.bincount(y[a])[y[a]])
    model=xgb.XGBClassifier(n_estimators=160,max_depth=4,learning_rate=.05,min_child_weight=20,subsample=.9,colsample_bytree=.9,random_state=42+i,n_jobs=3,tree_method='hist')
    model.fit(U,y[a],sample_weight=u)
    p=model.predict_proba(V)[:,1].astype(float)
    old=np.load(f/f'{i}_XGB_Base.npy')
    c=np.load(cal/'checkpoints'/f'{i}_weighted_XGB.npy')
    assert p.shape==c.shape==old.shape and np.isfinite(p).all()
    row=[i,len(p),max(abs(old-c)),max(abs(p-old)),max(abs(p-c)),int((p!=c).sum())]
    writer.writerow(row);s.flush();print(mode,row,flush=True)
    if mode=='3':
        np.save(out/'private'/f'{i}_XGB_Base.npy',p)
        if i==0:model.save_model(out/'private/XGB_Base.ubj')
''')

# %% 72  Windows-Six/check_six.py
SOURCES['Windows-Six/check_six.py'] = ("c4ea56125e06176857eb89a6353c2d3ff7c707498cb1c63ababe034ee3f1ce7e", r'''from pathlib import Path
import numpy as np,pandas as pd,json
from scipy.special import logit,expit
out=Path(__file__).resolve().parent
cal=Path('analysis/calibration/rerun')
base=cal/'private/benchmark'
d=np.load(base/'design.npz')
def read(n,count):
 a=pd.read_csv(out/'results'/(n+'.csv'))
 assert len(a)==count and np.isfinite(a.select_dtypes('number')).all().all(),n
 return a
def close(x,y):np.testing.assert_allclose(x,y,atol=1e-8,rtol=0)
l=read('learning',25)
assert not l.duplicated(['fold','fraction']).any()
for i in range(1,6):
 a=l[l.fold==i]
 close(a.fraction,[.1,.25,.5,.75,1])
 close(a.n,np.floor(a.fraction*(d['ids']!=i).sum()))
assert l[['train','held']].apply(lambda v:v.between(0,1)).all().all()
s=read('sets',4)
assert set(zip(s.method,s.year))=={(k,j) for k in ['pooled','conditional'] for j in [2020,2023]}
close(s.both+s.single+s['empty'],1)
close(s['size'],2*s.both+s.single)
close(s.train,182025);close(s.cal,39006)
close(s.n,np.where(s.year==2020,39006,288978))
u=s[s.year==2023]
close(u.coverage,(u.positive*40709+u.negative*248269)/288978)
p=read('pairs',136)
assert len({frozenset(t) for t in zip(p['first'],p.second)})==136 and (p.strength>=0).all()
h=pd.read_csv(out/'results/dependence.csv')
assert set(h.feature)==set(p['first'])|set(p.second) and h.feature.nunique()==17
close(h.groupby('feature').n.sum(),5000)
r=read('risk',37*96)
c=read('calibration',37).set_index('model')
assert c.index.is_unique and set(c.index)==set(r.model)
for k,g in r.groupby('model'):
 close(g.target,np.arange(5,101)/100)
 assert (g.coverage+1e-10>=g.target).all() and g.coverage.is_monotonic_increasing
 assert (g.detected<=g.cases+1e-10).all() and g.error.between(0,1).all()
ref=pd.read_csv(cal/'results/thresholds.csv').query("tag=='raw_XGB' and calibration=='platt' and policy=='f1_opt'").iloc[0]
v=r.query("model=='Selected'").iloc[-1]
close(v.error,(ref.fp+ref.fn)/(ref.tn+ref.tp+ref.fp+ref.fn));close(v.detected,ref.recall)
a=json.loads((out/'results/platt_check.json').read_text())
close(a['cut'],ref.cut)
raw=np.load(base/'checkpoints/0_raw_XGB.npy').astype(float)
x=logit(np.clip(expit(a['intercept']+a['slope']*logit(np.clip(raw,1e-7,1-1e-7))),1e-6,1-1e-6))
b=c.loc['Selected']
e=expit(b.intercept+b.slope*x)-d['z']
for z in [e,e*x,expit(b.offset+x)-d['z']]:close(np.average(z,weights=d['q']),0)
diag=out/'diagnostics'
m=pd.read_csv(diag/'metrics.csv').set_index('configuration')
assert len(m)==37
close(pd.read_csv(diag/'histograms.csv').groupby('configuration').errors.sum().reindex(m.index),m.errors)
for folder,num in [(diag,18),(out/'figures',6)]:
 for ext in ['.svg','.pdf','.png']:
  files=list(folder.glob('*'+ext))
  assert len(files)==num and all(f.stat().st_size>0 for f in files),(folder,ext,len(files))
print('PASS | 37 configurations, 136 pairs, 17 dependence profiles, 25 learning fits, 4 prediction-set rows, 24 figures')
''')

# %% 73  Windows-Six/evaluate.py
SOURCES['Windows-Six/evaluate.py'] = ("0509ea643cb573f417856760e504946ad8d111f10cda0e735098ff4af89d638c", r'''"""Run from the project directory after python run.py full. Aggregate exports only."""
from pathlib import Path
import json,itertools
import numpy as np,pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy.special import logit,expit
from scipy.ndimage import gaussian_filter1d
from sklearn.metrics import roc_curve,precision_recall_curve,roc_auc_score,average_precision_score
from matplotlib.ticker import PercentFormatter
o=Path(__file__).resolve().parent/'diagnostics';o.mkdir(parents=True,exist_ok=True)
r=Path('analysis/calibration/rerun');b=r/'private/benchmark';r=r/'results'
a=np.load(b/'design.npz');y=a['z'].astype(int);w=a['q'].astype(float)
assert len(y)==288978 and y.sum()==40709 and w.min()>0
test=pd.read_csv(r/'temporal.csv').set_index(['tag','calibration'])
models=['LR','CART','RF','GNB','XGB','LGBM'];names=['Logistic regression','Decision tree','Random forest','Naive Bayes','XGBoost','LightGBM']
arms=['survey','raw','weighted','ROS','RUS','SMOTENC']
saved=pd.read_csv(r/'thresholds.csv').set_index(['tag','calibration','policy'])
sel=json.load(open(r/'policy.json'));cal=json.load(open(Path(__file__).resolve().parent/'results/platt_check.json'))
assert sel['tag']=='raw_XGB' and sel['policy']=='f1_opt' and sel['calibration']=='platt'
xp=np.arange(1,101)/100;bins=np.linspace(0,1,41)
summ=[];gain=[];hist=[];scores={};bad={};counts={};smooth={}
for arm,m in list(itertools.product(arms,models))+[('selected','XGB')]:
 k=arm+'_'+m;special=arm=='selected';tag=sel['tag'] if special else k;method='platt' if special else 'original'
 p=np.load(b/'checkpoints'/('0_'+tag+'.npy')).astype(float)
 if special:p=expit(cal['intercept']+cal['slope']*logit(np.clip(p,1e-7,1-1e-7)))
 assert np.isfinite(p).all() and p.min()>=0 and p.max()<=1
 ref=saved.loc[tag,method,'f1_opt' if special else 'fixed'];t=sel['threshold'] if special else .2
 pred=p>=t;err=pred!=y;cells=np.bincount(2*y+pred,minlength=4);tn,fp,fn,tp=cells
 assert np.array_equal(cells,ref[['raw_tn','raw_fp','raw_fn','raw_tp']].values.astype(int)),k
 z=test.loc[tag,method]
 auc=roc_auc_score(y,p,sample_weight=w);ap=average_precision_score(y,p,sample_weight=w);loss=np.average((p-y)**2,weights=w)
 assert np.max(np.abs(np.array([auc,ap,loss])-z[['auc','ap','brier']].values))<1e-6
 conf=np.where(pred,p,1-p)[err]
 q=np.argsort(-p,kind='stable');last=np.r_[p[q][:-1]!=p[q][1:],True]
 cx=np.r_[0,np.cumsum(w[q])[last]];cy=np.r_[0,np.cumsum((w*y)[q])[last]]
 g=np.interp(xp,cx/cx[-1],cy/cy[-1])
 for share,u in zip(xp,g):gain.append([k,share,u,u/share,u/share*np.average(y,weights=w)])
 h=np.histogram(conf,bins)[0];assert h.sum()==err.sum()
 for l,u,vv in zip(bins[:-1],bins[1:],h):hist.append([k,l,u,vv])
 if arm in ['survey','selected']:
  scores[k]=p;bad[k]=err;counts[k]=cells.reshape(2,2)
 smooth[k]=gaussian_filter1d(np.histogram(conf,np.linspace(0,1,501))[0].astype(float),7.5)*12.5
 summ.append([k,t,tn,fp,fn,tp,fp+fn,np.median(conf),np.median(p[err&pred]) if fp else np.nan,np.median(1-p[err&~pred]) if fn else np.nan,(conf>=.5).sum(),auc,ap,loss,ref.recall,ref.specificity,ref.precision,ref.f1,g[9],g[19],g[19]/.2])
df=pd.DataFrame(summ,columns='configuration threshold TN FP FN TP errors median_wrong median_FP median_FN errors_ge_half auc ap brier recall specificity precision f1 capture10 capture20 lift20'.split()).set_index('configuration');df.to_csv(o/'metrics.csv')
gain=pd.DataFrame(gain,columns=['configuration','fraction','capture','lift','precision']);gain.to_csv(o/'gain.csv',index=False)
hist=pd.DataFrame(hist,columns=['configuration','left','right','errors']);hist.to_csv(o/'histograms.csv',index=False)
keys=list(scores);base=keys[:6]
freq=sum(bad[k] for k in base)
pd.DataFrame([[i,int(sum((freq==i)&(y==0))),int(sum((freq==i)&(y==1)))] for i in range(7)],columns=['wrong_models','noncases','cases']).to_csv(o/'overlap.csv',index=False)
print(df.loc[keys].round(5).to_string(),flush=True)
mpl.rcParams.update({'font.family':'DejaVu Serif','font.size':13.5,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#698196','text.color':'#142E44','axes.labelcolor':'#142E44','xtick.color':'#28465A','ytick.color':'#28465A','xtick.major.size':0,'ytick.major.size':0,'svg.fonttype':'none','pdf.fonttype':42,'axes.titleweight':'bold','axes.titlepad':7})
green='#007747';navy='#11354C';red='#BB182F';blue='#1B5790'
def save(k):
 for ext in ['pdf','svg','png']:plt.savefig(o/(k+'.'+ext),dpi=175,facecolor='white')
 plt.close()
def grid(a):a.grid(axis='y',lw=.55,color='#DCE5EA');a.set_axisbelow(True)
def matrix(a,k,title):
 arr=counts[k];a.pcolormesh([0,1,2],[0,1,2],arr,cmap='Blues',vmin=0,vmax=249000,edgecolors='white',lw=1)
 a.set(ylim=(2,0),xticks=[.5,1.5],yticks=[.5,1.5],xticklabels=['Negative','Positive'],yticklabels=['0 or 1','2+'])
 for j,l in itertools.product(range(2),repeat=2):
  a.text(l+.5,j+.5,[['TN','FP'],['FN','TP']][j][l]+'\n'+format(arr[j,l],','),ha='center',va='center',fontsize=15,weight='bold',color='white' if arr[j,l]>138000 else navy)
 a.set_title(title,color=green if 'XGBoost' in title else navy)
def error(a,k,title):
 h=hist[hist.configuration==k];a.bar(bins[:-1],h.errors,width=.025,align='edge',color='#FF8A89',edgecolor='#932935',linewidth=.5)
 a.plot((np.arange(500)+.5)/500,smooth[k],lw=1.7,color=red);a.axvline(.5,ls='--',color=navy,lw=1.3)
 a.set(xlim=(0,1),xticks=np.linspace(0,1,5));a.set_title(title,color=green if 'XGBoost' in title else navy);grid(a)
for arm in arms:
 f,axes=plt.subplots(2,3,figsize=(10.8,6.35),layout='constrained')
 for a,k,title in zip(axes.flat,[arm+'_'+m for m in models],names):
  if k not in counts:counts[k]=df.loc[k,['TN','FP','FN','TP']].to_numpy(dtype=int).reshape(2,2)
  matrix(a,k,title)
 f.supxlabel('Model decision',fontsize=15);f.supylabel('Reported falls',fontsize=15);save('matrix-'+arm)

 f,axes=plt.subplots(2,3,figsize=(11,6.65),layout='constrained')
 for a,k,title in zip(axes.flat,[arm+'_'+m for m in models],names):error(a,k,title)
 f.supxlabel('Score assigned to the incorrect class',fontsize=15);f.supylabel('Error count',fontsize=15);save('errors-'+arm)
f,(a,c)=plt.subplots(1,2,figsize=(10.7,4.25),gridspec_kw={'width_ratios':[.88,1.22]},layout='constrained')
matrix(a,keys[-1],'Calibrated XGBoost');a.set(xlabel='Model decision',ylabel='Reported falls')
error(c,keys[-1],'Incorrect decisions');c.set(xlabel='Probability assigned to the wrong class',ylabel='Error count');save('chosen')
colors=['#1B4F93','#9D5923','#684A9E','#BD406E',green,'#DB8510']
for mode in ['ranking','capacity']:
 f,ax=plt.subplots(1,2,figsize=(10.6,4.6),layout='constrained')
 for j in [0,1,2,3,5,4]:
  k=base[j];p=scores[k];q=gain.query('configuration==@k')
  if mode=='ranking':
   xx,zz,_=roc_curve(y,p,sample_weight=w);pr,rc,_=precision_recall_curve(y,p,sample_weight=w)
   data=[(xx,zz),(rc[::-1],pr[::-1])]
  else:data=[(xp,q.capture.values),(xp,q.lift.values)]
  for a,(x,z) in zip(ax,data):
   ix=np.unique(np.linspace(0,len(x)-1,1500).astype(int));a.plot(x[ix],z[ix],lw=2.75 if j==4 else 1.5,color=colors[j],label=names[j])
 if mode=='capacity':
  for a,vv in zip(ax,['capture','lift']):a.plot(xp,gain.query("configuration=='selected_XGB'")[vv],color=navy,ls='--',lw=1.7,label='Selected rule')
 ax[0].plot([0,1],[0,1],ls=':',color='#798C9D');ax[1].axhline(np.average(y,weights=w) if mode=='ranking' else 1,ls=':',color='#798C9D')
 for j,a in enumerate(ax):
  a.set(xlim=(0,1),xlabel=(['False positive rate','Recall'][j] if mode=='ranking' else 'Share reviewed'),ylabel=(['Sensitivity','Precision'] if mode=='ranking' else ['Cases captured','Lift over random review'])[j]);grid(a)
  if j==0 or mode=='ranking':a.set_ylim(0,1.01)
  else:a.set_ylim(bottom=0)
 ax[0].legend(loc='lower right',fontsize=10.7,frameon=False);save(mode)
f,ax=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
for a,field,title,fmt in zip(ax,['auc','brier'],['AUROC','Brier loss'],['.4f','.4f']):
 mat=df[field].values[:36].reshape(6,6)
 a.pcolormesh(np.arange(7),np.arange(7),mat,cmap='Blues' if field=='auc' else 'Blues_r',edgecolors='white')
 a.set(xticks=np.arange(6)+.5,xticklabels=['LR','CART','RF','GNB','XGB','LGBM'],yticks=np.arange(6)+.5,yticklabels=['Survey','Raw','Weighted','ROS','RUS','SMOTENC'] if a==ax[0] else [],ylim=(6,0));a.tick_params(labelsize=11);a.set_title(title)
 for j,l in itertools.product(range(6),repeat=2):
  v0=(mat[j,l]-mat.min())/np.ptp(mat);dark=v0>.61 if field=='auc' else v0<.39
  a.text(l+.5,j+.5,format(mat[j,l],fmt),ha='center',va='center',fontsize=10.8,color='white' if dark else navy)
save('sweep')
f,(a,c)=plt.subplots(1,2,figsize=(11,4.85),layout='constrained')
rel=pd.read_csv(r/'reliability.csv')
for j,k in enumerate(keys):
 tag=k if j<6 else sel['tag'];method='original' if j<6 else 'platt'
 z=test.loc[tag,method];col=colors[j] if j<6 else navy
 a.errorbar(z.auc,6-j,xerr=[[z.auc-z.auc_lo],[z.auc_hi-z.auc]],lw=2.5,capsize=5,color=col,fmt='o',markersize=6)
 rr=rel.query("tag==@tag and calibration==@method and n>0")
 c.plot(rr.predicted,rr.observed,'o--' if j==6 else 'o-',ms=3.5,lw=1.9,color=col)
a.set_yticks(range(7),(names+['Selected model'])[::-1]);a.set_xticks([.76,.77,.78,.79]);a.set(xlabel='AUROC',ylim=(-.6,6.6));a.grid(axis='x',lw=.6,color='#DCE5EA')
for label,col in zip(a.get_yticklabels(),(colors+[navy])[::-1]):label.set_color(col)
c.plot([0,1],[0,1],ls=':',lw=1.3,color='#374958');c.set(xlim=(0,1),ylim=(0,1),xlabel='Mean score',ylabel='Observed proportion');grid(c)
a.set_title('Pointwise 95% intervals');c.set_title('Calibration by score bin')
save('uncertainty')
f,a=plt.subplots(figsize=(10.8,3.8),layout='constrained')
for jj,(v0,color,label) in enumerate([(0,blue,'False alerts'),(1,red,'Missed cases')]):
 xx=np.arange(1,7);nn=np.array([sum((freq==i)&(y==v0)) for i in xx]);bars=a.bar(xx+(jj-.5)*.38,nn,width=.37,label=label,color=color);a.bar_label(bars,labels=[f'{v:,}' for v in nn],padding=3,fontsize=12)
a.set(xticks=xx,xlabel='Number of classifiers making the same error',ylabel='Respondents',ylim=(0,28500));a.legend(frameon=False,ncol=2,loc='upper left');grid(a);save('common')
''')

# %% 74  Windows-Six/plots.py
SOURCES['Windows-Six/plots.py'] = ("0373e9e3072b1952d0704a2393714c08252a5914f648d0013843dc1c206b3598", r'''from pathlib import Path
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
out=root/'figures';out.mkdir(exist_ok=True)
def read(n):return pd.read_csv(root/'results'/(n+'.csv'))
G='#007447';B='#19538a';O='#b94827';N='#132e48'
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':15,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#a3b2c0','text.color':N,'axes.labelcolor':N,'xtick.color':N,'ytick.color':N,'axes.titleweight':'bold','legend.frameon':False})
def fig(n=1):
 f,a=plt.subplots(1,n,figsize=(10.7,4.75),layout='constrained')
 for i in f.axes:i.set_axisbelow(True);i.grid(axis='y',color='#dae3eb')
 return a
def save(n):
 for ext in ['pdf','svg','png']:plt.savefig(out/(n+'.'+ext),dpi=160)
 plt.close()
a,b=fig(2)
r=read('risk').query("model=='Selected'")
for ax,y,label,col in [(a,'error','Error among retained decisions (%)',O),(b,'cases','Recurrent cases retained (%)',G),(b,'detected','All cases detected (%)',B)]:
 ax.plot(100*r.coverage,100*r[y],lw=3,label=label,color=col)
 ax.set_xlabel('Survey weight retained (%)')
 ax.set_xticks([5,20,40,60,80,100]);ax.axvline(80,ls=':',color=N)
a.set_title('Error among retained decisions (%)');b.legend(loc='upper left',fontsize=13)
b.set_title('Share of all recurrent cases (%)')
save('retention')
a,b=fig(2)
m=read('calibration').set_index('model').loc[['survey_GNB','survey_CART','survey_RF','survey_LR','survey_LGBM','survey_XGB','Selected']]
for ax,col,t in [(a,'intercept',0),(b,'slope',1)]:
 ax.axvline(t,ls=':',color=O)
 for j,v in enumerate(m[col]):
  c=G if j==6 else B
  ax.plot(v,j,'o',color=c,ms=9);ax.annotate(f'{v:.3f}',(v,j),xytext=(10,0),textcoords='offset points',va='center',color=c)
 ax.set_yticks(range(7),['Gaussian NB','Tree','Forest','Logistic','LightGBM','XGBoost','Selected'] if ax==a else ['']*7)
 ax.set_xlim((-1.85,.58) if ax==a else (0,1.38));ax.set_ylim(-.6,6.6)
 ax.set_title(col.capitalize()+f'  (ideal {t})')
save('coefficients')
d=read('dependence')
for ax,k,title,labels in zip(fig(3),['Age','Physical','Mental'],['Age (years)','Poor physical health (days)','Poor mental health (days)'],[['45–54','55–64','65–74','75+']]+[['0','1–6','7–13','14–30']]*2):
 s=d[d.feature==k];ax.axhline(0,color=N,ls=':');ax.plot(labels,s.value,'o-',color=G,lw=2.5,ms=9);ax.vlines(np.arange(4),s.lo,s.hi,lw=2,color=B)
 ax.set_title(title,fontsize=15);ax.tick_params(axis='x',labelsize=13);ax.margins(x=.16)
 if k=='Age':ax.set_ylabel('Contribution to log odds')
save('depend')
a=fig();s=read('pairs')[:7].iloc[::-1]
lab={'Physical':'Poor physical health days','Walking':'Walking difficulty','Female':'Female sex','Cognition':'Cognitive difficulty'}
a.barh([lab.get(x,x)+' × '+lab.get(y,y) for x,y in zip(s['first'],s.second)],s.strength,color=[B]*5+[G,G],height=.57)
for i,v in enumerate(s.strength):a.text(v+.001,i,f'{v:.4f}',va='center')
a.set_xlim(0,max(.057,s.strength.max()*1.28));a.set_xlabel('Mean absolute pair contribution (log odds)');a.grid(False)
save('interact')
a,b=fig(2)
s=read('sets')
for j,row in s.iterrows():
 c=G if j%2 else B
 a.scatter(row.coverage*100,3-j,color=c,s=90)
 a.text(row.coverage*100+.05,3-j,f'{row.coverage:.2%}',va='center',color=c)
 b.barh(3-j,row.single*100,color=c,height=.5)
 b.barh(3-j,row.both*100,left=row.single*100,color='#d9e4ed',height=.5)
 b.text(row.single*50,3-j,f'{row.single:.1%}',ha='center',va='center',color='white')
 b.text((1+row.single)*50,3-j,f'{row.both:.1%}',ha='center',va='center')
a.set_yticks([3,2,1,0],['Pooled 2020','Pooled 2023','By class 2020','By class 2023'])
a.axvline(90,color=O,ls=':');a.set_xlim(min(88.8,s.coverage.min()*100-.2),max(90.55,s.coverage.max()*100+.65));a.set_title('True label included (%)')
b.set_title('One label vs. both labels (%)');b.set_yticks([])
for ax in [a,b]:ax.set_ylim(-.5,3.5)
save('conformal')
a=fig();s=read('learning').groupby('fraction')
for k,c,name in [('train',B,'Training'),('held',G,'Held out')]:
 a.errorbar(s.n.mean()/1000,s[k].mean(),yerr=s[k].std(),fmt='o-',lw=2.5,color=c,label=name,capsize=6)
a.set_xlabel('Training responses per fold (thousands)');a.set_ylabel('Survey-weighted AUROC');a.legend();a.set_xticks([21,52,104,156,208])
save('samplecurve')
print(s.mean())
''')

# %% 75  Windows-Six/sensitivity_checks.py
SOURCES['Windows-Six/sensitivity_checks.py'] = ("b60a91ab641e3c4a5cb411cde7ea35f7e43d2ae8929f74293cf2a3079398b72a", r'''"""Run from Project after the full experiment. Only aggregate results are exported."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logit, expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

root = Path('analysis')
dest = Path(__file__).resolve().parent / 'results'
dest.mkdir(exist_ok=True)
dev, test = [pd.read_pickle(root / f'features/aligned/private/{y}.pkl') for y in (2020, 2023)]
raw = root / 'benchmark/code/data/raw/BDSinfo.xlsx'
if not raw.is_file():
    raw = Path('../../Original-Data/BDSinfo.xlsx')
trials = pd.read_excel(raw)
assert trials.groupby('Subject')[['Age','Gender','BMI','Falls12m']].nunique(dropna=False).max().max() == 1
br = trials.drop_duplicates('Subject').query('Age>=45')
x = np.column_stack([np.minimum(80,np.floor(br.Age)),br.Gender=='F',br.BMI])
y = (br.Falls12m>=2).to_numpy()
assert len(y)==80 and y.sum()==4
w = dev.Weight/dev.Weight.mean()
rows = []
for k in (2,3):
    inputs = dev[['Age','Female','BMI'][:k]]
    train = inputs.fillna(inputs.median()).to_numpy()
    scale = StandardScaler().fit(train,sample_weight=w)
    clf = LogisticRegression(C=1,max_iter=1000,tol=1e-8)
    clf.fit(scale.transform(train),dev.Y,sample_weight=w)
    scores = clf.predict_proba(scale.transform(x[:,:k]))[:,1]
    leave = [roc_auc_score(np.delete(y,i),np.delete(scores,i)) for i in np.flatnonzero(y)]
    rows.append((k,roc_auc_score(y,scores),min(leave),max(leave)))
assert np.allclose(np.array(rows)[:,1:],[[.337171,.199561,.440789],[.473684,.333333,.587719]],atol=1e-5)
pd.DataFrame(rows,columns=['inputs','AUROC','omit_one_case_min','omit_one_case_max']).to_csv(dest/'brazil_sensitivity.csv',index=False)
cal = root / 'calibration/rerun'
s = np.load(cal/'private/benchmark/checkpoints/0_raw_XGB.npy').astype(float)
par = json.loads((dest/'platt_check.json').read_text())
pred = expit(par['intercept']+par['slope']*logit(np.clip(s,1e-7,1-1e-7)))
base = np.average(dev.Y,weights=dev.Weight)
def loss(p):
    return np.average((test.Y-p)**2,weights=test.Weight)
b0,b1 = loss(base),loss(pred)
assert np.isclose(b0,.1123016541) and abs(b1-pd.read_csv(cal/'results/temporal.csv').query("tag=='raw_XGB' and calibration=='platt'").iloc[0].brier)<1e-6
pd.DataFrame([dict(training_prevalence=base,constant_brier=b0,selected_brier=b1,relative_reduction=1-b1/b0)]).to_csv(dest/'constant_benchmark.csv',index=False)
print('Sensitivity checks passed.')
''')

# %% 76  Windows-Six/six.py
SOURCES['Windows-Six/six.py'] = ("f5160d6ade75c5a51d48d4e17f32c29e7aa75a0c18ebaeda9b0e1fcbaef79769", r'''"""Run from the project root after run.py full. Only aggregates are exported."""
from pathlib import Path
import sys,json
out=Path(__file__).resolve().parent/'results'
out.mkdir(exist_ok=True)
cal=Path('analysis/calibration/rerun').resolve()
feat=Path('analysis/features/aligned').resolve()
sys.path.insert(0,str(feat))
from shared import *
from sklearn.model_selection import train_test_split
ds=np.load(cal/'private/benchmark/design.npz')
assert np.array_equal(ds['y'],y) and np.array_equal(ds['z'],z)
for key,arr in [('w',D.Weight),('q',T.Weight),('idx',T.index),('ids',np.load(feat/'private/folds.npy'))]:np.testing.assert_array_equal(ds[key],arr)
def write(name,rows): pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
def fit(a,b):
 A,B=impute(D.iloc[a],b)
 M=model(42).fit(A[base].to_numpy(float),y[a],sample_weight=len(a)/(2*np.bincount(y[a])[y[a]]))
 return [M.predict_proba(i[base].to_numpy(float))[:,1] for i in [A,B]]
ids=ds['ids']
print(base,np.unique(ids),len(ids))
if 'learn' in sys.argv:
 rows=[]
 for i in np.unique(ids):
  tr=np.random.default_rng(42+int(i)).permutation(np.flatnonzero(ids!=i))
  v=np.flatnonzero(ids==i)
  for f in [.1,.25,.5,.75,1]:
   a=tr[:int(f*len(tr))]
   r,s=fit(a,D.iloc[v])
   rows.append(dict(fold=i,fraction=f,n=len(a),train=roc_auc_score(y[a],r,sample_weight=w[a]),held=roc_auc_score(y[v],s,sample_weight=w[v])))
   print(rows[-1])
 write('learning',rows)
if 'sets' in sys.argv:
 a,b=train_test_split(np.arange(len(y)),test_size=.30,random_state=941)
 c,h=np.array_split(b,2)
 _,s=fit(a,pd.concat([D.iloc[c],D.iloc[h],T]))
 u,v,t=np.split(s,[len(c),len(b)])
 nc=np.where(y[c],1-u,u)
 def qt(x):return np.sort(x)[int(np.ceil(.9*(len(x)+1)))-1]
 rows=[]
 for method,(l,r) in [('pooled',(qt(nc),)*2),('conditional',tuple(qt(nc[y[c]==k]) for k in (0,1)))]:
  for year,p,g in [(2020,v,y[h]),(2023,t,z)]:
   neg=p<=l;pos=1-p<=r;hit=np.where(g,pos,neg)
   rows.append(dict(method=method,year=year,train=len(a),cal=len(c),n=len(g),q0=l,q1=r,coverage=hit.mean(),negative=hit[g==0].mean(),positive=hit[g==1].mean(),both=(neg&pos).mean(),single=(neg^pos).mean(),empty=(~neg&~pos).mean(),size=(neg.astype(int)+pos).mean()))
 write('sets',rows)
if 'explain' in sys.argv or 'scores' in sys.argv:
 X,V=impute(D,T)
 xa=X[base].to_numpy(float); scaler=StandardScaler().fit(xa)
 m=model(42).fit(scaler.inverse_transform(scaler.transform(xa)),y,sample_weight=np.ones(len(y)))
 s=m.predict_proba(V[base].to_numpy(float))[:,1]
 np.testing.assert_array_equal(s,np.load(cal/'private/benchmark/checkpoints/0_raw_XGB.npy'))
 co=json.loads((out/'platt_check.json').read_text())
 p=expit(co['intercept']+co['slope']*logit(np.clip(s.astype(float),1e-7,1-1e-7)))
 t=json.loads((cal/'results/policy.json').read_text())['threshold']
if 'explain' in sys.argv:
 ii=np.random.default_rng(593).choice(len(z),5000,replace=False)
 dm=xgb.DMatrix(V[base].iloc[ii].to_numpy(float),nthread=3)
 bo=m.get_booster()
 phi=bo.predict(dm,pred_contribs=True).astype(float)
 H=bo.predict(dm,pred_interactions=True).astype(float)
 assert np.allclose(phi.sum(1),bo.predict(dm,output_margin=True),atol=1e-4)
 assert np.allclose(H.sum(2),phi,atol=1e-5) and np.allclose(H,H.transpose(0,2,1),atol=1e-5)
 H*=co['slope'];phi*=co['slope']
 pairs=[];dep=[]
 for j,k in enumerate(base):
  for l in range(j):
   pairs.append(dict(first=base[l],second=k,strength=np.average(abs(H[:,l,j]+H[:,j,l]),weights=q[ii])))
  x=V[k].to_numpy()[ii]
  cut={'Age':[54,64,74],'BMI':[24.999,29.999,34.999],'Mental':[0,6,13],'Physical':[0,6,13]}.get(k)
  bins=np.digitize(x,cut,right=True) if cut else x
  for b in np.unique(bins):
   a=bins==b
   dep.append(dict(feature=k,group=b,n=a.sum(),value=np.average(phi[a,j],weights=q[ii][a]),lo=np.percentile(phi[a,j],10),hi=np.percentile(phi[a,j],90)))
 write('pairs',sorted(pairs,key=lambda r:-r['strength']))
 write('dependence',dep)
if 'scores' in sys.argv:
 risk=[]; reg=[]
 for path in [None]+sorted((cal/'private/benchmark/checkpoints').glob('0_*.npy')):
  name=path.stem[2:] if path else 'Selected'
  prob=np.load(path).astype(float) if path else p
  cut=.20 if path else t
  x=logit(np.clip(prob,1e-6,1-1e-6))
  A=np.stack([np.ones(len(z)),x],axis=1)
  def solve(offset):
   B=A[:,:1] if offset else A
   beta=np.zeros(B.shape[1])
   for _ in range(60):
    mu=expit(B@beta+(x if offset else 0))
    step=np.linalg.solve((B.T*(q*mu*(1-mu)))@B,B.T@(q*(z-mu)))
    beta+=step
    if max(abs(step))<1e-8:return beta
   raise ArithmeticError(name)
  a,b=solve(False)
  reg.append(dict(model=name,intercept=a,slope=b,offset=solve(True)[0]))
  d=prob>=cut
  order=np.argsort(-abs(prob-cut),kind='stable')
  def cum(x):return np.cumsum((q*x)[order])
  mass=cum(1);err=cum(d!=z);pos=cum(z);tp=cum(z*d);dist=abs(prob-cut)[order]
  for f in np.arange(5,101)/100:
   i=np.searchsorted(mass,mass[-1]*f)
   i=np.searchsorted(-dist,-dist[i],side='right')-1
   risk.append(dict(model=name,target=f,coverage=mass[i]/mass[-1],error=err[i]/mass[i],cases=pos[i]/pos[-1],detected=tp[i]/pos[-1],distance=dist[i]))
 write('risk',risk);write('calibration',reg)
''')

# %% 77  Windows-Six/solver.py
SOURCES['Windows-Six/solver.py'] = ("cda2401361e58fddd52a030f440a7a5c07b8cf533c6b540dc0f4beffa24daa57", r'''import os,sys,warnings
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from scipy.special import logit,expit
from scipy.optimize import root
import json
p=Path('analysis/calibration/rerun')
base=p/'private/benchmark'
d=np.load(base/'design.npz')
w=d['w']/d['w'].mean();y=d['y']
for tag in ['raw_XGB']:
 x=np.empty(len(y))
 for i in range(1,6): x[d['ids']==i]=np.load(base/'checkpoints'/f'{i}_{tag}.npy')
 t=pd.read_csv(p/'results/development.csv').query("tag==@tag and calibration=='platt'").iloc[0].f1_opt
 a=logit(np.clip(x,1e-7,1-1e-7))
 b=logit(np.clip(np.load(base/'checkpoints'/f'0_{tag}.npy'),1e-7,1-1e-7))
 with warnings.catch_warnings(record=True) as msgs:
  warnings.simplefilter('always')
  lr=LogisticRegression(C=np.inf,max_iter=500,tol=1e-10).fit(a[:,None],y,sample_weight=w)
 def eq(v):
  r=(expit(v[0]+v[1]*a)-y)*w
  return [r.mean(),(a*r).mean()]
 sol=root(eq,[0,1])
 assert sol.success and np.max(np.abs(eq(sol.x)))<1e-8
 pred=lr.predict_proba(b[:,None])[:,1]
 alt=expit(sol.x[0]+sol.x[1]*b)
 print(tag,len(msgs),len(b),np.max(abs(pred-alt)),np.sum((pred>=t)!=(alt>=t)))

 assert max(abs(pred-alt))<1e-6 and np.array_equal(pred>=t,alt>=t)
 out=Path(__file__).resolve().parent/'results'
 out.mkdir(exist_ok=True)
 (out/'platt_check.json').write_text(json.dumps(dict(model=tag,intercept=sol.x[0],slope=sol.x[1],max_difference=float(max(abs(pred-alt))),cut=t)))
''')

# %% 78  Analysis-v5/cohort.py
SOURCES['Analysis-v5/cohort.py'] = ("faff1406df4adac0d10ea4340721b66d33b19c6eef7ef917a14078a52ee931a4", r'''from pathlib import Path
import sys,zipfile,pandas as pd,numpy as np
raw,feat=map(Path,sys.argv[1:3])
out=Path(__file__).resolve().parent
data=[]
for year in (2020,2023):
 t=pd.read_pickle(feat/f'private/{year}.pkl')
 with zipfile.ZipFile(raw/f'LLCP{year}ASC.zip') as f,f.open(f.namelist()[0]) as fp:
  dates=np.array([r[22:26]+r[18:22] for r in fp],dtype=int)
 print(year,dates.min(),dates.max(),dates[t.index].min(),dates[t.index].max())
 for key in t.columns[:17]:
  v=t[key];ok=v.notna()
  data.append(dict(year=year,field=key,missing=v.isna().sum(),mean=np.average(v[ok],weights=t.Weight[ok]),sd=np.sqrt(np.average((v[ok]-np.average(v[ok],weights=t.Weight[ok]))**2,weights=t.Weight[ok]))))
pd.DataFrame(data).to_csv(out/'cohort.csv',index=False)
''')

# %% 79  Analysis-v5/plots_v5.py
SOURCES['Analysis-v5/plots_v5.py'] = ("83c86c7f3cd0b1218ec676bf362a2192ab4147b973a681c6cbfa96401b81485f", r'''import sys,json
from pathlib import Path
import numpy as np,pandas as pd,matplotlib as mpl,matplotlib.pyplot as plt
from scipy.special import expit,logit
from sklearn.metrics import roc_curve,precision_recall_curve
from matplotlib.ticker import FormatStrFormatter
here=Path(__file__).resolve().parent
cal,art=map(Path,sys.argv[1:3]);art.mkdir(exist_ok=True)
b=cal/'private/benchmark';d=np.load(b/'design.npz');y=d['z'];w=d['q']
def load(k):return np.load(b/'checkpoints'/('0_'+k+'.npy')).astype(float)
mpl.rcParams.update({'font.family':'Liberation Serif','font.size':12.5,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','text.color':'#142e44','axes.edgecolor':'#899fab','axes.labelcolor':'#142e44'})
G='#007447';B='#19538a';O='#b94827';N='#132e48'
def frame(n,h=3.7):
 f,ax=plt.subplots(1,n,figsize=(10,h),layout='constrained')
 f.get_layout_engine().set(w_pad=.13,h_pad=.055,wspace=.08)
 for a in f.axes:a.set_axisbelow(True);a.grid(axis='y',color='#e2e8eb')
 return f,ax
def save(name):
 for ext in ['svg','png','pdf']:plt.savefig(art/(name+'.'+ext),dpi=220)
 plt.close()
f,ax=frame(3,3.25)
cfg=json.loads((here/'linux-selected.json').read_text())
s=expit(cfg['intercept']+cfg['slope']*logit(np.clip(load('weighted_XGB'),1e-7,1-1e-7)))
def curves(ax,p,color,lw=1.7,label=None):
 x,v,_=roc_curve(y,p,sample_weight=w);pr,r,_=precision_recall_curve(y,p,sample_weight=w)
 for a,h,k in [(ax[0],x,v),(ax[1],r,pr)]:
  ix=np.unique(np.linspace(0,len(h)-1,4000).astype(int))
  a.plot(h[ix],k[ix],lw=lw,color=color,label=label)
def setup(ax):
 for a,x,z in zip(ax,['False-positive rate','Recall','Mean score'],['Sensitivity','Precision','Observed share']):
  a.set(xlabel=x,ylabel=z,xlim=(-.015,1.015),ylim=(-.015,1.015),xticks=np.arange(6)/5,yticks=np.arange(6)/5)
  a.tick_params(pad=5)
 ax[0].plot([0,1],[0,1],ls='--',color='#90a3b2')
 ax[1].axhline(np.average(y,weights=w),ls='--',color='#90a3b2')
setup(ax);curves(ax,s,G)
for a,title in zip(ax,['ROC','Precision and recall','Calibration']):a.set_title(title)
ax[2].plot([0,1],[0,1],'--',color='#90a3b2')
for k,c in [('original',O),('platt',G)]:
 r=pd.read_csv(cal/'results/reliability.csv').query('tag=="weighted_XGB" and calibration==@k and n>0')
 ax[2].plot(r.predicted,r.observed,'o-',ms=4,color=c,label=k.title())
ax[2].legend(frameon=False,fontsize=11,loc='upper left')
save('performance')
f,ax=frame(2,4.1);setup(ax)
for k,col,name in zip(['LR','CART','RF','GNB','XGB','LGBM'],[B,'#9d5923','#684a9e','#bd406e',G,'#db8510'],['Logistic regression','Decision tree','Random forest','Naive Bayes','XGBoost','LightGBM']):
 curves(ax,load('survey_'+k),col,1.6,name)
f.legend(*ax[0].get_legend_handles_labels(),loc='outside lower center',ncol=3,frameon=False)
save('ranking')
f,(a,b)=frame(2,3.7)
for j,row in pd.read_csv(here/'sets.csv').iterrows():
 c=G if j%2 else B
 a.scatter(row.coverage*100,3-j,color=c,s=65)
 a.annotate(f'{row.coverage:.2%}',(row.coverage*100,3-j),xytext=(10,0),textcoords='offset points',color=c,va='center')
 b.barh(3-j,row.single*100,color=c,height=.5)
 b.barh(3-j,row.both*100,left=row.single*100,color='#d9e4ed',height=.5)
 b.text(row.single*50,3-j,f'{row.single:.1%}',ha='center',va='center',color='white')
 b.text((1+row.single)*50,3-j,f'{row.both:.1%}',ha='center',va='center')
a.set_yticks([3,2,1,0],['Pooled 2020','Pooled 2023','By class 2020','By class 2023'])
a.axvline(90,color=O,ls=':',zorder=0);a.set(xlim=(88.85,90.62),xticks=[89,89.5,90,90.5],title='True label included (%)')
b.set_title('One label vs. both labels (%)');b.set_yticks([])
for u in [a,b]:u.set_ylim(-.5,3.5)
save('conformal')
f,ax=frame(2,4.4)
for a,k,title in zip(ax,['auc','brier'],['AUROC','Brier loss']):
 t=pd.read_csv(cal/'results/temporal.csv').query("calibration=='original'").set_index('tag')
 arms=['survey','raw','weighted','ROS','RUS','SMOTENC'];models=['LR','CART','RF','GNB','XGB','LGBM']
 mat=np.array([[t.loc[u+'_'+v,k] for v in models] for u in arms])
 a.grid(False);a.imshow(mat,aspect='auto',cmap='Blues' if k=='auc' else 'Blues_r')
 a.set(xticks=range(6),xticklabels=models,yticks=range(6),yticklabels=['Survey','Raw','Weighted','ROS','RUS','SMOTENC'] if k=='auc' else [],title=title)
 a.tick_params(length=0)
 for (i,j),val in np.ndenumerate(mat):
  z=(val-mat.min())/np.ptp(mat)
  a.text(j,i,f'{val:.4f}',ha='center',va='center',color='white' if (z if k=='auc' else 1-z)>.60 else N,fontsize=11.6)
save('sweep')
f,ax=frame(2,3.9);df=pd.read_csv(here/'net-benefit.csv')
for k,col,label in [('full',G,'17 inputs'),('survey_LR',B,'Survey LR'),('reduced',O,'12 inputs'),('all','#787878','Review all'),('none',N,'Review none')]:
 ax[0].plot(df.threshold,100*df[k],label=label,color=col,ls='--' if k in ('all','none') else '-')
ax[0].set(ylim=(-1,10),ylabel='Net benefit per 100',xlabel='Review threshold')
ax[0].legend(frameon=False,fontsize=10,ncol=2)
ax[1].axhline(0,ls=':',color=N);ax[1].plot(df.threshold,1000*(df.full-df.survey_LR),color=G)
ax[1].set(ylabel='Difference per 1,000',xlabel='Review threshold',title='17-input XGBoost minus survey LR')
ax[0].set_title('Hypothetical review of reported history')
save('decision')
''')

# %% 80  Analysis-v5/reselect.py
SOURCES['Analysis-v5/reselect.py'] = ("be7bf3cbcfe37157541a3f928312c0d34e8e474c75fab63d696e860173bd8167", r'''"""Conditional multiplier analysis on fixed Linux out-of-fold predictions."""
from pathlib import Path
import os,sys
outdir=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from common import *
y,w,ids=d['y'],d['w'],d['ids']
w=w/w.mean();dev=pd.read_csv('results/development.csv')
loss=np.empty((len(dev),len(y)))
for tag in tags:
    v=oof(tag)
    for method in methods:
        p=np.zeros(len(y))
        for i in range(1,6):
            a=ids!=i
            p[~a]=calibrate(method,v[a],y[a],w[a])(v[~a])
        k=dev.query('tag==@tag and calibration==@method').index.item()
        loss[k]=(y-p)**2*w
        assert abs(loss[k].mean()-dev.loc[k,'brier'])<1e-9
    print(tag,flush=True)
rng=np.random.default_rng(148)
scores=[]
for i in range(20):
    mult=rng.exponential(size=(len(y),25))
    scores.append((loss@mult)/(w@mult))
a=np.hstack(scores)
dev['wins']=np.bincount(a.argmin(axis=0),minlength=len(dev))
dev[['tag','calibration','brier','wins']].sort_values('wins',ascending=False).to_csv(outdir/'selection.csv',index=False)
''')

# %% 81  Analysis-v5/score.py
SOURCES['Analysis-v5/score.py'] = ("7567da19547f6e1ba3d8e9478d8313825cb853f43999e85a1195c6bddd176977", r'''"""Score coded research records with the frozen Linux reference fit."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import xgboost as xgb
from scipy.special import expit, logit

folder = Path(__file__).resolve().parent
cfg = json.loads((folder / 'linux-selected.json').read_text())

def score(frame):
    x = frame[cfg['features']].astype(float).fillna(cfg['fill']).to_numpy()
    if not np.isfinite(x).all():
        raise ValueError('Non-finite values in input')
    model = xgb.XGBClassifier()
    model.load_model(folder / 'linux-selected.ubj')
    raw = model.predict_proba(x)[:, 1].astype(float)
    p = expit(cfg['intercept'] + cfg['slope'] * logit(np.clip(raw, cfg['clip'], 1-cfg['clip'])))
    return pd.DataFrame(dict(raw=raw, calibrated=p, flagged=p >= cfg['threshold']))

if __name__ == '__main__':
    import sys
    score(pd.read_csv(sys.argv[1])).to_csv(sys.argv[2], index=False, mode='x')
''')

# %% 82  Analysis-v5/sensitivity.py
SOURCES['Analysis-v5/sensitivity.py'] = ("7218efde167e105a7418e0f528864ea3d35fd3d54a719909586a063329b73f20", r'''"""Run with paths to the completed Linux features and calibration rerun directories."""
from pathlib import Path
import os,sys,json
for k in ['MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='3'
feat,cal=[Path(a).resolve() for a in sys.argv[1:3]]
out=Path(__file__).resolve().parent
sys.path.insert(0,str(feat))
import numpy, scipy, sklearn, xgboost
from infer import *
from threadpoolctl import threadpool_limits
threadpool_limits(limits=3, user_api="blas")
from sklearn.metrics import precision_recall_curve
def platt(x,y,w):
    m=LogisticRegression(C=np.inf,max_iter=500,tol=1e-10).fit(logit(np.clip(x,1e-7,1-1e-7))[:,None],y,sample_weight=w/w.mean())
    return m.intercept_[0],m.coef_[0,0]
def apply(x,a,b):return expit(a+b*logit(np.clip(x,1e-7,1-1e-7)))
def opt(y,w,p):
    j=np.argsort(-p,kind='stable');k=np.r_[np.diff(p[j])!=0,True]
    a=np.cumsum((w*y)[j])[k];b=np.cumsum(w[j])[k]
    return p[j][k][np.argmax(2*a/(a[-1]+b))]
def run(cols,tag):
    oof=np.zeros(len(y))
    for k,(a,b) in enumerate(list(StratifiedKFold(5,shuffle=True,random_state=42).split(D,y))+[(np.arange(len(y)),None)],1):
        k=k%6;X,V=impute(D.iloc[a],T if k==0 else D.iloc[b])
        x=X[cols].to_numpy(float);sc=StandardScaler().fit(x)
        m=model(42+k).fit(sc.inverse_transform(sc.transform(x)),y[a],sample_weight=len(a)/(2*np.bincount(y[a])[y[a]]))
        v=m.predict_proba(V[cols].to_numpy(float))[:,1].astype(float)
        if tag=='full':np.testing.assert_array_equal(v,np.load(cal/f'private/benchmark/checkpoints/{k}_weighted_XGB.npy'))
        if k:oof[b]=v
    ids=np.load(feat/'private/folds.npy');s=np.zeros(len(y))
    for i in range(1,6):
        a=ids!=i;s[~a]=apply(oof[~a],*platt(oof[a],y[a],w[a]))
    cut=opt(y,w,s);inter,slope=platt(oof,y,w);p=apply(v,inter,slope)
    print(tag,cut,inter,slope,flush=True)
    if tag=='full':
        assert abs(cut-0.19920493615331028)<1e-9
        m.save_model(out/'linux-selected.ubj')
        med=D[cols].median()
        for c in cols:
            if c not in ['Age','BMI','Physical','Mental'] and med[c] not in D[c].dropna().unique():med[c]=D[c].mode()[0]
        assert D[cols].fillna(med).equals(X[cols])
        (out/'linux-selected.json').write_text(json.dumps(dict(features=cols,fill=med.to_dict(),intercept=inter,slope=slope,threshold=cut,clip=1e-7,alternative_descriptive_cut=opt(y,w,apply(oof,inter,slope))),indent=2))
    return p,cut
def stats(name,p,t):
    h=p>=t;tp=q@(h*z);pos=q@z;neg=q@(1-z);fp=q@h-tp
    return dict(model=name,cut=t,auc=auc(p)[0],ap=average_precision_score(z,p,sample_weight=q),brier=np.average((p-z)**2,weights=q),recall=tp/pos,specificity=1-fp/neg,precision=tp/(tp+fp),flagged=np.average(h,weights=q))
p,t=run(base,'full')
u,c=run([k for k in base if k not in ['Walking','Dressing','Errands','Physical','General']],'reduced')
lr=np.load(cal/'private/benchmark/checkpoints/0_survey_LR.npy').astype(float)
pd.DataFrame([stats('full',p,t),stats('reduced',u,c),stats('survey LR',lr,.2)]).to_csv(out/'sensitivity.csv',index=False)
pd.DataFrame([compare('full minus reduced',auc(p),auc(u)),compare('full minus LR',auc(p),auc(lr))]).to_csv(out/'paired.csv',index=False)
rows=[]
for a in np.arange(5,41)/100:
    r={'threshold':a}
    for key,b in [('full',p),('reduced',u),('survey_LR',lr),('all',np.ones(len(z))),('none',np.zeros(len(z)))]:
        r[key]=np.average((b>=a)*(z-(1-z)*a/(1-a)),weights=q)
    rows.append(r)
pd.DataFrame(rows).to_csv(out/'net-benefit.csv',index=False)
''')

# %% 83  Analysis-v5/verify_extra.py
SOURCES['Analysis-v5/verify_extra.py'] = ("1b34b8b2738b789d6052437200c35f9c9406d3eec1993ba8ab1ca1d954a0391d", r'''"""Independent aggregate checks. Use trusted local project inputs only."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
from score import score

feat, cal, workbook, archive = map(Path, sys.argv[1:5])
dev, test = [pd.read_pickle(feat / f'private/{year}.pkl') for year in (2020,2023)]
br = pd.read_excel(workbook)
assert br.groupby('Subject')[['Age','Gender','BMI','Falls12m']].nunique(dropna=False).max().max()==1
br = br.drop_duplicates('Subject').query('Age>=45')
x = np.column_stack([np.minimum(80,np.floor(br.Age)),br.Gender=='F',br.BMI])
case = (br.Falls12m>=2).to_numpy()
assert len(case)==80 and case.sum()==4
w = (dev.Weight / dev.Weight.mean()).to_numpy()
y = dev.Y.to_numpy()
rows = []
for k in (2,3):
    frame = dev[['Age','Female','BMI'][:k]]
    a = frame.fillna(frame.median()).to_numpy(float)
    mean = np.average(a,axis=0,weights=w)
    sd = np.sqrt(np.average((a-mean)**2,axis=0,weights=w))
    X = np.column_stack([np.ones(len(a)),(a-mean)/sd])
    def objective(beta):
        eta = X @ beta
        penalty = beta.copy()
        penalty[0] = 0
        loss = w @ (np.logaddexp(0,eta)-y*eta) + .5*(penalty @ penalty)
        return loss, X.T @ (w*(expit(eta)-y)) + penalty
    fit = minimize(objective,np.zeros(k+1),jac=True,method='BFGS',tol=1e-5)
    assert np.max(np.abs(fit.jac))/len(X)<1e-7
    eta = fit.x[0] + ((x[:,:k]-mean)/sd) @ fit.x[1:]
    diff = eta[case,None]-eta[~case]
    concordance = ((diff>0)+.5*(diff==0)).mean(axis=1)
    omit = (concordance.sum()-concordance)/(len(concordance)-1)
    rows.append([k,concordance.mean(),omit.min(),omit.max()])
np.testing.assert_allclose(rows,pd.read_csv(archive).values,atol=1e-10,rtol=0)
pred = score(test)
np.testing.assert_array_equal(pred.raw,np.load(cal/'private/benchmark/checkpoints/0_weighted_XGB.npy'))
baseline = np.average((test.Y-np.average(y,weights=w))**2,weights=test.Weight)
brier = np.average((test.Y-pred.calibrated.to_numpy())**2,weights=test.Weight)
expected = pd.read_csv(cal/'results/temporal.csv').query("tag=='weighted_XGB' and calibration=='platt'").iloc[0]
assert abs(brier-expected.brier)<1e-8 and abs(baseline-.1123016541)<1e-8
print('Brazil, inputs / AUROC / leave-one-case minimum and maximum',rows)
print('Constant and calibrated Brier scores',baseline,brier)
print('Raw scores identical',len(pred),'records. Flagged cases',sum(pred.flagged.to_numpy()*test.Y.to_numpy()))
''')

SUPPORT = {}
SUPPORT['Project/LICENSE'] = r'''Rights and source-specific terms

No blanket open-source license is granted for the team's original material.
The project owners may select one before public release. This notice does
not remove rights already granted by upstream sources.

US CDC: Behavioral Risk Factor Surveillance System, public-use survey
releases and documentation. Source terms and exceptions apply.
https://www.cdc.gov/other/agencymaterials.html
Use of these materials and links does not imply endorsement by CDC, ATSDR,
HHS or the US Government. This project is independent of those agencies.

Santos DA and Duarte M. Human Balance Evaluation Database, v1.0.0.
PhysioNet, 2016. https://doi.org/10.13026/C2WW2W
Contains information from HBEDB, made available under the Open Data
Commons Attribution License v1.0 (ODC-By).
https://opendatacommons.org/licenses/by/1-0/
Retain this attribution and the data directory notices with redistributions.
No endorsement by the dataset creators or PhysioNet is implied.

Third-party software and cited publications retain their own rights.
'''
SUPPORT['Project/requirements.txt'] = r'''pandas==2.2.3
numpy==2.3.5
scipy==1.17.0
scikit-learn==1.8.0
xgboost==3.4.1; sys_platform != "linux" or platform_machine != "x86_64"
xgboost-cpu==3.4.1; sys_platform == "linux" and platform_machine == "x86_64"
matplotlib==3.10.8
openpyxl==3.1.5

imbalanced-learn==0.14.2
lightgbm==4.6.0
psutil==7.2.2
sklearn-compat==0.1.7
'''
SUPPORT['Analysis-v5/linux-selected.json'] = r'''{
  "features": [
    "Age",
    "Female",
    "BMI",
    "General",
    "Physical",
    "Mental",
    "Inactive",
    "Stroke",
    "Depression",
    "Arthritis",
    "Diabetes",
    "Hearing",
    "Vision",
    "Cognition",
    "Walking",
    "Dressing",
    "Errands"
  ],
  "fill": {
    "Age": 65.0,
    "Female": 1.0,
    "BMI": 27.44,
    "General": 2.0,
    "Physical": 0.0,
    "Mental": 0.0,
    "Inactive": 0.0,
    "Stroke": 0.0,
    "Depression": 0.0,
    "Arthritis": 0.0,
    "Diabetes": 0.0,
    "Hearing": 0.0,
    "Vision": 0.0,
    "Cognition": 0.0,
    "Walking": 0.0,
    "Dressing": 0.0,
    "Errands": 0.0
  },
  "intercept": -1.9835797784849603,
  "slope": 1.054323554442104,
  "threshold": 0.19920493615331025,
  "clip": 1e-07,
  "alternative_descriptive_cut": 0.19959346541953626
}'''
SUPPORT['Analysis-v5/sets.csv'] = r'''method,year,train,cal,n,q0,q1,coverage,negative,positive,both,single,empty,size
pooled,2020,182025,39006,39006,0.6873952,0.6873952,0.8992462698046454,0.9052534232272307,0.8625341841385598,0.49879505717069167,0.5012049428293083,0.0,1.4987950571706916
pooled,2023,182025,39006,288978,0.6873952,0.6873952,0.8929191841593478,0.8899620975635298,0.9109533518386598,0.537601478313228,0.462398521686772,0.0,1.537601478313228
conditional,2020,182025,39006,39006,0.6797861,0.71520597,0.8996051889452905,0.9007487843441425,0.892616226071103,0.5562990309183202,0.4437009690816797,0.0,1.5562990309183202
conditional,2023,182025,39006,288978,0.6797861,0.71520597,0.8911889486396888,0.8842223555901059,0.9336755999901741,0.5877610060281405,0.4122389939718594,0.0,1.5877610060281406
'''
SUPPORT['Analysis-v5/net-benefit.csv'] = r'''threshold,full,reduced,survey_LR,all,none
0.05,0.0875003167117628,0.08616282074693628,0.0865407036358381,0.08304596528498912,0.0
0.06,0.08165877703736227,0.07919276638548675,0.08129064547811604,0.07329113512844646,0.0
0.07,0.0767811675751589,0.07284388853870723,0.0759942713480775,0.06332652367821466,0.0
0.08,0.0726860178753043,0.06772109742975059,0.07186782978495686,0.05314529023993442,0.0
0.09,0.06885164131108927,0.06369025176538953,0.06826423995485015,0.04274029342938425,0.0
0.1,0.06558820209396916,0.05940150062084119,0.0648959869029619,0.03210407446748851,0.0
0.11,0.06211524139613236,0.05572506205202743,0.06194666932080994,0.021228839349145698,0.0
0.12,0.0596709094251138,0.05234071912232194,0.05915609801252835,0.010106439796295084,0.0
0.13,0.056880771335149176,0.04916640301223005,0.0562769309367378,-0.0012716471025980933,0.0
0.14,0.054227000081174676,0.04642934990589252,0.053185721266691965,-0.012914340673558535,0.0
0.15,0.05135632509109395,0.04365984108824818,0.05094818282409461,-0.0248309799756004,0.0
0.16,0.04924013003460779,0.04111613547605002,0.04871288499035677,-0.03703134878483374,0.0
0.17,0.04706824132336896,0.038585253314242084,0.04634731455778324,-0.04952570238465102,0.0
0.18,0.044675970598691044,0.03610856598410266,0.043999302436249145,-0.06232479631617111,0.0
0.19,0.04297604349140565,0.03395814135489524,0.04196088757027699,-0.07543991725834608,0.0
0.2,0.040902164872661434,0.031952366906586684,0.04009067184563386,-0.0888829162240754,0.0
0.21,0.03913767660408519,0.030346961358230663,0.03817457475440175,-0.10266624427754471,0.0
0.22,0.037639909194751214,0.02839546431391041,0.036742854342915035,-0.11680299099905168,0.0
0.23,0.036156907037842446,0.02684271359961696,0.03473736104365641,-0.13130692594709134,0.0
0.24,0.034235356497289614,0.02518642973791064,0.033356946140769256,-0.14619254339376356,0.0
0.25,0.03251229251760148,0.023932200563683694,0.031852027989872876,-0.16147511063901374,0.0
0.26,0.030942537393178125,0.022265976657665536,0.029698898130967984,-0.1771707202422437,0.0
0.27,0.029426700013029307,0.021006498991904737,0.028256606124660792,-0.19329634654693198,0.0
0.28,0.02803166407189017,0.020354699911250322,0.026596079483403385,-0.2098699069156394,0.0
0.29,0.026770861295910577,0.019226581266181642,0.024816069697373388,-0.22691032813980325,0.0
0.3,0.025759211465787614,0.018014984753640828,0.02332770123103253,-0.24443761854180046,0.0
0.31,0.024468347246031374,0.0168355247094034,0.022147852026720666,-0.26247294634675417,0.0
0.32,0.02296798546108072,0.015451907340601269,0.02115409517083366,-0.2810387249695005,0.0
0.33,0.0216731748812383,0.014547356466371347,0.019992048981635004,-0.3001587059391946,0.0
0.34,0.02075285639489947,0.013527492833374585,0.018479569502425325,-0.3198580802716066,0.0
0.35,0.019353833626109755,0.012348092420089458,0.017361747757554464,-0.34016358919886197,0.0
0.36,0.018261178674121352,0.0118706525470865,0.016351616288551953,-0.36110364528009425,0.0
0.37,0.0173466208017308,0.011068050899588809,0.0152548485131217,-0.382708465046445,0.0
0.38,0.016258313958664027,0.010082138802799295,0.014568519800194987,-0.40501021448267793,0.0
0.39,0.01508635451954613,0.00930769401871177,0.013711962318743443,-0.4280431688184596,0.0
0.4,0.014042774121318269,0.00871010978510393,0.013018216874580053,-0.45184388829876726,0.0
'''

# Frozen tree model, compressed UBJSON
MODEL_HASH = "5dfa608ff484426af4832b7d9716912b133aa04c1537b43bef592581ea2ffecf"
MODEL = (
    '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'
    'Z7EUjRvaFcaMSYYJJuWQ16MLVHnqQd/QioYt+yUzxZ87MCcqz9FT04sY3fXRjGGBH21jUsQ98UmKnaRLM6t+Kqv+U1z1JW76'
    '+pr1532BTeX63xdXSVil9YcGlfQFfjGmTv22JL76IfkbWDWTZzqfxgtYk/G9WfOwvf0LTCpPQntePcMrd2zHRhtE2PDWTHhh'
    'aSba/L4tumxwAl6qmYJmTtiIxw2YhRJ19mLNuQXQMd0F7cnPRSHyy+Hq6x7M3cpBaGmX59BsaBKKKXVF1lPbwjWZhkxllxSk'
    '12M7vBr2VHZZ1cMoXFksXl1FDd77qlDLwYIotLahrPuvppJz3hS28wsR7qz+LDqmlkCplMqRt/q/oLxv5FFTj9RQG+MqRC2r'
    'soTZp1SFHbvaAJNZ+UKvkoXsFO5YsPGNCmH1YinBmpQGxrJLiRY3PhD+WTWE1aDHhN/ye4R3x6dEwswrvz6rlGSfVYvGC5GX'
    '4zI4uUU63GKWC/kD9ZlSqxKm1XEWVC4rZyzKFzB8DXX6w3kOo2mUwZgp1dCJHuW0nhQzfYc0s+r/C6v+sg+wvJ5VTeT6P94H'
    'KGHYl8aXnT7AgA99eKZBPfD8Djb4Xp80bK+Qga03mqGy4X642Ocxmj0nE728kIEG8nlo9UpntGeHMhpwTx+NvbwDJ6RloRfP'
    'tZBqjB6sVuuI4mwWIf9Bdki37WqYuHA4UlhZjOxXbEMxE+bA49UKcNfCE/CN63BodNARwUp/2WWV2+gAefG+k1epvncsC5XP'
    'DSAO2EdR1rFTqCXyqoXW2ECcHBkg9D3Fo7r0tyBLGEXKw+o2Nc7rHJUakSRSf2rjluIKhUl6T8HaqdOF5jUQaL+fDB6e8SFw'
    '5Amw6HN7otNv9oTRxEvEQJEG0ckiiAibZU6MMupLxB6/8OuzSln2WRXTnkbkoyvQr1U5HNpyCOzwUsw8m+lA5yqzmAI/PyZL'
    '0JPZaGdK9xlqQVdPqqGfWbC4v9myuDfTpNhJujSz6u9nFUs6r35nVRO5/v8eV2mxvu0b1Gmk//zcCv+S9jyT6Vl4XtZ7fOf8'
    'XWzX6wYGL2NRrvAOXsGMwkYmtdjQ3RKWaJ1FKz1z0N3lA+G+0m4ojmeIkw0OQvQKYk1NR+ioeRqteLYBLdm4Aa66Ooe5ebkt'
    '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'
    'TOtMzvv8WHx5+VMsn/2OXaK6CJ+e2ZZT0dDBqVEPkNLhELDnnDPstvkI23fWfljO3mEf8gvgcOIo2pLYDrGK8dLLKlurvdGi'
    'UX7mlEA4XRR2pyXdLz6M8nPh0ePitopym7ehDth/pM0/9KbPPFtMqY5RpV2uzKfJ/vb03pukoOJxXG648I6I130vsX2pPely'
    '1oKosOtAljhFkDq7D1nX6L4kzo2ZTrx4oUUubzqB+GTegozc+ILMdrlCzsmY8+uzylb6WTX7Sgh8vGog3BTpCoub7AFtj1ZD'
    'V9PTYN0HXxjrqQwSRrDMlnh7JmiYGdS73Ad4u+WDwf75jH9BvgRHSbTfrPrXWPWXe3/M59eMv3ju+ZlVDRT6P6ZZF89alOPV'
    'aSvq97MQzwZpkPn1tdb4rNpczj3ZfZKLjLzF3bC6hi6kXeYmlvbD4/Bj7oj7dtz/zFF0AFSz7IQxnP3xHripzhxs2qUaufu8'
    '5WaW3eDa3pgEW/lcxn2DFdmac4Zoyap7bLMza+GsIZachoMc7i+/AWUmmyGj9gFYQ5jDFk7cz4ZN64w0eo+XXlblhkV6ipRn'
    'mtPyLaJEY/N3UPfS5ak9Mk9p3yvn83qN+yBqAh5Tuwsy6Q0O+pSF6jN6xLILdD9rPTqLSxJq2aaSm7vtsc317CuY8zqGuD/V'
    'yWbvlT1Ci7YryRUH5wgMjpwg1g/bS6T7upADzqkTd+w7kH6xPcgXx0rJwD1Dfn1WEdLPquFFyfB1wCLYO3MfLC4oBCUqCGru'
    '8Af9DviC92lmMNZAD8QtKAGK+i+A6OBapqpJJRiyJ5nZ585IcJRE+82qRmUVMPhjfVVtr7+/Yhbzp+egkJ/WUKEvmVVK3xxX'
    'v4+t0jcHihddtt4CyvOkQVvBGOzma79CnNa2/fzma3bgOJ3juDR/O6Y0QvGeDzZcpZccDp6WhTSGbsIJJYbobIEaVp96Dxmv'
    'X4MzmudB0YaNHP2khPOv1scGpb6osv17cHd/IVJp+wBdW8HhPhWb2Bu7pqO4NvtQ5gYNNGbxbJhaUolaGkhzfdUlmV3CHRMn'
    '0fxh2qJYT3PKxFmPHqaoLNIpvS862pWjtdaWEYuHn6FqQifQi5fNpZLnbMnjTxlA6yoSgjs2G3Om7q0iB6utIZp2H0NMc1oq'
    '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'
    'z1ZUaEF0UcHEYBLPDyQ4ox7X68HiX+9F1YAhHE5zxf5fw0p8TiXbsFhNF1emYYE4nEaQyXH+CLW/bS0Pq7MD6Rdu12kv1x60'
    'n1kd7bziHD3foRvEawna40MYHDPdhXJRENBm3Mn0nNqTZIdSH/Jw2BfyzMggWumBLXWzWwLstTuUNHwzEq5Tu03prT5FlT3w'
    'o+Z08KCeLXShHrhbEJpXFhMPIU3GdckgnCasJKcaTyX7++yRXlgxNmc/MGdXCDFbjUgmbpiz8H7deezSoXz049p+rM+jDKRu'
    'YGpeuIspu3ZCEc9M+0xeuxGb8w6qa2LWobMEFfN8bKpHZnJfZ/Bze2bII/2cp7I7vB6j2uX+jMDM3ebCtiGoxwhr9tX6eYj3'
    'YT32UtVpVPPNCu45kxrkdvH9/wFYrZN+WH06Pg+/PeoD3uuqAM+95QoMJ70FxpMcwXBhKjA+uga/Yt8LKOtq4k87bQVWQBvY'
    'vz6NPw8IwZHs4RI8JdF+w6rFYVWfPR1pPKMSZVfg6KsiUGGYA05/A1Q9yDIKw8QQE5WtN1fsSx5o2zR7Ei9k06xKDC7xvbgA'
    '46es5WF1TYFvLruMwhwr+d13eML2Xypgl9K2VFsTPTqr+zo6UW8aOXGUGXmktCuU3yQgOZ9mEymjMin1ylB66FV/uv3KSCpl'
    '6XJ63kdVwnmeJ9nF6jTxeZE86cdNJpdVGZGhvDuEGe5N7CuLJnwsY0HCSif4boAiGWE+Qnphhbiq5jMqshMxg+gYJtcmHJvo'
    'XM3j9nuOPnKayFKdazDVl22wfWa32aTWLHby2CJeuuZV4a3bAkwtPViQOei9TfdV65CR7+cIvML4yLTtcahb1xJ2u+0km/js'
    'L+hU1UrBjmPn0Vl9Q9FP93YIchM/s9eV5bjbX0QiYT0X/w/Aar3UwwpotzIHnM+LgdaQmUDfaTCeUXsdz/DwwLe//Ig/C6gB'
    '8jpeeLxTMl7eNhDPD0jH5Xr1AcqtnuP8kBcSPCXRfsOqxWFVD5/dpSrE1q/givh6n+ieDParYCJYfT/D2pEzuv6dqMgiwz1Z'
    'tE3YXLH/49uAYvtzBSCnyfumIPspa3FYWWv14hsWT6FOGy7jtxurTLUPHEueT8yhhF2c+JxLk6nkduPhlUsa0HIBlwzBrEj1'
    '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'
    '3dm6190E5n7+Gco4yjjKOrb7+f8Al1fjGQ=='
)

def main():
    parser = argparse.ArgumentParser(description="Inspect study code or score coded records.")
    g = parser.add_mutually_exclusive_group()
    g.add_argument("--list", action="store_true")
    g.add_argument("--show", type=int, choices=range(1,len(SOURCES)+1), metavar="NUMBER")
    g.add_argument("--extract",type=Path)
    g.add_argument("--score",nargs=2,metavar=("INPUT","OUTPUT"))
    args = parser.parse_args()
    files = {}
    for name,(expected,body) in SOURCES.items():
        data=body.encode()
        if hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError(name)
        if name.endswith(".py"):
            compile(body,name,"exec")
        files[name]=data
    files.update({k:v.encode() for k,v in SUPPORT.items()})
    model=zlib.decompress(base64.b64decode(MODEL))
    if hashlib.sha256(model).hexdigest()!=MODEL_HASH:
        raise ValueError("Model integrity check failed")
    files["Analysis-v5/linux-selected.ubj"]=model
    if args.show:
        print(list(SOURCES.values())[args.show-1][1])
    elif args.list:
        for i,name in enumerate(SOURCES,1):
            print(i,name)
    elif args.extract:
        args.extract.mkdir(parents=True,exist_ok=False)
        for name,data in files.items():
            out=args.extract/name
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(data)
    elif args.score:
        import pandas as pd
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("linux-selected.ubj","linux-selected.json"):
                (Path(tmp)/name).write_bytes(files["Analysis-v5/"+name])
            scope={"__name__":"frozen_reader","__file__":str(Path(tmp)/"score.py")}
            exec(compile(files["Analysis-v5/score.py"],"score.py","exec"),scope)
            scope["score"](pd.read_csv(args.score[0])).to_csv(args.score[1],index=False,mode="x")
    else:
        print("PASS |",len(SOURCES),"source files, Python syntax and model integrity. No training performed.")
        print("Use --list for the index or --help for options.")

if __name__=="__main__":
    main()
