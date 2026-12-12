#!/usr/bin/env python3
"""Summarize frozen title-level estimates, keeping source works and crop seeds distinct."""
import argparse
import csv
import hashlib
import statistics
from collections import defaultdict
from pathlib import Path
from score import csvrows, writecsv

PRIMARY='20261212'
REPEAT='20261213'
NAMES={'published':'Published translations','gutenberg_argos':'Gutenberg','gpt4_argos':'GPT-4',
       'gpt4o_argos':'GPT-4o','gpt5_argos':'GPT-5','claude_argos':'Claude Sonnet 4','gemini_argos':'Gemini 2.5 Pro'}
ORDER=['gutenberg_argos','gpt4_argos','gpt4o_argos','gpt5_argos','claude_argos','gemini_argos']
def quantile(values,p):
    vals=sorted(values);at=(len(vals)-1)*p;j=int(at)
    return vals[j]+(at-j)*(vals[min(j+1,len(vals)-1)]-vals[j])
def summarize(pairs, frame, catalog, out):
    info={r['key']:r for r in csvrows(frame)}
    records={(r['target'],r['work']):r for r in csvrows(catalog)}
    docs=csvrows(pairs);keys=[(r['cohort'],r['work'],r['target'],r['seed']) for r in docs]
    if len(keys)!=len(set(keys)):raise ValueError('Duplicate work/language/seed estimates')
    buckets=defaultdict(list);repeat=defaultdict(dict)
    for r in docs:
        c,w,l,s=(r['cohort'],r['work'],r['target'],r['seed'])
        groups=['all']
        if c=='published':
            groups.append('earlier' if records[l,w]['prior_pair']=='1' else 'added')
        else:
            if info[w]['fixed']=='1':groups.append('fixed_length_panel')
            if info[w]['paired']=='1':groups.append('theme_paired_panel')
        for g in groups:buckets[c,l,s,g].append(r)
        repeat[c,l,w][s]=r
    summaries=[]
    for (c,l,s,g),rs in sorted(buckets.items()):
        ok=[r for r in rs if r['ratio'] not in ('',None)]
        values=[float(r['ratio']) for r in ok];n=len(values)
        def ratio_stat(f):return f(values) if n else ''
        shared=[float(r['common_ratio']) for r in ok if r['common_ratio']]
        med=statistics.median
        summaries.append(dict(cohort=c,target=l,seed=s,subset=g,attempted=len(rs),scored=n,
            higher=sum(v>1 for v in values),lower=sum(v<1 for v in values),equal=sum(v==1 for v in values),
            median_ratio=ratio_stat(med),q25=ratio_stat(lambda v:quantile(v,.25)),
            q75=ratio_stat(lambda v:quantile(v,.75)),minimum=ratio_stat(min),maximum=ratio_stat(max),
            en_median=med(float(r['en_rate']) for r in ok) if n else '',
            target_median=med(float(r['target_rate']) for r in ok) if n else '',
            ratio_of_medians=med(float(r['target_rate']) for r in ok)/med(float(r['en_rate']) for r in ok) if n else '',
            common_cutoff_median=med(shared) if shared else '',
            both_full=sum(int(r['common'])==41 for r in rs)))
    writecsv(out/'summary.csv',list(summaries[0]),summaries)
    seeds=defaultdict(list)
    for (c,l,w),d in repeat.items():
        if PRIMARY in d and REPEAT in d and d[PRIMARY]['ratio'] and d[REPEAT]['ratio']:
            seeds[c,l].append((float(d[PRIMARY]['ratio']),float(d[REPEAT]['ratio'])))
    stable=[]
    for (c,l),v in sorted(seeds.items()):
        a,b=zip(*v)
        stable.append(dict(cohort=c,target=l,works=len(v),median_primary=statistics.median(a),
               median_repeat=statistics.median(b),both_higher=sum(x>1 and y>1 for x,y in v),
               both_lower=sum(x<1 and y<1 for x,y in v),crossed_unity=sum((x-1)*(y-1)<0 for x,y in v),
               median_absolute_change=statistics.median(abs(x-y) for x,y in v)))
    if stable:writecsv(out/'repeatability.csv',list(stable[0]),stable)
    return docs,summaries

def figure_data(docs,summaries,out):
    import math
    out.mkdir(parents=True,exist_ok=True)
    bounds=[-.5,.5];values={}
    for lang,offset in [('fr',.14),('de',-.14)]:
        rows=[r for r in docs if r['cohort']=='published' and r['target']==lang and r['seed']==PRIMARY and r['ratio']]
        pts=[]
        for r in rows:
            jitter=int(hashlib.sha256(r['work'].encode()).hexdigest()[:8],16)/(2**32-1)-.5
            x=math.log2(float(r['ratio']));bounds.append(x)
            pts.append(dict(x=x,y=(1 if lang=='fr' else 0)+jitter*.37))
        writecsv(out/f'published_{lang}.csv',['x','y'],pts)
        for target,cohorts in [('pub',['published']),('mt',ORDER)]:
            rr=[]
            for i,c in enumerate(cohorts):
                s=next(q for q in summaries if q['cohort']==c and q['target']==lang and q['seed']==PRIMARY and q['subset']=='all')
                if not int(s['scored']):continue
                x=math.log2(float(s['median_ratio']));low=math.log2(float(s['q25']));high=math.log2(float(s['q75']))
                bounds.extend([low,high])
                y=((1 if lang=='fr' else 0) if target=='pub' else (len(ORDER)-1-i+offset))
                rr.append(dict(x=x,y=y,minus=x-low,plus=high-x,n=s['scored']))
                values[c,lang]=s['scored']
            writecsv(out/f'{target}_summary_{lang}.csv',['x','y','minus','plus','n'],rr)
    lo=math.floor((min(bounds)-.08)*2)/2;hi=math.ceil((max(bounds)+.08)*2)/2
    ticks=list(range(math.ceil(lo),math.floor(hi)+1))
    (out/'range.tex').write_text('\\def\\xminval{'+str(lo)+'}\\def\\xmaxval{'+str(hi)+'}\n'
       +'\\pgfplotsset{ratio ticks/.style={xtick={'+','.join(map(str,ticks))+'},xticklabels={'+','.join(f'{2**t:g}' for t in ticks)+'}}}\n')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('pairs','frame','catalog','out'):cli.add_argument(name,type=Path)
    cli.add_argument('--figure-data',type=Path)
    a=cli.parse_args();docs,summary=summarize(a.pairs,a.frame,a.catalog,a.out)
    if a.figure_data:figure_data(docs,summary,a.figure_data)
