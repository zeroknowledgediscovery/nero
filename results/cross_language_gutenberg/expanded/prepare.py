#!/usr/bin/env python3
"""Construct local text-pair manifests. Network access is available only with published --fetch."""
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

from score import ANCHORS, csvrows, normalize, writecsv
from stage import body
from translate import atom, digest

COLS='cohort work target title en_id target_id en_path target_path en_sha target_sha window'.split()

def rel(path,base):
    return os.path.relpath(path.resolve(),base.resolve())

def generated(root,target,out):
    rows=[];audit=[]
    for r in csvrows(root/'inputs.csv'):
        key=r['key'];source=root/r['path'];translated=root/'translations'/f'{key}_{target}.txt'
        record=translated.with_suffix('.json')
        status='missing_translation';meta={}
        if translated.exists() and record.exists():
            meta=json.loads(record.read_text());src=source.read_bytes();tar=translated.read_bytes()
            if not (digest(src)==r['sha256']==meta['source_sha256'] and digest(tar)==meta['sha256']):
                raise ValueError('Invalid frozen translation: '+key)
            status='eligible' if min(len(normalize(s.decode('utf-8'))) for s in (src,tar))>=60000 else 'too_short'
            if status=='eligible':
                rows.append(dict(cohort=r['cohort']+'_argos',work=key,target=target,title=r['theme'],
                    en_id=key,target_id=key+'_'+target,en_path=rel(source,out),target_path=rel(translated,out),
                    en_sha=r['sha256'],target_sha=meta['sha256'],window=60000))
        audit.append(dict(key=key,target=target,status=status,source_sha256=r['sha256'],
                          translation_sha256=meta.get('sha256',''),empty_chunks=meta.get('empty_chunks',''),
                          extra_segments=meta.get('decoded_segments',meta.get('chunks',0))-meta.get('chunks',0)))
    writecsv(out/'eligibility.csv',list(audit[0]),audit)
    writecsv(out/'manifest.csv',COLS,rows)

def fetch_book(pg,cache):
    dst=cache/f'{pg}.txt'
    if dst.exists():return dst
    for url in (f'https://gutenberg.pglaf.org/cache/epub/{pg}/pg{pg}.txt',
                f'https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt',
                f'https://www.gutenberg.org/ebooks/{pg}.txt.utf-8'):
        response=subprocess.run(['curl','--fail','--silent','--show-error','--location','--retry','1','--max-time','35',url],capture_output=True)
        if response.returncode==0 and b'PROJECT GUTENBERG' in response.stdout[:18000].upper():
            atom(dst,response.stdout);return dst
    return dst

def choose(ids,language,cache,out,fetch):
    for spec in ids.split(';'):
        bodies=[];hashes=[]
        for pg in spec.split('+'):
            raw=fetch_book(pg,cache) if fetch else cache/f'{pg}.txt'
            if not raw.is_file():break
            rawbytes=raw.read_bytes()
            try:
                text=rawbytes.decode('utf-8-sig').replace('\r\n','\n')
                content=body(text)
                if pg=='65346':
                    stop=re.search(r'(?im)^\s*Tom,\s*der kleine Detektiv\.\s*$',content)
                    start=re.search(r'(?im)^\s*_?Tom Sawyer_?\s+im\s+_?Luftballon_?\.\s*$',content)
                    if not start or not stop or start.start()>=stop.start():
                        raise ValueError('Could not isolate Tom Sawyer Abroad in edition 65346')
                    content=content[start.start():stop.start()]
            except (ValueError,UnicodeDecodeError):break
            bodies.append(content);hashes.append(digest(rawbytes))
        if len(bodies)!=len(spec.split('+')):continue
        data='\n\n'.join(bodies).encode('utf-8')
        if len(normalize(data.decode()))<80000:continue
        path=out/'texts'/f'{spec}.txt'
        atom(path,data)
        return spec,path,digest(data),'+'.join(hashes)
    return None

def published(candidates,target,cache,out,fetch,shard,shards,selection):
    audit=[];pairs=[];used=set()
    for r in csvrows(candidates):
        if r['target']!=target or int(r['work'],16)%shards!=shard:continue
        if selection=='pilot' and r['prior_pair']!='1':continue
        if selection=='expansion' and r['prior_pair']=='1':continue
        status=''
        if r.get('edition_review')=='exclude':status='edition_review_exclusion'
        src=other=None
        if not status:
            src=choose(r['en_ids'],'en',cache,out,fetch)
            other=choose(r['target_ids'],target,cache,out,fetch)
            if not src or not other:status='unavailable_or_short'
            elif src[0] in used:status='same_original_edition'
            else:
                status='eligible';used.add(src[0])
                pairs.append(dict(cohort='published',work=r['work'],target=target,title=r['title'],en_id=src[0],
                      target_id=other[0],en_path=rel(src[1],out),target_path=rel(other[1],out),
                      en_sha=src[2],target_sha=other[2],window=80000))
        audit.append(dict(r,status=status,selected_en=src[0] if src else '',selected_target=other[0] if other else '',
              raw_en_sha=src[3] if src else '',raw_target_sha=other[3] if other else ''))
    if audit:writecsv(out/'eligibility.csv',list(audit[0]),audit)
    writecsv(out/'manifest.csv',COLS,pairs)
    print('Catalogue coverage',target,Counter(r['status'] for r in audit),flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);subs=cli.add_subparsers(dest='action',required=True)
    for name,paths in [('generated',('root','out')),('published',('candidates','cache','out'))]:
        p=subs.add_parser(name)
        for n in paths:p.add_argument(n,type=Path)
        p.add_argument('--target',required=True,choices=ANCHORS)
        if name=='published':
            p.add_argument('--fetch',action='store_true');p.add_argument('--shard',type=int,default=0);p.add_argument('--shards',type=int,default=1);p.add_argument('--selection',choices=['all','pilot','expansion'],default='all')
    a=cli.parse_args()
    if a.action=='generated':generated(a.root,a.target,a.out)
    else:published(a.candidates,a.target,a.cache,a.out,a.fetch,a.shard,a.shards,a.selection)
