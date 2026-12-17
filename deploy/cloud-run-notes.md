# Cloud Run Deployment Notes — my-scion-fabric-serving

## Service

- **Service name:** my-scion-fabric-serving
- **Region:** us-central1 (default; PO may override)
- **Port:** 8080
- **Min instances:** 0 (scale-to-zero)
- **Max instances:** 10 (default)
- **Memory:** 512Mi
- **CPU:** 1

## IAM — Least-privilege service account

The runtime service account requires these roles:
- `roles/datastore.user` — Firestore read/write for demo persistence
- `roles/storage.objectAdmin` on the demo GCS bucket — export writes
- `roles/aiplatform.user` — Vertex AI Gemini calls

No `roles/owner`, `roles/editor`, or `roles/iam.admin`.

## Secrets and configuration

All secrets and configuration must be supplied at deploy time via:
- Cloud Run environment variables (non-sensitive config: REVISION, GCP_PROJECT_ID, GCS_BUCKET_NAME, FIRESTORE_COLLECTION)
- Secret Manager secret references for any API keys or credentials

**Zero hardcoded secrets in the image or source code.**

## Deployment procedure (deployer agent runs this after Wave 1 is verified)

```bash
sha=$(git -C /workspace rev-parse HEAD)
d=/tmp/deploy-$sha
rm -rf "$d" && mkdir -p "$d"
git -C /workspace archive "$sha" | tar -x -C "$d"
gcloud run deploy my-scion-fabric-serving \
  --source="$d" \
  --region=us-central1 \
  --port=8080 \
  --min-instances=0 \
  --max-instances=10 \
  --memory=512Mi \
  --service-account=<SA_EMAIL> \
  --to-latest
```

After deploy: record revision, rollback revision, and commit SHA in `knowledge-plane/state/LIVE.md`.

## Rollback

```bash
gcloud run services update-traffic my-scion-fabric-serving \
  --to-revisions=<PREV_REVISION>=100 \
  --region=us-central1
```
