# Synthetic NERO benchmarks

These are generated data, not experimental turbulence measurements and not detector performance results. The six indexed replicates of each experiment use fixed seeded random streams. Only compare or split whole runs; record lengths within a run are nested.

## Quick test with `nero_new`

Use the checked-in Linux x86-64 binary. Start in `synthetic_benchmarks/`
(`cd synthetic_benchmarks` from the repository root). This runs four inputs,
each across cutoffs 0–40, and prints the median of each 41-value profile.
It needs Bash, tar, gzip, and Python 3 (standard library only). It does not
train a model or modify the checkout.

```bash
(
  set -euo pipefail
  work=$(mktemp -d /tmp/nero-pilot.XXXXXX)
  tar -xf symbols.tar -C "$work"
  export OMP_NUM_THREADS=1

  for input in \
    binary/run_01_iid \
    binary/run_01_xor \
    lorenz/run_01_8192_x \
    lorenz/run_01_8192_symbol_iaaft
  do
    gzip -dc "$work/$input.txt.gz" > "$work/$input.txt"
    ../bin/nero_new -f "$work/$input.txt" -w 0 -x 0 -R 1 \
      -d 20000 -M 40 --shared-counts -o "$work/$input.json"
  done

  python3 - "$work" <<'PY'
import json
import statistics
import sys
from pathlib import Path

root = Path(sys.argv[1])
for p in sorted(root.glob("*/*.json")):
    rates = json.loads(p.read_text())["entropy_rate"]
    if len(rates) != 41:
        raise ValueError(f"{p}: expected 41 cutoffs, got {len(rates)}")
    print(f"{p.stem:30s} median={statistics.median(rates):.3f} bits/symbol")
PY
  echo "Full profiles: $work"
)
```

| Input | Expected NERO median (bits/symbol) |
| --- | ---: |
| IID fair bits | 0.996 |
| XOR blocks | 0.794 |
| Lorenz original (8,192 symbols) | 0.931 |
| Lorenz symbol-matched surrogate (8,192 symbols) | 0.848 |

These are pilot results with a 20,000-candidate cap, not default-depth results.
The XOR entropy rate is known to be **2/3**; 0.794 is the estimator output.
The true entropy rates of the Lorenz inputs are not known. To run the other
independent replicates, replace `run_01` with `run_02` through `run_06`.
Keep the input length and options fixed within each comparison.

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

