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


## Hosted API check on complete originals

From a Dropbox-synced repository root, with `NERO_PASSWORD` set:

```bash
python3 experiments/humanization/run_full_originals.py --out full_originals_scores
```

By default this reads the same 15 full unedited source documents from
`api_data_collection/generated_txt/` (synced data, not Git-tracked).
`--sources` also accepts the private originals ZIP or a flat directory.
It submits one PDF per document without cropping in Python. The hosted app
chooses its normal 80,000-character window from the complete upload.
`full_originals.csv`, `summary.json`, and `raw/` record the results, including
the actual window offset, decision, cutoff, and coverage. `--prepare-only`
checks source hashes and PDF round trips without calling the hosted service.

## Length control: same 15 unedited originals

The length control reconstructs the exact short inputs used for this pilot and
scores them against the first 80,000 normalized characters of the **same
unedited story**. The long prefix is 79,999 characters if character 80,000
would be a trailing space. Both variants start at offset zero and are sent
to the same API instance. The runner verifies the original file hashes and
checks returned offsets, normalized hashes, lengths, and calibration. No
edited text is used for this control.

Use the private `nero_length_control_originals.zip` directly (no unzip
required), or give `--sources /path/to/api_data_collection/generated_txt`
on a Dropbox-synced checkout.

For a truly offline run, use the **same fitted model file and calibration
sidecar deployed to Cloud Run** (`webapp/models/full_profile_99sp.{txt,json}`
by default). Do not rebuild or recalibrate for this comparison. An alternate
path can be provided with `NERO_MODEL` pointing to the model text file;
the sidecar must be next to it. Once dependencies and artifacts are available,
start the local server from the repo root:

```bash
env -u NERO_PASSWORD -u NERO_SESSION_SECRET -u NERO_REQUIRE_AUTH bash webapp/start.sh
```

In another terminal in the repo:

```bash
webapp/.venv/bin/python experiments/humanization/run_length_control.py \
  --sources nero_length_control_originals.zip \
  --out length_control_scores \
  --expect-threshold 0.4836291713838601
```

The expected cutoff above is the one used by the original deployed pilot.
The same cutoff does not prove identical model weights: use the same
model artifact. To call the **hosted** version instead, pass
`--url https://nero-gp7m2nymma-ue.a.run.app`; it uses `NERO_PASSWORD` and
requires internet access. Use a fresh `--out` per run. `--prepare-only`
verifies and renders all 30 inputs without contacting an API.

`summary.json` counts Human → AI recoveries, AI → Human reversals, and
unchanged or unscored pairs, pooled and by generator. `length_pairs.csv`
contains both scores, decisions, Q02, cutoff and coverage. Exact responses
are saved under `raw/`. Treat nonzero exit status as an incomplete run.
This is an opening-prefix length control, not necessarily the same crop
used for that document in the paper.

## Full-length edited editions

See [FULL_TEXT_EDITS.md](FULL_TEXT_EDITS.md) for the complete-story condition,
provenance, and the scoring command for its private ZIP.
