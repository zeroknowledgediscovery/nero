# NERO PDF web app

**Hosted app:** [Open NERO PDF analysis](https://nero-gp7m2nymma-ue.a.run.app/). The Cloud Run service is password-protected; contact the corresponding author for access.

Upload a text-bearing English PDF and obtain:

- **Q02**: the manuscript's strict 26-letter, 2nd-percentile entropy-rate estimate (bits per normalized character).
- **Full-profile classifier score**: LightGBM's continuous class-1 (machine-generated) score using the 5,599-feature `notebook012_all_letters` representation.
- **Predicted Human or AI-generated** at a 99% empirical specificity operating point, with the threshold and calibration specificity/sensitivity.
- The 26 letter medians, crop and coverage information, and downloadable JSON containing all 26 × 41 reconstructed rates.



## Predictive value and uncertainty

The displayed decision still uses the frozen 99%-specificity cutoff. The percentage
instead uses the **submitted score**: the AI fraction among held-out scores at or above
it for an AI prediction, or the human fraction among scores at or below it for a Human
prediction. The 95% interval is a Wilson interval with an effective sample size based
on document-group sizes in that tail. It describes uncertainty in the held-out reference
cohort at that threshold, not a posterior probability for the individual input.
An empty reference tail gives “Estimate unavailable,” not a default percentage.

For a model built before this update, deploy updates the JSON sidecar by rescoring the
original held-out calibration fold with the existing frozen booster. It requires the
same Dropbox-synced checkpoints and pinned scikit-learn environment as the original
build. It verifies the original cutoff and confusion counts before writing metadata.
It does not refit the classifier, recompute NERO profiles, or replace the model file.
To do just that step from the NERO checkout:

```bash
webapp/.venv/bin/python webapp/build_model.py --calibrate-existing webapp/models/full_profile_99sp.txt
```

## Named API keys and usage

To turn on named access, deploy from the authenticated NERO checkout:

```bash
NERO_KEY_BUCKET=pkcsaas-01-nero-keys bash webapp/deploy_cloudrun.sh
```

Choose a globally unique bucket name if that one is unavailable. The script creates
a dedicated bucket in the NERO project with uniform access and enforced public-access
prevention, grants the Cloud Run service account object access **on that bucket**,
and prompts for a distinct admin password in Secret Manager. Keep using the same
`NERO_KEY_BUCKET` on later deployments. With named keys enabled, the prior shared
password is disabled unless the deployer explicitly sets `NERO_ALLOW_LEGACY=1`.
That exception is untracked and never grants admin access.

1. Open `/login?admin=1`, sign in with the separate admin password, and select **Admin**.
2. Enter a person or lab name and generate a key. Copy it from the one-time display.
3. A recipient uses the key on the sign-in page or sends it as
   `Authorization: Bearer <key>` in API requests.
4. Use **Disable** to reject future requests under that key, including existing
   browser sessions. **Enable** restores the key without restoring old sessions.
   For rotation, make a new key and disable the old one.

```python
import os
from webapp.nero_client import NeroClient
client = NeroClient(api_key=os.environ["NERO_API_KEY"])
result = client.analyze_pdf("example.pdf")
```

The admin view derives exact totals from immutable objects under `usage/` in
the dedicated bucket. Separate concurrent requests write separate objects. A
successful API response counts as completed, including results that abstain from
an authorship decision; HTTP errors count as failed. Both PDF analysis and built-in
examples are included. The log stores key ID, UTC time, browser or API, operation,
and HTTP status, not keys, document text, names of uploaded files, or scores.
Only the key's SHA-256 digest, display name, and operational metadata are persisted.
This deployment does not impose quotas. Dashboard refresh scans usage object
names, so if traffic grows substantially, add time-partitioned summaries before
making it a high-traffic dashboard. Do not expire the usage prefix if you need
lifetime totals. The request link on sign-in opens a pre-addressed email for the
visitor to send; it does not send email from Cloud Run.


## One-click cohort examples

The app includes four **actual** documents from the strict, shared-window
manuscript archive. Click a card under “Try a cohort example” (no upload needed):

| Cohort | Document | Archive ID |
|---|---|---|
| Gutenberg | Jane Austen, *Pride and Prejudice* | `gutenberg:Guten_index1342.txt` |
| US public-domain corpus | William Howard Taft, *Popular Government* (1913) | `us_pd:populargovernmen00taft.txt` |
| GPT-5 | Generated prose, archive 0 | `gpt5:gpt_five0.txt` |
| Gemini 2.5 Pro | Generated prose, archive 0 | `gemini:gemini_25_pro0.txt` |

The original 80,000-character shared-window reconstruction profiles (26 × 41)
are bundled in `example_profiles.json`, with frozen checkpoint keys, source/crop
hashes, crop positions and expected archive summaries. They are real cached
NERO outputs, not synthetic data or hard-coded classifications. Each click
recomputes Q02 and the 5,599 features and scores them using the **currently loaded
deployment classifier and its calibration**. No native binary calls are needed
for these examples, so results appear quickly. Uploaded PDFs still run the full
native reconstruction. The examples do not store raw text/PDFs, and are not
independent validation. The archive cohort labels are shown separately from
predicted authorship; no outcome is forced to match the cohort label.

The authenticated API supports `GET /api/examples` and
`POST /api/examples/{example_id}/analyze` with IDs `gutenberg`, `us_pd`,
`gpt5`, and `gemini`. JSON includes the standard analysis result, provenance
and an example metadata object; PDF-specific fields are null.

## Quick start (Linux x86-64)

From a NERO checkout containing the synced paper analysis archive:

```bash
git pull
bash webapp/start.sh
```

For password-protected Google Cloud deployment, see [CLOUD_RUN.md](CLOUD_RUN.md).

Open **http://127.0.0.1:8000**. The script makes a virtual environment, installs dependencies, and, only if absent, builds and calibrates the deployment model from the existing scored checkpoints. **No NERO training-corpus recomputation or external text/model API is needed.** Initial model fitting may take a few minutes. Run subsequent launches with the same command.

### Where the training data live

The original repeated grouped CV archived out-of-fold predictions, not a fitted production model. To provide an actual inference classifier, `build_model.py` uses the 7,978 strict manuscript documents (5,193 human, 2,785 AI) to fit **one** model on four folds and calibrate on the first held-out fold of the manuscript's seed-42 stratified group-disjoint CV with the original 5,599-feature schema, 400 trees, depth 5, 15 leaves, learning rate .04, L2 5, minimum leaf 30, row/column sampling .85, seed 42. It verifies the archive, score, split and eligibility hashes and all checkpoint identities. Groups are reconstructed exactly as in the paper, including transitive shared archive group IDs and raw/crop hashes. The calibration fold is fixed in advance and excluded from fitting. No fold is selected for good performance. The predictions used to set the cutoff come from the very same fitted model that serves uploads.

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

The builder writes `webapp/models/full_profile_99sp.txt` (native LightGBM text format) and `full_profile_99sp.json` (provenance, feature schema, model hash and 99%-specificity calibration). Keep both together; the generated artifacts are ignored by Git. They can be copied to another trusted machine running the same app. Set `NERO_MODEL` to an absolute path to the text model file (the JSON must sit beside it) and restart the server. The older uncalibrated `full_profile.txt` model is preserved; start.sh builds the new default file once if absent. A custom old model may still supply a continuous score but cannot supply a 99%-specificity decision. Model and calibration readiness are displayed at the top of the page. If starting manually with no model file, the app returns Q02 only and explicitly marks the classifier unavailable; it never substitutes a heuristic or a dummy model.

## Decision at 99% specificity

The positive class is AI-generated. Sort the continuous scores of the held-out human documents and choose the cutoff at zero-based index `n_human - floor(n_human/100) - 1`. The app predicts **AI-generated if score > cutoff**, otherwise **Human**. Ties at the cutoff are classified human, so the held-out human calibration false-positive count is at most `floor(n_human/100)`. The calibration fold's achieved specificity, sensitivity, cutoff and counts are frozen in the model metadata, displayed in the web UI and returned in the API JSON. The specificity is empirical **on the calibration fold used to set the cutoff**, not an independent test or a guarantee on new populations. The classifier score itself is not a calibrated probability of authorship.

No threshold is transferred from a different fitted model or guessed when calibration is missing. The builder does not retrain on the held-out fold after setting the threshold.

### If the decision is missing

Stop **the existing server** with Ctrl+C before updating; a running Uvicorn
process does not reload Python code just because Git files changed.

```bash
git pull
unset NERO_MODEL  # use the default calibrated model
bash webapp/start.sh
```

Hard-refresh the browser (Ctrl+Shift+R) and analyze the PDF again. In another
terminal, `curl http://127.0.0.1:8000/api/status` should show
`"app_version":"1.2.0"` (or later) and `"decision_ready":true`.
If it reports false, check that both `models/full_profile_99sp.txt` and
`models/full_profile_99sp.json` exist under webapp/ and match. If either file is
missing or invalid, move the incomplete pair out of the models directory and
restart to build a fresh pair from the archive. An older custom model has no
valid 99%-specificity threshold. Browser assets are versioned and new server
responses disable caching to prevent a stale page from hiding the decision.

## Exact inference protocol

1. Extract text using PyMuPDF `page.get_text()`, joined by newlines, matching the historical arXiv archive recovery convention. No OCR or layout inference is added. Headers, footnotes and references that are present in the extracted text are retained.
2. Reuse `entropy_calibration/lower_tail/run.py::normalize_input` for English archived text: lowercase, remove everything except a–z and whitespace, collapse whitespace to single spaces, drop leading/trailing spaces. This is the English protocol, not accent-folded multilingual normalization.
3. Use a single contiguous window of `min(80000, normalized_length)` symbols. The manuscript RNG stream is `random.Random("nero-lower-tail-v1:20261211:" + crop_key)`. For a new PDF there is no archive ID: the app uses the normalized-text SHA-256 as the deterministic crop key. All letters and cutoffs use the same window. The result records the key, seed, start, and hashes.
4. Call the exact frozen `bin/nero_new` executable once per supported starting letter with `-w <0..25> -d 200000 -M 40 -x 0 -R 1 --shared-counts`. Its SHA-256 is verified before execution, and OpenMP is limited to one thread.
5. Per letter, take the median of positive finite cutoff estimates. **All 26** must have valid medians. Q02 is the linearly interpolated 2nd percentile (the mean of the two smallest medians). No redefinition on partial profiles.
6. Construct the original 61 aggregate/rank features plus 26 × 213 exact Notebook 012 features using `notebook012_features.py`. Observed zeros are retained for the feature extractor; unavailable cutoffs remain missing. The ordered feature names are checked against the archived CV feature manifest's SHA-256; no length, cohort, compression or comparator feature enters the classifier.

Short documents are scored under the variable-window archive protocol when all letters are valid, with a warning. If any letter lacks a positive finite estimate, both strict Q02 and classifier score are unavailable. An image-only PDF requires OCR before upload. Arbitrary PDFs and extracted scientific text can differ from the training distribution; a score is **not a calibrated probability of authorship**, not a definitive attribution, and not evidence of misconduct. The reported pooled CV AUC is not an estimate of performance on an unrelated PDF.

## API and configuration

### Hosted API from Python

The hosted app serves the same JSON as its **Download JSON** button. No new
deployment or API key is required. This standard-library client signs in with
the existing app password and keeps the session cookie in memory. Run from
the repository root:

```bash
python3 webapp/nero_client.py document.pdf > result.json
```

The CLI prompts for the password or reads `NERO_PASSWORD` if your automation
supplies it as a secret. Don't put the password on the command line or in Git.
The PDF is uploaded to the configured NERO server.

To call it from Python (with the repository root on the import path):

```python
from getpass import getpass
from webapp.nero_client import NeroClient

nero = NeroClient(password=getpass("NERO app password: "))
result = nero.analyze_pdf("document.pdf")
print(result["decision"], result["classifier_score"], result["q02"])
```

Reuse the client for sequential uploads. HTTP 429 means the server is busy;
wait and retry. A successful response can still have a null score or decision;
inspect `classifier_status`, `decision_status`, and `valid_letters`.
For a local, unprotected instance use `--url http://127.0.0.1:8000 --no-auth`
on the CLI, or pass that URL and omit the password in Python.

### Use the Python client without repository access

GitHub access and NERO app access are separate. If the repository is private,
there are two ways to get the client:

- **With GitHub access:** Clone the private repository with your authorized
  GitHub account and use `from webapp.nero_client import NeroClient` from the
  repository root, as shown above.
- **Without GitHub access:** Ask the NERO maintainer for a copy of
  `webapp/nero_client.py`. Put it next to your Python script and import it
  as a standalone module:

  ```python
  from getpass import getpass
  from nero_client import NeroClient

  nero = NeroClient(password=getpass("NERO app password: "))
  result = nero.analyze_pdf("document.pdf")
  print(result["decision"], result["classifier_score"], result["q02"])
  ```

  The same standalone file also works from the command line:
  `python3 nero_client.py document.pdf > result.json`.

Either way, you need Python 3, network access to the hosted service, and its
app password, which the maintainer supplies separately. The default hosted
URL is built into the client; use `NeroClient(base_url=..., password=...)`
if you have a different deployment. No GitHub token is sent to NERO, and
you don't need the server code, the model, or any third-party Python packages.

**PyPI is optional.** Share the single file for occasional or internal use.
If users need a versioned `pip install` workflow, package just the client and
distribute it as a wheel or through a private package index. Public PyPI is
only useful if you want anyone to be able to install the client; publishing
it would not grant access to the hosted service. Never bundle the app password.

### Local endpoints and server settings

```bash
curl -F file=@document.pdf http://127.0.0.1:8000/api/analyze
curl http://127.0.0.1:8000/api/status
```

- `PORT`: launch port (default 8000).
- `NERO_BINARY`: path to the original executable (same frozen hash required).
- `NERO_MODEL`: path to the native model text file (JSON sidecar required).
- `NERO_MAX_PDF_MIB`: per-file upload limit (local default 40, Cloud Run 30).
- `NERO_LETTER_TIMEOUT`: per-letter timeout in seconds (default 120).
- Limits: 40 MiB PDF, 1,000 pages, 10 million extracted characters, one concurrent analysis per server process. Use a trusted reverse proxy with request-body limits, timeouts, and authentication before exposing the app beyond localhost.

Uploaded PDFs are read by the server, not sent to external model APIs. The application does not save PDFs or extracted text; the normalized crop and binary outputs are in a temporary directory removed on completion/failure. Only run on a trusted Linux server, and keep PyMuPDF current for untrusted PDF parsing. The native executable is Linux x86-64; use a compatible Linux environment on other platforms. A local server is the default; for Cloud Run the authenticated service processes PDFs on Google Cloud, not on the client.

Run smoke tests:

```bash
cd webapp
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
```

The tests use synthetic fixtures (including a temporary test classifier if LightGBM is installed); no simulated classifier is included in the production app.
