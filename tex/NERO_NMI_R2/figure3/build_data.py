"""Build Figure 3 plot CSVs offline from frozen NERO scores."""
import argparse,csv,hashlib,json,math,random,statistics as st
from collections import Counter,defaultdict
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
HERE=Path(__file__).resolve().parent
p.add_argument('--repo',type=Path,default=HERE.parents[2])
a=p.parse_args()
out=HERE/'data';out.mkdir(exist_ok=True)
def read(f):
 with f.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def save(name,rows):
 with (out/name).open('w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def median(r):
 return st.median(x for x in r if isinstance(x,(float,int)) and math.isfinite(x) and x>0)
def quant(v,p):
 q=(len(v)-1)*p
 i=int(q)
 return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(q-i)
meta=a.repo/'notebooks/results012'
src={}
for t in read(meta/'source_files.csv'):
 f=a.repo/t['path'];assert hashlib.sha256(f.read_bytes()).hexdigest()==t['sha256']
 for r in read(f):
  if not r['rates']:continue
  try:v=median(json.loads(r['rates']))
  except st.StatisticsError:continue
  src[t['cohort']+':'+r['']]=v
eligible=[r for r in read(meta/'document_eligibility.csv') if r['all_document_eligible']=='True']
assert len(eligible)==8357
coh=defaultdict(list)
for r in eligible:coh[r['cohort']].append(src[r['row_id']])
groups=[('gutenberg','Gutenberg'),('gutenberg_legacy','Gutenberg legacy'),('arxiv','arXiv'),('loc_pd','Library of Congress'),('us_pd','US-PD'),('gpt35_legacy','GPT-3.5 legacy'),('gpt40_legacy','GPT-4.0 legacy'),('gpt40_api','GPT-4.0 API'),('gpt4o_legacy','GPT-4o legacy'),('gpt4o_api','GPT-4o API'),('claude','Claude Sonnet 4'),('gemini','Gemini 2.5 Pro'),('gpt5','GPT-5')]
assert set(coh)=={k for k,n in groups}
eng=defaultdict(list)
for r in read(a.repo/'entropy_calibration/expanded/runs/english_eight/letter_results.csv'):
 if r['letter']=='q' and r['category'] in ('Gutenberg fiction','Gutenberg nonfiction','arXiv'):
  eng[r['category']].append(median(float(r[f'h{k:02d}']) for k in range(41) if r[f'h{k:02d}']))
us=read(HERE/'inputs/uspd_q_scores.csv')
assert len(us)==89
for r in us:
 tag='US-PD transcripts' if any(x in r['title'].casefold() for x in ('oral history','transcript')) else 'US-PD other'
 eng[tag].append(float(r['q_score']))
assert {k:len(v) for k,v in eng.items()}=={'Gutenberg fiction':30,'Gutenberg nonfiction':30,'arXiv':30,'US-PD transcripts':19,'US-PD other':70}
assert max(max(v) for v in [*coh.values(),*eng.values()])<4
def table(prefix,values,groups):
 labels=[]; summaries=[]; obs=[]
 for i,(k,label) in enumerate(groups):
  v=sorted(values[k]); n=len(v)
  labels.append(f'{{{label} ({n:,})}}')
  summaries.append(dict(row=i,median=quant(v,.5),p25=quant(v,.25),p75=quant(v,.75)))
  obs.extend(dict(row=i,group=k,rate=x) for x in v)
  if n>1:
   density=[sum(math.exp(-.5*((x/100-y)/.06)**2) for y in v)/n for x in range(401)]
   # Height is scaled per cohort; curves display shape, not sample size.
   save(f'{prefix}{i}.csv',[dict(x=x/100,baseline=i,ridge=i-.65*z/max(density)) for x,z in enumerate(density)])
 (out/f'{prefix}_labels.tex').write_text(r'\pgfplotsset{'+prefix+r' labels/.style={yticklabels={'+','.join(labels)+'}}}\n')
 save(f'{prefix}_summary.csv',summaries);save(f'{prefix}_values.csv',obs)
table('archive',coh,groups)
table('genre',eng,[(k,'arXiv research articles' if k=='arXiv' else k) for k in ('Gutenberg fiction','Gutenberg nonfiction','arXiv','US-PD transcripts','US-PD other')])
r=read(HERE/'inputs/matched_q_scores.csv')
jitter=random.Random(2288)
points=[];summary=[]
for i,(k,n) in enumerate((('gpt4_12',12),('gpt4o_48',48),('gpt5_48',48))):
 v=[x for x in r if x['panel']==k];assert len(v)==n
 strata=defaultdict(list)
 for x in v:
  d=float(x['human_q'])-float(x['ai_q'])
  strata[x['theme']].append(d)
  points.append(dict(row=i+.20+jitter.uniform(-.11,.11),gap=d))
 rng=random.Random(42)
 bs=sorted(st.mean(x for v in strata.values() for x in rng.choices(v,k=len(v))) for _ in range(20000))
 summary.append(dict(row=i,mean=st.mean(x for v in strata.values() for x in v),lower=quant(bs,.025),upper=quant(bs,.975),n=n))
save('pairs.csv',points);save('pair_summary.csv',summary)
print(summary)
