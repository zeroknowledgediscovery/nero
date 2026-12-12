#!/usr/bin/env python3
"""Compare an independent offline translation and scoring run with frozen work-level estimates."""
import argparse
import statistics
from collections import defaultdict
from pathlib import Path
from score import csvrows, writecsv


def compare(reference, independent, out):
    def key(row):
        return row['cohort'], row['work'], row['target']
    frozen = {key(r): r for r in csvrows(reference / 'manifest.csv')}
    reference_scores = {key(r) + (r['seed'],): r for r in csvrows(reference / 'pairs.csv')}
    trial = {key(r):r for r in csvrows(independent / 'manifest.csv')}
    rows = []
    groups = defaultdict(list)
    for result in csvrows(independent / 'pairs.csv'):
        index = key(result)
        source = trial[index]
        recorded = frozen[index]
        if recorded['en_sha'] != source['en_sha']:
            raise ValueError(f'English text differs for {index}')
        baseline = reference_scores[index + (result['seed'],)]
        if not baseline['ratio'] or not result['ratio']:
            continue
        x, y = float(baseline['ratio']), float(result['ratio'])
        row = dict(cohort=index[0],work=index[1],target=index[2],seed=result['seed'],
                   recorded_sha=recorded['target_sha'],independent_sha=source['target_sha'],
                   identical=int(recorded['target_sha']==source['target_sha']),
                   recorded_ratio=x,independent_ratio=y,absolute_difference=abs(x-y),
                   crossed_unity=int((x-1)*(y-1)<0))
        rows.append(row)
        for group in ('all',index[0]):
            groups[group,index[2],result['seed']].append(row)
    if not rows:
        raise ValueError('No comparable pairs')
    writecsv(out / 'decoder_replay.csv',list(rows[0]),rows)
    summary = []
    for (group,lang,seed),v in sorted(groups.items()):
        summary.append(dict(cohort=group,target=lang,seed=seed,works=len(v),identical=sum(r['identical'] for r in v),
            recorded_median=statistics.median(r['recorded_ratio'] for r in v),
            independent_median=statistics.median(r['independent_ratio'] for r in v),
            recorded_below_one=sum(r['recorded_ratio']<1 for r in v),
            independent_below_one=sum(r['independent_ratio']<1 for r in v),
            crossed_unity=sum(r['crossed_unity'] for r in v),
            median_absolute_change=statistics.median(r['absolute_difference'] for r in v),
            maximum_absolute_change=max(r['absolute_difference'] for r in v)))
    writecsv(out / 'decoder_replay_summary.csv',list(summary[0]),summary)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('reference','independent','out'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    compare(a.reference,a.independent,a.out)
