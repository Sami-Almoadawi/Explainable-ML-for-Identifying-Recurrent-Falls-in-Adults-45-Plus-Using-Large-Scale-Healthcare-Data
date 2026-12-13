from pathlib import Path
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
