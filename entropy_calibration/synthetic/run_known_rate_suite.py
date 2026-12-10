#!/usr/bin/env python3
"""Known-entropy calibration and held-out sync-word selection for nero_new."""
import argparse
import collections
import concurrent.futures
import csv
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import statistics as stat
import subprocess
import sys


def h2(p):
    return -sum(x * math.log2(x) for x in (p, 1 - p) if x)


lo, hi = 0.0, 0.5
for _ in range(60):
    p = (lo + hi) / 2
    if h2(p) < 2 / 3:
        lo = p
    else:
        hi = p
MATCHED_FLIP = (lo + hi) / 2

PROCESSES = {
    "iid_fair": ("iid", 0.5, 1.0),
    "iid_biased": ("iid", 0.2, h2(0.2)),
    "markov_slow": ("markov", 0.1, h2(0.1)),
    "markov_matched": ("markov", MATCHED_FLIP, 2 / 3),
    "xor_adjacent": ("xor", 0.5, 2 / 3),
    "xor_interleaved": ("interleave", 0.5, 2 / 3),
    "xor_biased": ("xor", 0.2, 2 * h2(0.2) / 3),
}


def rng_for(master, proc, split, index):
    # Separate reproducible RNG streams; selection and validation never share a seed.
    data = f"{master}/{proc}/{split}/{index}".encode()
    return random.Random(int.from_bytes(hashlib.sha256(data).digest(), "big"))


def xor_stream(n, p, rng):
    phase = rng.randrange(3)
    out = []
    for _ in range((n + phase + 2) // 3):
        a, b = int(rng.random() < p), int(rng.random() < p)
        out.extend((a, b, a ^ b))
    return out[phase:phase + n]


def generate(n, kind, p, rng):
    if kind == "iid":
        bits = [int(rng.random() < p) for _ in range(n)]
    elif kind == "markov":
        state = rng.randrange(2)  # stationary for this symmetric transition matrix
        bits = [state]
        for _ in range(n - 1):
            state ^= int(rng.random() < p)
            bits.append(state)
    elif kind == "xor":
        bits = xor_stream(n, p, rng)
    else:
        a, b = [xor_stream((n + 1) // 2, p, random.Random(rng.getrandbits(128))) for _ in range(2)]
        bits = list(itertools.chain.from_iterable(zip(a, b)))[:n]
    assert len(bits) == n
    return "".join("ab"[v] for v in bits)


def prefixes(data, maxlen):
    """For each overlapping word, count occurrences followed by a or b."""
    counts = {}
    for k in range(1, maxlen + 1):
        counts[k] = collections.Counter(data[i:i+k+1] for i in range(len(data) - k))
    return {word: (c[word + "a"], c[word + "b"])
            for k, c in counts.items()
            for word in map("".join, itertools.product("ab", repeat=k))}


def save_csv(path, rows):
    if not rows:
        raise ValueError(f"No rows for {path.name}")
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, default=Path(__file__).resolve().parents[1] / "bin" / "nero_new")
    p.add_argument("--out", type=Path, required=True, help="new output directory")
    p.add_argument("--symbols", type=int, default=50000)
    p.add_argument("--max-word", type=int, default=5)
    p.add_argument("--calibration-seeds", type=int, default=3)
    p.add_argument("--validation-seeds", type=int, default=6)
    p.add_argument("--seed", type=int, default=20261210)
    p.add_argument("--depth", type=int, default=20000, help="search depth during word selection")
    p.add_argument("--check-depth", type=int, default=200000, help="additional held-out depth")
    p.add_argument("--max-cutoff", type=int, default=40)
    p.add_argument("--min-support", type=int, default=250)
    p.add_argument("--jobs", type=int, default=2, help="parallel processes, one OpenMP thread each")
    p.add_argument("--process", action="append", choices=PROCESSES, help="repeat to run a subset")
    args = p.parse_args()
    if not (1 <= args.max_word <= 8 and args.symbols > args.max_word
            and min(args.calibration_seeds, args.validation_seeds, args.jobs, args.min_support,
                    args.depth, args.check_depth) >= 1 and args.max_cutoff >= 0):
        p.error("invalid lengths, depths, seed counts, support, cutoffs, or job count")
    args.binary = args.binary.resolve()
    if not args.binary.is_file() or not os.access(args.binary, os.X_OK):
        p.error(f"binary is not executable: {args.binary}")
    out = args.out.resolve()
    out.mkdir()
    (out / "streams").mkdir()
    (out / "profiles").mkdir()
    processes = list(dict.fromkeys(args.process or PROCESSES))
    counts, files = {}, {}
    support = max(args.min_support, args.max_cutoff + 1)
    settings = {**vars(args), "binary": str(args.binary), "out": str(out),
                "truth": {x: PROCESSES[x][2] for x in processes},
                "binary_sha256": hashlib.sha256(args.binary.read_bytes()).hexdigest()}
    (out / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
    for proc in processes:
        kind, gen_p, _truth = PROCESSES[proc]
        for split, nseed in (("cal", args.calibration_seeds), ("test", args.validation_seeds)):
            for seed in range(1, nseed + 1):
                key = (proc, split, seed)
                stream = generate(args.symbols, kind, gen_p, rng_for(args.seed, proc, split, seed))
                pathname = out / "streams" / f"{proc}-{split}-{seed:02d}.txt"
                pathname.write_text(stream + "\n")
                files[key], counts[key] = pathname, prefixes(stream, args.max_word)

    env = {**os.environ, "OMP_NUM_THREADS": "1", "OMP_THREAD_LIMIT": "1"}

    def measure(job):
        proc, split, seed, depth, word = job
        key = (proc, split, seed)
        a, b = counts[key][word]
        n = a + b
        estimate = None
        if n >= support:
            dst = out / "profiles" / f"{proc}-{split}-{seed:02d}-d{depth}-{word}.json"
            argv = [str(args.binary), "-f", str(files[key]), "-w", *("01"["ab".index(c)] for c in word),
                    "-x", "0", "-R", "1", "-d", str(depth), "-M", str(args.max_cutoff),
                    "--shared-counts", "-o", str(dst)]
            result = subprocess.run(argv, env=env, capture_output=True, text=True, timeout=180)
            if result.returncode != 0 or not dst.exists():
                raise RuntimeError(f"{job}: {result.stderr or result.stdout}")
            values = json.loads(dst.read_text())["entropy_rate"]
            if len(values) != args.max_cutoff + 1 or not all(map(math.isfinite, values)):
                raise RuntimeError(f"{job}: missing or invalid cutoffs")
            estimate = stat.median(values)
        return job, dict(process=proc, split=split, seed=seed, depth=depth, word=word,
                         support=n, p_b=b/n if n else None, estimate=estimate)

    def measure_all(jobs):
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            return dict(pool.map(measure, jobs))

    cal = range(1, args.calibration_seeds + 1)
    chosen, cal_rows = {}, []
    for proc in processes:
        words = [w for w in counts[(proc, "cal", 1)]
                 if all(sum(counts[(proc, "cal", seed)][w]) >= support for seed in cal)]
        if not words:
            raise RuntimeError(f"{proc}: no eligible words")
        cdata = measure_all([(proc, "cal", seed, args.depth, w) for seed in cal for w in words])
        cal_rows.extend(cdata.values())
        med = {w: stat.median(cdata[(proc, "cal", k, args.depth, w)]["estimate"] for k in cal) for w in words}
        next_p = {w: stat.median(cdata[(proc, "cal", k, args.depth, w)]["p_b"] for k in cal) for w in words}
        min_support = {w: min(cdata[(proc, "cal", k, args.depth, w)]["support"] for k in cal) for w in words}
        simple = lambda w: (len(w), -min_support[w], w)
        # Within 0.005 bits/symbol of the smallest seed median, prefer short and well-supported.
        shortlist = sorted((w for w in words if med[w] <= min(med.values()) + 0.005), key=simple)
        ranked = shortlist + sorted(set(words) - set(shortlist), key=lambda w: (med[w], *simple(w)))
        # Binary analog of the FractalNet entropy-independent convex-hull criterion.
        # Allow 0.01 in next-symbol probability, then prefer short/supported words.
        low = min((w for w in words if next_p[w] <= min(next_p.values()) + 0.01), key=simple)
        high = min((w for w in words if next_p[w] >= max(next_p.values()) - 0.01), key=simple)
        chosen[proc] = {
            "fixed_a": ["a"],
            "robust_min": shortlist[:1],
            "lowest_three": ranked[:3],
            "predictive_extremes": list(dict.fromkeys((low, high))),
        }
        print(proc, len(words), chosen[proc], flush=True)
    save_csv(out / "calibration_words.csv", cal_rows)
    # Persist the selections before evaluating any held-out entropy values.
    (out / "selected_words.json").write_text(json.dumps(chosen, indent=2) + "\n")

    test = range(1, args.validation_seeds + 1)
    depths = sorted({args.depth, args.check_depth})
    vdata = measure_all([(proc, "test", seed, depth, w)
                         for proc, rules in chosen.items()
                         for depth in depths for seed in test
                         for w in sorted({w for words in rules.values() for w in words})])
    save_csv(out / "validation_words.csv", list(vdata.values()))
    vrows, summaries = [], []
    for proc, rules in chosen.items():
        truth = PROCESSES[proc][2]
        for depth in depths:
            for rule, words in rules.items():
                valid = []
                for seed in test:
                    vals = [vdata[(proc, "test", seed, depth, w)]["estimate"] for w in words]
                    estimate = stat.mean(vals) if all(x is not None for x in vals) else None
                    if estimate is not None:
                        valid.append(estimate)
                    vrows.append(dict(process=proc, depth=depth, rule=rule, test_seed=seed, truth=truth,
                                      estimate=estimate, error=None if estimate is None else estimate-truth))
                summaries.append(dict(process=proc, depth=depth, rule=rule, words=" ".join(words),
                                      truth=truth, supported=len(valid), total=len(test),
                                      median=stat.median(valid) if valid else None,
                                      low=min(valid) if valid else None, high=max(valid) if valid else None,
                                      mae=stat.mean(abs(x-truth) for x in valid) if valid else None))
    save_csv(out / "validation_estimates.csv", vrows)
    save_csv(out / "summary.csv", summaries)
    print(f"Results: {out / 'summary.csv'}", flush=True)


if __name__ == "__main__":
    main()
