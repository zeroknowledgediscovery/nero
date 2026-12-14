#!/usr/bin/env python3
"""Aggregate frozen per-letter NERO profiles, without rerunning the binary."""
import argparse
import csv
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
METHODS = ("median_all_letters", "median_all_letters_m20", "q_median", "q_m20")


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def positive(value):
    return bool(value) and math.isfinite(float(value)) and float(value) > 0


def auc(ai, human, key):
    return sum((a[key] < h[key]) + 0.5 * (a[key] == h[key])
               for a in ai for h in human) / (len(ai) * len(human))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=HERE/"runs/english_eight/letter_results.csv")
    p.add_argument("--out", type=Path, default=HERE/"runs/all_letter_median")
    args = p.parse_args()
    docs = {}
    with args.input.open(newline="") as f:
        for row in csv.DictReader(f):
            rr = docs.setdefault(row["document"], {})
            if row["letter"] in rr:
                raise ValueError("Duplicate document/letter")
            rr[row["letter"]] = row
    scores = []
    for doc, rr in docs.items():
        if set(rr) != set("abcdefghijklmnopqrstuvwxyz"):
            raise ValueError("Expected all 26 letter rows: " + doc)
        q = rr["q"]
        rates = [float(r["median_nonzero"]) for r in rr.values() if positive(r["median_nonzero"])]
        m20 = [float(r["h20"]) for r in rr.values() if positive(r["h20"])]
        if not rates or not m20 or not positive(q["median_nonzero"]) or not positive(q["h20"]):
            raise ValueError("Missing eligible document score: " + doc)
        scores.append(dict(document=doc, group=q["group"], category=q["category"],
                           letters=len(rates), letters_m20=len(m20),
                           median_all_letters=median(rates), median_all_letters_m20=median(m20),
                           q_median=float(q["median_nonzero"]), q_m20=float(q["h20"])))
    cats = list(dict.fromkeys(r["category"] for r in scores))
    summary = []
    for cat in cats:
        rr = [r for r in scores if r["category"] == cat]
        summary.append(dict(category=cat, n=len(rr), min_letters=min(r["letters"] for r in rr),
                            full_letters=sum(r["letters"] == 26 for r in rr),
                            **{k: median(r[k] for r in rr) for k in METHODS}))
    ai = [r for r in scores if r["group"] == "AI"]
    human = [r for r in scores if r["group"] == "human"]
    guten = [r for r in human if r["category"].startswith("Gutenberg")]
    comparisons = [("All human vs AI", human, ai), ("Gutenberg vs AI", guten, ai)]
    comparisons += [("Gutenberg vs " + c, guten, [r for r in ai if r["category"] == c])
                    for c in cats if any(r["category"] == c for r in ai)]
    aucs = [dict(comparison=name, n_human=len(h), n_ai=len(a),
                 **{k: auc(a, h, k) for k in METHODS}) for name, h, a in comparisons]
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out/"scores.csv", sorted(scores, key=lambda r: r["document"]))
    write(args.out/"summary.csv", summary)
    write(args.out/"auc.csv", aucs)
    for r in summary + aucs:
        print(r)


if __name__ == "__main__":
    main()
