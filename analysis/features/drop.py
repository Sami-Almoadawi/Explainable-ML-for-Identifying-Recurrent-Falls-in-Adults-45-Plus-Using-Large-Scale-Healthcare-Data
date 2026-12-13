from shared import *
A,B=impute(D,T)
train=sets(A)['Combined'];test=sets(B)['Combined']
groups={'Limitations':['Limitations','JointBurden'],'Conditions8':['Conditions8','JointBurden'],'Conditions4':['Conditions4','Conditions8','JointBurden'],'JointBurden':['JointBurden'],'WalkInteractions':['Walk_Age','Walk_Female','Walk_Cognition','Walk_Depression'],'DualDistress':['DualDistress'],'Kidney':['Kidney','Conditions8','JointBurden'],'COPD':['COPD','Conditions8','JointBurden'],'Asthma':['Asthma','Conditions8','JointBurden'],'Cardiac':['HeartAttack','Coronary','Conditions8','JointBurden'],'Education':['Education'],'Partnered':['Partnered'],'Walking':['Walking','Walk_Age','Walk_Female','Walk_Cognition','Walk_Depression','Limitations','JointBurden'],'Depression':['Depression','Conditions4','Conditions8','JointBurden','Walk_Depression']}
for name,cols in groups.items():
 U=train.drop(columns=cols).to_numpy(float)
 V=test.drop(columns=cols).to_numpy(float)
 sc=StandardScaler().fit(U)
 m=model(42)
 m.fit(sc.inverse_transform(sc.transform(U)),y,sample_weight=len(y)/(2*np.bincount(y)[y]))
 np.save('private/drop_'+name+'.npy',m.predict_proba(V)[:,1])
 print(name,flush=True)
save('dropped_inputs',[dict(group=k,removed=' '.join(v)) for k,v in groups.items()])
