"""Rebuild the paper's Figure 1 and supplementary letter table from frozen scores."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import string

here = Path(__file__).resolve().parent
base = here.parents[2] / "entropy_calibration" / "expanded"
methods = dict(n5="per_path_5", n10="per_path_10", gz="gzip_packed", xz="xz_packed")
sources = ["iid_fair", "iid_biased", "markov_matched", "xor_adjacent", "xor_interleaved"]
lengths = [50000, 100000, 200000, 500000, 1000000]


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


def write(name, rows):
    with (here / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


rows = list(read(base / "compression_reference/summary.csv"))
index = {(r["process"], int(r["symbols_per_block"]), r["rule"]): r for r in rows}
assert len(index) == len(rows)
rates, curves = [], []
for j, proc in enumerate(sources):
    row = dict(x=j)
    for key, rule in methods.items():
        r = index[proc, lengths[-1], rule]
        assert int(r["total"]) == 100
        row[key] = r["median"]
        assert row.setdefault("target", r["truth"]) == r["truth"]
    rates.append(row)
for n in lengths:
    row = dict(k=n//1000)
    for key, rule in methods.items():
        r = index["ALL", n, rule]
        assert int(r["total"]) == 500
        row[key+"hit"] = 100 * int(r["recovered"]) / 500
        row[key+"mae"] = r["mae"]
        row[key+"scored"] = r["scored"]
    curves.append(row)
write("rates.csv", rates)
write("curves.csv", curves)

# Reuse the same standardized windows for every letter.
groups = defaultdict(dict)
for r in read(base / "runs/english_eight/letter_results.csv"):
    cell = groups[r["category"], r["letter"]]
    assert r["document"] not in cell
    cell[r["document"]] = float(r["median_nonzero"])
names = ["Gutenberg fiction", "Gutenberg nonfiction", "arXiv", "GPT-4",
         "GPT-4o", "Claude Sonnet 4", "Gemini 2.5 Pro", "GPT-5"]
assert len(groups) == 26*len(names)
for name in names:
    ref = groups[name, "q"]
    assert len(ref) == 30
    assert all(groups[name, c].keys() == ref.keys() for c in string.ascii_lowercase)
table = []
for name in names[1:]:
    gap = {c: median(groups[names[0], c].values()) - median(groups[name, c].values())
           for c in string.ascii_lowercase}
    table.append(f"{name} & {sum(d>0 for d in gap.values())}/26 & "
                 f"{gap['q']:+.3f} & {median(gap.values()):+.3f} " + r"\\")
(here / "letters.tex").write_text("\n".join(table)+"\n")
