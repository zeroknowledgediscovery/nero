#!/usr/bin/env bash
# Stage the frozen inference runtime and deploy to the same GCP project as DTAG.
# The only data uploaded are the inference code, frozen native binary and fitted
# model + calibration metadata and four numerical example profiles.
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
ADMIN_SECRET="${NERO_GCP_ADMIN_SECRET:-${SERVICE}-admin-password}"
KEY_BUCKET="${NERO_KEY_BUCKET:-}"
MAIL_SECRET="${SERVICE}-sendgrid"
MAIL_FROM="${NERO_MAIL_FROM:-}"
PUBLIC_ORIGIN="${NERO_PUBLIC_ORIGIN:-}"
ALLOW_LEGACY="${NERO_ALLOW_LEGACY:-0}"
[[ "$ALLOW_LEGACY" =~ ^[01]$ ]] || { echo "NERO_ALLOW_LEGACY must be 0 or 1." >&2; exit 2; }
if [[ -n "$KEY_BUCKET" && ! "$KEY_BUCKET" =~ ^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$ ]]; then
  echo "NERO_KEY_BUCKET must be a bucket name, not a gs:// URL." >&2; exit 2
fi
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
# Legacy deployment sidecars carry only cutoff-level counts. Rescore the held-out
# checkpoints with the existing booster before staging a score-specific rollout.
if ! "$VENV/bin/python" -c 'import json,sys; sys.exit(0 if "score_predictive_values" in json.load(open(sys.argv[1])) else 1)' "$META"; then
  echo "Adding score-specific predictive values from the frozen calibration fold (no refit)..."
  "$VENV/bin/python" "$ROOT/webapp/build_model.py" --calibrate-existing "$MODEL"
fi
PYTHONPATH="$ROOT/webapp" "$VENV/bin/python" - "$MODEL" <<'PY'
from pathlib import Path
import sys
from engine import ROOT, binary_check, FullProfileModel
from examples import load_examples
from calibration import decision_operating_point
assert len(load_examples()) == 4
binary_check(ROOT / "bin" / "nero_new")
model = FullProfileModel(Path(sys.argv[1]))
if model.calibration is None or model.score_tails is None:
    raise SystemExit("Refusing to deploy without fixed and score-specific calibration metadata.")
point = decision_operating_point(model.calibration, model.score_tails)
print("Validated native binary, classifier, feature schema and calibration metadata.")
print(f"Decision cutoff: {point['threshold']:.2f}; held-out specificity "
      f"{point['specificity']:.2%}; held-out sensitivity {point['sensitivity']:.2%}.")
for name, field in (("AI PPV", "ppv"), ("Human NPV", "npv")):
    band = point[field]
    if band is None:
        print(f"{name} at {point['threshold']:.2f}: unavailable.")
    else:
        print(f"{name} at {point['threshold']:.2f}: {band['value']:.2%} "
              f"(95% interval {band['lower']:.2%}–{band['upper']:.2%}).")
PY

# Explicit allowlist; this also excludes git history, environment files, raw
# corpora, checkpoints, manuscripts, PDFs and other local model artifacts.
for f in webapp/app.py webapp/auth.py webapp/key_store.py webapp/engine.py webapp/calibration.py \
  webapp/examples.py webapp/example_profiles.json webapp/key_requests.py webapp/static/key-access.js \
  webapp/requirements.txt webapp/static/index.html webapp/static/style.css webapp/static/app.js webapp/static/nero-visor.svg \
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
  artifactregistry.googleapis.com secretmanager.googleapis.com storage.googleapis.com --project "$PROJECT"
# Prevent accidentally disabling named authentication on later redeployments.
current_spec="$(gcloud run services describe "$SERVICE" --project "$PROJECT" --region "$REGION" --format=json 2>/dev/null || true)"
if [[ -n "$current_spec" ]]; then
  current_bucket="$(printf '%s' "$current_spec" | "$VENV/bin/python" -c 'import json,sys; spec=json.load(sys.stdin); env=spec.get("spec",{}).get("template",{}).get("spec",{}).get("containers",[{}])[0].get("env",[]); print(next((x.get("value","") for x in env if x.get("name")=="NERO_KEY_BUCKET"),""))')"
  if [[ -n "$current_bucket" && "$KEY_BUCKET" != "$current_bucket" ]]; then
    echo "This service already uses bucket $current_bucket. Set NERO_KEY_BUCKET to that bucket before redeploying." >&2
    exit 2
  fi
  # Keep the mail configuration on deploys that don't supply these settings.
  current_env() {
    printf '%s' "$current_spec" | "$VENV/bin/python" -c 'import json,sys; spec=json.load(sys.stdin); env=spec.get("spec",{}).get("template",{}).get("spec",{}).get("containers",[{}])[0].get("env",[]); print(next((x.get("value","") for x in env if x.get("name")==sys.argv[1]),""))' "$1"
  }
  MAIL_FROM="${MAIL_FROM:-$(current_env NERO_MAIL_FROM)}"
  PUBLIC_ORIGIN="${PUBLIC_ORIGIN:-$(current_env NERO_PUBLIC_ORIGIN)}"
fi
unset current_spec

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
RUNTIME_SECRETS=("$PASSWORD_SECRET" "$SESSION_SECRET")
SECRETS_ARG="NERO_PASSWORD=$PASSWORD_SECRET:$PASS_VERSION,NERO_SESSION_SECRET=$SESSION_SECRET:$SESSION_VERSION"
ENV_ARG="NERO_REQUIRE_AUTH=1,NERO_REQUIRE_CALIBRATED_MODEL=1,NERO_MAX_PDF_MIB=30"
if [[ -n "$KEY_BUCKET" ]]; then
  if ! gcloud storage buckets describe "gs://$KEY_BUCKET" --project "$PROJECT" >/dev/null 2>&1; then
    gcloud storage buckets create "gs://$KEY_BUCKET" --project "$PROJECT" --location "$REGION" \
      --uniform-bucket-level-access --public-access-prevention
  fi
  project_number="$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')"
  gcloud storage buckets describe "gs://$KEY_BUCKET" --project "$PROJECT" --raw --format=json | \
    "$VENV/bin/python" -c 'import json,sys; b=json.load(sys.stdin); iam=b.get("iamConfiguration",{}); u=iam.get("uniformBucketLevelAccess",{}).get("enabled"); app=iam.get("publicAccessPrevention"); owner=b.get("projectNumber"); sys.exit(0 if str(owner)==sys.argv[1] and u is True and app=="enforced" else "Use a dedicated bucket in this project with uniform access and public-access prevention enforced.")' "$project_number"
  gcloud storage buckets add-iam-policy-binding "gs://$KEY_BUCKET" \
    --member "serviceAccount:$SA_EMAIL" --role roles/storage.objectUser --project "$PROJECT" >/dev/null
  if ! gcloud secrets describe "$ADMIN_SECRET" --project "$PROJECT" >/dev/null 2>&1; then
    [[ -t 0 ]] || { echo "Create $ADMIN_SECRET interactively first." >&2; exit 2; }
    IFS= read -rs -p "New NERO admin password (8+ characters): " APW; echo
    IFS= read -rs -p "Confirm NERO admin password: " ACONFIRM; echo
    [[ "${#APW}" -ge 8 && "${#APW}" -le 1024 && "$APW" == "$ACONFIRM" ]] || {
      unset APW ACONFIRM; echo "Admin passwords must match and be 8 to 1024 characters." >&2; exit 2;
    }
    printf '%s' "$APW" | gcloud secrets create "$ADMIN_SECRET" --project "$PROJECT" --replication-policy automatic --data-file=-
    unset APW ACONFIRM
  fi
  ADMIN_VERSION="$(version "$ADMIN_SECRET")"
  RUNTIME_SECRETS+=("$ADMIN_SECRET")
  SECRETS_ARG+=",NERO_ADMIN_PASSWORD=$ADMIN_SECRET:$ADMIN_VERSION"
  ENV_ARG+=",NERO_KEY_BUCKET=$KEY_BUCKET,NERO_ALLOW_LEGACY=$ALLOW_LEGACY"
fi
if [[ -n "$MAIL_FROM" || -n "$PUBLIC_ORIGIN" ]]; then
  [[ -n "$KEY_BUCKET" && -n "$MAIL_FROM" && -n "$PUBLIC_ORIGIN" ]] || {
    echo "Set NERO_KEY_BUCKET, NERO_MAIL_FROM and NERO_PUBLIC_ORIGIN together." >&2; exit 2;
  }
  PYTHONPATH="$ROOT/webapp" "$VENV/bin/python" - "$MAIL_FROM" "$PUBLIC_ORIGIN" <<'PYMAIL'
import sys
from key_requests import SendGridMailer
try:
    SendGridMailer("validation-only", *sys.argv[1:])
    assert "," not in sys.argv[2] and "," not in sys.argv[1]
except (ValueError, AssertionError):
    sys.exit("Use a verified sender email and an HTTPS origin without a path.")
PYMAIL
  if ! gcloud secrets describe "$MAIL_SECRET" --project "$PROJECT" >/dev/null 2>&1; then
    [[ -t 0 ]] || { echo "Create $MAIL_SECRET interactively first." >&2; exit 2; }
    IFS= read -rs -p "SendGrid Mail Send API key: " SENDGRID_KEY; echo
    [[ "$SENDGRID_KEY" == SG.* ]] || { unset SENDGRID_KEY; echo "Expected a SendGrid API key." >&2; exit 2; }
    printf '%s' "$SENDGRID_KEY" | gcloud secrets create "$MAIL_SECRET" --project "$PROJECT" --replication-policy automatic --data-file=-
    unset SENDGRID_KEY
  fi
  MAIL_VERSION="$(version "$MAIL_SECRET")"
  RUNTIME_SECRETS+=("$MAIL_SECRET")
  SECRETS_ARG+=",NERO_SENDGRID_API_KEY=$MAIL_SECRET:$MAIL_VERSION"
  ENV_ARG+=",NERO_MAIL_FROM=$MAIL_FROM,NERO_PUBLIC_ORIGIN=$PUBLIC_ORIGIN"
fi
for secret in "${RUNTIME_SECRETS[@]}"; do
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
  --set-env-vars "$ENV_ARG" \
  --set-secrets "$SECRETS_ARG"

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
if [[ -n "$KEY_BUCKET" ]]; then
  code="$(curl -sS -o /dev/null -w '%{http_code}' "$URL/api/admin/keys")"
  [[ "$code" == 403 ]] || { echo "Unexpected unauthenticated admin response: $code" >&2; exit 1; }
  curl -fsS "$URL/request-api-key" >/dev/null
  echo "Access gate verified. Open $URL/login?admin=1 to create the first named API key."
else
  echo "Password gate verified. Open $URL, enter the password, check classifier readiness and analyze a PDF."
fi
