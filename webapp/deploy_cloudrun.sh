#!/usr/bin/env bash
# Stage the frozen inference runtime and deploy to the same GCP project as DTAG.
# The only data uploaded are the inference code, frozen native binary and fitted
# 99%-specificity model + metadata and four numerical example profiles.
# Never submit the full research checkout.
set -euo pipefail
set +x  # Never trace password provisioning.
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
PROJECT="${NERO_GCP_PROJECT:-pkcsaas-01}"
REGION="${NERO_GCP_REGION:-us-east1}"
SERVICE="${NERO_GCP_SERVICE:-nero}"
REGISTRY="${NERO_GCP_REPOSITORY:-psisim}"
SA_NAME="${SERVICE}-runtime"
SA_EMAIL="${SA_NAME}@${PROJECT}.iam.gserviceaccount.com"
PASSWORD_SECRET="${NERO_GCP_PASSWORD_SECRET:-${SERVICE}-password}"
SESSION_SECRET="${NERO_GCP_SESSION_SECRET:-${SERVICE}-session-secret}"
MODEL="${NERO_MODEL:-$ROOT/webapp/models/full_profile_99sp.txt}"
META="${MODEL%.txt}.json"
VENV="$ROOT/webapp/.venv"
PYTHON="${PYTHON:-python3}"
STAGE_ONLY=0

if [[ "${1:-}" == "--stage-only" && "$#" -eq 2 ]]; then
  STAGE_ONLY=1
  STAGE="$2"
  mkdir -p "$STAGE"
  STAGE="$(cd "$STAGE" && pwd)"
  if [[ -n "$(ls -A "$STAGE")" ]]; then
    echo "Staging directory must be empty: $STAGE" >&2; exit 2
  fi
elif [[ "$#" -ne 0 ]]; then
  echo "Usage: bash webapp/deploy_cloudrun.sh [--stage-only EMPTY_DIRECTORY]" >&2; exit 2
else
  command -v gcloud >/dev/null || { echo "Install and authenticate the Google Cloud CLI, then retry." >&2; exit 2; }
  gcloud auth print-access-token >/dev/null || { echo "Run gcloud auth login, then retry." >&2; exit 2; }
  STAGE="$(mktemp -d)"
  trap 'rm -rf -- "$STAGE"' EXIT
fi

if [[ "$MODEL" != *.txt ]]; then
  echo "NERO_MODEL must be the path to a calibrated .txt model." >&2; exit 2
fi
# An executable venv is not proof that dependency installation finished.
# Repair incomplete environments, reusing the same pinned requirements.
if [[ ! -x "$VENV/bin/python" ]]; then
  "$PYTHON" -m venv "$VENV"
fi
if ! "$VENV/bin/python" -c 'import numpy, lightgbm, sklearn, fitz, fastapi, uvicorn, python_multipart' >/dev/null 2>&1; then
  echo "Installing or repairing NERO web app dependencies..."
  if ! "$VENV/bin/python" -m pip --version >/dev/null 2>&1; then
    "$VENV/bin/python" -m ensurepip --upgrade
  fi
  "$VENV/bin/python" -m pip install -r "$ROOT/webapp/requirements.txt"
  "$VENV/bin/python" -c 'import numpy, lightgbm, sklearn, fitz, fastapi, uvicorn, python_multipart'
fi
if [[ ! -f "$MODEL" && ! -f "$META" && -z "${NERO_MODEL:-}" ]]; then
  echo "Building the calibrated model from the synced paper archive..."
  "$VENV/bin/python" "$ROOT/webapp/build_model.py"
fi
if [[ ! -f "$MODEL" || ! -f "$META" ]]; then
  echo "Missing calibrated model or JSON sidecar. See webapp/README.md." >&2; exit 2
fi
PYTHONPATH="$ROOT/webapp" "$VENV/bin/python" - "$MODEL" <<'PY'
from pathlib import Path
import sys
from engine import ROOT, binary_check, FullProfileModel
from examples import load_examples
assert len(load_examples()) == 4
binary_check(ROOT / "bin" / "nero_new")
model = FullProfileModel(Path(sys.argv[1]))
if model.calibration is None:
    raise SystemExit("Refusing to deploy an uncalibrated classifier; unset NERO_MODEL and use the default model.")
print("Validated native binary, classifier, feature schema and 99%-specificity metadata.")
PY

# Explicit allowlist; this also excludes git history, environment files, raw
# corpora, checkpoints, manuscripts, PDFs and other local model artifacts.
for f in webapp/app.py webapp/auth.py webapp/engine.py webapp/calibration.py \
  webapp/examples.py webapp/example_profiles.json \
  webapp/requirements.txt webapp/static/index.html webapp/static/style.css webapp/static/app.js \
  entropy_calibration/lower_tail/run.py entropy_calibration/lower_tail/notebook012_features.py \
  entropy_calibration/expanded/common.py entropy_calibration/english/prepare_corpus.py; do
  install -D -m 0644 "$ROOT/$f" "$STAGE/$f"
done
install -D -m 0755 "$ROOT/bin/nero_new" "$STAGE/bin/nero_new"
install -D -m 0644 "$MODEL" "$STAGE/webapp/models/full_profile_99sp.txt"
install -D -m 0644 "$META" "$STAGE/webapp/models/full_profile_99sp.json"
install -m 0644 "$ROOT/webapp/Dockerfile" "$STAGE/Dockerfile"
echo "Staged inference runtime and calibrated classifier."
if [[ "$STAGE_ONLY" == 1 ]]; then
  echo "Staging directory: $STAGE (contains model; keep private)"
  exit 0
fi

REV="$(git rev-parse --short HEAD)"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT}/${REGISTRY}/${SERVICE}:${REV}-$(date -u +%Y%m%d%H%M%S)"
echo "Project: $PROJECT | Region: $REGION | Service: $SERVICE"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com secretmanager.googleapis.com --project "$PROJECT"

# Unique NERO secrets, provision once. Password never appears in a command
# argument or the checkout. Pin enabled numeric versions on each deployment.
if ! gcloud secrets describe "$PASSWORD_SECRET" --project "$PROJECT" >/dev/null 2>&1; then
  [[ -t 0 ]] || { echo "Create $PASSWORD_SECRET interactively first." >&2; exit 2; }
  IFS= read -rs -p "New NERO password: " PW; echo
  IFS= read -rs -p "Confirm NERO password: " CONFIRM; echo
  [[ "${#PW}" -ge 1 && "${#PW}" -le 1024 && "$PW" == "$CONFIRM" ]] || { unset PW CONFIRM; echo "Passwords must be nonempty, match, and fit within 1024 characters." >&2; exit 2; }
  printf '%s' "$PW" | gcloud secrets create "$PASSWORD_SECRET" --project "$PROJECT" --replication-policy automatic --data-file=-
  unset PW CONFIRM
fi
if ! gcloud secrets describe "$SESSION_SECRET" --project "$PROJECT" >/dev/null 2>&1; then
  "$VENV/bin/python" -c 'import secrets; print(secrets.token_hex(32), end="")' | \
    gcloud secrets create "$SESSION_SECRET" --project "$PROJECT" --replication-policy automatic --data-file=-
fi
version() {
  local name
  name="$(gcloud secrets versions list "$1" --project "$PROJECT" --filter='state=ENABLED' --sort-by=~createTime --limit=1 --format='value(name)')"
  name="${name##*/}"
  [[ "$name" =~ ^[0-9]+$ ]] || { echo "No enabled version of $1" >&2; return 2; }
  printf '%s' "$name"
}
PASS_VERSION="$(version "$PASSWORD_SECRET")"
SESSION_VERSION="$(version "$SESSION_SECRET")"

if ! gcloud iam service-accounts describe "$SA_EMAIL" --project "$PROJECT" >/dev/null 2>&1; then
  gcloud iam service-accounts create "$SA_NAME" --project "$PROJECT" --display-name "NERO Cloud Run runtime"
fi
for secret in "$PASSWORD_SECRET" "$SESSION_SECRET"; do
  bound=0
  for attempt in {1..8}; do
    if gcloud secrets add-iam-policy-binding "$secret" --project "$PROJECT" \
      --member "serviceAccount:$SA_EMAIL" --role roles/secretmanager.secretAccessor >/dev/null; then
      bound=1; break
    fi
    echo "Waiting for IAM propagation (attempt $attempt/8)..." >&2; sleep 10
  done
  [[ "$bound" == 1 ]] || { echo "Cannot grant runtime secret access." >&2; exit 1; }
done
if ! gcloud artifacts repositories describe "$REGISTRY" --project "$PROJECT" --location "$REGION" >/dev/null 2>&1; then
  gcloud artifacts repositories create "$REGISTRY" --project "$PROJECT" --location "$REGION" --repository-format docker
fi
gcloud builds submit "$STAGE" --project "$PROJECT" --tag "$IMAGE" --timeout 1200s
gcloud run deploy "$SERVICE" --project "$PROJECT" --region "$REGION" --image "$IMAGE" \
  --allow-unauthenticated --service-account "$SA_EMAIL" --port 8080 \
  --cpu 2 --memory 4Gi --concurrency 4 --min-instances 0 --max-instances 1 --timeout 3600 \
  --set-env-vars 'NERO_REQUIRE_AUTH=1,NERO_REQUIRE_CALIBRATED_MODEL=1,NERO_MAX_PDF_MIB=30' \
  --set-secrets "NERO_PASSWORD=$PASSWORD_SECRET:$PASS_VERSION,NERO_SESSION_SECRET=$SESSION_SECRET:$SESSION_VERSION"

URL="$(gcloud run services describe "$SERVICE" --project "$PROJECT" --region "$REGION" --format='value(status.url)')"
echo "NERO URL: $URL"
curl -fsS --retry 4 --retry-delay 2 "$URL/api/health"; echo
for endpoint in /api/status /api/analyze /api/examples /api/examples/gutenberg/analyze; do
  method=GET; [[ "$endpoint" == */analyze ]] && method=POST
  code="$(curl -sS -o /dev/null -w '%{http_code}' -X "$method" "$URL$endpoint")"
  [[ "$code" == 401 ]] || { echo "Unexpected unauthenticated $endpoint: $code" >&2; exit 1; }
done
code="$(curl -sS -o /dev/null -w '%{http_code}' "$URL/")"
[[ "$code" == 303 ]] || { echo "Expected login redirect: $code" >&2; exit 1; }
echo "Password gate verified. Open $URL, enter the password, check classifier readiness and analyze a PDF."
