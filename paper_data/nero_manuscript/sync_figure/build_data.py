"""Regenerate Supplementary Figure S1 CSVs from the frozen English study."""
from pathlib import Path
import csv
from collections import Counter

here = Path(__file__).resolve().parent
src = here.parents[2] / 'entropy_calibration' / 'english'
with (src / 'rank_summary.csv').open(newline='') as f:
    ranks = list(csv.DictReader(f))
assert len(ranks) == 50
counts = Counter(int(r['q_rank']) if r['q_complete'] == '1' else 4 for r in ranks)
assert set(counts) == {1, 2, 3, 4}
with (here / 'ranks.csv').open('w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['rank', 'count'])
    w.writerows((k, counts[k]) for k in range(1, 5))
with (src / 'q_offset_entropy.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 400
def quantile(values, p):
    a = sorted(values)
    j = (len(a)-1)*p
    k = int(j)
    return a[k]+(j-k)*(a[min(k+1,len(a)-1)]-a[k])
with (here / 'offsets.csv').open('w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['offset','q25','q50','q75','r25','r50','r75'])
    for i in range(1,9):
        r = [x for x in rows if int(x['offset']) == i]
        assert len(r) == 50 and len({x['document'] for x in r}) == 50
        vals = [quantile([float(x[col]) for x in r], p)
                for col in ('q_entropy','median_equal_count_random_anchor_entropy')
                for p in (.25,.5,.75)]
        w.writerow([i]+[f'{v+0.0:.6f}' for v in vals])
