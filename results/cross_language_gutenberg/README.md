# Gutenberg cross-language checks

## Expanded translation comparisons

Use **language_ratios.csv** for the current analysis and **title_ratios.csv**
for the individual works. English is scored under the same anchor as its
comparison, q for French and v for German. Table 1 in the NMI draft uses
the original archive samples and the expanded translation sets.

| Target | Sample | EN / target | Ratio of medians | Median within-work ratio |
|---|---|---:|---:|---:|
| French | Archive | 4565 / 50 | 1.430 | — |
| French | Four added works | 4 / 4 | 1.593 | 1.584 |
| French | All translations | 9 / 9 | 1.580 | 1.479 |
| German | Archive A + B | 19 / 19 | 0.825 | — |
| German | Four added works | 4 / 4 | 0.884 | 0.900 |
| German | All translations | 9 / 9 | 0.873 | 0.891 |

The French estimate is higher in 9/9 pairs and German lower in 9/9.
Five works occur in both sets. Archive A and B match length, not work.
The agreement in direction holds up better than the initial numerical
agreement. Comparisons depend on edition, normalization and anchor.

Run `python ratios.py` here to regenerate both tables. To re-estimate
the eight additional pairs, get the texts from sources.csv and run
`python expand.py /path/to/nero_new raw/` first. Use UTF-8 files named
by Gutenberg ID, e.g. raw/174.txt. Verify the bytes against new_texts.csv.
The German volume 65346 contains two stories. Only the first is paired.
Added pairs were selected by edition availability, before scoring.
Each comparison uses its own shared relative starts. Dorian Gray is
scored separately for the two comparisons. new_cutoffs.csv contains
all 656 window starts and scores including six zero estimates from
English 236 and 36. Using only jointly positive finite cutoffs gives
median within-title ratios 1.477 and 0.891, respectively.

## Original pilot and anchor diagnostics

Ratios below are **the median of the comparison-language scores divided
by the median of the English scores**, not medians of within-pair ratios.
Each document score is the median of positive finite NERO estimates over
cutoffs 0–40. Reported scores are bits per normalized symbol.

| Comparison | Anchor | English n | Other language n | English median | Other-language median | Ratio |
|---|---|---:|---:|---:|---:|---:|
| French, historical archive | q | 4,565 | 50 | 0.7752 | 1.1087 | 1.4303 |
| French, same-novel translations | q | 5 | 5 | 0.9918 | 1.4178 | 1.4296 |
| German, historical archive | q | 4,565 | 62 | 0.7752 | 0.6415 | 0.8276 |
| German, same-novel translations | q | 5 | 5 | 0.8874 | 0.6149 | 0.6930 |
| German, archive rerun A | q | 12 | 12 | 1.0155 | 0.6847 | 0.6743 |
| German, archive rerun A | v | 12 | 12 | 2.0615 | 1.6995 | 0.8244 |
| German, archive rerun B | v | 7 | 7 | 2.0090 | 1.6894 | 0.8409 |
| German, archive reruns pooled | v | 19 | 19 | 2.0590 | 1.6979 | 0.8247 |
| German, same-novel translations | v | 5 | 5 | 1.9351 | 1.7237 | 0.8907 |

## Provenance and interpretation

- **Historical archive:** Notebook 012 eligible Gutenberg IDs joined to
  Project Gutenberg catalog language tags. Of 4,729 records, 4,565 are
  tagged English only and 27 are tagged multilingual with English. The
  historical mixed-language Gutenberg median is 0.7756, versus 0.7752
  for English only. These records are not all novels or original-language
  editions. The supplemental 150k table uses the archived length field,
  not a new windowing experiment.
- **Translation pilots:** Five curated English novels and published
  translations per language. Each cutoff gets a seeded contiguous
  80,000-symbol window at the same relative start fraction for both
  editions. This is not sentence alignment. Gutenberg wrappers are
  removed; accent folding gives a–z plus spaces, with German ß expanded
  to ss. NERO uses depth 200,000, one rerun and shared counts. German
  *Uncle Tom's Cabin* combines all three published volumes, each with
  its wrapper removed. English originals are kept fixed when comparing
  anchors; French and German pilots share four titles, not all five.
- **French:** Each of the five translations scored higher. In the
  26-letter sweep on identical French crops, q minimized each novel's
  median among complete profiles. Some k medians were lower with
  partial coverage; k never completed a French profile.
- **German:** v was selected without inspecting entropy scores, as
  the rarest letter by average count among letters present at least 60
  times in every window of the ten translation-pilot texts. It actually
  occurred at least 339 times per window there. Every v profile in the
  translations and both archive reruns returned all 41 cutoffs; every
  German translation and every length-matched German archive record
  scored lower than its English comparison under v. German q translation
  profiles had only 3–20 usable cutoffs; no German q profile was complete
  in archive rerun A. Restricting both sides of each translation pair to
  common usable q cutoffs gave a ratio of 0.620.
- **Archive reruns A and B:** Eligible historical German and English
  texts with archived length at least 150,000, no translation-pilot
  titles, up to one work per author in each language and sample.
  German records rank by seeded ID hash; English matches minimize
  absolute log archived-length difference, without score matching.
  B uses a new hash order, excludes A's works and other volumes of those
  works, and prioritizes German authors not in A. No IDs or works are
  reused, but some authors recur. Genres and topics are not matched.
  All reruns use the same 80K crop rule, with q/v sharing the exact crop
  at each cutoff in A. These small reruns do not stand in for the entire
  archive under v.

## Files

- summary.csv: the primary ratios.
- archive_languages.csv and archive_languages_150k.csv: counts, means
  and quartiles by catalog language. Mixed tags are reported separately.
- translations_per_text.csv and archive_reruns_per_text.csv: the
  per-text observed medians, usable cutoff counts, Gutenberg IDs and
  input checksums. The Gutenberg edition URL is
  https://www.gutenberg.org/ebooks/ID.
- french_anchor_sweep.csv: all 26 candidates with coverage and rates.

The direction persisted under pairing by work. French ratios agree in
magnitude in this pilot; German archive reruns agree with each other,
and the German translation ratio under the same anchor is closer to one.
These are measured corpus-, encoding-, and anchor-dependent estimates,
not universal language entropy ratios. Do not compare absolute rates
across q and v as if they were the same measurement.
