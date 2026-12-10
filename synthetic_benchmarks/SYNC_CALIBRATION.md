# NERO calibration protocol: independent evaluation blocks

The exploratory tests showed that choosing a sync word separately on
each path can help. This test asks whether it produces **accurate rates
on an unused block of that path**, without using the true rate for word
selection. All selections, thresholds and simulator settings are fixed
by the runner before its results are summarized.

Run from `synthetic_benchmarks/`:

```bash
./run_sync_calibration.py --out sync-calibration
```

- Five analytic processes: fair IID (1 bit/symbol), biased IID with
  P(b)=0.2 (binary entropy of 0.2), a symmetric Markov chain with rate
  2/3, adjacent fair XOR (2/3), and interleaved fair XOR (2/3).
- Twelve independently seeded paths per process, using three disjoint
  blocks per path. Compare 50,000 against 500,000 symbols per block by
  using nested prefixes of corresponding blocks. Treat the path, not
  its two length settings, as the replicate.
- Require at least 60 next-symbol observations in each selection block.
  Nominate short supported words near each next-symbol probability
  endpoint in four word-length bands. Among the nominees, choose the
  word minimizing the larger of the two block-median NERO estimates.
  Compare a five-symbol cap, a ten-symbol cap, and fixed `a`. All
  three are evaluated on the identical untouched third block, at 200k
  candidates and cutoffs 0–40.
- The working accuracy target is absolute error ≤0.05 bits/symbol on
  at least 80% of the 12 paths **per process at the long length**; report
  the hit count and all unsupported runs as misses. This is a descriptive
  acceptance rule, not an assertion of universal consistency. Also
  report signed errors and absolute error by process.
- Use only Python's standard library and the repository's Linux
  `nero_new`. The output retains the three text blocks, exact per-path
  selections, profiles, and `validation.csv`. Use `--process` to
  restrict the suite, `--seeds` to change replicate count, or a fresh
  `--master-seed` for independent confirmation without retuning.

A word chosen on one path is never transferred to another path. The
holdout block is not independent of the path's latent process and phase,
by design; it is independent of the word-selection data. It measures
within-path transfer, while the 12 seeds measure path-to-path variation.
