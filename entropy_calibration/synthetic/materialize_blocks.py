#!/usr/bin/env python3
"""Materialize or verify exact text inputs for the frozen NERO calibration."""
import argparse
import hashlib
import json
from pathlib import Path

from run_known_rate_suite import PROCESSES, generate, rng_for

HERE = Path(__file__).resolve().parent


def manifest(path):
    return {relative: digest for digest, relative in
            (line.split(maxsplit=1) for line in path.read_text().splitlines())}


def blocks(protocol):
    lengths = sorted(protocol["symbols_per_block"])
    nmax = lengths[-1]
    for proc in protocol["processes"]:
        kind, p, _ = PROCESSES[proc]
        for seed in range(1, protocol["seeds_per_process"] + 1):
            rng = rng_for(protocol["master_seed"], proc, "block-validation", seed)
            path = generate(3*nmax, kind, p, rng)
            for length in lengths:
                for i in range(3):
                    relative = f"{proc}-{seed:02d}-{length}/block{i}.txt"
                    yield relative, (path[i*nmax:i*nmax+length] + "\n").encode("ascii")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("--fixture", action="store_true", help="five short seed-01 paths only")
    ap.add_argument("--check-only", action="store_true", help="verify already materialized files")
    args = ap.parse_args()
    expect = manifest(HERE / "blocks.sha256")
    if args.fixture:
        expect = {p: h for p, h in expect.items() if "-01-50000/" in p}
    if not args.check_only:
        protocol = json.loads((HERE / "results/protocol.json").read_text())
        for relative, raw in blocks(protocol):
            if relative not in expect:
                continue
            if hashlib.sha256(raw).hexdigest() != expect[relative]:
                raise SystemExit(f"Regeneration did not match frozen input: {relative}")
            path = args.out / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and path.read_bytes() != raw:
                raise SystemExit(f"Refusing to overwrite different file: {path}")
            path.write_bytes(raw)
    for relative, digest in expect.items():
        path = args.out / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Missing or mismatched block: {path}")
    print(f"Verified {len(expect)} SHA-256 block digests at {args.out}")


if __name__ == "__main__":
    main()
