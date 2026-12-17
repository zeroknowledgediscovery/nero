# NERO on Google Cloud Run

**Current deployed service:** [https://nero-gp7m2nymma-ue.a.run.app/](https://nero-gp7m2nymma-ue.a.run.app/). Access is password-protected; the password is distributed separately from this public repository.

Deploy from the NERO checkout on the machine that has already run the PDF app
(or has access to the original frozen paper archive). This follows the DTAG /
ZeBRA deployment pattern: public HTTPS entry point, **application-level
password login**, Secret Manager, and a dedicated runtime service account.

| Setting | Default |
| --- | --- |
| GCP project | `pkcsaas-01` |
| Region | `us-east1` |
| Cloud Run service | `nero` |
| Artifact Registry | `psisim` (the existing registry) |
| Runtime identity | `nero-runtime@pkcsaas-01.iam.gserviceaccount.com` |
| Secrets | `nero-password`, `nero-session-secret` |
| Compute | 2 vCPUs, 4 GiB; 0–1 instances |
| Analysis concurrency | One reconstruction at a time per instance; additional analyses return 429 while busy |
| Upload limit | 30 MiB PDF (Cloud Run HTTP/1 request limit is 32 MiB including multipart overhead) |
| Request timeout | 3600s maximum; each letter still has the existing 120s timeout |

## Deploy

From the repository root, with the Google Cloud CLI authenticated as a user
authorized for Cloud Build, Cloud Run, Artifact Registry, Secret Manager and
service account IAM:

```bash
git pull --ff-only
gcloud auth login  # only if not already authenticated
unset NERO_MODEL   # use the default calibrated classifier
bash webapp/deploy_cloudrun.sh
```

The first deployment asks for a new **NERO-specific** password (any nonempty password, up to 1024 characters)
twice without echoing it, and generates a separate random session-signing
secret. Both go to Secret Manager through stdin; neither is committed, included
in the build context, or passed as a command-line value. On subsequent runs the
existing secrets are reused. The script creates or reuses the service account
and repository, grants the runtime identity access to just the two NERO
secrets, and pins their enabled numeric versions in the deployed revision.

The script uses `webapp/models/full_profile_99sp.txt` and its matching JSON
sidecar. If neither exists, it builds the calibrated model from the frozen
archive, as described in [README.md](README.md). If only one exists or the
artifact is invalid, it aborts; the app does not fall back to an uncalibrated model. Optionally set
`NERO_MODEL` to the absolute path of another compatible calibrated model pair.
No retraining occurs in Cloud Run.

Cloud Build receives only an allowlisted temporary inference bundle: the
exact binary, the four paper inference helpers, web code, model and metadata,
and four hash-verified numerical example profiles from the frozen manuscript
archive. No raw corpora, full checkpoint archive, manuscripts, local PDFs,
Git history or secrets are uploaded. The trained model is included in the project container image
and Cloud Build's staged source archive; restrict access to that project and
registry, and review build staging retention if needed. Do not make the
registry or staging bucket publicly readable. The temporary local staging
directory is removed when the script exits.

The script builds the Linux x86-64 container, validates the frozen binary and
calibration in the image, deploys the `nero` service, prints its URL, checks
the public minimal health endpoint, and verifies that unauthenticated access
to the root, status API and analysis API is blocked. Open the printed URL in
a browser, enter the password, check the **Ready**
status and upload a known PDF. Compare its Q02, score, cutoff and decision with
the local app. Verify that all four “Try a cohort example” buttons return
results with their known cohort and archived reconstruction provenance.

## Later updates

Run the deployment command again after pulling changes. Use a different
service/project/region only intentionally:
`NERO_GCP_PROJECT`, `NERO_GCP_REGION`, `NERO_GCP_SERVICE`,
`NERO_GCP_REPOSITORY`, `NERO_GCP_PASSWORD_SECRET` and
`NERO_GCP_SESSION_SECRET` override the defaults.

To rotate the password, add a new Secret Manager version without echoing the
value, then rerun the deployment script to pin the updated version. Existing
sessions become invalid on the new revision.

```bash
IFS= read -rs -p 'New NERO password: ' PW; echo
printf '%s' "$PW" | gcloud secrets versions add nero-password --project pkcsaas-01 --data-file=-
unset PW
bash webapp/deploy_cloudrun.sh
```

Retrieve the URL or read logs:

```bash
gcloud run services describe nero --project pkcsaas-01 --region us-east1 --format='value(status.url)'
gcloud run services logs read nero --project pkcsaas-01 --region us-east1 --limit 50
```

Only `GET /api/health` and the sign-in endpoints are intentionally public.
The PDF app, upload API, example list/analysis APIs, result/status API, static assets and API docs require
authentication. Signed sessions expire after eight hours and use Secure,
HttpOnly, SameSite=Strict cookies on Cloud Run. Sign out removes the browser
cookie. A password or session-secret rotation invalidates previously issued
cookies on the new revision. Missing secrets or an invalid/uncalibrated
classifier prevent startup. Local localhost use with no passwords configured
remains unchanged.

This is a shared-password research deployment, not individual identity or an
enterprise authorization service. A strong unique password is recommended, but no minimum complexity or length beyond nonempty input is enforced.
The app delays invalid logins but does not implement distributed rate limiting,
individual account revocation or audit logging; limit sharing to trusted
research users. Use Google IAM/IAP or other managed identity/rate limiting
before broader access. PDFs are processed in the cloud service's temporary
filesystem/memory, not retained by NERO. Cloud Run and Artifact Registry/Cloud
Build can incur usage and storage charges.

For an offline inspection of exactly what will be uploaded (do not commit
the staged model):

```bash
STAGE="$(mktemp -d)"
bash webapp/deploy_cloudrun.sh --stage-only "$STAGE"
# Optional local container build on a machine with Docker:
docker build --platform linux/amd64 -t nero-local "$STAGE"
rm -rf "$STAGE"
```

### In-app API key requests

On the sign-in page, **Request an API key** opens a form instead of launching
a mail app. Submissions store the email, the agreement version, and the UTC
acknowledgment time in the existing private named-key bucket. No outgoing email
or usable key is created by submitting the form. Repeat requests for the same
email are deduplicated. NERO does not retain submitted documents after analysis.

Open **Admin → Key requests → Generate & email** to approve and send the
requester a one-time, 24-hour claim link. The link opens a NERO page; the recipient
must explicitly click **Reveal API key** before the key is activated. The bearer
key is displayed only once. Resending before it is claimed replaces the previous
link, and there is a one-minute cooldown. Provider acceptance is not a delivery
receipt. Email click/open tracking is disabled for these messages. The email
contains the claim link, not the key itself.

**First deployment with email enabled.** Make a [SendGrid Mail Send API key](https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send)
and set up a [verified sender](https://www.twilio.com/docs/sendgrid/for-developers/sending-email/sender-identity).
Use a sender you control. From the Dropbox-synced NERO checkout:

```bash
git switch nero-named-keys &&
git pull --ff-only origin nero-named-keys &&
NERO_KEY_BUCKET=pkcsaas-01-nero-keys \
NERO_MAIL_FROM='YOUR_VERIFIED_SENDER_EMAIL' \
NERO_PUBLIC_ORIGIN=https://nero-gp7m2nymma-ue.a.run.app \
bash webapp/deploy_cloudrun.sh
```

Enter the SendGrid key at the hidden prompt. The deploy script stores it in
Secret Manager as `nero-sendgrid` (or `<service>-sendgrid`) and pins the enabled
version. Later deploys reuse the stored sender/origin and secret. The usual
named-key deployment works without a mail provider: people can submit requests,
but Admin cannot generate and email a key until a sender is configured.
Manual key creation in Admin remains available either way.

After deployment, submit a request using your own email, approve it in Admin,
open the email, click **Reveal API key**, and use the revealed key at sign-in.
Reopening the same claim link should not reveal another key. For a failed or
unconfirmed email, correct the sender configuration, then use **Resend new link**
on the existing request rather than creating another key.
