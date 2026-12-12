#!/usr/bin/env python3
"""Freeze completed experiment shards into a content-addressed text kit and portable result tables."""
import argparse
import csv
import gzip
import io
import json
import shutil
import zipfile
from collections import Counter
from pathlib import Path

from prepare import COLS
from report import figure_data, paired_themes, summarize
from score import ANCHORS, COLUMNS, csvrows, replay, writecsv
from translate import atom, digest


def table(z, name):
    with z.open(name) as binary, io.TextIOWrapper(binary, encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def store_text(data, raw, expected):
    if digest(raw) != expected:
        raise ValueError('Input checksum mismatch: ' + expected)
    rel = f'texts/{expected}.txt'
    if not (data / rel).exists():
        atom(data / rel, raw)
    return rel


def add_unique(mapping, key, value):
    if key in mapping and mapping[key] != value:
        raise ValueError(f'Inconsistent repeated record: {key}')
    mapping[key] = value


def collect(a):
    report, data = a.results, a.data
    report.mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    frames = {r['key']: r for r in csvrows(a.frame)}
    catalog = {(r['target'], r['work']): r for r in csvrows(a.catalog)}
    manifests, pub_audit, sources, mt_audit, translation_records = {}, {}, {}, {}, {}
    cutoffs = {}
    source_fetches = {}
    for kind, paths in [('published', a.published), ('machine', a.machine)]:
        for archive in sorted(paths):
            with zipfile.ZipFile(archive) as z:
                if kind == 'published':
                    prefix = ''
                    for r in table(z, 'eligibility.csv'):
                        if r['status'] != 'in_pilot':
                            add_unique(pub_audit, (r['target'], r['work']), r)
                else:
                    prefix = 'scored/'
                    audit = table(z, prefix + 'eligibility.csv')
                    if not audit:
                        raise ValueError(f'No machine eligibility in {archive}')
                    lang = audit[0]['target']
                    for r in table(z, 'eligibility.csv'):
                        if r['status'] == 'ready':
                            raw = z.read(r['path'])
                            r['path'] = store_text(data, raw, r['sha256'])
                        add_unique(source_fetches, (lang,r['key']), dict(target=lang, **r))
                        previous = sources.setdefault(r['key'], r)
                        # A Gutenberg wrapper or a later chapter can change independently of the measured prefix.
                        if any(previous[k] != value for k,value in r.items() if k != 'raw_sha256'):
                            raise ValueError('Nonidentical English excerpts or source metadata: ' + r['key'])
                    for r in audit:
                        key = r['key']
                        add_unique(mt_audit, (lang, key), r)
                        meta = json.loads(z.read(f'translations/{key}_{lang}.json'))
                        assert meta['source_sha256'] == sources[key]['sha256']
                        meta['path'] = store_text(data, z.read(f'translations/{key}_{lang}.txt'), meta['sha256'])
                        meta['single_token_retries'] = meta.get('single_token_retries', 0)
                        meta['source_tokens_copied'] = meta.get('source_tokens_copied', 0)
                        meta['decoded_segments'] = meta.get('decoded_segments', meta['chunks'])
                        add_unique(translation_records, (lang, key), meta)
                for row in table(z, prefix + 'manifest.csv'):
                    key = row['cohort'], row['work'], row['target']
                    for side in ('en', 'target'):
                        if kind == 'published':
                            row[side + '_path'] = store_text(data, z.read(row[side + '_path']), row[side + '_sha'])
                        else:
                            row[side + '_path'] = f"texts/{row[side + '_sha']}.txt"
                            if not (data / row[side + '_path']).is_file():
                                raise ValueError(f'Unstaged text for {key}')
                    add_unique(manifests, key, row)
                for r in table(z, prefix + 'cutoffs.csv'):
                    key = r['cohort'], r['work'], r['target']
                    m = manifests[key]
                    if (r['anchor'] != ANCHORS[r['target']] or r['en_sha'] != m['en_sha']
                            or r['target_sha'] != m['target_sha'] or r['window'] != m['window']):
                        raise ValueError(f'Score metadata differ for {key}')
                    add_unique(cutoffs, key + (r['seed'], int(r['cutoff'])), r)
    if set(pub_audit) != set(catalog):
        raise ValueError('Incomplete published-work screening')
    if set(sources) != set(frames):
        raise ValueError('Incomplete machine source frame')
    ready = {k for k, r in sources.items() if r['status'] == 'ready'}
    expected = {(lang, k) for lang in ANCHORS for k in ready}
    if set(mt_audit) != expected or set(translation_records) != expected:
        raise ValueError('Incomplete machine translations')
    scored = {('published', w, l) for (l,w), r in pub_audit.items() if r['status'] == 'eligible'}
    scored |= {(frames[k]['cohort'] + '_argos', k, l) for (l,k), r in mt_audit.items() if r['status'] == 'eligible'}
    if set(manifests) != scored:
        raise ValueError('Eligible pairs and scored manifests differ')
    if set(cutoffs) != {k + (s,m) for k in manifests for s in ('20261212', '20261213') for m in range(41)}:
        raise ValueError('Each eligible work-language pair needs both complete sets of 41 cutoffs')
    def emit(path, mapping):
        rows = [mapping[k] for k in sorted(mapping)]
        if rows:
            writecsv(path, sorted(set().union(*(r.keys() for r in rows))) if path.name=='translation_audit.csv' else list(rows[0]), rows)
    emit(report / 'published_eligibility.csv', pub_audit)
    emit(report / 'source_eligibility.csv', sources)
    emit(report / 'source_fetches.csv', source_fetches)
    emit(report / 'generated_eligibility.csv', mt_audit)
    emit(report / 'translation_audit.csv', translation_records)
    emit(data / 'inputs.csv', {k: sources[k] for k in ready})
    writecsv(report / 'manifest.csv', COLS, (manifests[k] for k in sorted(manifests)))
    rows = [cutoffs[k] for k in sorted(cutoffs)]
    with (report / 'cutoffs.csv.gz').open('wb') as stream, gzip.GzipFile(filename='', fileobj=stream, mode='wb', mtime=0) as zipped, io.TextIOWrapper(zipped, encoding='utf-8', newline='') as text:
        w = csv.DictWriter(text, COLUMNS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    shutil.copyfile(a.catalog, report / 'catalog_candidates.csv')
    shutil.copyfile(a.frame, report / 'source_frame.csv')
    mapping = [{k:r[k] for k in ('panel','theme','topic','pg')} for r in csvrows(a.theme_map)]
    writecsv(report / 'theme_map.csv', list(mapping[0]), mapping)
    replay(rows, report / 'pairs.csv')
    docs, summaries = summarize(report / 'pairs.csv', report / 'source_frame.csv', report / 'catalog_candidates.csv', report)
    figure_data(docs, summaries, report / 'figure_data')
    paired_themes(docs, report / 'theme_map.csv', report)
    print('Source frame:', Counter(r['status'] for r in sources.values()))
    print('Machine translation eligibility:', Counter(r['status'] for r in mt_audit.values()))
    print('Published edition eligibility:', Counter(r['status'] for r in pub_audit.values()))
    print(len(manifests), 'scored work-language pairs,', len(rows), 'paired cutoff rows')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('catalog', 'frame', 'theme-map', 'results', 'data'):
        p.add_argument('--' + key, required=True, type=Path)
    for name in ('published', 'machine'):
        p.add_argument('--' + name, nargs='+', type=Path, required=True)
    collect(p.parse_args())
