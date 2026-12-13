from shared import *
design=np.load('private/strata.npz')
iv,n=design['iv'],design['n']
def se(x):
 a=np.bincount(iv,weights=x,minlength=len(n));b=np.bincount(iv,weights=x*x,minlength=len(n))
 return np.sqrt((np.maximum(0,b-a*a/n)*n/np.maximum(1,n-1)).sum()+b[n==1].sum())
def ratio(a,b):
 v=a.sum()/b.sum()
 return v,(a-b*v)/b.sum()
def auc(s):
 ids=np.unique(s,return_inverse=True)[1].ravel()
 a=np.bincount(ids,weights=q*z);b=np.bincount(ids,weights=q*(1-z))
 L=(b.cumsum()-.5*b)/b.sum();H=(a.sum()-a.cumsum()+.5*a)/a.sum()
 v=(a*L).sum()/a.sum()
 return v,q*(z*(L[ids]-v)/a.sum()+(1-z)*(H[ids]-v)/b.sum())
def compare(name,first,second):
 diff=first[0]-second[0];sd=se(first[1]-second[1])
 return dict(contrast=name,delta=diff,lo=diff-1.96*sd,hi=diff+1.96*sd,p=2*norm.sf(abs(diff)/sd) if sd else 1)
def adjusted(name,rows):
 x=pd.DataFrame(rows).sort_values('p')
 x['holm']=np.minimum(1,np.maximum.accumulate(x.p.to_numpy()*np.arange(len(x),0,-1)))
 save(name,x)
