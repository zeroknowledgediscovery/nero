"""Combine the original archive and paired pilots with the new editions."""
import csv
from statistics import median
from math import isfinite

def read(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

def save(name, header, rows):
    with open(name+'.csv','w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)

summary, titles = [], []
for lang,anchor in [('fr','q'),('de','v')]:
    def add(group,n,m,en,other,individual=()):
        summary.append([lang,anchor,group,n,m,en,other,other/en,
                        median(individual) if individual else '',
                        sum(x>1 for x in individual) if individual else '',
                        sum(x<1 for x in individual) if individual else ''])

    def paired(group,rows):
        en,other=zip(*rows)
        add(group,len(en),len(other),median(en),median(other),[b/a for a,b in rows])

    if lang=='fr':
        for suffix in ['','_150k']:
            d={r['tag']:r for r in read('archive_languages'+suffix)}
            add('archive'+suffix,int(d['en']['n']),int(d[lang]['n']),
                float(d['en']['median']),float(d[lang]['median']))
    else:
        archive={}
        for r in read('archive_reruns_per_text'):
            if r['anchor']==anchor:
                archive.setdefault((r['experiment'][-1],r['pair']),{})[r['language']]=float(r['rate'])
        for sample in ['a','b','pooled']:
            paired('archive_'+sample,[(p['en'],p[lang]) for (s,i),p in archive.items() if s==sample or sample=='pooled'])

    allpairs,common=[],[]
    for stage,file in [('pilot','translations_per_text'),('added','new_texts')]:
        books={}
        for r in read(file):
            if r['anchor']==anchor and (r.get('target')==lang or r.get('experiment')=={'fr':'french_translations','de':'german_translations'}[lang]):
                books.setdefault(r['title'],{})[r['language']]=r
        pairs=[]
        for title,book in books.items():
            e,t=book['en'],book[lang]
            x,y=float(e['rate']),float(t['rate'])
            pairs.append((x,y))
            titles.append([lang,anchor,stage,title,e['gutenberg_ids'],t['gutenberg_ids'],e['usable_cutoffs'],t['usable_cutoffs'],x,y,y/x])
            if stage=='added':
                def rates(gid):
                    return {r['cutoff']:float(r['rate']) for r in read('new_cutoffs')
                            if r['target']==lang and r['id']==gid and r['rate'] and isfinite(float(r['rate'])) and float(r['rate'])>0}
                a,b=rates(e['gutenberg_ids']),rates(t['gutenberg_ids'])
                assert median(a.values())==x and median(b.values())==y
                keys=a.keys() & b.keys()
                common.append(tuple(median(d[k] for k in keys) for d in (a,b)))
            else:
                assert e['usable_cutoffs']==t['usable_cutoffs']=='41'
                common.append((x,y))
        assert len(pairs)==(5 if stage=='pilot' else 4)
        paired(stage,pairs)
        allpairs.extend(pairs)
    paired('combined',allpairs)
    paired('common_cutoffs',common)

save('language_ratios','language anchor sample n_en n_target median_en median_target ratio_of_medians median_pair_ratio n_higher n_lower',summary)
save('title_ratios','language anchor stage title id_en id_target usable_en usable_target rate_en rate_target ratio',titles)
