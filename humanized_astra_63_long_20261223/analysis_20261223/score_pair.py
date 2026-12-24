"""Recompute NERO profiles and paired features with a privately supplied, hash-matched runtime.

Input is two exact normalized ASCII text files. Match the recorded full and
equal-length SHA-256s before using the outputs. Does not generate rewrites.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import lightgbm as lgb
from scipy.special import logit
from reproduce import features
import pandas as pd
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('rewritten',type=Path)
 p.add_argument('--repo',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--model',type=Path,required=True);p.add_argument('--document',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 sys.path.insert(0,str(a.repo.resolve()/'webapp'))
 from engine import score_window,aggregate,FEATURE_SHA
 from train_10k import partial_vector
 f=json.loads((ROOT/'data/runtime_fingerprints.json').read_text())
 assert sha(a.binary.read_bytes())==f['binary_sha256'] and sha(a.model.read_bytes())==f['model_sha256'] and FEATURE_SHA==f['feature_sha256']
 table=pd.concat([pd.read_csv(x) for x in (ROOT/'data').glob('paired_medians_*.csv')]);r=table[table.document==a.document]
 assert len(r)==1; r=r.iloc[0]
 o,e=a.original.read_bytes(),a.rewritten.read_bytes()
 assert sha(o)==r.original_full_sha and sha(e)==r.edited_full_sha
 assert not (set(o)|set(e))-set(b' abcdefghijklmnopqrstuvwxyz')
 n=min(len(o),len(e));assert 60000<n<=80000
 o,e=o[:n],e[:n]
 assert sha(o)==r.sha0 and sha(e)==r.sha1
 model=lgb.Booster(model_file=str(a.model.resolve()))
 def compute(b):
  v=score_window(b,a.binary.resolve());m=aggregate(v,'q');s=float(model.predict(partial_vector(v).reshape(1,-1),num_threads=1)[0]);return v,m,s
 v0,m0,s0=compute(o);v1,m1,s1=compute(e)
 assert abs(s0-r.score0)<1e-9 and abs(s1-r.score1)<1e-9
 assert abs(m0['q02']-r.q02_0)<1e-9 and abs(m1['q02']-r.q02_1)<1e-9
 for before,prof in [('before_',v0),('after_',v1)]:
  for c in 'abcdefghijklmnopqrstuvwxyz':
   val=float(np.median([v for v in prof[c] if v is not None and v>0]))
   assert np.isclose(val,r[before+c],rtol=1e-10,atol=1e-12)
 a.out.write_text(json.dumps(dict(document=a.document,sha0=sha(o),sha1=sha(e),profile0=v0,profile1=v1,features=features(r)),indent=2))
 print('Verified raw profiles for',a.document)
if __name__=='__main__':main()
