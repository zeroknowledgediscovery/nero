# Known-rate synthetic controls

The calibration compares NERO estimates with **analytic entropy rates**, using
five binary processes, 12 independently seeded paths per process, and three
disjoint blocks per path. The 50,000- and 500,000-symbol windows use nested
prefixes of the corresponding blocks, so those two lengths are not independent
replicates. The longer controls contain 90 million input symbols in total.
No ground-truth rates, generator labels, or latent phases are inputs to
the synchronization-word selector.

## Data and exact reproduction

- [results/protocol.json](results/protocol.json): frozen seeds, lengths,
  support rule, cutoff range, candidate budgets, and accuracy criterion.
- [blocks.sha256](blocks.sha256): checksums of all 360 input files, including
  the terminating newline. Each path consists of three plain-text `a/b` blocks.
- `fixture_blocks.tar.gz`: 15 ready-to-run blocks (seed 1, all five families,
  50,000 symbols per block). The generator materializes all 360 blocks with
  exact checksums; the repository does not need a 99 MB text dump.
- [results/validation.csv](results/validation.csv): 360 frozen results, one
  row per family, seed, length and rule. Blank estimates indicate insufficient
  support rather than a measured zero.
- [results/summary.csv](results/summary.csv): support, hit counts, Wilson
  intervals within each family, medians, and absolute errors for each setting.

Use Python 3 and the Linux x86-64 repository binary `bin/nero_new`
([pinned build](https://github.com/zeroknowledgediscovery/nero/blob/b8493cf83646daa80f9dc75fdf3dac9e8a714a1c/bin/nero_new),
SHA-256 `9f8f5e4b128e3c6bcf96c8930f74de430bc2c42cffb322f9d8b7ff9346a20486`).
From this `synthetic/` folder, assuming it is one level inside the new
top-level NERO analysis folder:

```bash
# Inspect or verify the supplied inputs; no binary is needed.
mkdir -p fixture
tar -xzf fixture_blocks.tar.gz -C fixture
python3 materialize_blocks.py --fixture --check-only fixture
python3 materialize_blocks.py generated_blocks  # all 360 inputs
```

```bash
# Exact full rerun. Output directory must not already exist.
python3 run_sync_calibration.py --binary ../../bin/nero_new --out full_rerun
python3 materialize_blocks.py --check-only full_rerun
python3 verify_results.py full_rerun

# Quicker check: one seed for each of the five processes at both lengths.
python3 run_sync_calibration.py --binary ../../bin/nero_new --seeds 1 --out seed01_rerun
python3 verify_results.py --subset seed01_rerun
```

The runner generates the frozen inputs internally using the same function as
`materialize_blocks.py`. It saves all input files, 41-point NERO profiles, and
the exact word selections. For example, to run the fixed-\(a\) reference
directly on the evaluation block of the fair IID fixture:

```bash
OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1 ../../bin/nero_new \
  -f fixture/iid_fair-01-50000/block2.txt -w 0 -x 0 -R 1 -d 200000 -M 40 \
  --shared-counts -o fair_iid_profile.json
```

Fresh master seeds can be used to test generalizability without changing any
selection setting. The frozen-result verifier intentionally rejects such runs.

## Analytic rates

| Generator | Construction | Rate (bits/symbol) |
|---|---|---:|
| Fair IID | Independent fair bits | 1 |
| Biased IID | Independent Bernoulli(0.2) bits | 0.721928… |
| Symmetric Markov | Stationary binary chain, flip probability chosen so its binary entropy is 2/3 | 2/3 |
| Adjacent XOR | Independent blocks (A, B, A ⊕ B), fair A and B, uniformly randomized starting phase | 2/3 |
| Interleaved XOR | Alternating symbols from two independent adjacent-XOR paths, with independent phases | 2/3 |

For IID, the rate equals the binary entropy of the one-symbol marginal.
For the symmetric Markov process, the first bit costs one bit and each
additional bit has conditional entropy equal to that of a flip. Each full
XOR triple has two fresh bits; the unknown starting phase and the partial
blocks at the window edges contribute only a bounded number of bits, which
vanishes after division by sequence length. Splitting the interleaved
sequence into even and odd indices is invertible, and the two subsequences
are independent, so interleaving preserves their mean rate. Both XOR controls
have independent fair marginals for every *pair* of distinct positions:
the examples test higher-order structure the binary marginal and pairwise
correlations cannot see.

## Frozen analysis

Two blocks nominate and select synchronization words. For each length band
1–2, 3–5, 6–8 and 9–10, search observed binary words with at least 60
next-symbol observations in **each** selection block. Nominate words near
both extremes of the empirical next-symbol laws, using the worse of the two
blocks for each extreme. Within 0.01 of an extreme, prefer shorter words, then
greater minimum support, then lexicographic order. Also include `a`. For
each word-length cap (five or ten), retain the nominee minimizing the worse
of the two block-median NERO estimates; ties prefer shorter then
lexicographically earlier words. The fixed-`a` baseline uses no selection.

Score all methods on the same third, untouched block, which is disjoint
from the selection data but shares its path's process and latent phase.
The candidate-context budgets are 20,000 for selection and 200,000 for
evaluation. The reported scalar is the median over cutoffs 0–40. All
runs disable cropping, use one pass and one thread, and share context counts
across cutoffs. The minimum of 60 continuations is also required on the
evaluation block. The criterion was absolute error at most 0.05 bits/symbol
for at least 80% of paths **within each process** at the longer length.
An unsupported path counts as a miss.

At 500,000 symbols per block, the ten-symbol cap hit the error tolerance on
56/60 paths versus 48/60 for the five-symbol cap and 36/60 for fixed `a`.
The ten-symbol cap met the per-process criterion in four of five families,
including 12/12 interleaved XOR paths. On biased IID it hit 9/12
(two unsupported, one inaccurate), versus 12/12 for fixed `a`.
These are finite-sample calibration results, not an assertion that the
selector is universally preferable or consistent.
