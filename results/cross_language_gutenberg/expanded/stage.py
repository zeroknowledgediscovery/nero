#!/usr/bin/env python3
"""Stage all distinct English Gutenberg and GPT-5 sources in the frozen paired-fiction panel."""
import argparse
import csv
import hashlib
import re
from pathlib import Path

from translate import SOURCE_CHARS, atom, digest


def body(text):
    start = re.search(r'^\s*\*\*\*\s*START OF (?:THIS|THE) PROJECT GUTENBERG E[Bb][Oo][Oo][Kk].*?\*\*\*[^\n]*\n', text, re.I | re.M)
    end = re.search(r'^\s*\*\*\*\s*END OF (?:THIS|THE) PROJECT GUTENBERG E[Bb][Oo][Oo][Kk]', text, re.I | re.M)
    if not start or not end or start.end() >= end.start():
        raise ValueError('Missing Gutenberg text boundaries')
    return text[start.end():end.start()].strip()


def stage(pairs, repo, books, out):
    with pairs.open(newline='') as f:
        panel = [row for row in csv.DictReader(f) if row['panel'] == 'gpt5_48']
    if len({r['pg'] for r in panel}) != len(panel) or len({r['topic'] for r in panel}) != len(panel):
        raise ValueError('Panel does not have one book and one generation per pairing')
    out.mkdir(parents=True, exist_ok=True)
    columns = ['key','cohort','theme','topic','pg','path','sha256','raw_sha256','status']
    results = []
    for row in panel:
        for cohort in ('gutenberg','gpt5'):
            pg, topic = row['pg'], row['topic']
            key = ('pg'+pg) if cohort=='gutenberg' else ('gpt5_'+topic)
            path = (books / f'{pg}.txt' if cohort == 'gutenberg' else
                    repo / 'api_data_collection/generated_txt/api_gpt5.0' / f'gpt_five{topic}.txt')
            result = dict(key=key,cohort=cohort,theme=row['theme'],topic=topic,pg=pg)
            if not path.is_file():
                results.append(dict(result,status='missing_source'))
                continue
            raw = path.read_bytes()
            text = raw.decode('utf-8-sig')
            if cohort=='gutenberg':
                text=body(text.replace('\r\n','\n'))
            passage=text[:SOURCE_CHARS]
            if len(passage)<SOURCE_CHARS:
                results.append(dict(result,raw_sha256=digest(raw),status='short_source'))
                continue
            data=passage.encode('utf-8')
            relative = f'sources/{key}.txt'
            atom(out/relative,data)
            results.append(dict(result,path=relative,sha256=digest(data),raw_sha256=digest(raw),status='ready'))
    for name, rows in [('eligibility',results),('inputs',[r for r in results if r['status']=='ready'])]:
        with (out / f'{name}.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,columns,lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    print('Eligible',sum(r['status']=='ready' for r in results),'of',len(results),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for n in ('pairs','repo','books','out'):
        cli.add_argument(n,type=Path)
    a=cli.parse_args()
    stage(a.pairs,a.repo,a.books,a.out)
