from infer import *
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
