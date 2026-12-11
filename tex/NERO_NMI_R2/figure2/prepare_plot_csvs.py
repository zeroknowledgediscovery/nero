"""Transform frozen summary data into PGFPlots-ready tables."""
import csv
from pathlib import Path
P=Path(__file__).resolve().parent/'data'
def read(name):
    with (P/name).open() as f:return list(csv.DictReader(f))
def write(name,rows):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
hist=read('histogram.csv')
assert sum(int(r['human']) for r in hist)==5465
assert sum(int(r['ai']) for r in hist)==2892
# Two adjacent horizontal steps per bin, ending at the true upper edge.
rows=[]
for r in hist:
    left=float(r['left'])
    rows.append(dict(x=left,human=100*int(r['human'])/5465,ai=100*int(r['ai'])/2892))
rows.append(dict(x=3.85,human=0,ai=0))
write('hist_steps.csv',rows)
# Full cohort sizes; separate 1-record legacy Gutenberg archive, not a group estimate.
a=read('archive.csv'); assert sum(int(r['n']) for r in a)==8357
for group,subset in [('human',a[:5]),('ai',a[5:])]:
    write('archive_'+group+'.csv',[dict(y=i+(0 if group=='human' else 5),**r) for i,r in enumerate(subset)])
s=read('standardized.csv'); assert sum(int(r['attempted']) for r in s)==240
# Order by corpus, then by GPT-4 / GPT-4o / Claude / Gemini / GPT-5.
by_category={r['category']:r for r in s}
order=['Gutenberg fiction','Gutenberg nonfiction','arXiv','GPT-4','GPT-4o',
       'Claude Sonnet 4','Gemini 2.5 Pro','GPT-5']
s=[by_category[key] for key in order]
labels=[r'Gutenberg\\fiction',r'Gutenberg\\nonfiction','arXiv','GPT-4','GPT-4o',
        'Claude 4','Gemini 2.5','GPT-5']
# Explicit braces keep the comma-delimited tick-label list intact in PGFPlots.
ticks=','.join('{'+label+r'\\'+row['n']+'/'+row['attempted']+'}' for label,row in zip(labels,s))
scored=sum(int(row['n']) for row in s)
attempted=sum(int(row['attempted']) for row in s)
(P/'coverage.tex').write_text(
    r'\pgfplotsset{standard counts/.style={xticklabels={'+ticks+'}}}'+'\n'+
    r'\newcommand{\NEROscored}{'+f'{scored}/{attempted}'+'}\n')
for group,subset in [('human',s[:3]),('ai',s[3:])]:
    write('standard_'+group+'.csv',[dict(x=i+(0 if group=='human' else 3),**r) for i,r in enumerate(subset)])
