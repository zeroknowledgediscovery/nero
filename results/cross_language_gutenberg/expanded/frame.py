#!/usr/bin/env python3
"""Build the union of the frozen fixed-length fiction and theme-paired samples; stage local source excerpts."""
import argparse
import csv
import hashlib
from pathlib import Path
from score import csvrows, writecsv
from stage import body
from translate import SOURCE_CHARS, atom, digest

MODELS={
 'GPT-4':('gpt4','api_gpt4.0/gpt_4zero'),
 'GPT-4o':('gpt4o','api_gpt4o/gpt_4o'),
 'GPT-5':('gpt5','api_gpt5.0/gpt_five'),
 'Claude Sonnet 4':('claude','api_claude_sonnet_4.0/claude_sonnet'),
 'Gemini 2.5 Pro':('gemini','api_gemini_2.5_pro/gemini_25_pro'),
}
PANELS={'gpt4_12':'GPT-4','gpt4o_48':'GPT-4o','gpt5_48':'GPT-5'}

def capture(paired,fixed,out,catalog=None):
    items={}
    def add(group,identity,f2,f3,theme='',pg='',topic=''):
        if group=='Gutenberg fiction':
            cohort='gutenberg';key='pg'+identity;path=identity+'.txt'
        else:
            cohort,base=MODELS[group];key=cohort+'_'+identity
            path=f'api_data_collection/generated_txt/{base}{identity}.txt'
        item=items.setdefault(key,dict(key=key,cohort=cohort,source=path,fixed=0,paired=0,theme='',pg='',topic=''))
        item['fixed']|=f2;item['paired']|=f3
        # A book can be paired with different model topics. Use the GPT-5 map as its reference.
        if theme:item['theme']=theme
        if pg:item['pg']=pg
        if topic and (group!='Gutenberg fiction' or f3):item['topic']=topic
    for r in csvrows(fixed):
        group=r['category']
        if group=='Gutenberg fiction':add(group,r['source_id'],1,0,pg=r['source_id'])
        if group in MODELS:add(group,r['topic'],1,0,topic=r['topic'])
    paired_rows=csvrows(paired)
    for r in paired_rows:
        if r['panel'] not in PANELS:continue
        add(PANELS[r['panel']],r['topic'],0,1,r['theme'],r['pg'],r['topic'])
        if r['panel']=='gpt5_48':add('Gutenberg fiction',r['pg'],0,1,r['theme'],r['pg'],r['topic'])
    titles = {}
    if catalog is not None:
        from catalog import parse
        titles = {r['id']: r['title'] for r in parse(catalog) if r['lang']=='en'}
    family_names = {cohort:name for name,(cohort,_) in MODELS.items()}
    rows=sorted(items.values(),key=lambda r:r['key'])
    for row in rows:
        row['batch']='core' if row['paired'] and row['cohort'] in ('gutenberg','gpt5') else 'additional'
        row['source_label'] = (titles.get(row['pg'], 'Project Gutenberg '+row['pg']) if row['cohort']=='gutenberg'
                               else family_names[row['cohort']]+' topic '+row['topic'])
    writecsv(out,list(rows[0]),rows)

def stage(frame,repo,books,out,batch,shard,shards,fetch):
    from prepare import fetch_book
    rows=[];cols=['key','cohort','theme','topic','pg','path','sha256','raw_sha256','status']
    for r in csvrows(frame):
        key=r['key']
        if (batch!='all' and r['batch']!=batch) or int(digest(key.encode())[:12],16)%shards!=shard:continue
        item={k:r[k] for k in ('key','cohort','theme','topic','pg')}
        human=r['cohort']=='gutenberg'
        rawpath=(fetch_book(r['pg'],books) if fetch else books/r['source']) if human else repo/r['source']
        if not rawpath.exists():
            rows.append(dict(item,status='missing_source'));continue
        raw=rawpath.read_bytes();text=raw.decode('utf-8-sig')
        try: excerpt=(body(text.replace('\r\n','\n')) if human else text)[:SOURCE_CHARS]
        except ValueError:rows.append(dict(item,raw_sha256=digest(raw),status='unresolved_boundaries'));continue
        if len(excerpt)<SOURCE_CHARS:
            rows.append(dict(item,raw_sha256=digest(raw),status='short_source'));continue
        data=excerpt.encode('utf-8');relative=f'sources/{key}.txt';atom(out/relative,data)
        rows.append(dict(item,path=relative,sha256=digest(data),raw_sha256=digest(raw),status='ready'))
    writecsv(out/'eligibility.csv',cols,rows)
    writecsv(out/'inputs.csv',cols,[r for r in rows if r['status']=='ready'])
    print('Eligible',sum(r['status']=='ready' for r in rows),'of',len(rows),flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cmd=cli.add_subparsers(dest='op',required=True)
    b=cmd.add_parser('capture')
    for x in ('paired','fixed','out'):b.add_argument(x,type=Path)
    b.add_argument('--catalog',type=Path,help='Local MARC ZIP for descriptive Gutenberg work titles')
    s=cmd.add_parser('stage')
    for x in ('frame','repo','books','out'):s.add_argument(x,type=Path)
    s.add_argument('--batch',choices=('all','core','additional'),default='all')
    s.add_argument('--shard',type=int,default=0);s.add_argument('--shards',type=int,default=1)
    s.add_argument('--fetch-books',action='store_true')
    a=cli.parse_args()
    if a.op=='capture':capture(a.paired,a.fixed,a.out,a.catalog)
    else:stage(a.frame,a.repo,a.books,a.out,a.batch,a.shard,a.shards,a.fetch_books)
