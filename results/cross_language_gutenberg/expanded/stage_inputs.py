#!/usr/bin/env python3
"""Rebuild the frozen English and published-edition inputs from local files. --fetch-books permits online acquisition."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from collect import store_text
from frame import stage
from prepare import choose
from score import csvrows, writecsv


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('repo', 'books', 'out'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--results', type=Path, default=Path(__file__).resolve().parent / 'results')
    p.add_argument('--fetch-books', action='store_true')
    a = p.parse_args()
    a.books.mkdir(parents=True, exist_ok=True)
    a.out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        stage(a.results / 'source_frame.csv', a.repo, a.books, scratch / 'machine',
              'all', 0, 1, a.fetch_books)
        frozen = {r['key']: r for r in csvrows(a.results / 'source_eligibility.csv')}
        inputs = csvrows(scratch / 'machine/inputs.csv')
        if {r['key'] for r in inputs} != {k for k, r in frozen.items() if r['status'] == 'ready'}:
            raise ValueError('Staged English source coverage differs from the frozen experiment')
        for row in inputs:
            raw = (scratch / 'machine' / row['path']).read_bytes()
            row['path'] = store_text(a.out, raw, frozen[row['key']]['sha256'])
        writecsv(a.out / 'inputs.csv', list(inputs[0]), sorted(inputs, key=lambda r:r['key']))
        editions = set()
        for row in csvrows(a.results / 'manifest.csv'):
            if row['cohort'] == 'published':
                for side in ('en','target'):
                    editions.add((row[side + '_id'], 'en' if side == 'en' else row['target'], row[side + '_sha']))
        for edition, lang, sha in sorted(editions):
            choice = choose(edition, lang, a.books, scratch / 'published', a.fetch_books)
            if not choice:
                raise ValueError('Unavailable published edition: ' + edition)
            store_text(a.out, choice[1].read_bytes(), sha)
    print(f'Staged {len(inputs)} English excerpts and {len(editions)} identified edition bodies.')


if __name__ == '__main__':
    main()
