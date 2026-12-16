# NERO PDF web app

Upload a text-bearing English PDF and obtain:

- **Q02**: the manuscript's strict 26-letter, 2nd-percentile entropy-rate estimate (bits per normalized character).
- **Full-profile classifier score**: LightGBM's continuous class-1 (machine-generated) score using the 5,599-feature `notebook012_all_letters` representation.
- The 26 letter medians, crop and coverage information, and downloadable JSON containing all 26 × 41 reconstructed rates.

## Quick start (Linux x86-64)

From a NERO checkout containing the synced paper analysis archive:

```bash
git pull
bash webapp/start.sh
```

Open **http://127.0.0.1:8000**. The script makes a virtual environment, installs dependencies, and, only if absent, builds the deployment model from the existing scored checkpoints. **No NERO training-corpus recomputation or external text/model API is needed.** Initial model fitting may take a few minutes. Run subsequent launches with the same command.

### Where the training data live

The original repeated grouped CV archived out-of-fold predictions, not a fitted production model. To provide an actual inference classifier, `build_model.py` refits **one** model on all 7,978 strict manuscript documents (5,193 human, 2,785 AI) with the original 5,599-feature schema, 400 trees, depth 5, 15 leaves, learning rate .04, L2 5, minimum leaf 30, row/column sampling .85, seed 42. It verifies the archive, score, split and eligibility hashes and all checkpoint identities. This deployment model is **not** a cross-validation fold and its training performance is not the paper's held-out AUC.

Required synced inputs (normally already present in the Dropbox NERO checkout):

```
entropy_calibration/lower_tail/runs/replacement_v1/
  manifests_variable/archive.csv
  archive_variable_shared/
    protocol.json
    scores.csv
    checkpoints/*.json
notebooks/results012/
  split_manifest.csv
  document_eligibility.csv
```

These large run artifacts are not in this Git repository. If working on a different checkout, point the builder at the original synced run and manifest:

```bash
cd webapp
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build_model.py \
  --run-dir /path/to/archive_variable_shared \
  --manifest /path/to/manifests_variable/archive.csv \
  --jobs 8
.venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

The builder requires the **exact** paper inputs, including their byte hashes. Do not regenerate/rebase the frozen manifest just to build the model; the builder only reads the manifest for IDs and checkpoint keys and does not need the source paths in it to exist.

The builder writes `webapp/models/full_profile.txt` (native LightGBM text format) and `full_profile.json` (provenance, feature schema and model hash). Keep both together; the generated artifacts are ignored by Git. They can be copied to another trusted machine running the same app. Set `NERO_MODEL` to an absolute path to the text model file (the JSON must sit beside it) and restart the server. Model readiness is displayed at the top of the page. If starting manually with no model file, the app returns Q02 only and explicitly marks the classifier unavailable; it never substitutes a heuristic or a dummy model.

## Exact inference protocol

1. Extract text using PyMuPDF `page.get_text()`, joined by newlines, matching the historical arXiv archive recovery convention. No OCR or layout inference is added. Headers, footnotes and references that are present in the extracted text are retained.
2. Reuse `entropy_calibration/lower_tail/run.py::normalize_input` for English archived text: lowercase, remove everything except a–z and whitespace, collapse whitespace to single spaces, drop leading/trailing spaces. This is the English protocol, not accent-folded multilingual normalization.
3. Use a single contiguous window of `min(80000, normalized_length)` symbols. The manuscript RNG stream is `random.Random("nero-lower-tail-v1:20261211:" + crop_key)`. For a new PDF there is no archive ID: the app uses the normalized-text SHA-256 as the deterministic crop key. All letters and cutoffs use the same window. The result records the key, seed, start, and hashes.
4. Call the exact frozen `bin/nero_new` executable once per supported starting letter with `-w <0..25> -d 200000 -M 40 -x 0 -R 1 --shared-counts`. Its SHA-256 is verified before execution, and OpenMP is limited to one thread.
5. Per letter, take the median of positive finite cutoff estimates. **All 26** must have valid medians. Q02 is the linearly interpolated 2nd percentile (the mean of the two smallest medians). No redefinition on partial profiles.
6. Construct the original 61 aggregate/rank features plus 26 × 213 exact Notebook 012 features using `notebook012_features.py`. Observed zeros are retained for the feature extractor; unavailable cutoffs remain missing. The ordered feature names are checked against the archived CV feature manifest's SHA-256; no length, cohort, compression or comparator feature enters the classifier.

Short documents are scored under the variable-window archive protocol when all letters are valid, with a warning. If any letter lacks a positive finite estimate, both strict Q02 and classifier score are unavailable. An image-only PDF requires OCR before upload. Arbitrary PDFs and extracted scientific text can differ from the training distribution; a score is **not a calibrated probability of authorship**, not a definitive attribution, and not evidence of misconduct. The reported pooled CV AUC is not an estimate of performance on an unrelated PDF.

## API and configuration

```bash
curl -F file=@document.pdf http://127.0.0.1:8000/api/analyze
curl http://127.0.0.1:8000/api/status
```

- `PORT`: launch port (default 8000).
- `NERO_BINARY`: path to the original executable (same frozen hash required).
- `NERO_MODEL`: path to the native model text file (JSON sidecar required).
- `NERO_LETTER_TIMEOUT`: per-letter timeout in seconds (default 120).
- Limits: 40 MiB PDF, 1,000 pages, 10 million extracted characters, one concurrent analysis per server process. Use a trusted reverse proxy with request-body limits, timeouts, and authentication before exposing the app beyond localhost.

Uploaded PDFs are read by the server, not sent to a third party. The application does not save PDFs or extracted text; the normalized crop and binary outputs are in a temporary directory removed on completion/failure. Only run on a trusted Linux server, and keep PyMuPDF current for untrusted PDF parsing. The native executable is Linux x86-64; use a compatible Linux environment on other platforms. A local server is the default, not a public deployed site.

Run smoke tests:

```bash
cd webapp
.venv/bin/python -m unittest discover -s tests -v
```

The tests use synthetic fixtures (including a temporary test classifier if LightGBM is installed); no simulated classifier is included in the production app.
