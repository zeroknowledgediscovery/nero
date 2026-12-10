# Synthetic NERO benchmarks

These are generated data, not experimental turbulence measurements and not detector performance results. The six indexed replicates of each experiment use fixed seeded random streams. Only compare or split whole runs; record lengths within a run are nested.

## Quick test with `nero_new`

Use the checked-in Linux x86-64 binary. From the repository root:

```bash
bash synthetic_benchmarks/run_pilot.sh                  # depth 20000, cutoffs 0–40
bash synthetic_benchmarks/run_pilot.sh -d 50000 -M 20   # depth 50000, cutoffs 0–20
bash synthetic_benchmarks/run_pilot.sh --test xor -w both -d 1000000 -M 40
```

From this folder, use `bash run_pilot.sh` with the same options. The
[script](run_pilot.sh) runs four inputs and prints the median of each profile.
The `-d` (`--depth`) option sets the candidate budget; `-M`
(`--max-cutoff`) is the **inclusive** upper cutoff, so `-M 20` gives 21
values. JSON profiles are saved in the temporary directory printed at the end.
Use `--test xor`, `--test iid`, or `--test lorenz` to run a subset;
`--run 2` through `--run 6` select another replicate. Set `-w 0` for sync
`a`, `-w 1` for `b`, or `-w both` to compare those single letters on identical inputs.
For a multi-symbol prefix, use `-w ab` or `-w 0,1`. The runners pass it to
`nero_new` as `-w 0 1` (two arguments, in order). For example:

```bash
./run_pilot.sh --test xor -w ab -d 20000 -M 40
./run_lorenz_sweep.sh --run 1 --length 8192 -w ab -d 20000 -M 40
```

The binary tests contain only `a` and `b`; the Lorenz tests contain `a`–`h`.
A prefix absent from an input produces unsupported zero rates, not evidence
that the input has zero entropy. The runners warn in that case.
Use `--out DIR` to keep outputs in a new directory you choose. With both
sync settings, JSON files are grouped under `sync-0/` and `sync-1/`.
Run `./run_pilot.sh --help` for all options.

The script uses Bash, tar, gzip, awk and sort. It does not require Python,
train a model, or modify the checkout when using the default output directory.

| Input | Expected NERO median (bits/symbol) |
| --- | ---: |
| IID fair bits | 0.996 |
| XOR blocks | 0.794 |
| Lorenz original (8,192 symbols) | 0.931 |
| Lorenz symbol-matched surrogate (8,192 symbols) | 0.848 |

These are the script's default pilot results (20,000-candidate cap, cutoffs 0–40), not the binary's default-depth results.
The XOR entropy rate is known to be **2/3**; 0.794 is the estimator output.
The true entropy rates of the Lorenz inputs are not known. For the other independent replicates, see the full matrix commands in
[`handoff.md`](../handoff.md#full-shipped-matrix). Keep the input length and
options fixed within each comparison.

The fast path requires a fixed sync symbol and no cropping. Here `-w 0`
selects `a`, `-x 0` disables cropping, and `-R 1` avoids rerunning the same
input. No `-a` argument is needed.

## Binary control: same pairwise behavior, different entropy rate

Each of the six `iid` and `xor` sequences has 150,000 symbols (`a=0`, `b=1`). The first sequence is independent fair bits. The second generates independent pairs of fair bits and appends their XOR to each pair, then observes the stream at a random one-of-three phase. Both processes have uniform marginal and pair distributions, but independent fair bits have entropy rate **1 bit/symbol**, whereas XOR blocks have **2/3 bit/symbol**. The offset is recorded for verification only; do not feed it to NERO. To assess sample-length dependence, use equal prefixes of 15,000, 50,000, and 150,000 and report results by replicate. Replicates, not prefix lengths, are the independent units.

## Lorenz control: test residual sequential structure

Six separately initialized simulations use `(sigma, rho, beta)=(10,28,8/3)`. The observed coordinate is x, sampled every 0.05 simulation-time units after a 100-unit transient. Each run provides nested lengths 8,192, 32,768 and 65,536. Each length has its **own** iterated amplitude-adjusted Fourier transform (IAAFT) surrogates.

- `*_x.txt.gz`: original, discretized into eight ordered letters `a` through `h` using the same seven cut points within the run.
- `*_iaaft.txt.gz`: continuous IAAFT surrogate, then discretized with the same cut points. This preserves the continuous empirical marginal and closely matches its Fourier amplitudes. **It does not closely match all correlations after binning; use as a separate sensitivity analysis.**
- `*_symbol_iaaft.txt.gz`: IAAFT applied to the **ordinal symbol codes themselves**. Use this as the primary control for a symbolic estimator. It has exactly the same symbol counts and approximately the same spectrum for the numeric coding a=0,…,h=7. This does **not** guarantee matching all pairwise transition probabilities. Use the diagnostics rather than assuming the match is exact.
- `run_XX_continuous.npz`: raw float32 `x`, fixed bin `edges` and each continuous `surrogate_N`. Denote an original prefix by `x[:N]`.

The Lorenz system is a synthetic nonlinear dynamical system. These data do not establish a true Lorenz entropy rate, show that a difference is due to a particular mechanism, or substitute for independent real flow runs. This pilot has one surrogate of each type per length/run; generate more independently seeded surrogates before treating it as a formal surrogate-data significance test.

## Known-rate sync selection suite

Run from this folder with the checked-in `nero_new` and Python 3
(standard library only):

```bash
./run_known_rate_suite.py --out known-rate-results
```

This generates seven processes with analytic rates: fair and biased
IID coins, two stationary symmetric Markov chains, and adjacent,
interleaved, and biased XOR blocks. The matched Markov chain and the
two fair XOR constructions all have rate 2/3 bit/symbol. The adjacent
and interleaved XOR streams also both have fair, pairwise-independent
bits, but their XOR constraints occur at different lags.

The runner screens every binary word of lengths 1–5 that meets the
minimum support on all calibration seeds. It freezes four rules before
scoring fresh seeds: fixed `a`, a supported robust minimum of the
calibration rates, an average of three low-ranked words, and an average
of short words near the next-symbol probability extremes. It evaluates
the same selected words at both candidate depths. No rule uses the
known entropy value for selection.

Use `--help` for options including `--depth`, `--check-depth`,
`--max-cutoff`, `--max-word`, `--min-support`, and seed counts.
Use `--process xor_adjacent` for a single-process run. The destination
must be new. It contains the generated streams, full JSON cutoff
profiles, frozen selections, held-out seed estimates, and `summary.csv`.
See [the checked-in summary](known_rate_summary.csv) and
[handoff](../handoff.md#known-rate-suite-held-out-sync-selection) for the
reference run and interpretation.

## Use and reproduce

Symbol streams are gzip-compressed single ASCII runs, with no headers or blank lines. From the repo root:

```bash
cd synthetic_benchmarks
tar -xf symbols.tar -C data
gzip -dc data/binary/run_01_iid.txt.gz > /tmp/nero-iid.txt
gzip -dc data/binary/run_01_xor.txt.gz > /tmp/nero-xor.txt
# Or regenerate everything as loose files:
python generate.py --out /tmp/nero-synthetic
```

Requires NumPy and SciPy. The exact versions, random seed, integration settings and SHA-256 checksums for the unpacked inputs are in `data/manifest.json`. Chaotic trajectories can diverge numerically across integration libraries or platforms, so use the checked-in data and checksums for exact replay. `data/diagnostics.csv` gives parity, lag-1–32 autocorrelation, and continuous or symbolic Fourier-amplitude mismatch as applicable. No NERO model is trained by the generator. As a first pass, compare NERO's median and full threshold profile across lengths and held-out runs; report results in bits per symbol if the tool output uses that scale or convert explicitly.

