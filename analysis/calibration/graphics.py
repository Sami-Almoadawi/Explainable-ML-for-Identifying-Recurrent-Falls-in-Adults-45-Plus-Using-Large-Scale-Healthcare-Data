import report as r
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
