"""Run from the project directory after python run.py full. Aggregate exports only."""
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
