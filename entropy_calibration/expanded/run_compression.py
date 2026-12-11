#!/usr/bin/env python3
"""Estimate code lengths on the expanded calibration suite's held-out blocks."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import gzip
import itertools
import json
import lzma
import platform
import statistics as stats
import sys
import zlib
from pathlib import Path

from common import HERE, digest, freeze, read_csv, save_json, sha, write_csv

GENERATOR = HERE.parent / "synthetic" / "run_known_rate_suite.py"
sys.path.insert(0, str(GENERATOR.parent))
from run_known_rate_suite import PROCESSES, generate, rng_for


def encode(text, representation):
    if representation == "ascii":
        return text.encode("ascii")
    if representation != "packed" or len(text) % 8:
        raise ValueError("Packed input requires whole bytes")
    # Prefix a sentinel bit so leading zero bits are preserved.
    bits = text.translate(str.maketrans("ab", "01"))
    return int("1" + bits, 2).to_bytes(len(text) // 8 + 1, "big")[1:]


def compress(data, codec):
    if codec == "gzip":
        return gzip.compress(data, compresslevel=6, mtime=0)
    if codec == "xz":
        return lzma.compress(data, format=lzma.FORMAT_XZ, preset=1)
    raise ValueError(codec)


def evaluate(job):
    proc, seed, protocol, out = job
    dest = out / "paths" / f"{proc}-{seed:03d}.json"
    if dest.exists():
        return json.loads(dest.read_text())
    lengths = protocol["symbols_per_block"]
    nmax = max(lengths)
    kind, p, truth = PROCESSES[proc]
    rng = rng_for(protocol["master_seed"], proc, "block-validation", seed)
    held = generate(3*nmax, kind, p, rng)[2*nmax:]
    rows = []
    for n in lengths:
        text = held[:n]
        block_hash = digest((text + "\n").encode("ascii"))
        support = text[:-1].count("a")
        for rep in ("packed", "ascii"):
            data = encode(text, rep)
            for codec in ("gzip", "xz"):
                stream = compress(data, codec)
                rate = 8 * len(stream) / n
                error = abs(rate - truth)
                rows.append(dict(process=proc, seed=seed, symbols_per_block=n,
                                 rule=codec+"_"+rep, truth=truth, estimate=rate,
                                 absolute_error=error, within_005=int(error <= .05),
                                 compressed_bytes=len(stream), input_bytes=len(data),
                                 block_sha256=block_hash, fixed_a_support=support))
    save_json(dest, rows)
    return rows


def run(args):
    source = args.synthetic.resolve()
    out = args.out.resolve()
    if source == out:
        raise ValueError("Choose a separate output directory")
    protocol = json.loads((source / "protocol.json").read_text())
    if sha(GENERATOR) != protocol["generator_sha256"]:
        raise ValueError("Generator differs from the frozen protocol")
    if not protocol["nested_prefixes"] or protocol["tolerance"] != .05:
        raise ValueError("Unexpected synthetic protocol")
    count = args.seeds if args.seeds is not None else protocol["seeds_per_process"]
    if not 1 <= count <= protocol["seeds_per_process"] or args.jobs < 1:
        raise ValueError("Invalid seed count or worker count")
    freeze(out / "protocol.json", dict(source=protocol, seeds=count,
           gzip_level=6, xz_preset=1, framing="complete streams, no subtraction",
           packed="MSB first, a=0, b=1", python=platform.python_version(),
           zlib=zlib.ZLIB_RUNTIME_VERSION, runner_sha256=sha(__file__)))
    jobs = [(p, s, protocol, out) for s in range(1, count+1) for p in protocol["processes"]]
    rows = []
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for i, batch in enumerate(pool.map(evaluate, jobs), 1):
            rows.extend(batch)
            if i % 25 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} paths", flush=True)
    summarize(rows, jobs, source, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--seeds", type=int, help="First N paths per source, preserving original block offsets")
    parser.add_argument("--synthetic", type=Path, default=HERE/"runs"/"synthetic")
    parser.add_argument("--out", type=Path, default=HERE/"runs"/"compression")
    run(parser.parse_args())


def summarize(rows, jobs, source, out):
    protocol = jobs[0][2]
    lengths = protocol["symbols_per_block"]
    keys = {(p, s, n) for p, s, _, _ in jobs for n in lengths}
    methods = ("gzip_packed", "xz_packed", "gzip_ascii", "xz_ascii")
    rules = ("fixed_a", "per_path_5", "per_path_10")

    def key(r):
        return r["process"], int(r["seed"]), int(r["symbols_per_block"])

    def index(records, names):
        table = {(key(r), r["rule"]): r for r in records}
        if len(table) != len(records) or set(table) != set(itertools.product(keys, names)):
            raise ValueError("Incomplete or duplicated path/length/method grid")
        return table

    codec = index(rows, methods)
    reference = source / "validation.csv"
    if reference.exists():
        archive = [r for r in read_csv(reference) if key(r) in keys]
        nero = index(archive, rules)
    else:
        archive, nero = [], {}
    verified = 0
    for k in sorted(keys):
        proc, seed, n = k
        r = codec[k, methods[0]]
        cp = source / "checkpoints" / f"{proc}-{seed:03d}-{n}.json"
        if cp.exists():
            expected = json.loads(cp.read_text())["block_sha256"][2]
            if expected != r["block_sha256"]:
                raise ValueError(f"Block hash mismatch: {k}")
            verified += 1
        if nero:
            fixed = nero[k, "fixed_a"]
            if int(fixed["support"]) != r["fixed_a_support"] or float(fixed["truth"]) != r["truth"]:
                raise ValueError(f"Archived support or truth mismatch: {k}")
    print(f"{verified}/{len(keys)} block hashes checked, {len(nero)//3} archived supports checked")
    ordered = [codec[k, name] for k in sorted(keys) for name in methods]
    write_csv(out / "validation.csv", ordered)
    summaries = []
    for n in lengths:
        for proc in ["ALL"] + protocol["processes"]:
            for rule in methods + (rules if nero else ()):
                table = codec if rule in methods else nero
                group = [table[k, rule] for k in sorted(keys)
                         if k[2] == n and proc in ("ALL", k[0])]
                rates = [float(r["estimate"]) for r in group if r["estimate"] != ""]
                errors = [float(r["estimate"]) - float(r["truth"]) for r in group if r["estimate"] != ""]
                hits = sum(int(r["within_005"]) for r in group)
                summaries.append(dict(process=proc, symbols_per_block=n, rule=rule,
                    total=len(group), scored=len(rates), recovered=hits, recovery=hits/len(group),
                    truth=group[0]["truth"] if proc != "ALL" else "",
                    median=stats.median(rates) if rates and proc != "ALL" else "",
                    bias=stats.mean(errors) if errors else "",
                    mae=stats.mean(map(abs, errors)) if errors else ""))
                if proc == "ALL":
                    print(f"{n:7} {rule:15} {hits}/{len(group)}")
    write_csv(out / "summary.csv", summaries)
    save_json(out / "checks.json", dict(blocks=len(keys), hashes_checked=verified,
              archived_supports_checked=len(nero)//3,
              validation_sha256=sha(reference) if nero else None))


if __name__ == "__main__":
    main()
