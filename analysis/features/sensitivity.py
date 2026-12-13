from infer import *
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
