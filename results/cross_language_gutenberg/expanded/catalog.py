#!/usr/bin/env python3
"""Identify published English-fiction translation candidates in a local Project Gutenberg MARCXML ZIP."""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

NS='{http://www.loc.gov/MARC21/slim}'
LANG={'fr':'French','de':'German'}
FICTION=re.compile(r'\b(fiction|novels?|stories|romances|fairy tales)\b',re.I)
PARTIAL=re.compile(r'\b(abridg(?:ed|ement)|retold|adapt(?:ed|ation)|selections?|excerpts?|extraits?|choix de|gekürzt|bearbeitet|auswahl|tome|band|teil|vol(?:ume)?\.?)\s*(?=\b|[0-9])',re.I)
def norm(x):
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in unicodedata.normalize('NFKD',x.casefold()) if not unicodedata.combining(c))))
def titlekey(x):
    return re.sub(r'^(the|a|an) ','',norm(x))
def fields(record,tag,code):
    return [e.text or '' for e in record.findall(f"{NS}datafield[@tag='{tag}']/{NS}subfield[@code='{code}']")]
def parse(path):
    result=[]
    with zipfile.ZipFile(path) as z, z.open(next(n for n in z.namelist() if n.lower().endswith('.xml'))) as src:
        for _,r in ET.iterparse(src,events=('end',)):
            if r.tag!=NS+'record':continue
            pg=r.findtext(f"{NS}controlfield[@tag='001']",'')
            if pg in {'76','64482','17565','1400','49424','120'}:
                print('MARC',pg,[(f.get('tag'),[(sf.get('code'),sf.text) for sf in f]) for f in r.findall(NS+'datafield') if f.get('tag') in {'041','100','240','245','246','650','655'}][:15],flush=True)
            lang=fields(r,'041','a')
            if not pg.isdigit() or len(lang)!=1 or lang[0] not in ('en','fr','de'):
                r.clear();continue
            main=fields(r,'245','a')
            author=fields(r,'100','a')
            if main and author:
                rights=' '.join(fields(r,'540','a'))
                title=' '.join(main+fields(r,'245','b')).strip(' /:;')
                role=fields(r,'700','4')+fields(r,'700','e')
                subs=' '.join(fields(r,'650','a')+fields(r,'650','v')+fields(r,'655','a')+fields(r,'651','v')+fields(r,'600','v'))
                result.append(dict(id=pg,lang=lang[0],author=norm(' '.join(author+fields(r,'100','d'))),
                  title=title,main=main[0],uniform=['. '.join(' '.join(sf.text or '' for sf in fld.findall(f"{NS}subfield[@code='{code}']")).strip() for code in ('a','l')).strip('. ') for fld in r.findall(f"{NS}datafield[@tag='240']")],subj=subs,
                  translated=any('translator' in x.lower() or x=='trl' for x in role),
                  rights=rights))
            r.clear()
    return result

def candidates(catalog,prior,out):
    # Equal edition weights would over-represent frequently translated works. Keep alternatives for eligibility, then pick one.
    rec=parse(catalog)
    english=defaultdict(dict)
    for r in rec:
        if r['lang']!='en' or r['translated'] or not FICTION.search(r['subj']) or PARTIAL.search(r['title']):
            continue
        if any(re.search(r'\.\s*English\b',x,re.I) for x in r['uniform']):continue
        for name in [r['main'],*r['uniform']]:
            if titlekey(name):english[r['author'],titlekey(name)][r['id']]=r
    grouped=defaultdict(dict)
    for r in rec:
        if r['lang'] not in LANG or PARTIAL.search(r['title']):continue
        for uniform in r['uniform']:
            u=re.sub(r'\s*\$l\s*',' . ',uniform,flags=re.I)
            match=re.fullmatch(r'(.+?)[.\s]+(?:'+LANG[r['lang']]+r')[.\s]*',u.strip(),re.I)
            if not match:continue
            key=(r['author'],titlekey(match[1]))
            if key in english:grouped[(r['lang'],*key)][r['id']]=r
    with prior.open() as f:pilot=list(csv.DictReader(f))
    existing={l:({v['id_en'] for v in pilot if v['language']==l},
                  {i for v in pilot if v['language']==l for i in v['id_target'].split(';')}) for l in LANG}
    out.mkdir(exist_ok=True,parents=True)
    with (out/'candidates.csv').open('w',newline='') as f:
        cols=['work','target','author','match_title','title','en_ids','target_ids','prior_pair']
        w=csv.DictWriter(f,cols,lineterminator='\n');w.writeheader()
        # Main and uniform titles can be aliases for the same edition. Merge those groups
        # before selecting one edition or assigning works to independent runner shards.
        for target in LANG:
            parent = {}
            def root(node):
                parent.setdefault(node,node)
                while parent[node] != node:
                    parent[node] = parent[parent[node]]
                    node = parent[node]
                return node
            by_group = {}
            for (language,author,key), others in sorted(grouped.items()):
                if language != target:
                    continue
                eng = english[author,key]
                nodes = [('en',i) for i in eng] + [(target,i) for i in others]
                lead = root(nodes[0])
                for node in nodes[1:]:
                    parent[root(node)] = lead
                by_group[(author,key)] = (nodes[0],eng,others)
            merged = {}
            for name,(node,eng,others) in by_group.items():
                names,src,dst = merged.setdefault(root(node),([],{},{}))
                names.append(name)
                src.update(eng)
                dst.update(others)
            for names,eng,others in sorted(merged.values(),key=lambda group:min(group[0])):
                author,key = min(names)
                ids=sorted(eng,key=int);targets=sorted(others,key=int)
                work=hashlib.sha256((author+'|'+key).encode()).hexdigest()[:16]
                w.writerow(dict(work=work,target=target,author=author,match_title=key,title=eng[ids[0]]['main'].strip(' /:;.'),
                  en_ids=';'.join(ids),target_ids=';'.join(targets),
                  prior_pair=int(bool(set(ids)&existing[target][0] or set(targets)&existing[target][1]))))
    meta={'catalog_sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),'en_fr_de_records_with_author':len(rec),
          'candidate_work_language_groups':len(grouped),
          'rule':'same primary author and normalized source title in 240, target explicitly French or German, English fiction subject, no English translation credit, no marked partial volume'}
    (out/'catalog.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('catalog','prior','out'):p.add_argument(n,type=Path)
    o=p.parse_args();candidates(o.catalog,o.prior,o.out)
