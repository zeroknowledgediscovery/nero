"""Regenerate PGFPlots data and supplementary TeX from archived long-form data.
No fitting, API calls, native binary, or private model required for figures.
Optionally --params includes the hash-verified private fitted coefficient table.
"""
import argparse, hashlib, json, re, sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, roc_auc_score

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
p=argparse.ArgumentParser()
p.add_argument('--analysis',type=Path,default=ROOT/'humanized_astra_63_long_20261223/analysis_20261223')
p.add_argument('--protocol',type=Path,default=ROOT/'humanized_astra_63/Generation Protocol v1.0.md')
p.add_argument('--manifest',type=Path,default=ROOT/'humanized_astra_63_long_20261223/generation_manifest.json')
p.add_argument('--params',type=Path)
a=p.parse_args()
a.analysis=a.analysis.resolve()
sys.path.insert(0,str(a.analysis))
from frozen_inference import paired_features, FEATURES, LOCK, load_params, verify_archive
out=HERE/'data'; out.mkdir(exist_ok=True)
r=lambda n:pd.read_csv(a.analysis/'results'/n)
d=r('nero_broader_candidate.csv').merge(pd.concat([r('gptzero_ai.csv').rename(columns={'name':'document'}),r('gptzero_human.csv').drop(columns='label')]),on='document',validate='1:1')
assert len(d)==80 and d.label.value_counts().to_dict()=={0:40,1:40}
assert np.allclose(d.s,d.nero_frozen_score) and d.gptzero_label.eq('HUMAN_ONLY').all()
d['gpt']=1-d.gptzero_human
for key,name,x in [('s','original',.869375),('gpt','gptzero',.921875),('unified_score','response',.96)]:
    f,t,_=roc_curve(d.label,d[key],drop_intermediate=False)
    assert np.isclose(roc_auc_score(d.label,d[key]),x)
    pd.DataFrame({'fpr':100*f,'tpr':100*t,'fp':40*f,'tp':40*t}).to_csv(out/f'roc_{name}.csv',index=False)
for label,name in [(0,'human'),(1,'ai')]:
    u=d[d.label==label]
    u[['s','unified_score','route']].to_csv(out/f'points_{name}.csv',index=False)
m=pd.concat([pd.read_csv(f) for f in sorted((a.analysis/'data').glob('paired_medians_*.csv'))])
m=m.merge(d[['document','label','route']],on=['document','label'],validate='1:1')
assert len(m)==39 and m.route.eq('rewrite').all()
rows=[]
for r0 in m.itertuples():
    x=paired_features(r0.score0,r0.score1,r0.q02_0,r0.q02_1,[getattr(r0,'before_'+c) for c in 'abcdefghijklmnopqrstuvwxyz'],[getattr(r0,'after_'+c) for c in 'abcdefghijklmnopqrstuvwxyz'])
    rows.append(dict(label=r0.label,**dict(zip(FEATURES,x))))
z=pd.DataFrame(rows)
for label,name in [(0,'human'),(1,'ai')]:
    z[z.label==label].to_csv(out/f'response_{name}.csv',index=False)
assert z.loc[z.label==0,'dmedian'].max()<z.loc[z.label==1,'dmedian'].min()
assert z.loc[z.label==0,'dabs'].max()<z.loc[z.label==1,'dabs'].min()
# Convert the archived protocol verbatim (formatting only).
ESC={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','–':'--','—':'---','“':'``','”':"''",'’':"'",'‘':"`",'…':r'\ldots{}','→':r'$\rightarrow$'}
def esc(s):return ''.join(ESC.get(c,c) for c in s)
def inline(s):
    # Existing Markdown emphasis rendered without changing its wording.
    return re.sub(r'\*\*(.*?)\*\*',lambda m:r'\textbf{'+m.group(1)+'}',esc(s))
src=a.protocol.read_text().split('# Humanized Text Generation — Project Instructions')[-1].strip()
assert len(re.findall(r'(?m)^## ',src))==20
lines=[]; listing=False
for line in src.splitlines():
    if line.startswith('- '):
        if not listing:lines.append(r'\begin{itemize}');listing=True
        lines.append(r'\item '+inline(line[2:]));continue
    if listing:lines.append(r'\end{itemize}');listing=False
    if line.startswith('## '):lines.append(r'\subsubsection*{'+inline(line[3:])+'}')
    elif line.strip():lines.append(inline(line)+r'\par')
if listing:lines.append(r'\end{itemize}')
(HERE/'generation_protocol.tex').write_text('\n'.join(lines)+'\n')
g=json.loads(a.manifest.read_text())['samples'];assert len(g)==40
names=[]
for x in g:
    num,*words,year=x['name'].split('_')
    names.append((num,' '.join(words).capitalize(),year,x['words']))
rows=[]
for x,y in zip(names[:20],names[20:]):
    rows.append(' & '.join([esc(str(x[0])),esc(x[1]),x[2],f'{x[3]:,}',esc(str(y[0])),esc(y[1]),y[2],f'{y[3]:,}'])+r' \\')
header=r'''\begin{table}[!ht]
\centering\scriptsize
\caption{\textbf{The 40 AI-generated long-form comparison passages.} Topic, fictional year and released word count are taken from the generation manifest. Total released words: 522,386.}
\label{tab:humanized-topics}
\setlength{\tabcolsep}{2pt}
\begin{tabular}{@{}rlrr@{\hspace{7pt}}rlrr@{}}
\toprule
ID & Topic & Year & Words & ID & Topic & Year & Words\\
\midrule
'''
(HERE/'generation_topics.tex').write_text(header+'\n'.join(rows)+'\n'+r'\bottomrule\end{tabular}\end{table}'+'\n')
if a.params:
    f=load_params(a.params);verify_archive(f)
    rows=[r'\begin{table}[!ht]\centering\caption{Frozen response-model parameters (rounded for display). The intercept is $'+format(f['intercept'],'.10f')+r'$.}\label{tab:private-weights}\begin{tabular}{lrrr}\toprule Feature & $\mu_j$ & $\tau_j$ & $\beta_j$ \\ \midrule']
    for j,name in enumerate(FEATURES):
        rows.append(f'$x_{j+1}$ & '+ ' & '.join(f'{f[k][j]:.9f}' for k in ['fit_mean','fit_scale','coef'])+r' \\')
    rows.append(r'\bottomrule\end{tabular}\end{table}')
    (HERE/'private_weights.tex').write_text('\n'.join(rows)+'\n')
print('Verified 80 scores for ROC, 39 paired response vectors and 40 generation records.')
