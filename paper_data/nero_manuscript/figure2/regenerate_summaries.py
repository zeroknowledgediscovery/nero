#!/usr/bin/env python3
"""Recompute frozen plotting summaries from the repository's committed sources."""
import argparse,csv,json,math,statistics,subprocess,sys
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROCS=['gutenberg','gutenberg_legacy','arxiv','loc_pd','us_pd','gpt35_legacy','gpt40_legacy','gpt40_api','gpt4o_legacy','gpt4o_api','claude','gemini','gpt5']

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def quant(a,p):
    a=sorted(a);i=(len(a)-1)*p;j=math.floor(i)
    return round(a[j]+(a[min(j+1,len(a)-1)]-a[j])*(i-j),8)
def summary(key,name,a):
    return {key:name,'n':len(a),**{k:quant(a,p) for k,p in zip(('p05','p25','median','p75','p95'),(.05,.25,.5,.75,.95))}}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path,nargs='?',default=HERE.parents[2])
    a=ap.parse_args();r=a.repo.resolve();p=r/'notebooks/results012'
    e=read(p/'document_eligibility.csv');eligible=[x for x in e if x['all_document_eligible']=='True']
    assert len(eligible)==8357
    rates={}
    for src in read(p/'source_files.csv'):
        for x in read(r/src['path']):
            if not x['rates']:continue
            vals=[v for v in json.loads(x['rates']) if isinstance(v,(int,float)) and math.isfinite(v) and v>0]
            if vals:rates[src['cohort']+':'+x['']]=statistics.median(vals)
    test=read(p/'test_predictions.csv')
    assert len(test)==4179 and all(abs(rates[x['row_id']]+float(x['nero_zero_shot']))<=1e-8 for x in test)
    for x in eligible:x['rate']=rates[x['row_id']]
    groups=Counter(x['label'] for x in eligible);assert groups=={'0':5465,'1':2892}
    dst=HERE/'data';dst.mkdir(exist_ok=True)
    write(dst/'archive.csv',[summary('cohort',c,[x['rate'] for x in eligible if x['cohort']==c]) for c in PROCS])
    write(dst/'pooled.csv',[summary('label',name,[x['rate'] for x in eligible if x['label']==label]) for label,name in [('0','human'),('1','ai')]])
    hist=Counter((math.floor(x['rate']/.05),x['label']) for x in eligible)
    write(dst/'histogram.csv',[dict(left=round(i*.05,4),human=hist[i,'0'],ai=hist[i,'1']) for i in range(max(k[0] for k in hist)+1)])
    eng=[x for x in read(r/'entropy_calibration/expanded/runs/english_eight/letter_results.csv') if x['letter']=='q']
    assert len(eng)==240 and len({x['document'] for x in eng})==240
    categories={}
    coverage=[]
    for x in eng:
        values=[float(x[f'h{i:02d}']) for i in range(41) if x[f'h{i:02d}'].strip()]
        usable=[v for v in values if math.isfinite(v) and v>0]
        n=len(usable)
        assert int(x['nonzero'])==n and int(x['complete'])==int(n==41), x['document']
        rate=statistics.median(usable) if usable else None
        if n:
            assert math.isclose(rate,float(x['median_nonzero']),rel_tol=0,abs_tol=1e-12), x['document']
        categories.setdefault(x['category'],[]).append((n,rate))
        coverage.append(dict(document=x['document'],category=x['category'],
                             usable_cutoffs=n,total_cutoffs=41,median_rate=rate))
    write(dst/'standardized_coverage.csv',coverage)
    write(dst/'standardized.csv',[
        {**summary('category',c,[rate for _,rate in rows if rate is not None]),
         'attempted':len(rows),'complete':sum(n==41 for n,_ in rows)}
        for c,rows in categories.items()])
    subprocess.run([sys.executable,str(HERE/'prepare_plot_csvs.py')],check=True)
if __name__=='__main__':main()
