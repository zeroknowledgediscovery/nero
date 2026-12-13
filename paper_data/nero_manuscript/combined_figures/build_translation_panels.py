#!/usr/bin/env python3
"""Regenerate Figure 3c,d from frozen per-pair results."""
import csv
import math
import sys
from pathlib import Path
root = Path(sys.argv[1]) / 'results/cross_language_gutenberg/expanded/results'
out = Path(__file__).resolve().parent / 'data'
out.mkdir(exist_ok=True)
def read(name):
    with (root / name).open(newline='') as f:
        return list(csv.DictReader(f))
def write(name, rows):
    with (out / (name+'.csv')).open('w', newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def q(a,p):
    b=sorted(a); i=(len(b)-1)*p; j=math.floor(i)
    return b[j]+(i-j)*(b[min(j+1,len(b)-1)]-b[j])
def bootstrap(groups,n):
    state=42; vals=[]
    for _ in range(20000):
        s=0.0
        for group in groups:
            for _ in group:
                state=(1664525*state+1013904223)&0xffffffff
                s+=group[state*len(group)//2**32]
        vals.append(s/n)
    return q(vals,.025),q(vals,.975)
rows=[r for r in read('theme_pairs.csv') if r['seed']=='20261212']
gaps=[]
for i,f in enumerate(['gpt4','gpt4o','gpt5']):
    for j,l in enumerate(['fr','de']):
        a=[r for r in rows if r['family']==f and r['target']==l]
        groups=[[float(r['target_difference']) for r in a if r['theme']==k] for k in ['romance','speculative']]
        v=sum(groups,[]); n=len(v); assert n==[12,48,48][i] and len(a)==n
        mean=sum(v)/n; lo,hi=bootstrap(groups,n)
        gaps.append(dict(family=f,lang=l,n=n,mean=mean,lo=lo,hi=hi,xlo=mean-lo,xhi=hi-mean,y=2-i+(.15 if j==0 else -.15)))
write('translation_gap',gaps)
for l in ['fr','de']: write('translation_gap_'+l,[r for r in gaps if r['lang']==l])
rows=read('french_window_compression.csv'); assert len(rows)==387 and {r['seed'] for r in rows}=={'20261212'}
comp=[]
for i,k in enumerate(['published','machine']):
    a=[r for r in rows if (r['cohort']=='published' if k=='published' else r['cohort'].endswith('_argos'))]
    assert len(a)==[65,322][i]
    for j,m in enumerate(['nero','gzip','xz']):
        v=[float(r[m+'_common_ratio']) for r in a]; assert all(math.isfinite(x) and x>0 for x in v)
        lo,md,hi=[q(v,p) for p in [.25,.5,.75]]
        comp.append(dict(cohort=k,method=m,n=len(v),median=md,lo=lo,hi=hi,x=math.log2(md),xlo=math.log2(md/lo),xhi=math.log2(hi/md),y=2-j+(.15 if i==0 else -.15)))
write('compression_ratio',comp)
for k in ['published','machine']: write('compression_ratio_'+k,[r for r in comp if r['cohort']==k])
