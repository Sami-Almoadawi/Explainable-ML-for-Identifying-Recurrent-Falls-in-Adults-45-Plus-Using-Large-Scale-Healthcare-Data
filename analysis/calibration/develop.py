"""Freeze all policies from development scores before opening temporal predictions."""
from common import *
def run():
    y,w,ids=d['y'],d['w'],d['ids']
    w=w/w.mean()
    rows=[]
    for tag in tags:
        v=oof(tag)
        for method in methods:
            p=np.zeros(len(y))
            for i in range(1,6):
                a=ids!=i
                p[~a]=calibrate(method,v[a],y[a],w[a])(v[~a])
            # All attainable nonempty cutoffs. Ties favor the larger threshold.
            j=np.argsort(-p,kind='stable')
            k=np.r_[np.diff(p[j])!=0,True]
            tp=np.cumsum((w*y)[j])[k]
            fp=np.cumsum((w*(1-y))[j])[k]
            t=p[j][k]
            se=tp/tp[-1]; sp=1-fp/fp[-1]
            f=2*tp/(tp+fp+tp[-1])
            ix=int(np.argmax(f))
            rows.append(dict(tag=tag,calibration=method,**stats(y,p,w),fixed=.2,f1_opt=t[ix],youden=t[np.argmax(se+sp)],sens80=t[np.argmax(se>=.8)],development_f1=f[ix]))
        print(tag,flush=True)
    x=save('development',rows)
    win=x.loc[x.brier.idxmin()]
    lock=dict(tag=win.tag,calibration=win.calibration,policy='f1_opt',threshold=win.f1_opt,sha256=hashlib.sha256((out/'development.csv').read_bytes()).hexdigest())
    (out/'policy.json').write_text(json.dumps(lock,indent=2))
    print(lock)
if __name__=='__main__':run()
