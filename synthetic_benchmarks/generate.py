#!/usr/bin/env python3
"""Generate controls for training-free entropy-profile experiments."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import scipy
from scipy.integrate import odeint
from scipy.fft import irfft, rfft


def xor_stream(n, rng):
    ab = rng.integers(0, 2, size=((n + 4) // 3 + 1, 2), dtype=np.uint8)
    triples = np.column_stack([ab, ab[:, 0] ^ ab[:, 1]])
    phase = int(rng.integers(3))
    return triples.ravel()[phase:phase+n], phase


def lorenz_rhs(v, _t):
    x, y, z = v
    return 10 * (y - x), 28 * x - y - x * z, x * y - (8 / 3) * z


def flow(n, rng, dt=.05):
    # Disjoint seeded initial conditions and a discarded 100-unit transient.
    burn = int(round(100 / dt))
    initial = rng.uniform(-12, 12, 3)
    traj, info = odeint(lorenz_rhs, initial, dt * np.arange(n + burn),
                        atol=1e-10, rtol=1e-9, full_output=True)
    if info["message"] != "Integration successful." or not np.isfinite(traj).all():
        raise RuntimeError(info["message"])
    return traj[burn:, 0].astype(np.float32), initial.tolist()


def iaaft(x, rng, iterations):
    """Iterated amplitude-adjusted Fourier transform; exact ranks, approximate spectrum."""
    target = np.abs(rfft(x.astype(float) - x.mean(dtype=float)))
    sorted_x = np.sort(x)
    y = rng.permutation(x)
    best = y
    best_err = np.inf
    for _ in range(iterations):
        freq = rfft(y.astype(float) - y.mean(dtype=float))
        projected = irfft(target * np.exp(1j * np.angle(freq)), n=len(x))
        new = np.empty_like(y)
        new[np.argsort(projected, kind="stable")] = sorted_x
        rel = spectral_error(x, new, target)
        if rel < best_err:
            best_err = rel
            best = new
        if np.array_equal(y, new):
            break
        y = new
    assert np.array_equal(sorted_x, np.sort(best))
    return best, float(best_err)


def spectral_error(a, b, target=None):
    if target is None:
        a = a.astype(float)
        target = np.abs(rfft(a - a.mean()))
    b = b.astype(float)
    got = np.abs(rfft(b - b.mean()))
    return float(np.linalg.norm(target - got) / np.linalg.norm(target))


def acf(v, max_lag):
    v = v.astype(float)
    w = rfft(v - v.mean(), n=2*len(v))
    corr = irfft(w * w.conj(), n=2*len(v))[:max_lag+1]
    return corr[1:] / corr[0]


def write_symbols(path, v):
    alphabet = np.frombuffer(b"abcdefghijklmnopqrstuvwxyz", dtype=np.uint8)
    # Single ASCII run, no headers, digits, spaces, or newline.
    path.write_bytes(gzip.compress(alphabet[v].tobytes(), compresslevel=7, mtime=0))


def run(out, seed, repetitions, binary_n, lengths, iterations):
    if not repetitions >= 1 or binary_n < 600 or min(lengths) < 600 or iterations < 1:
        raise ValueError("Need >=1 replicate, >=600 samples per series, and >=1 IAAFT iteration.")
    (out / "binary").mkdir(parents=True, exist_ok=True)
    (out / "lorenz").mkdir(exist_ok=True)
    children = np.random.SeedSequence(seed).spawn(3 * repetitions)
    metadata = {"seed": seed, "replicates": repetitions, "binary_n": binary_n,
                "lorenz_lengths": lengths, "iaaft_max_iterations": iterations,
                "lorenz_observation_dt": .05, "lorenz_burn_time": 100,
                "numpy": np.__version__, "scipy": scipy.__version__, "runs": []}
    diagnostics = []
    for k in range(repetitions):
        rid = f"run_{k+1:02}"
        br, lr, sr = (np.random.default_rng(child) for child in children[3*k:3*k+3])
        u = br.integers(0, 2, binary_n, dtype=np.uint8)
        v, phase = xor_stream(binary_n, br)
        write_symbols(out / "binary" / f"{rid}_iid.txt.gz", u)
        write_symbols(out / "binary" / f"{rid}_xor.txt.gz", v)
        for label, zz in [("iid",u),("xor",v)]:
            start = -phase % 3 if label == "xor" else 0
            t = zz[start:start + ((len(zz)-start)//3)*3].reshape(-1,3)
            diagnostics.append({"run":rid,"series":label,"n":len(zz),
                                "fraction_b":float(zz.mean()),
                                "max_abs_acf_lags_1_32":float(np.max(np.abs(acf(zz,32)))),
                                "fraction_aligned_odd_parity":float((t.sum(1)%2).mean())})
        x, initial = flow(max(lengths), lr)
        # Fixed within a run across all lengths and pairs, learned from the source trace.
        edges = np.quantile(x.astype(float), np.arange(1, 8) / 8)
        arrays = {"x": x, "edges": edges}
        for n in lengths:
            a = x[:n]
            b, error = iaaft(a, sr, iterations)
            az = np.searchsorted(edges, a, side="right").astype(np.uint8)
            bz = np.searchsorted(edges, b, side="right").astype(np.uint8)
            assert not np.array_equal(az, bz)
            assert np.array_equal(np.bincount(az,minlength=8), np.bincount(bz,minlength=8))
            arrays[f"surrogate_{n}"] = b
            write_symbols(out / "lorenz" / f"{rid}_{n}_x.txt.gz", az)
            write_symbols(out / "lorenz" / f"{rid}_{n}_iaaft.txt.gz", bz)
            diagnostics.append({"run":rid,"series":"lorenz_pair","n":n,
                 "spectrum_relative_l2":error,
                 "acf_max_abs_diff_lags_1_32":float(np.max(np.abs(acf(a,32)-acf(b,32)))),
                 "symbol_acf_max_abs_diff_lags_1_32":float(np.max(np.abs(acf(az,32)-acf(bz,32))))})
            # A separate null matches the observable fed to the entropy estimator.
            # Use a disjoint seed so adding this control does not change the continuous pairs.
            sym_rng = np.random.default_rng(np.random.SeedSequence([seed,k,n,8675309]))
            cz, symerr = iaaft(az, sym_rng, iterations)
            assert not np.array_equal(az, cz)
            write_symbols(out / "lorenz" / f"{rid}_{n}_symbol_iaaft.txt.gz", cz)
            diagnostics.append({"run":rid,"series":"symbol_iaaft_pair","n":n,
                 "symbol_spectrum_relative_l2":symerr,
                 "symbol_acf_max_abs_diff_lags_1_32":float(np.max(np.abs(acf(az,32)-acf(cz,32))))})
        np.savez_compressed(out/"lorenz"/f"{rid}_continuous.npz", **arrays)
        metadata["runs"].append({"run":rid,"xor_first_full_block_offset":(-phase)%3,"lorenz_initial_xyz":initial})
        print(rid, "complete", flush=True)
    fields=list(dict.fromkeys(key for row in diagnostics for key in row))
    with (out/"diagnostics.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fields)
        w.writeheader()
        w.writerows(diagnostics)
    metadata["sha256"] = {str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sorted(out.rglob("*")) if p.is_file() and p.name!="manifest.json"}
    (out/"manifest.json").write_text(json.dumps(metadata,indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path(__file__).with_name("data"))
    cli.add_argument("--seed", type=int, default=20261209)
    cli.add_argument("--replicates", type=int, default=6)
    cli.add_argument("--binary-n", type=int, default=150_000)
    cli.add_argument("--lorenz-lengths", type=int, nargs="+", default=[8192, 32768, 65536])
    cli.add_argument("--iaaft-iterations", type=int, default=85)
    args = cli.parse_args()
    run(args.out, args.seed, args.replicates, args.binary_n, sorted(set(args.lorenz_lengths)),
        args.iaaft_iterations)

