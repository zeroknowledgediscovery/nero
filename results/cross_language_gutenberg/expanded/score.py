#!/usr/bin/env python3
"""Run NERO on offline text pairs or recompute all summaries from saved cutoff rows."""
import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import random
import re
import statistics
import subprocess
import tempfile
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from stage import body
from translate import atom, digest

BINARY_SHA='9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486'
ANCHORS={'fr':'q','de':'v'}
CUTOFFS=range(41)
COLUMNS='cohort work target title en_id target_id en_sha target_sha window seed anchor cutoff en_start target_start en_rate target_rate'.split()
def good(x):
    return x not in (None, '') and math.isfinite(float(x)) and float(x)>0
def normalize(text):
    text=text.lower().replace('œ','oe').replace('æ','ae').replace('ß','ss')
    text=''.join(c for c in unicodedata.normalize('NFKD',text) if not unicodedata.combining(c))
    return ' '.join(re.sub(r'[^a-z\s]','',text).split()).encode('ascii')
def csvrows(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))
def writecsv(path,cols,rows):
    import io
    out=io.StringIO(newline='');w=csv.DictWriter(out,cols,lineterminator='\n');w.writeheader();w.writerows(rows)
    atom(path,out.getvalue().encode())
def run_one(args):
    row,seed,root,run,binary=args
    n=int(row['window']);target=row['target'];anchor=ANCHORS[target]
    raw=[(root/row[s+'_path']).read_bytes() for s in ('en','target')]
    hashes=[digest(d) for d in raw]
    expected=[row.get(s+'_sha','') for s in ('en','target')]
    if any(e and e!=h for e,h in zip(expected,hashes)):raise ValueError('Text digest mismatch: '+str(row))
    meta={k:row[k] for k in ('cohort','work','target','title','en_id','target_id')}
    meta.update(en_sha=hashes[0],target_sha=hashes[1],window=n,seed=seed,anchor=anchor)
    stamp=digest(json.dumps(dict(meta,binary=BINARY_SHA,protocol=1),sort_keys=True).encode())
    cache=run/'checkpoints'/(stamp+'.csv')
    if cache.exists():
        saved=csvrows(cache)
        if [int(r['cutoff']) for r in saved]==list(CUTOFFS):return saved
    data=[normalize(t.decode('utf-8-sig')) for t in raw]
    if min(map(len,data))<n:raise ValueError('Short normalized input: '+str(row))
    rng=random.Random(f'nero-fr-de-v1:{seed}:{row["work"]}')
    positions=[rng.random() for _ in CUTOFFS]
    env=dict(os.environ,OMP_NUM_THREADS='1',OMP_THREAD_LIMIT='1')
    rows=[]
    with tempfile.TemporaryDirectory() as td:
        inp,out=Path(td)/'input.txt',Path(td)/'rate.json'
        for m,rel in enumerate(positions):
            record=dict(meta,cutoff=m)
            for side,doc in zip(('en','target'),data):
                start=int(rel*(len(doc)-n+1));inp.write_bytes(doc[start:start+n]);out.unlink(missing_ok=True)
                cmd=[str(binary),'-f',str(inp),'-w',str(ord(anchor)-97),'-x','0','-R','1','-d','200000','-M',str(m),'--shared-counts','-o',str(out)]
                p=subprocess.run(cmd,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=180)
                if p.returncode!=0:raise RuntimeError(f'{row["work"]}/{m}: '+p.stderr.decode(errors='replace')[-800:])
                rate=json.loads(out.read_text())['entropy_rate'][m]
                record[side+'_start']=start;record[side+'_rate']=rate
            rows.append(record)
    writecsv(cache,COLUMNS,rows)
    print(row['cohort'],row['work'],target,seed,'41 cutoffs',flush=True)
    return rows
def replay(rows,output):
    pairs=defaultdict(list)
    for r in rows:pairs[r['cohort'],r['work'],r['target'],str(r['seed'])].append(r)
    summaries=[]
    for key,entries in sorted(pairs.items()):
        c,w,t,s=key
        if sorted(int(r['cutoff']) for r in entries)!=list(CUTOFFS):raise ValueError('Incomplete or duplicate cutoffs for '+str(key))
        en=[float(r['en_rate']) for r in entries if good(r['en_rate'])]
        other=[float(r['target_rate']) for r in entries if good(r['target_rate'])]
        common=[r for r in entries if good(r['en_rate']) and good(r['target_rate'])]
        med=statistics.median
        h=med(en) if en else None;v=med(other) if other else None
        joint=(med(float(r['target_rate']) for r in common)/med(float(r['en_rate']) for r in common)) if common else None
        sums=dict(cohort=c,work=w,target=t,seed=s,title=entries[0]['title'],en_id=entries[0]['en_id'],
                  target_id=entries[0]['target_id'],window=entries[0]['window'],anchor=ANCHORS[t],
                  en_usable=len(en),target_usable=len(other),common=len(common),en_rate=h,target_rate=v,
                  ratio=(v/h if h and v else None),common_ratio=joint)
        summaries.append(sums)
    if summaries:writecsv(output,list(summaries[0]),summaries)
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    run=sub.add_parser('run')
    for n in ('pairs','binary','out'):run.add_argument(n,type=Path)
    run.add_argument('--seeds',nargs='+',type=int,default=[20261212])
    run.add_argument('--jobs',type=int,default=4)
    rep=sub.add_parser('replay');rep.add_argument('cutoffs',type=Path);rep.add_argument('out',type=Path)
    a=p.parse_args()
    if a.cmd=='replay':replay(csvrows(a.cutoffs),a.out);return
    b=a.binary.resolve()
    if digest(b.read_bytes())!=BINARY_SHA:raise ValueError('Unexpected NERO binary')
    pairs=csvrows(a.pairs)
    keys=[(r['cohort'],r['work'],r['target']) for r in pairs]
    if len(keys)!=len(set(keys)) or len(a.seeds)!=len(set(a.seeds)):raise ValueError('Duplicate work, language or crop seed')
    with ThreadPoolExecutor(a.jobs) as pool:
        chunks=pool.map(run_one,((r,s,a.pairs.parent,a.out,b) for r in pairs for s in a.seeds))
        rows=[row for chunk in chunks for row in chunk]
    writecsv(a.out/'cutoffs.csv',COLUMNS,rows)
    replay(rows,a.out/'pairs.csv')

if __name__=='__main__':main()
