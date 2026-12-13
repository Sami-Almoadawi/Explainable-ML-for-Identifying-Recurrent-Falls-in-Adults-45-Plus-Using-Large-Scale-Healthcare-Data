from infer import *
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
