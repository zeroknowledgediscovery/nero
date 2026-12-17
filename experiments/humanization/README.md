# Paired prose-edit pilot for NERO

This exploratory pilot asks whether a single style-only AI line edit can move an
already-flagged AI passage below the **existing** NERO classifier cutoff. It does
not test human authorship: both variants have AI provenance. These are paired
opening passages, not a full-document or long-window benchmark.

## Cohort and intervention

- 15 fresh archive documents: 8 GPT-5 and 7 Gemini 2.5 Pro. The previously tested
  `gpt_five124.txt` is excluded. Selection did not use scores, labels from NERO,
  or observed cutoff coverage. Within generator, sort by the unsigned FNV-1a
  32-bit hash of the ASCII string `20261216:<filename>` (filename as tiebreaker);
  take eight or seven eligible `.txt` files, respectively. Eligible files
  were at least 120,000 bytes and visible in the retrieved catalog (all 219 GPT-5
  entries and the first 450 Gemini entries returned by the archive listing).
- Opening excerpt: from the start through the first complete paragraph that
  brings the NERO-normalized length to at least 14,000 characters; do not pick
  passages or replace files based on outcomes. These exact inputs are frozen
  in `manifest.json` by SHA-256. Full source hashes and realized lengths are
  included. No source text or edit is committed to the public repository.
- One AI prose pass per excerpt, blinded to NERO: make phrasing more natural,
  trim overworked comparisons, and preserve point of view, plot, characters,
  dialogue beats, and paragraph order. No repeat edits selected on detector
  output. The edits can change length, which is part of the tested treatment.
- Both variants are under the 80,000-character cap, so the whole passage is
  scored, and the API must return offset zero and the expected normalized
  hash/length. This removes the different-random-window confound from the
  initial two-PDF smoke test. It does not remove short-text coverage effects
  or guarantee the resulting scores generalize to full novels.

## Run from the repository root

Download the privately supplied cohort ZIP, which contains the paired
`original/` and `edited/` files. The runner needs Python, PyMuPDF for
locally generating and checking PDFs, and the existing `webapp/nero_client.py`.

```bash
git pull --ff-only
unzip nero_humanization_cohort.zip -d /path/to/cohort
python3 -m pip install pymupdf
python3 experiments/humanization/run.py \
  --inputs /path/to/cohort --out ./humanization_check --prepare-only
python3 experiments/humanization/run.py \
  --inputs /path/to/cohort --out ./humanization_scores
```

The second command makes 30 sequential requests to the hosted NERO API. It
uses `NERO_PASSWORD` if already exported, otherwise prompts privately. This
runs from the command line without a browser, but a hosted API call **does**
require network access and sends the PDF to the NERO server. For a truly
offline comparison, run the calibrated web app locally (see
[webapp README](../../webapp/README.md)) and pass
`--url http://127.0.0.1:8000 --no-auth` for an unprotected local instance.
In either case, preserve the same fitted classifier and cutoff; do not refit
or retune during the pilot. Use a new output directory for each run.

## Read the results

- `raw/`: exact responses (or request errors), one JSON per input.
  `service.json`: reported service version and readiness at start.
- `pairs.csv`: decisions, classifier scores, Q02, coverage, lengths, cutoff,
  deltas, and flag flips. A positive delta means the edited score rose.
- `summary.json`: denominators and flips pooled and by generator. Primary:
  **AI-generated → Human**, out of pairs where both variants returned
  decisions and the original was flagged. Also report the original flag
  count, request errors, and edited abstentions separately. An abstention
  is not a successful flip. Treat nonzero exit status as an incomplete run.
- This is a small, single-pass stress test. Do not infer general robustness,
  a population-level bypass rate, or actual human authorship from it. Report
  the counts rather than a rounded percentage alone.

Test with `python3 experiments/humanization/test_run.py`. Its mocked API
produces synthetic fixture scores only; they are not pilot results.
