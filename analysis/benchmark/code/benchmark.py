"""Supplement to Falls.py. Run from the project folder with Python 3.12."""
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
