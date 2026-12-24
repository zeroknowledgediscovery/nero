"""Recreate the per-document tables from archived predictions and request provenance.
No API, model files, fitting or new generation.
"""
import argparse,csv,json,math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
p=argparse.ArgumentParser()
p.add_argument('--analysis',type=Path,default=ROOT/'humanized_astra_63_long_20261223/analysis_20261223')
p.add_argument('--manifest',type=Path,default=ROOT/'humanized_astra_63_long_20261223/generation_manifest.json')
a=p.parse_args()
def read(path):return list(csv.DictReader(open(path,newline='')))
def indexed(rows,key):
    result={r[key]:r for r in rows}
    assert len(result)==len(rows)
    return result
candidate=indexed(read(a.analysis/'results/nero_broader_candidate.csv'),'document')
provenance=indexed(read(HERE/'data/gptzero_request_provenance.csv'),'document')
generation=indexed(json.loads(a.manifest.read_text())['samples'],'name')
human=indexed(read(a.analysis/'data/human_sample_manifest.csv'),'document')
rows=[]
for cohort in ('ai','human'):
    records=read(a.analysis/'results'/f'gptzero_{cohort}.csv')
    assert len(records)==40
    for r in records:
        doc=r.get('name',r.get('document'))
        v=provenance[doc]
        c=candidate[doc]
        assert r['sha256']==v['input_sha256']
        assert r['gptzero_version']==v['api_version']=='2026-11-04-base'
        assert v['neat_version']=='5.0b' and v['language']=='en'
        assert v['returned_class']==r['gptzero_label']=='HUMAN_ONLY'
        assert float(r['gptzero_mixed'])==0
        assert abs(sum(float(r['gptzero_'+k]) for k in ('human','mixed','ai'))-1)<1e-12
        assert math.isclose(float(c['s']),float(r['nero_frozen_score']),abs_tol=1e-12)
        assert c['test']=='True' and int(c['label'])==int(cohort=='ai')
        if cohort=='ai':
            g=generation[doc]
            assert g['sha256']==r['sha256']
            normalized=g['normalized']
            source=g['path'];commit=g['commit'];blob=g['blob']
        else:
            g=human[doc]
            assert g['sha256']==r['sha256']
            normalized=g['normalized_chars']
            source=doc;commit=blob=''
        rows.append(dict(document=doc,truth=cohort,source=source,source_commit=commit,source_blob=blob,words=r['words'],input_chars=r['input_chars'],archive_normalized_chars=normalized,**{k:v[k] for k in v if k not in ('document','cohort')},gptzero_ai=r['gptzero_ai'],gptzero_human=r['gptzero_human'],gptzero_mixed=r['gptzero_mixed'],gptzero_nonhuman=format(1-float(r['gptzero_human']),'.17g'),nero_original=c['s'],nero_unified=c['unified_score'],nero_unified_logit=c['unified_logit'],nero_route=c['route'],nero_primary_prediction='AI' if float(c['unified_logit'])>-.06005927028101919 else 'Human'))
assert len(rows)==len(provenance)==len(candidate)==80
assert sum(r['nero_primary_prediction']=='AI' and r['truth']=='ai' for r in rows)==35
assert sum(r['nero_primary_prediction']=='AI' and r['truth']=='human' for r in rows)==1
rows.sort(key=lambda r:(r['truth'],r['document']))
with open(HERE/'data/document_scores.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def esc(s):return s.replace('_',r'\_')
parts=[]
for truth,title in [('ai','AI-generated long-form passages'),('human','Historical human controls')]:
    parts += [r'\clearpage',r'\begin{table}[!ht]',r'\centering\footnotesize',
      r'\caption{\textbf{'+title+r': individual detector scores.} GPTZero 5.0b returned HUMAN\_ONLY with high confidence for every document; $P(M)=0$ for all. Its ROC score is $1-P(H)$; since $P(M)=0$, $P(A)$ is numerically equivalent. NERO $s$ is the original score; $R$ is the unified score; the final decision uses the frozen primary threshold. Values are rounded for display; the full-precision CSV includes input SHA-256, request times and exact version fields.}',
      r'\label{tab:individual-'+truth+r'}',
      r'\setlength{\tabcolsep}{3pt}',r'\renewcommand{\arraystretch}{1.02}',
      r'\begin{tabular}{@{}lrrrrrl@{}}',r'\toprule',
      r'Document & Words & $P(A)$ & $P(H)$ & $s$ & $R$ & Decision\\',r'\midrule']
    for r in rows:
        if r['truth']!=truth:continue
        doc=r['document'].split(':')[-1].removesuffix('.txt')
        # The AI document index maps to the complete topic table; retain exact IDs in CSV.
        if truth=='ai':doc=doc[:2]+' '+doc[3:].replace('_',' ')
        else:doc=esc(doc)
        parts.append(f"{doc} & {int(r['words']):,} & {float(r['gptzero_ai']):.8f} & {float(r['gptzero_human']):.8f} & {float(r['nero_original']):.6f} & {float(r['nero_unified']):.6f} & {r['nero_primary_prediction']}"+r'\\')
    parts += [r'\bottomrule',r'\end{tabular}',r'\end{table}']
(HERE/'document_scores.tex').write_text('\n'.join(parts)+'\n')
