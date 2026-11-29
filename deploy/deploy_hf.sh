#!/usr/bin/env bash
# Deploy the SwasthyaSetu backend to a free Hugging Face Space (Docker SDK).
#
# Prerequisites:
#   1. A free account at https://huggingface.co/join
#   2. hf auth login          # paste a WRITE token from https://huggingface.co/settings/tokens
#
# Usage:
#   bash deploy/deploy_hf.sh <hf-username>/<space-name>
#   e.g. bash deploy/deploy_hf.sh arihantpratapsingh/SwasthyaSetu-API
#
# The Space gets a public URL: https://<user>-<space-name>.hf.space
# Then set NEXT_PUBLIC_API_URL to that URL for the frontend build.

set -euo pipefail

REPO_ID="${1:-}"
if [ -z "$REPO_ID" ]; then
  echo "Usage: bash deploy/deploy_hf.sh <hf-username>/<space-name>" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/SwasthyaSetu"
STAGE="$(mktemp -d)"

echo "==> Staging application into $STAGE"
cp -r "$SRC"/. "$STAGE"/
rm -rf "$STAGE/__pycache__" "$STAGE/data/raw" "$STAGE/vectorstore" \
       "$STAGE/frontend" "$STAGE/SwasthyaSetu" "$STAGE/.env" \
       "$STAGE/api.log" "$STAGE/data/processed"
cp "$ROOT/deploy/Dockerfile" "$STAGE/Dockerfile"
cp "$ROOT/deploy/README.md" "$STAGE/README.md"

if [ ! -d "$STAGE/chroma_data" ]; then
  echo "ERROR: chroma_data/ is missing. Build the vector store first:" >&2
  echo "  cd SwasthyaSetu && python ingestion/download_sources.py && python ingestion/run_pipeline.py" >&2
  rm -rf "$STAGE"; exit 1
fi

echo "==> Creating Space $REPO_ID"
hf repo create "$REPO_ID" --repo-type space --space_sdk docker -y || true

echo "==> Uploading (code + chroma store, ~25 MB)"
hf upload "$REPO_ID" "$STAGE" . --repo-type space

rm -rf "$STAGE"

cat <<EOF

==> Uploaded. The Space is building now (first build ~10-15 min: torch + model).

  1. Add the API key:  Space → Settings → Variables and secrets
       GOOGLE_API_KEY = <your key>            (secret)
       CORS_ORIGINS   = http://localhost:3000 (add your frontend URL later)

  2. Wait for the build, then check health:
       curl https://${REPO_ID%%/*}-$(echo "${REPO_ID##*/}" | tr '[:upper:]' '[:lower:]').hf.space/api/health

  3. Point the frontend at it and rebuild:
       echo "NEXT_PUBLIC_API_URL=https://${REPO_ID%%/*}-$(echo "${REPO_ID##*/}" | tr '[:upper:]' '[:lower:]').hf.space" > frontend/.env.local
       cd frontend && npm run build && npm run start
EOF
