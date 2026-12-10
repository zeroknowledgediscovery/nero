#!/usr/bin/env python3
"""Compare rerun rows and retained per-path evaluation profiles with the frozen outputs."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read_rows(path):
    rows = {}
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            key = tuple(r[k] for k in ("process", "seed", "symbols_per_block", "rule"))
            if key in rows:
                raise ValueError(f"duplicate row: {key}")
            rows[key] = r
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run", type=Path, help="directory that contains validation.csv and per-path outputs")
    ap.add_argument("--subset", action="store_true", help="allow a frozen-protocol subset, e.g. --seeds 1")
    args = ap.parse_args()
    expected = read_rows(HERE / "results/validation.csv")
    replay = read_rows(args.run / "validation.csv")
    if not replay or (not args.subset and replay.keys() != expected.keys()):
        raise SystemExit("Incomplete result keyset")
    supported = 0
    for key, row in replay.items():
        baseline = expected.get(key)
        if baseline != row:
            raise SystemExit(f"Result differs on {key}: {baseline} vs {row}")
        process, seed, length, rule = key
        path = args.run / f"{process}-{int(seed):02d}-{length}"
        selection = json.loads((path / "selection.json").read_text())["rules"]
        word = row["word"]
        assert (selection[rule] or "") == word, (key, "selected word")
        if not row["estimate"]:
            assert row["within_005"] == "0", (key, "unsupported must be a miss")
            continue
        profile = json.loads((path / f"eval-{word}-200000.json").read_text())["entropy_rate"]
        assert len(profile) == 41 and all(map(math.isfinite, profile)), (key, "invalid profile")
        assert median(profile) == float(row["estimate"]), (key, "wrong median")
        assert abs(float(row["truth"]) - median(profile)) == float(row["absolute_error"]), key
        supported += 1
    print(f"Exact result-row matches: {len(replay)} ({supported} with verified evaluation profiles)")


if __name__ == "__main__":
    main()
