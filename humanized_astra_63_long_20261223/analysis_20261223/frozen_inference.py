"""Locked v1 scoring; no model fitting, threshold selection, or API calls.

For each text, supply the original full-window frozen base score. For routed
texts supply the paired equal-length normalized prefix metrics and all 26
positive finite anchor medians. The source document must be in the locked
60,001–80,000 normalized-character domain. This module operates on metrics;
native extraction/rewrite execution are separate steps (see FROZEN.md).
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT / 'frozen_manifest.json').read_text())
LOW, HIGH = LOCK['routing']['lower'], LOCK['routing']['upper']
CUTOFF = LOCK['decision']['primary_logit_cutoff']
FEATURES = LOCK['features']

def load_params(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != LOCK['parameter_sha256']:
        raise ValueError('Parameter file differs from locked v1')
    p = json.loads(raw)
    if p['config_id'] != LOCK['config_id'] or p['feature_order'] != FEATURES:
        raise ValueError('Wrong configuration or feature order')
    return p

def route(s):
    if not np.isfinite(s) or not 0 <= s <= 1:
        raise ValueError('Original base score is unavailable or invalid')
    return 'human' if s <= LOW else 'AI' if s > HIGH else 'rewrite'

def paired_features(score0, score1, q02_0, q02_1, before, after):
    b, a = np.asarray(before, dtype=float), np.asarray(after, dtype=float)
    if (b.shape != (26,) or a.shape != (26,) or not np.isfinite(b).all()
            or not np.isfinite(a).all() or np.any(b <= 0) or np.any(a <= 0)
            or not 0 < score0 < 1 or not 0 < score1 < 1
            or not np.isfinite([q02_0, q02_1]).all()):
        raise ValueError('Incomplete or invalid paired profile; abstain')
    d = a-b
    return np.array([logit(score1)-logit(score0), q02_1-q02_0,
                     d[np.argsort(b)[:3]].mean(), np.median(d),
                     np.abs(d).mean(), np.mean(d > 0)])

def score(s, params, paired=None):
    """Return one continuous score and a decision at the fixed primary cutoff."""
    r = route(s)
    if r == 'human':
        z = logit(s)-logit(LOW)
    elif r == 'AI':
        z = 3+logit(s)-logit(HIGH)
    else:
        if paired is None:
            return dict(route=r, status='abstain', unified_score=None,
                        unified_logit=None, ai_detected=None)
        x = np.asarray(paired, dtype=float)
        if x.shape != (6,) or not np.isfinite(x).all():
            raise ValueError('Invalid response feature vector; abstain')
        z = ((x-np.asarray(params['fit_mean']))/np.asarray(params['fit_scale'])) @ np.asarray(params['coef']) + params['intercept']
    return dict(route=r, status='scored', unified_score=float(expit(z)),
                unified_logit=float(z), ai_detected=int(z>CUTOFF))

def verify_archive(params):
    """No fitting: recompute archived 80-case scores and compare row by row."""
    for name, expected in LOCK['archive_sha256'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Archived input changed: {name}')
    cohort = pd.read_csv(ROOT/'data/cohort_scores.csv')
    test = cohort[cohort.test].copy()
    med = pd.concat([pd.read_csv(p) for p in sorted((ROOT/'data').glob('paired_medians_*.csv'))])
    paired = med.set_index('document')
    pred = []
    for row in test.itertuples():
        x = None
        if route(row.s) == 'rewrite':
            m = paired.loc[row.document]
            x = paired_features(m.score0,m.score1,m.q02_0,m.q02_1,
                                [m['before_'+c] for c in 'abcdefghijklmnopqrstuvwxyz'],
                                [m['after_'+c] for c in 'abcdefghijklmnopqrstuvwxyz'])
        r=score(row.s,params,x)
        assert r['route']==row.route and r['status']=='scored'
        pred.append(dict(document=row.document,label=row.label,**r))
    p=pd.DataFrame(pred)
    ref=pd.read_csv(ROOT/'results/nero_broader_candidate.csv').set_index('document').loc[p.document]
    np.testing.assert_allclose(p.unified_score,ref.unified_score,rtol=0,atol=1e-12)
    auc=roc_auc_score(p.label,p.unified_score)
    fp=int(((p.label==0)&(p.ai_detected==1)).sum())
    tp=int(((p.label==1)&(p.ai_detected==1)).sum())
    natural_fp=int(((p.label==0)&(p.unified_logit>0)).sum())
    natural_tp=int(((p.label==1)&(p.unified_logit>0)).sum())
    assert len(p)==80 and (abs(auc-.96)<1e-12 and (fp,tp)==(1,35) and (natural_fp,natural_tp)==(0,33))
    return dict(n=80,auc=auc,human_false_flags=fp,ai_detected=tp,
                natural_human_false_flags=natural_fp,natural_ai_detected=natural_tp)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--params',required=True,type=Path)
    ap.add_argument('--verify',action='store_true',required=True)
    a=ap.parse_args()
    print(json.dumps(verify_archive(load_params(a.params)),indent=2))
