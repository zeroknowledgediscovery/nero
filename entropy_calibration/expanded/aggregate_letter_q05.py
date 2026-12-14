#!/usr/bin/env python3
"""Audit and aggregate all 26 frozen NERO letter profiles. No binary reruns."""
import argparse
import csv
import math
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
LETTERS = "abcdefghijklmnopqrstuvwxyz"
CUTOFFS = [f"h{i:02d}" for i in range(41)]
METHODS = ("q05", "q_median", "median_all_letters", "minimum", "q05_m20")
EXPECTED = {"Gutenberg fiction": "human", "Gutenberg nonfiction": "human",
            "arXiv": "human", "GPT-4": "AI", "GPT-4o": "AI", "GPT-5": "AI",
            "Claude Sonnet 4": "AI", "Gemini 2.5 Pro": "AI"}

def quantile(values, p):
    x = sorted(values)
    if not x:
        raise ValueError("No eligible values")
    t = (len(x)-1)*p
    k = math.floor(t)
    return x[k] + (t-k)*(x[min(k+1, len(x)-1)]-x[k])

def number(x):
    return float(x) if x not in ("", None) else math.nan

def positive(x):
    return math.isfinite(x) and x > 0

def auc(human, ai, key):
    if not human or not ai:
        raise ValueError("Empty comparison")
    return sum((a[key] < h[key]) + .5*(a[key] == h[key])
               for a in ai for h in human)/(len(ai)*len(human))

def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def analyze(path, strict=True):
    docs = defaultdict(dict)
    partial = invalid_m20 = nrows = 0
    max_error = 0.
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            nrows += 1
            doc, letter = row["document"], row["letter"]
            if not doc or letter not in LETTERS or letter in docs[doc]:
                raise ValueError(f"Invalid/duplicate document-letter: {doc}/{letter}")
            vals = [number(row[k]) for k in CUTOFFS]
            valid = [v for v in vals if positive(v)]
            if not valid or int(row["nonzero"]) != len(valid):
                raise ValueError(f"Invalid cutoff count: {doc}/{letter}")
            rate = median(valid)
            archived = number(row["median_nonzero"])
            if not positive(archived) or not math.isclose(rate, archived, rel_tol=0, abs_tol=1e-10):
                raise ValueError(f"Archived median mismatch: {doc}/{letter}")
            max_error = max(max_error, abs(rate-archived))
            partial += len(valid) != 41
            invalid_m20 += not positive(vals[20])
            docs[doc][letter] = (rate, vals[20], row["group"], row["category"],
                                 int(row["usable_anchors"]))
    scores = []
    for doc, letters in sorted(docs.items()):
        if set(letters) != set(LETTERS):
            raise ValueError(f"Missing synchronization letter: {doc}")
        meta = {(r[2], r[3]) for r in letters.values()}
        if len(meta) != 1:
            raise ValueError(f"Inconsistent labels: {doc}")
        group, cat = meta.pop()
        if group != EXPECTED.get(cat):
            raise ValueError(f"Unexpected category/group: {doc}")
        ranked = sorted(letters, key=lambda a: (letters[a][0], a))
        rates = [letters[a][0] for a in ranked]
        m20 = [r[1] for r in letters.values() if positive(r[1])]
        scores.append(dict(document=doc, group=group, category=cat, letters=len(rates),
                           letters_m20=len(m20), q05=quantile(rates, .05),
                           q_median=letters["q"][0], median_all_letters=quantile(rates, .5),
                           minimum=rates[0], q05_m20=quantile(m20, .05),
                           rank1_letter=ranked[0], rank2_letter=ranked[1], rank3_letter=ranked[2],
                           rank2_rate=rates[1], rank3_rate=rates[2],
                           rank2_support=letters[ranked[1]][4], rank3_support=letters[ranked[2]][4]))
    counts = Counter(r["category"] for r in scores)
    if strict and (counts != Counter({c: 30 for c in EXPECTED}) or nrows != 6240):
        raise ValueError(f"Unexpected frozen cohort: {counts}, {nrows} rows")
    ai = [r for r in scores if r["group"] == "AI"]
    human = [r for r in scores if r["group"] == "human"]
    guten = [r for r in human if r["category"].startswith("Gutenberg")]
    arxiv = [r for r in human if r["category"] == "arXiv"]
    categories = [(cat, [r for r in scores if r["category"] == cat]) for cat in EXPECTED]
    summary = [dict(category=cat, n=len(rr), **{k: median(r[k] for r in rr) for k in METHODS})
               for cat, rr in categories+[("All human", human), ("Gutenberg", guten), ("AI", ai)] if rr]
    comparisons = [("All human vs AI", human, ai), ("Gutenberg vs AI", guten, ai)]
    comparisons += [("Gutenberg vs "+cat, guten, rr) for cat, rr in categories if EXPECTED[cat]=="AI"]
    comparisons += [("arXiv vs AI", arxiv, ai)]
    aucs = [dict(comparison=name, n_human=len(h), n_ai=len(a),
                 **{k: auc(h,a,k) for k in METHODS}) for name,h,a in comparisons if h and a]
    audit = [dict(documents=len(scores), profiles=nrows, partial_cutoff_profiles=partial,
                  nonpositive_or_missing_m20=invalid_m20, max_archived_median_error=max_error,
                  input_sha256=hashlib.sha256(path.read_bytes()).hexdigest())]
    return scores, summary, aucs, audit

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=HERE/"runs/english_eight/letter_results.csv")
    p.add_argument("--out", type=Path, default=HERE/"runs/all_letter_q05")
    p.add_argument("--allow-other-counts", action="store_true",
                   help="Allow non-frozen sample counts; still require all 26 letters and known labels.")
    args = p.parse_args()
    tables = analyze(args.input, not args.allow_other_counts)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, rows in zip(("scores", "summary", "auc", "audit"), tables):
        write(args.out/(name+".csv"), rows)
    for r in tables[1]+tables[2]+tables[3]:
        print(r)

if __name__ == "__main__":
    main()
