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
from urllib.parse import unquote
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
def titlekeys(title):
    # MARC occasionally keeps the subtitle or a literal $b in 245$a.
    lead=re.split(r'\s*[:;]|\s+\$b\s*|,\s+(?:complete|illustrated)\b',title,1,flags=re.I)[0]
    return {titlekey(s) for s in (title,lead) if titlekey(s)}

def fields(record,tag,code):
    return [e.text or '' for e in record.findall(f"{NS}datafield[@tag='{tag}']/{NS}subfield[@code='{code}']")]
def parse(path):
    result=[]
    with zipfile.ZipFile(path) as z, z.open(next(n for n in z.namelist() if n.lower().endswith('.xml'))) as src:
        for _,r in ET.iterparse(src,events=('end',)):
            if r.tag!=NS+'record':continue
            pg=r.findtext(f"{NS}controlfield[@tag='001']",'')
            lang=fields(r,'041','a')
            if not pg.isdigit() or len(lang)!=1 or lang[0] not in ('en','fr','de'):
                r.clear();continue
            main=fields(r,'245','a')
            author=fields(r,'100','a')
            if main and author:
                rights=' '.join(fields(r,'540','a'))
                title=' '.join(main+fields(r,'245','b')).strip(' /:;')
                role=fields(r,'700','4')+fields(r,'700','e')
                subs=' '.join(fields(r,'653','a')+fields(r,'650','a')+fields(r,'650','v')+fields(r,'655','a')+fields(r,'651','v')+fields(r,'600','v'))
                notes=fields(r,'500','a')
                links={unquote(m[1]).rstrip('/.') for note in notes if 'wikipedia page about this book' in note.lower()
                       for m in re.finditer(r'https?://en\.wikipedia\.org/wiki/([^\s?#]+)',note,re.I)}
                result.append(dict(wiki=sorted(links),lcc=fields(r,'050','a'),id=pg,lang=lang[0],author=norm(' '.join(author+fields(r,'100','d'))),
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
            for key in titlekeys(name):english[r['author'],key][r['id']]=r
        # Limit work-page-only matching to catalogued British or American literature.
        if len(r['wiki'])==1 and any(re.match(r'^P[RS]\b',c) for c in r['lcc']):
            english[r['author'],'wiki:'+r['wiki'][0]][r['id']]=r
    grouped=defaultdict(dict)
    for r in rec:
        if r['lang'] not in LANG or PARTIAL.search(r['title']):continue
        keys=set()
        for uniform in r['uniform']:
            u=re.sub(r'\s*\$l\s*',' . ',uniform,flags=re.I)
            match=re.fullmatch(r'(.+?)[.\s]+(?:'+LANG[r['lang']]+r')[.\s]*',u.strip(),re.I)
            if match:keys.update(titlekeys(match[1]))
        if len(r['wiki'])==1:keys.add('wiki:'+r['wiki'][0])
        for key in keys:
            if (r['author'],key) in english:grouped[r['lang'],r['author'],key][r['id']]=r
    if not grouped:
        raise ValueError('No eligible title links. Check catalogue fields before scoring.')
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
    with (out/'candidates.csv').open() as f:
        listings=list(csv.DictReader(f))
    with Path(__file__).with_name('reviewed_editions.csv').open() as f:
        for edit in csv.DictReader(f):
            members=set(edit['target_ids'].split('+'))
            matched=[r for r in listings if r['target']==edit['target'] and
                     (edit['en_ids'] in r['en_ids'].split(';') or members.intersection(r['target_ids'].split(';')))]
            if len(matched)>1:raise ValueError('Ambiguous manual edition match: '+str(edit))
            source=next(r for r in rec if r['id']==edit['en_ids'] and r['lang']=='en')
            if matched:
                row=matched[0]
            else:
                author=source['author'];key=titlekey(edit['title'])
                row=dict(work=hashlib.sha256((author+'|'+key).encode()).hexdigest()[:16],
                         author=author,match_title=key,prior_pair='0',target=edit['target'])
                listings.append(row)
            row.update(en_ids=edit['en_ids'],target_ids=edit['target_ids'],title=edit['title'],
                       edition_review=edit['action'],review_note=edit['note'])
    # Retain all earlier work pairs and their exact editions, including multipart sets.
    # Matching on either original or translation ID avoids double-counting catalogue aliases.
    for original in pilot:
        lang=original['language'];en=original['id_en'];targets=original['id_target'].split(';')
        match=[r for r in listings if r['target']==lang and
               (en in r['en_ids'].split(';') or set(targets)&set(re.split(r'[;+]',r['target_ids'])))]
        if len(match)>1:raise ValueError('Ambiguous earlier pair: '+str(original))
        if match:row=match[0]
        else:
            source=next(r for r in rec if r['id']==en and r['lang']=='en')
            key=titlekey(original['title']);author=source['author']
            row=dict(work=hashlib.sha256((author+'|'+key).encode()).hexdigest()[:16],target=lang,
                     author=author,match_title=key)
            listings.append(row)
        row.update(en_ids=en,target_ids='+'.join(targets),title=original['title'],prior_pair='1',
                   edition_review='include',review_note='Earlier published pair; both crop seeds rerun.')
    with (out/'candidates.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,cols+['edition_review','review_note'],lineterminator='\n')
        w.writeheader();w.writerows(sorted(listings,key=lambda r:(r['target'],r['work'])))
    meta={'catalog_sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),'en_fr_de_records_with_author':len(rec),
          'linked_author_title_language_keys_before_consolidation':len(grouped),
          'reviewed_work_language_candidates':len(listings),
          'catalog_url':'https://www.gutenberg.org/cache/epub/feeds/pgmarc.xml.zip',
          'rule':'one English-fiction work per language; same author and explicit language-specific uniform title or a common catalogue work-page link for PR/PS English fiction; no marked partial volume'}
    (out/'catalog.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(meta,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('catalog','prior','out'):p.add_argument(n,type=Path)
    o=p.parse_args();candidates(o.catalog,o.prior,o.out)
