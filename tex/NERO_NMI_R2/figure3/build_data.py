"""Reconstruct Figure 3 from the two frozen fixed-q score tables."""
import csv
import random
import statistics as st
from pathlib import Path

here = Path(__file__).resolve().parent
out = here / 'data'
out.mkdir(exist_ok=True)


def read(name):
    with (here / 'inputs' / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (out / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def quant(values, p):
    # Linear interpolation on sorted values
    q = (len(values) - 1) * p
    i = int(q)
    return values[i] + (values[min(i + 1, len(values)-1)] - values[i]) * (q-i)


jitter = random.Random(2288)
us = read('uspd_q_scores.csv')
groups = [[], []]
for item in us:
    transcript = any(word in item['title'].casefold() for word in ('oral history', 'transcript'))
    groups[int(not transcript)].append(float(item['q_score']))
assert list(map(len, groups)) == [19, 70]
summaries = []
for i, values in enumerate(groups):
    values.sort()
    assert 0 < min(values) and max(values) < 4
    save(f'us{i}.csv', [dict(x=i+jitter.uniform(-.23, .23), rate=v) for v in values])
    summaries.append(dict(x=i, median=st.median(values), low=quant(values,.25), high=quant(values,.75)))
save('us_summary.csv', summaries)

pairs = read('matched_q_scores.csv')
books = []
overall, theme_rows = [], []
for i, (panel, sizes) in enumerate([('gpt4_12',(7,5)), ('gpt4o_48',(24,24)), ('gpt5_48',(24,24))]):
    rows = [r for r in pairs if r['panel'] == panel]
    books.append({r['pg'] for r in rows})
    assert len(books[-1]) == len(rows) == sum(sizes)
    strata = []
    base = i * 3.6
    for j, theme in enumerate(('romance', 'speculative')):
        gaps = [float(r['human_q']) - float(r['ai_q']) for r in rows if r['theme'] == theme]
        assert len(gaps) == sizes[j] and min(gaps) > -.5 and max(gaps) < .8
        strata.append(gaps)
        y = base + j + 1
        save(f'dots{i}{j}.csv', [dict(gap=g, y=y+jitter.uniform(-.22,.22)) for g in gaps])
        theme_rows.append(dict(panel=panel, theme=theme, y=y, mean=st.mean(gaps), n=len(gaps),
                               positive=sum(g > 0 for g in gaps)))
    rng = random.Random(42)
    bs = sorted(st.mean(x for v in strata for x in rng.choices(v, k=len(v))) for _ in range(20000))
    gaps = sum(strata, [])
    overall.append(dict(panel=panel, y=base, mean=st.mean(gaps), lower=quant(bs,.025),
                        upper=quant(bs,.975), n=len(gaps), positive=sum(g > 0 for g in gaps)))
assert books[0] < books[1] == books[2]
save('theme_summary.csv', theme_rows)
save('pair_summary.csv', overall)
print(summaries, overall)
