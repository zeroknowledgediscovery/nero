#!/usr/bin/env python3
"""Compare French and English code lengths on the paired windows used for NERO."""
import argparse
import gzip
import hashlib
import lzma
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

from score import csvrows, good, normalize, writecsv


HERE = Path(__file__).resolve().parent
PRIMARY_SEED = "20261212"


def key(row):
    return row["cohort"], row["work"]


def measure(job):
    data, pair, cutoffs, nero_ratio = job
    window = int(pair["window"])
    if sorted(int(row["cutoff"]) for row in cutoffs) != list(range(41)):
        raise ValueError(f"Expected 41 distinct windows for {key(pair)}")
    result = dict(cohort=pair["cohort"], work=pair["work"], window=window,
                  seed=PRIMARY_SEED, nero_ratio=nero_ratio)
    usable = [good(row["en_rate"]) and good(row["target_rate"]) for row in cutoffs]
    result["common_cutoffs"] = sum(usable)
    common_sizes = {"gzip": {}, "xz": {}}
    for side, language in (("en", "en"), ("target", "fr")):
        raw = (data / pair[f"{side}_path"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pair[f"{side}_sha"]:
            raise ValueError(f"Unexpected text for {key(pair)}, {language}")
        text = normalize(raw.decode("utf-8-sig"))
        result[f"{language}_chars"] = len(text)
        sizes = {"gzip": [], "xz": []}
        for row in cutoffs:
            if int(row["window"]) != window or row[f"{side}_sha"] != pair[f"{side}_sha"]:
                raise ValueError(f"Window metadata mismatch for {key(pair)}, {language}")
            start = int(row[f"{side}_start"])
            if not 0 <= start <= len(text) - window:
                raise ValueError(f"Invalid window start for {key(pair)}, {language}")
            block = text[start:start + window]
            sizes["gzip"].append(len(gzip.compress(block, compresslevel=6, mtime=0)))
            sizes["xz"].append(len(lzma.compress(block, format=lzma.FORMAT_XZ, preset=1)))
        for codec, values in sizes.items():
            result[f"{codec}_{language}_bpc"] = 8 * median(values) / window
            shared = [size for size, keep in zip(values, usable) if keep]
            if shared:
                common_sizes[codec][language] = median(shared)
    result["length_ratio"] = result["fr_chars"] / result["en_chars"]
    for codec in ("gzip", "xz"):
        result[f"{codec}_ratio"] = result[f"{codec}_fr_bpc"] / result[f"{codec}_en_bpc"]
        sizes = common_sizes[codec]
        result[f"{codec}_common_ratio"] = sizes["fr"] / sizes["en"] if sizes else None
    common = [row for row, keep in zip(cutoffs, usable) if keep]
    result["nero_common_ratio"] = (median(float(r["target_rate"]) for r in common) /
                                   median(float(r["en_rate"]) for r in common)) if common else None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE / "data", help="Text root from the offline kit")
    parser.add_argument("--results", type=Path, default=HERE / "results", help="Published results directory")
    parser.add_argument("--out", type=Path, required=True, help="Output CSV with one row per work")
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")

    pairs = [r for r in csvrows(args.results / "manifest.csv") if r["target"] == "fr"]
    windows = defaultdict(list)
    for row in csvrows(args.results / "cutoffs.csv.gz"):
        if row["target"] == "fr" and row["seed"] == PRIMARY_SEED:
            windows[key(row)].append(row)
    nero = {key(r): float(r["ratio"]) for r in csvrows(args.results / "pairs.csv")
            if r["target"] == "fr" and r["seed"] == PRIMARY_SEED}
    keys = {key(r) for r in pairs}
    if not pairs or len(keys) != len(pairs) or keys != windows.keys() or keys != nero.keys():
        raise ValueError("French text, cutoff and work-level tables do not match")
    jobs = [(args.data, r, windows[key(r)], nero[key(r)]) for r in pairs]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(measure, jobs))
    writecsv(args.out, list(results[0]), results)
    for label, published in (("published", True), ("machine", False)):
        group = [r for r in results if (r["cohort"] == "published") == published]
        if group:
            for column in ("length_ratio", "nero_ratio", "gzip_ratio", "xz_ratio",
                           "nero_common_ratio", "gzip_common_ratio", "xz_common_ratio"):
                values = [r[column] for r in group if r[column] is not None]
                if not values:
                    continue
                print(f"{label} {column}: median {median(values):.6f}, "
                      f"French higher in {sum(v > 1 for v in values)}/{len(values)}")


if __name__ == "__main__":
    main()
