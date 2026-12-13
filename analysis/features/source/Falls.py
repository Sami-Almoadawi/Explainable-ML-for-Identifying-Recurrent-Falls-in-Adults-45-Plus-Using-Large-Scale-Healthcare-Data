# Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data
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
