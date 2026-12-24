"""Reproduce all long-form comparison tables offline from recorded medians and scores.

No private classifier/binary, API access, or newly generated text is needed for
this statistical reproduction. For raw-profile rescoring see score_pair.py.
"""
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import expit,logit
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import LeaveOneOut,cross_val_predict
from collections import Counter
ROOT=Path(__file__).resolve().parent
LOW,HIGH=.001,.23659514347019941
OLD_T=.4459787620160679
MEAN=-5.962733883300954
FEATURES={
 'original_response':['orig_logit','delta_logit','delta_q02'],
 'response_only':['delta_logit','delta_q02'],
 '+original_q02':['delta_logit','delta_q02','raw_q02'],
 'broader':['delta_logit','delta_q02','dqlow','dmedian','dabs','dfrac'],
 'broader+origQ':['delta_logit','delta_q02','raw_q02','dqlow','dmedian','dabs','dfrac'],
 'quantile_shape':['delta_logit','raw_q02','dq0','dq1','dq2','dq3','dq4','dq5','dq6'],
 'low_tail':['delta_logit','raw_q02','dq0','dq1','dq2','dqlow','dqlow5'],
 'original_shape':['delta_logit','delta_q02','q0','q1','q2','q3','q4','q5','q6']}
def features(row):
    """Positive finite entropy medians per anchor are stored in data/."""
    m0=np.array([row['before_'+c] for c in 'abcdefghijklmnopqrstuvwxyz'])
    m1=np.array([row['after_'+c] for c in 'abcdefghijklmnopqrstuvwxyz'])
    d=m1-m0
    q=np.quantile(m0,[.02,.05,.1,.25,.5,.75,.9])
    q1=np.quantile(m1,[.02,.05,.1,.25,.5,.75,.9])
    return dict(document=row.document,label=row.label,part=row.part,
        orig_logit=logit(row.score0),delta_logit=logit(row.score1)-logit(row.score0),
        raw_q02=row.q02_0,delta_q02=row.q02_1-row.q02_0,
        **{f'q{i}':v for i,v in enumerate(q)},
        **{f'dq{i}':v for i,v in enumerate(q1-q)},
        dmedian=np.median(d),dmean=d.mean(),dabs=np.abs(d).mean(),
        dfrac=np.mean(d>0),drms=np.sqrt(np.mean(d*d)),dstd=d.std(),
        dmin=d.min(),dmax=d.max(),dqlow=np.mean(d[np.argsort(m0)[:3]]),
        dqlow5=np.mean(d[np.argsort(m0)[:5]]),fixedq=m0[16],dfixedq=d[16])
def auc(d,score):return roc_auc_score(d.label,score)
def gated(d,p):
    return np.where(d.route=='human',d.s,np.where(d.route=='AI',2+d.s,1+p))
def fit(x,c,fs):
    m=make_pipeline(StandardScaler(),LogisticRegression(C=c,class_weight='balanced',max_iter=500))
    cv=cross_val_predict(m,x[fs],x.label,cv=LeaveOneOut(),method='predict_proba')[:,1]
    m.fit(x[fs],x.label)
    return m,cv
def fp_tp(d,z,t):
    z=np.asarray(z); y=d.label.values
    return dict(human_false_flags=int(sum((y==0)&(z>t))),ai_detected=int(sum((y==1)&(z>t))))
def score(d,method,lam,mu,pcol):
    s=d.s.values;q=d.q.values;p=d[pcol].fillna(.5).values;r=d.route.values
    if method=='separate_human':
        return np.where(r=='human',expit(logit(s)-lam*(q-1.1)),np.where(r=='rewrite',1+p,2+s))
    if method=='ordinal':
        return np.where(r=='human',s/LOW,np.where(r=='rewrite',1+p,2+(s-HIGH)))-lam*(q-1.1)
    if method=='signed':
        return np.where(r=='human',logit(s)-logit(LOW),np.where(r=='AI',logit(s)-logit(HIGH)+3,mu+logit(p)))-lam*(q-1.1)
    raise ValueError(method)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'reproduced');ap.add_argument('--sweeps',action='store_true');args=ap.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(ROOT/'data/cohort_scores.csv')
    med=pd.concat([pd.read_csv(p) for p in sorted((ROOT/'data').glob('paired_medians_*.csv'))],ignore_index=True)
    x=pd.DataFrame([features(r) for _,r in med.iterrows()]).merge(df[['document','test','s','route']],on='document',how='left')
    x.test=x.test.fillna(False).astype(bool)
    train=x[~x.test]; test=x[x.test]; te=df[df.test].copy();de=df[~df.test].copy()
    assert len(train)==37 and train.label.sum()==10 and len(test)==39 and len(te)==80 and not set(train.document)&set(te.document)
    # Use original row order used during the experiment (source part order, prior training, holdout, controls, new).
    # Logistic regression and tie-aware rank AUC are invariant to row ordering to numerical precision.
    gh=pd.read_csv(ROOT/'results/gptzero_human.csv')
    ga=pd.read_csv(ROOT/'results/gptzero_ai.csv')
    gpt=dict(zip(gh.document,1-gh.gptzero_human))|dict(zip(ga.name,1-ga.gptzero_human))
    te['gptzero_nonhuman']=te.document.map(gpt);assert te.gptzero_nonhuman.notna().all()
    m,cv=fit(train,.03,FEATURES['broader']);pt=m.predict_proba(test[FEATURES['broader']])[:,1]
    df['pnew']=df.document.map(dict(zip(train.document,cv))|dict(zip(test.document,pt)))
    assert df[df.route=='rewrite'].pnew.notna().all()
    te=df[df.test].copy();de=df[~df.test].copy()
    te['gptzero_nonhuman']=te.document.map(gpt)
    base=te.s.values
    old=gated(te,te.p)
    mod=gated(te,expit(logit(te.p.fillna(.5))-.7482225650226763*(logit(te.s)-MEAN)))
    optim=gated(te,expit(logit(te.p.fillna(.5))-.65*(logit(te.s)-MEAN)))
    broad=gated(te,te.pnew)
    z=score(te,'signed',0,0,'pnew');zd=score(de,'signed',0,0,'pnew')
    best=score(te,'signed',3,0,'pnew')
    c=float(np.sort(zd[de.label.values==0])[-4]);c_test=np.sort(z[te.label.values==0])[-4]
    summary=dict(gptzero_auc=auc(te,te.gptzero_nonhuman),frozen_nero_auc=auc(te,base),
        old_ranked_cascade_auc=auc(te,old),cancel_baseline_auc=auc(te,mod),optimized_weight_auc=auc(te,optim),
        broad_strict_gate_auc=auc(te,broad),broad_unified_auc=auc(te,z),retrospective_q02_variant_auc=auc(te,best),
        broad_routed_auc=roc_auc_score(test.label,pt),broad_development_routed_loocv_auc=roc_auc_score(train.label,cv),
        broad_natural_cutoff=fp_tp(te,z,0),broad_dev_5pct_cutoff=fp_tp(te,z,c),development_cutoff=c,
        broad_test_at_3_human_fp=fp_tp(te,z,c_test),
        original_default_nero=fp_tp(te,base,HIGH),original_low_cutoff=fp_tp(te,base,.003),old_locked_cascade=fp_tp(te,old,1+OLD_T))
    print(json.dumps(summary,indent=2))
    assert abs(summary['broad_unified_auc']-.9600)<1e-12,summary
    assert abs(summary['gptzero_auc']-.921875)<1e-12
    assert summary['broad_natural_cutoff']==dict(human_false_flags=0,ai_detected=33)
    assert summary['broad_dev_5pct_cutoff']==dict(human_false_flags=1,ai_detected=35)
    te['unified_logit']=z;te['unified_score']=expit(z);te['candidate_at_0_5']=(z>0).astype(int);te['candidate_at_dev_cutoff']=(z>c).astype(int)
    te.to_csv(out/'predictions.csv',index=False)
    x.to_csv(out/'profile_response_features.csv',index=False)
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    if args.sweeps:
        sweep=[]
        for name,fs in FEATURES.items():
            for cc in [.01,.03,.1,.3,1,3,10]:
                model,oof=fit(train,cc,fs);pp=model.predict_proba(test[fs])[:,1]
                t=te.document.map(dict(zip(test.document,pp)))
                sweep.append(dict(name=name,C=cc,cv_auc=roc_auc_score(train.label,oof),test_routed_auc=roc_auc_score(test.label,pp),test_all_auc=auc(te,gated(te,t))))
        pd.DataFrame(sweep).to_csv(out/'response_feature_sweep.csv',index=False)
        sweep=[]
        for method in ['separate_human','ordinal','signed']:
            for lam in [0,.1,.25,.5,.75,1,1.5,2,3,4,5,6,8,10,12,15,20,30,40,60,80]:
                for mu in ([0,.5,1,1.5,2,3] if method=='signed' else [0]):
                    t=score(te,method,lam,mu,'pnew');v=score(de,method,lam,mu,'pnew')
                    c=np.sort(t[te.label.values==0])[-4]
                    sweep.append(dict(method=method,lambda_=lam,mu=mu,dev_auc=auc(de,v),test_auc=auc(te,t),test_ai_at_3fp=fp_tp(te,t,c)['ai_detected']))
        pd.DataFrame(sweep).rename(columns={'lambda_':'lambda'}).to_csv(out/'broader_unified_sweep.csv',index=False)
        # Initial Q02 global score sweep, with the previous frozen stage-2 probabilities.
        def old_global(d,w,method,lam):
            s=d.s.values; q=d.q.values; p=d.p.fillna(.5).values; route=d.route.values
            pr=expit(logit(p)-w*(logit(s)-MEAN))
            if method=='pwl_logit':
                z=logit(np.where(route=='rewrite',LOW+(HIGH-LOW)*pr,s))
            elif method=='ordinal':
                z=np.where(route=='human',s/LOW,np.where(route=='rewrite',1+pr,2+(s-HIGH)/(1-HIGH)))
            else:
                z=np.where(route=='human',logit(s)-logit(LOW),np.where(route=='AI',logit(s)-logit(HIGH)+3,1.5+logit(pr)/2))
            return z-lam*(q-1.1)
        rows=[]
        for method in ['pwl_logit','ordinal','signed']:
            for w in [0,.25,.5,.748222565,1,1.5]:
                for lam in [0,.1,.2,.3,.5,.75,1,1.5,2,3,4,5,6,8,10,12,16,20,25,30,40]:
                    rows.append(dict(method=method,w=w,lambda_=lam,dev_auc=auc(de,old_global(de,w,method,lam)),test_auc=auc(te,old_global(te,w,method,lam))))
        pd.DataFrame(rows).rename(columns={'lambda_':'lambda'}).to_csv(out/'global_q02_sweep.csv',index=False)
if __name__=='__main__':main()
