from pathlib import Path
import numpy as np,pandas as pd
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
out=root/'figures';out.mkdir(exist_ok=True)
def read(n):return pd.read_csv(root/(n+'.csv'))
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
