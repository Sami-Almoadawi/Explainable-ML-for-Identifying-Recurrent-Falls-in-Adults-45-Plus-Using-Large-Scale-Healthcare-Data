from pathlib import Path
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
