# Known-rate Markov word-shuffling control

Two sources on the same 27-symbol alphabet (a-z and space). Let pi assign weights 2 to a-m and 1 to n-z, normalized by 39. For adjacent letters use the kernel Q_r(i,j)=r*1[i=j]+(1-r)*pi(j), whose stationary distribution is pi. After every letter emit a space with probability s=.2, otherwise draw the next letter using Q_.65. After a space, emit a letter using Q_c from the last letter before the space. c=0 defines a first-order reset source; c=.9 defines a second-order source carrying memory across the space. No consecutive spaces. Start with a letter from pi; stop after a fixed number of complete words, omitting the final delimiter. Expected length about six symbols per word.

Stationary space fraction s/(1+s), letter fraction 1/(1+s). Let E(r)=sum_i pi(i) H(Q_r(i,:)) and Hb(s) be binary entropy. Original rate is

h(c) = [Hb(s)+(1-s)E(.65)+s E(c)]/(1+s).

A uniform permutation of the identical words converges locally, as the number of words grows, to the independent-word renewal source with c=0. The shuffled reference is its population rate, not the exact finite-ensemble conditional entropy of permutations. Original/shuffled targets in bits per symbol:

| source | original | shuffled limit | delta |
|---|---:|---:|---:|
| reset | 3.003618 | 3.003618 | 0 |
| cross_space | 2.382491 | 3.003618 | +0.621127 |

The negative control is essential: shuffling complete words of a first-order character Markov chain with a delimiter does not destroy its population within-word dependence. The positive control introduces a precisely quantifiable dependence across the space. Both share word marginals and within-word structure.

Run from repository root:

```bash
python3 entropy_calibration/markov_word_shuffle/run.py --jobs 8
```

Default: ten independent paths per source, 100000 words per path (about 600k characters), original and one uniformly shuffled copy per path, 40 evaluations. No external data. Exact same frozen nero_new hash and standard English flags: -w 16 -d 200000 -M 40 -x 0 -R 1 --shared-counts. Median finite positive cutoff values; gzip level 6 and XZ preset 1 on the identical normalized ASCII payload. Compare NERO's paired response and absolute estimates with analytical targets, not only compressor changes. Boundary mutual information and copy fraction directly verify removal of the cross-word dependence, with finite-sample plug-in bias expected. Use --prepare-only to check input generation without binary; --out for a fresh protocol. Outputs runs/pilot/{input_checks,scores,paired,summary}.csv and profiles/. No numerical NERO results yet; local run required. This is separate from the existing lag-4/lag-8 calibration; no manuscript edits.
