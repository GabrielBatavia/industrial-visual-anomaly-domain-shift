import numpy as np
from scipy.stats import binomtest

METRICS=['auroc','fpr','fnr','sensitivity','specificity','balanced_accuracy']

def align(frame, ids):
    if frame.image_id.duplicated().any() or set(frame.image_id)!=set(ids):
        raise ValueError('Missing or duplicated paired IDs')
    return frame.set_index('image_id').loc[ids]

def ambiguity(scores, tau, half_unit):
    s=np.asarray(scores)
    return np.where(s+half_unit<tau,'definitely_normal',np.where(s-half_unit>=tau,'definitely_anomalous','ambiguous'))

def weighted_auc(y,s,w):
    """Batch weighted Mann–Whitney AUC, half credit for tied scores."""
    y,s=np.asarray(y),np.asarray(s);w=np.atleast_2d(w).astype(float)
    order=np.argsort(s,kind='stable');ss=s[order];ys=y[order];ws=w[:,order]
    starts=np.r_[0,np.flatnonzero(np.diff(ss))+1]
    neg=np.add.reduceat(ws*(ys==0),starts,axis=1)
    pos=np.add.reduceat(ws*(ys==1),starts,axis=1)
    numerator=(pos*(np.cumsum(neg,axis=1)-.5*neg)).sum(1)
    den=(w[:,y==0].sum(1)*w[:,y==1].sum(1))
    return np.divide(numerator,den,out=np.full(len(w),np.nan),where=den>0)

def weighted_metrics(y,s,tau,w):
    y,s=np.asarray(y),np.asarray(s);w=np.atleast_2d(w).astype(float);p=s>=tau
    n=w[:,y==0].sum(1);d=w[:,y==1].sum(1)
    fpr=np.divide(w[:,(y==0)&p].sum(1),n,out=np.full(len(w),np.nan),where=n>0)
    fnr=np.divide(w[:,(y==1)&~p].sum(1),d,out=np.full(len(w),np.nan),where=d>0)
    return np.column_stack((weighted_auc(y,s,w),fpr,fnr,1-fnr,1-fpr,1-(fpr+fnr)/2))

def metrics(y,s,tau):
    x=weighted_metrics(y,s,tau,np.ones(len(y)))[0]
    p=np.asarray(s)>=tau;y=np.asarray(y)
    out=dict(zip(METRICS,x.tolist()))
    for key,mask in [('tn',(y==0)&~p),('fp',(y==0)&p),('fn',(y==1)&~p),('tp',(y==1)&p)]:out[key]=int(mask.sum())
    out.update(n_normal=int((y==0).sum()),n_defective=int((y==1).sum()),accuracy=float((p==y).mean()))
    return out

def weights(y,B,seed,groups=None):
    rng=np.random.default_rng(seed); y=np.asarray(y)
    if groups is None:
        w=np.zeros((B,len(y)),dtype=np.int32)
        for label in [0,1]:
            ix=np.flatnonzero(y==label)
            if not len(ix):raise ValueError('Both classes required')
            w[:,ix]=rng.multinomial(len(ix),np.full(len(ix),1/len(ix)),size=B)
        return w
    _,index=np.unique(groups,return_inverse=True);G=int(index.max()+1)
    return rng.multinomial(G,np.full(G,1/G),size=B)[:,index]

def bootstrap_deltas(y,s0,shifted,tau,w):
    out=[]
    for start in range(0,len(w),250):
        ww=w[start:start+250];base=weighted_metrics(y,s0,tau,ww)
        out.append(np.stack([weighted_metrics(y,s,tau,ww)-base for s in shifted],axis=1))
    return np.concatenate(out)

def interval(x):
    x=np.asarray(x);finite=x[np.isfinite(x)]
    return [float(v) for v in np.quantile(finite,[.025,.975])] if len(finite) else [None,None]

def holm(p):
    p=np.asarray(p);order=np.argsort(p);out=np.empty(len(p));out[order]=np.minimum(1,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    return out

def transitions(y,s0,s1,tau):
    y=np.asarray(y);p0=s0>=tau;p1=s1>=tau
    return np.where(p0==p1,np.where(p1==y,'stable_correct','stable_incorrect'),np.where(p1==y,'recovered_error',np.where(y==0,'new_false_positive','new_false_negative')))

def mcnemar_counts(t):
    t=np.asarray(t);b=int(np.isin(t,['new_false_positive','new_false_negative']).sum());c=int((t=='recovered_error').sum())
    return b,c,float(binomtest(b,b+c,.5).pvalue) if b+c else 1.

def graph_components(ids,pairs):
    parent={x:x for x in ids}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b in pairs:
        if a not in parent or b not in parent:raise ValueError('Unknown candidate ID')
        aa,bb=find(a),find(b)
        if aa!=bb:parent[max(aa,bb)]=min(aa,bb)
    return {x:find(x) for x in ids}
